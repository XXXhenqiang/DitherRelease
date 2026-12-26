"""Flask 入口 + API 路由：DP 数据发布系统。

运行：uv run python app.py  →  http://localhost:5000

API 约定：
- 预算不足时返回 HTTP 200 + {"ok": false, "reason": ...}，
  由查询面板就地展示原因，不使用 4xx。
- 界面只暴露统计结果与分布，不返回任何单条原始记录。
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory

from dp import PrivacyBudget, AuditLog
from dp.mechanisms import (
    clip_values,
    laplace_mechanism,
    exponential_mechanism,
)

# ----------------------------------------------------------------------
# 数据集与公开元数据
# ----------------------------------------------------------------------

DATA_PATH = "data/iris.csv"

# 公开值域（领域知识给定的固定范围，非从数据推断——这是灵敏度有界的前提）
FIELD_META = {
    "sepal_length": {"type": "numeric", "domain": [4.0, 8.0]},
    "sepal_width": {"type": "numeric", "domain": [2.0, 4.5]},
    "petal_length": {"type": "numeric", "domain": [1.0, 7.0]},
    "petal_width": {"type": "numeric", "domain": [0.0, 2.5]},
    "species": {"type": "categorical"},
}

DF = pd.read_csv(DATA_PATH)

NUMERIC_FIELDS = [f for f, m in FIELD_META.items() if m["type"] == "numeric"]
CATEGORICAL_FIELDS = [f for f, m in FIELD_META.items() if m["type"] == "categorical"]

budget = PrivacyBudget(total_epsilon=3.0)
audit = AuditLog()

app = Flask(__name__, static_folder="static", static_url_path="")


# ----------------------------------------------------------------------
# 查询执行（内部函数，实验复用）
# ----------------------------------------------------------------------

def apply_filters(df: pd.DataFrame, filters: list[dict]) -> pd.DataFrame:
    ops = {
        "==": lambda s, v: s == v,
        "!=": lambda s, v: s != v,
        ">": lambda s, v: s > float(v),
        ">=": lambda s, v: s >= float(v),
        "<": lambda s, v: s < float(v),
        "<=": lambda s, v: s <= float(v),
    }
    for f in filters or []:
        field, op, value = f["field"], f["op"], f["value"]
        if field not in DF.columns or op not in ops:
            raise ValueError(f"非法过滤条件: {f}")
        if FIELD_META[field]["type"] == "categorical":
            df = df[ops[op](df[field], value)]
        else:
            df = df[ops[op](df[field], value)]
    return df


def describe_query(q: dict) -> str:
    parts = [q["type"].upper()]
    if q.get("field"):
        parts.append(f"({q['field']})")
    for f in q.get("filters") or []:
        parts.append(f"[{f['field']} {f['op']} {f['value']}]")
    return " ".join(parts)


def true_result(q: dict):
    df = apply_filters(DF, q.get("filters"))
    t = q["type"]
    if t == "count":
        return float(len(df))
    if t == "sum":
        lo, hi = FIELD_META[q["field"]]["domain"]
        return float(clip_values(df[q["field"]].to_numpy(), lo, hi).sum())
    if t == "mean":
        lo, hi = FIELD_META[q["field"]]["domain"]
        vals = clip_values(df[q["field"]].to_numpy(), lo, hi)
        return float(vals.mean()) if len(vals) else 0.0
    if t == "most_frequent":
        counts = df[q["field"]].value_counts()
        return {"counts": {k: int(v) for k, v in counts.items()}}
    raise ValueError(f"未知查询类型: {t}")


def noisy_result(q: dict, epsilon: float):
    """执行一次加噪查询。返回 (noisy, true_val, extra)。"""
    df = apply_filters(DF, q.get("filters"))
    t = q["type"]

    if t == "count":
        n = len(df)
        return laplace_mechanism(n, sensitivity=1.0, epsilon=epsilon), float(n), {}

    if t == "sum":
        lo, hi = FIELD_META[q["field"]]["domain"]
        clipped = clip_values(df[q["field"]].to_numpy(), lo, hi)
        s = float(clipped.sum())
        return laplace_mechanism(s, hi - lo, epsilon), s, {}

    if t == "mean":
        # ε/2 给带噪和（Δ=hi−lo），ε/2 给带噪计数（Δ=1）
        lo, hi = FIELD_META[q["field"]]["domain"]
        clipped = clip_values(df[q["field"]].to_numpy(), lo, hi)
        s, n = float(clipped.sum()), len(clipped)
        noisy_sum = laplace_mechanism(s, hi - lo, epsilon / 2)
        noisy_count = max(laplace_mechanism(n, 1.0, epsilon / 2), 0.5)
        true_mean = s / n if n else 0.0
        return noisy_sum / noisy_count, true_mean, {
            "noisy_sum": noisy_sum, "noisy_count": noisy_count
        }

    if t == "most_frequent":
        # 指数机制：效用 = 各类别计数，Δu = 1
        counts = df[q["field"]].value_counts()
        candidates = list(counts.index)
        utilities = [float(v) for v in counts.values]
        out = exponential_mechanism(candidates, utilities, 1.0, epsilon)
        true_winner = candidates[int(np.argmax(utilities))]
        return out["selected"], true_winner, {
            "candidates": candidates,
            "probabilities": out["probabilities"],
            "counts": {k: int(v) for k, v in counts.items()},
        }

    raise ValueError(f"未知查询类型: {t}")


def errors(true_val, noisy_val):
    if isinstance(true_val, str):
        return None, None  # 指数机制不套数值误差
    abs_err = abs(noisy_val - true_val)
    rel_err = abs_err / abs(true_val) if abs(true_val) > 1e-12 else None
    return abs_err, rel_err


# ----------------------------------------------------------------------
# 页面与 API
# ----------------------------------------------------------------------

@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.get("/api/dataset")
def api_dataset():
    fields = []
    for name, meta in FIELD_META.items():
        info = {"name": name, "type": meta["type"]}
        if meta["type"] == "numeric":
            info["domain"] = meta["domain"]
        else:
            info["categories"] = sorted(DF[name].unique().tolist())
        fields.append(info)
    return jsonify({
        "name": "Iris（鸢尾花，UCI 公开数据集）",
        "rows": int(len(DF)),
        "fields": fields,
    })


@app.post("/api/query")
def api_query():
    body = request.get_json(force=True)
    q = {
        "type": body["type"],
        "field": body.get("field"),
        "filters": body.get("filters") or [],
    }
    epsilon = float(body.get("epsilon", 0))
    desc = describe_query(q)

    ok, reason = budget.check(epsilon)
    if not ok:
        audit.record("query", desc, epsilon, False,
                     reason=reason, remaining=budget.remaining)
        return jsonify({
            "ok": False, "reason": reason,
            **budget.snapshot(),
        })

    try:
        noisy, true_val, extra = noisy_result(q, epsilon)
    except ValueError as e:
        return jsonify({"ok": False, "reason": str(e), **budget.snapshot()})

    budget.spend(epsilon)
    abs_err, rel_err = errors(true_val, noisy)
    audit.record("query", desc, epsilon, True,
                 result=noisy if not isinstance(noisy, float) else round(noisy, 4),
                 remaining=budget.remaining)

    resp = {
        "ok": True,
        "description": desc,
        "type": q["type"],
        "true": true_val,
        "noisy": noisy,
        "abs_error": abs_err,
        "rel_error": rel_err,
        "epsilon_spent": epsilon,
        **extra,
        **budget.snapshot(),
    }
    return jsonify(resp)


@app.get("/api/budget")
def api_budget():
    return jsonify(budget.snapshot())


@app.post("/api/budget/reset")
def api_budget_reset():
    body = request.get_json(silent=True) or {}
    total = body.get("total_epsilon")
    budget.reset(float(total) if total else None)
    audit.clear()
    audit.record("reset", "重置预算" + (f"（新总预算 ε={budget.total}）" if total else ""),
                 0.0, True, remaining=budget.remaining)
    return jsonify(budget.snapshot())


@app.get("/api/audit")
def api_audit():
    return jsonify(audit.to_list())


@app.get("/api/distribution")
def api_distribution():
    """加噪前后分布对比（效用评估用，演示模式：不消耗查询面板预算）。

    直方图每个桶是 count，桶互不相交，整体 Δ=2（有界 DP），
    每个桶加 Lap(0, 2/ε)，负值截断到 0。
    """
    field = request.args["field"]
    bins = int(request.args.get("bins", 20))
    epsilon = float(request.args.get("epsilon", 1.0))
    lo, hi = FIELD_META[field]["domain"]
    vals = clip_values(DF[field].to_numpy(), lo, hi)
    counts, edges = np.histogram(vals, bins=bins, range=(lo, hi))
    noisy_counts = counts + np.random.default_rng().laplace(0, 2.0 / epsilon, size=len(counts))
    noisy_counts = np.clip(noisy_counts, 0, None)
    return jsonify({
        "field": field, "epsilon": epsilon,
        "edges": [round(float(e), 3) for e in edges],
        "true": counts.tolist(),
        "noisy": [round(float(c), 2) for c in noisy_counts],
    })


# ----------------------------------------------------------------------
# 效用评估实验（离线重复实验，不消耗查询面板预算）
# ----------------------------------------------------------------------

def _eval_queries(queries: list[dict]) -> list[dict]:
    """预计算固定查询集的真值（含类型标签）。"""
    out = []
    for q in queries:
        out.append({**q, "true": true_result(q)})
    return out


def run_epsilon_sweep(queries: list[dict], epsilons: list[float], n_repeats: int):
    """图 A：固定查询集与次数，扫描每次查询的 ε，重复 N 次取平均。"""
    prepped = _eval_queries(queries)
    curves = {}
    for q in prepped:
        key = q["type"] + (f"({q['field']})" if q.get("field") else "")
        if q["type"] == "most_frequent":
            # 指数机制单独评估：正确选择率
            acc = []
            true_winner = max(q["true"]["counts"], key=q["true"]["counts"].get)
            for eps in epsilons:
                hits = sum(
                    noisy_result(q, eps)[0] == true_winner for _ in range(n_repeats)
                )
                acc.append(hits / n_repeats)
            curves[key] = {"kind": "exponential", "accuracy": acc}
            continue
        mean_abs, std_abs, mean_rel = [], [], []
        for eps in epsilons:
            abs_e, rel_e = [], []
            for _ in range(n_repeats):
                noisy, _, _ = noisy_result(q, eps)
                a, r = errors(q["true"], noisy)
                abs_e.append(a)
                if r is not None:
                    rel_e.append(r)
            mean_abs.append(float(np.mean(abs_e)))
            std_abs.append(float(np.std(abs_e)))
            mean_rel.append(float(np.mean(rel_e)) if rel_e else None)
        curves[key] = {
            "kind": "laplace",
            "mean_abs": mean_abs, "std_abs": std_abs, "mean_rel": mean_rel,
        }
    return {"epsilons": epsilons, "curves": curves}


def run_count_sweep(queries: list[dict], epsilon: float, k_max: int,
                    n_repeats: int, total: float):
    """图 B：固定 ε，扫描查询次数 k；展示「平均化的误差」与「剩余预算」。

    同一查询问 k 次取平均，误差按 1/√k 缩小，但预算按 k·ε 线性消耗——
    这正是必须跟踪预算的原因（参考站第 04 节）。
    """
    per_query_eps = epsilon
    total_per_round = per_query_eps * len(queries)
    prepped = _eval_queries(queries)
    curves = {}
    for q in prepped:
        if q["type"] == "most_frequent":
            continue
        key = q["type"] + (f"({q['field']})" if q.get("field") else "")
        mean_err = []
        for k in range(1, k_max + 1):
            errs = []
            for _ in range(n_repeats):
                avg = np.mean([noisy_result(q, per_query_eps)[0] for _ in range(k)])
                errs.append(abs(avg - q["true"]))
            mean_err.append(float(np.mean(errs)))
        curves[key] = {"kind": "laplace", "mean_abs_avg": mean_err}
    ks = list(range(1, k_max + 1))
    remaining = [round(max(total - k * total_per_round, 0.0), 4) for k in ks]
    return {
        "ks": ks, "epsilon_per_query": per_query_eps,
        "epsilon_per_round": total_per_round, "total_budget": total,
        "remaining": remaining, "curves": curves,
    }


@app.post("/api/experiment")
def api_experiment():
    body = request.get_json(force=True)
    kind = body["kind"]
    queries = body.get("queries") or [{"type": "count", "field": None, "filters": []}]
    n_repeats = int(body.get("n_repeats", 100))

    if kind == "epsilon_sweep":
        epsilons = [float(e) for e in body.get("epsilons",
                    [0.05, 0.1, 0.2, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0])]
        return jsonify({"kind": kind, **run_epsilon_sweep(queries, epsilons, n_repeats)})

    if kind == "count_sweep":
        return jsonify({"kind": kind, **run_count_sweep(
            queries,
            epsilon=float(body.get("epsilon", 0.2)),
            k_max=int(body.get("k_max", 20)),
            n_repeats=n_repeats,
            total=float(body.get("total_epsilon", budget.total)),
        )})

    return jsonify({"ok": False, "reason": f"未知实验类型: {kind}"}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
