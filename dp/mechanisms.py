"""差分隐私核心机制（拉普拉斯 / 指数 / 值域裁剪）。

理论约定（有界 DP / replace-one 邻接，与 CS860 L4/L7 一致）：
    count:     Δ = 1
    sum:       先 clip 到 [lo, hi]，Δ = hi - lo
    mean:      noisy_sum(ε/2) / noisy_count(ε/2)，各按自身灵敏度加噪
    histogram: 桶互不相交，整体 Δ = 2（与桶数无关）
    指数机制:   P(选 r) ∝ exp(ε · u(r) / (2Δu))，本系统取 Δu = 1
"""

from __future__ import annotations

import numpy as np

_rng = np.random.default_rng()


def clip_values(values: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """把取值裁剪到公开值域 [lo, hi]，使灵敏度有界。"""
    return np.clip(np.asarray(values, dtype=float), lo, hi)


def laplace_sample(scale: float, size: int = 1) -> np.ndarray:
    """从 Lap(0, scale) 采样（scale = Δ/ε）。方差 = 2·scale²。"""
    return _rng.laplace(loc=0.0, scale=scale, size=size)


def laplace_mechanism(true_value: float, sensitivity: float, epsilon: float) -> float:
    """拉普拉斯机制：M(x) = f(x) + Lap(0, Δ/ε)，用于数值型结果。"""
    if epsilon <= 0:
        raise ValueError("epsilon 必须为正")
    return float(true_value + laplace_sample(sensitivity / epsilon)[0])


def exponential_mechanism(
    candidates: list[str],
    utilities: list[float],
    sensitivity: float,
    epsilon: float,
) -> dict:
    """指数机制：按 P ∝ exp(ε·u(r)/(2Δu)) 从候选集中抽样，用于分类型选择。

    返回选中项、选中下标与每个候选的选择概率（供界面展示）。
    """
    if epsilon <= 0:
        raise ValueError("epsilon 必须为正")
    u = np.asarray(utilities, dtype=float)
    logits = epsilon * u / (2.0 * sensitivity)
    logits -= logits.max()  # 数值稳定
    probs = np.exp(logits)
    probs /= probs.sum()
    idx = int(_rng.choice(len(candidates), p=probs))
    return {
        "selected": candidates[idx],
        "index": idx,
        "probabilities": {c: float(p) for c, p in zip(candidates, probs)},
    }
