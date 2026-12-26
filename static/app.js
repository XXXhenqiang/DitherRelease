/* DP 数据发布系统 —— 前端逻辑 */
"use strict";

let DATASET = null;   // {name, rows, fields:[{name,type,domain|categories}]}

/* ---------------- 工具 ---------------- */
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];

async function api(path, opts) {
  const res = await fetch(path, opts);
  return res.json();
}
const post = (path, body) =>
  api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });

function fmt(v, digits = 4) {
  if (v === null || v === undefined) return "—";
  if (typeof v === "string") return v;
  return Number.isInteger(v) ? String(v) : (+v).toFixed(digits);
}

function numericFields() { return DATASET.fields.filter(f => f.type === "numeric"); }
function categoricalFields() { return DATASET.fields.filter(f => f.type === "categorical"); }

/* ---------------- 书签切换 ---------------- */
$$(".tab").forEach(btn => btn.addEventListener("click", () => {
  $$(".tab").forEach(b => b.classList.toggle("active", b === btn));
  $$(".panel").forEach(p => p.classList.toggle("active", p.id === "tab-" + btn.dataset.tab));
}));

/* ---------------- 预算显示 ---------------- */
function renderBudget(s) {
  $("#budget-text").textContent = `ε 剩余 ${fmt(s.remaining, 2)} / ${s.total}`;
  $("#budget-fill").style.width = (100 * s.remaining / s.total) + "%";
  $("#q-remaining").textContent = fmt(s.remaining, 3);
  $("#q-total").textContent = fmt(s.total, 3);
  $("#q-spent").textContent = fmt(s.spent, 3);
  $("#q-budget-fill").style.width = (100 * s.remaining / s.total) + "%";
}

/* ---------------- ① 数据面板 ---------------- */
async function loadDataset() {
  DATASET = await api("/api/dataset");
  $("#dataset-info").textContent = `${DATASET.name}　·　${DATASET.rows} 条样本　·　${DATASET.fields.length} 个字段`;
  const tb = $("#field-table tbody");
  tb.innerHTML = "";
  for (const f of DATASET.fields) {
    const tr = document.createElement("tr");
    const detail = f.type === "numeric"
      ? `公开值域 [${f.domain[0]}, ${f.domain[1]}]`
      : f.categories.join(" / ");
    tr.innerHTML = `<td>${f.name}</td>
      <td><span class="badge ${f.type}">${f.type === "numeric" ? "数值型" : "分类型"}</span></td>
      <td>${detail}</td>`;
    tb.appendChild(tr);
  }
  refreshFieldSelect();
  $("#dist-field").innerHTML = numericFields().map(f => `<option>${f.name}</option>`).join("");
}

/* ---------------- ② 查询面板 ---------------- */
const OPS_NUM = [">", ">=", "<", "<=", "==", "!="];
const OPS_CAT = ["==", "!="];

function refreshFieldSelect() {
  const t = $("#q-type").value;
  const wrap = $("#q-field-wrap");
  const sel = $("#q-field");
  if (t === "count") { wrap.style.display = "none"; return; }
  wrap.style.display = "";
  const pool = t === "most_frequent" ? categoricalFields() : numericFields();
  sel.innerHTML = pool.map(f => `<option>${f.name}</option>`).join("");
}

$("#q-type").addEventListener("change", refreshFieldSelect);

function addFilterRow() {
  const row = document.createElement("div");
  row.className = "filter-row";
  row.innerHTML = `
    <select class="f-field">${DATASET.fields.map(f => `<option value="${f.name}" data-type="${f.type}">${f.name}</option>`).join("")}</select>
    <select class="f-op"></select>
    <span class="f-value-wrap"><input class="f-value" placeholder="值"></span>
    <button class="btn small f-del">删除</button>`;
  const fieldSel = row.querySelector(".f-field");
  const opSel = row.querySelector(".f-op");
  const valWrap = row.querySelector(".f-value-wrap");
  function sync() {
    const type = fieldSel.selectedOptions[0].dataset.type;
    const ops = type === "numeric" ? OPS_NUM : OPS_CAT;
    opSel.innerHTML = ops.map(o => `<option>${o}</option>`).join("");
    if (type === "categorical") {
      const cats = categoricalFields().find(f => f.name === fieldSel.value).categories;
      valWrap.innerHTML = `<select class="f-value">${cats.map(c => `<option>${c}</option>`).join("")}</select>`;
    } else {
      valWrap.innerHTML = `<input class="f-value" type="number" step="any" placeholder="数值">`;
    }
  }
  fieldSel.addEventListener("change", sync);
  row.querySelector(".f-del").addEventListener("click", () => row.remove());
  sync();
  $("#filters").appendChild(row);
}
$("#add-filter").addEventListener("click", addFilterRow);

function collectFilters() {
  return $$(".filter-row").map(r => ({
    field: r.querySelector(".f-field").value,
    op: r.querySelector(".f-op").value,
    value: r.querySelector(".f-value").value,
  })).filter(f => f.value !== "");
}

$("#btn-query").addEventListener("click", async () => {
  const body = {
    type: $("#q-type").value,
    field: $("#q-type").value === "count" ? null : $("#q-field").value,
    filters: collectFilters(),
    epsilon: parseFloat($("#q-epsilon").value),
  };
  const res = await post("/api/query", body);
  renderBudget(res);
  loadAudit();
  if (!res.ok) {
    const box = $("#reject-box");
    box.textContent = "❌ 查询被拒绝：" + res.reason;
    box.classList.remove("hidden");
    return;
  }
  $("#reject-box").classList.add("hidden");
  showResult(res);
  document.querySelector('.tab[data-tab="result"]').click();
});

$("#btn-reset").addEventListener("click", async () => {
  const v = parseFloat($("#reset-total").value);
  const s = await post("/api/budget/reset", v ? { total_epsilon: v } : {});
  renderBudget(s);
  $("#reset-total").value = "";
  loadAudit();
});

/* ---------------- ③ 结果面板 ---------------- */
let expChart = null;

function showResult(res) {
  $("#result-empty").classList.add("hidden");
  const cards = $("#result-cards");
  cards.classList.remove("hidden");
  const isExp = res.type === "most_frequent";
  const items = [
    ["查询", res.description, ""],
    ["真实结果", fmt(res.true), "true"],
    ["加噪结果", fmt(res.noisy), "noisy"],
  ];
  if (!isExp) {
    items.push(["绝对误差", fmt(res.abs_error), "err"],
               ["相对误差", res.rel_error === null ? "—" : (100 * res.rel_error).toFixed(2) + "%", "err"]);
  } else {
    items.push(["选择正确", res.noisy === res.true ? "✓" : "✗（与真实众数不同）", "err"]);
  }
  items.push(["本次消耗 ε", fmt(res.epsilon_spent, 3), ""],
             ["剩余预算", fmt(res.remaining, 3), ""]);
  cards.innerHTML = items.map(([l, v, c]) =>
    `<div class="card ${c}"><div class="label">${l}</div><div class="value">${v}</div></div>`).join("");

  const box = $("#exp-mech-box");
  if (isExp) {
    box.classList.remove("hidden");
    expChart = expChart || echarts.init($("#exp-chart"));
    const cands = res.candidates;
    expChart.setOption({
      backgroundColor: "transparent",
      tooltip: {},
      xAxis: { type: "category", data: cands, axisLabel: { color: "#8b96ac" } },
      yAxis: [
        { type: "value", name: "计数 u", axisLabel: { color: "#8b96ac" } },
        { type: "value", name: "选择概率", max: 1, axisLabel: { color: "#8b96ac" } },
      ],
      series: [
        { name: "各类别计数（效用）", type: "bar", data: cands.map(c => res.counts[c]), itemStyle: { color: "#5eead4" } },
        { name: "选择概率", type: "line", yAxisIndex: 1, data: cands.map(c => res.probabilities[c]), itemStyle: { color: "#fbbf24" } },
      ],
      legend: { textStyle: { color: "#8b96ac" } },
    }, true);
  } else {
    box.classList.add("hidden");
  }
}

async function loadAudit() {
  const rows = await api("/api/audit");
  const tb = $("#audit-table tbody");
  tb.innerHTML = rows.map(r => `
    <tr>
      <td>${r.seq}</td><td>${r.timestamp}</td><td>${r.event}</td>
      <td>${r.description}</td><td>${r.epsilon || "—"}</td>
      <td>${r.result === null || r.result === undefined ? "—" : fmt(r.result)}</td>
      <td style="color:${r.success ? "#5eead4" : "#fca5a5"}">${r.success ? "成功" : "拒绝：" + r.reason}</td>
      <td>${fmt(r.remaining_after, 3)}</td>
    </tr>`).join("");
}

/* ---------------- ④ 效用评估 ---------------- */
const DARK_AXIS = { axisLabel: { color: "#8b96ac" }, nameTextStyle: { color: "#8b96ac" } };
const BASE_OPT = {
  backgroundColor: "transparent",
  textStyle: { color: "#e6ebf5" },
  legend: { textStyle: { color: "#8b96ac" } },
  tooltip: { trigger: "axis" },
};

function evalQueryRow(q) {
  const row = document.createElement("div");
  row.className = "eval-query-row";
  row.innerHTML = `
    <select class="eq-type">
      <option value="count">COUNT</option><option value="sum">SUM</option>
      <option value="mean">MEAN</option><option value="most_frequent">指数机制</option>
    </select>
    <select class="eq-field"></select>
    <button class="btn small eq-del">删除</button>`;
  const typeSel = row.querySelector(".eq-type");
  const fieldSel = row.querySelector(".eq-field");
  function sync() {
    const t = typeSel.value;
    fieldSel.style.display = t === "count" ? "none" : "";
    const pool = t === "most_frequent" ? categoricalFields() : numericFields();
    fieldSel.innerHTML = pool.map(f => `<option>${f.name}</option>`).join("");
  }
  typeSel.addEventListener("change", sync);
  row.querySelector(".eq-del").addEventListener("click", () => row.remove());
  sync();
  if (q) { typeSel.value = q.type; sync(); if (q.field) fieldSel.value = q.field; }
  $("#eval-queries").appendChild(row);
}
$("#eval-add-query").addEventListener("click", () => evalQueryRow());

function collectEvalQueries() {
  return $$(".eval-query-row").map(r => ({
    type: r.querySelector(".eq-type").value,
    field: r.querySelector(".eq-type").value === "count" ? null : r.querySelector(".eq-field").value,
    filters: [],
  }));
}

$("#exp-mode").addEventListener("change", () => {
  const b = $("#exp-mode").value === "count_sweep";
  $$(".mode-a").forEach(e => e.classList.toggle("hidden", b));
  $$(".mode-b").forEach(e => e.classList.toggle("hidden", !b));
});

let chartMain = null, chartSecond = null, distChart = null;

$("#btn-run-exp").addEventListener("click", async () => {
  const mode = $("#exp-mode").value;
  const queries = collectEvalQueries();
  if (!queries.length) { alert("请先添加固定查询集"); return; }
  const body = {
    kind: mode,
    queries,
    n_repeats: parseInt($("#exp-n").value),
    epsilons: $("#exp-epsilons").value.split(",").map(s => parseFloat(s.trim())).filter(Boolean),
    epsilon: parseFloat($("#exp-eps-fixed").value),
    k_max: parseInt($("#exp-k").value),
  };
  $("#btn-run-exp").textContent = "运行中…";
  const res = await post("/api/experiment", body);
  $("#btn-run-exp").textContent = "运行实验";
  chartMain = chartMain || echarts.init($("#chart-main"));
  chartSecond = chartSecond || echarts.init($("#chart-second"));
  if (res.kind === "epsilon_sweep") renderEpsilonSweep(res, chartMain, chartSecond);
  else renderCountSweep(res, chartMain, chartSecond);
});

function renderEpsilonSweep(res, c1, c2) {
  const xs = res.epsilons;
  const laplace = Object.entries(res.curves).filter(([, v]) => v.kind === "laplace");
  const expo = Object.entries(res.curves).filter(([, v]) => v.kind === "exponential");

  const series = [];
  for (const [name, c] of laplace) {
    series.push({ name, type: "line", data: c.mean_abs.map((m, i) => [xs[i], m]), smooth: true });
    // 误差棒
    series.push({
      name: name + " ±σ", type: "custom",
      data: c.mean_abs.map((m, i) => [xs[i], m - c.std_abs[i], m + c.std_abs[i]]),
      renderItem: (p, api) => {
        const x = api.coord([api.value(0), 0])[0];
        const y1 = api.coord([0, api.value(1)])[1];
        const y2 = api.coord([0, api.value(2)])[1];
        return {
          type: "group", children: [
            { type: "line", shape: { x1: x, y1, x2: x, y2 }, style: { stroke: "#fbbf24" } },
            { type: "line", shape: { x1: x - 4, y1, x2: x + 4, y2: y1 }, style: { stroke: "#fbbf24" } },
            { type: "line", shape: { x1: x - 4, y1: y2, x2: x + 4, y2 }, style: { stroke: "#fbbf24" } },
          ],
        };
      },
      z: 3,
    });
  }
  if (expo.length) {
    for (const [name, c] of expo)
      series.push({ name: name + "（正确率→）", type: "line", yAxisIndex: 1, data: c.accuracy.map((a, i) => [xs[i], a]), lineStyle: { type: "dashed" } });
  }
  c1.setOption({ ...BASE_OPT,
    title: { text: "图 A：初始 ε vs 平均误差（重复 N 次取平均，误差棒 ±σ）", textStyle: { color: "#7dd3fc", fontSize: 14 } },
    xAxis: { type: "log", name: "ε", logBase: 10, ...DARK_AXIS },
    yAxis: [
      { type: "value", name: "平均绝对误差", ...DARK_AXIS },
      { type: "value", name: "指数机制正确率", max: 1, ...DARK_AXIS },
    ],
    series,
  }, true);

  const relSeries = laplace.map(([name, c]) => ({
    name, type: "line", smooth: true,
    data: c.mean_rel.map((m, i) => [xs[i], m === null ? null : 100 * m]),
  }));
  c2.setOption({ ...BASE_OPT,
    title: { text: "平均相对误差（%） vs ε", textStyle: { color: "#7dd3fc", fontSize: 14 } },
    xAxis: { type: "log", name: "ε", logBase: 10, ...DARK_AXIS },
    yAxis: { type: "value", name: "相对误差 %", ...DARK_AXIS },
    series: relSeries,
  }, true);
}

function renderCountSweep(res, c1, c2) {
  const ks = res.ks;
  const series = Object.entries(res.curves).map(([name, c]) => ({
    name: name + "（k 次平均的误差）", type: "line", smooth: true,
    data: c.mean_abs_avg.map((m, i) => [ks[i], m]),
  }));
  series.push({
    name: "剩余预算 ε", type: "line", yAxisIndex: 1,
    data: res.remaining.map((r, i) => [ks[i], r]),
    lineStyle: { type: "dashed", color: "#fca5a5" }, itemStyle: { color: "#fca5a5" },
  });
  c1.setOption({ ...BASE_OPT,
    title: { text: `图 B：查询次数 vs 平均误差（每次 ε=${res.epsilon_per_query}，误差随 1/√k 缩小）`, textStyle: { color: "#7dd3fc", fontSize: 14 } },
    xAxis: { type: "value", name: "查询次数 k", minInterval: 1, ...DARK_AXIS },
    yAxis: [
      { type: "value", name: "平均绝对误差", ...DARK_AXIS },
      { type: "value", name: "剩余预算", ...DARK_AXIS },
    ],
    series,
  }, true);
  c2.setOption({ ...BASE_OPT,
    title: { text: "同一查询 k 次平均：噪声可被平均消除，但预算按 k·ε 消耗——这正是需要预算管理的原因", textStyle: { color: "#7dd3fc", fontSize: 13 } },
    xAxis: { type: "value", name: "k", minInterval: 1, ...DARK_AXIS },
    yAxis: { type: "value", name: "剩余预算 ε", ...DARK_AXIS },
    series: [{ name: "剩余预算", type: "line", areaStyle: {}, data: res.remaining.map((r, i) => [ks[i], r]) }],
  }, true);
}

$("#btn-dist").addEventListener("click", async () => {
  const f = $("#dist-field").value, b = $("#dist-bins").value, e = $("#dist-eps").value;
  const res = await api(`/api/distribution?field=${f}&bins=${b}&epsilon=${e}`);
  const centers = res.edges.slice(0, -1).map((v, i) => ((v + res.edges[i + 1]) / 2).toFixed(2));
  distChart = distChart || echarts.init($("#dist-chart"));
  distChart.setOption({ ...BASE_OPT,
    title: { text: `${res.field} 加噪前后分布对比（ε=${res.epsilon}，每桶 Lap(0,2/ε)，负值截断）`, textStyle: { color: "#7dd3fc", fontSize: 14 } },
    xAxis: { type: "category", data: centers, name: res.field, ...DARK_AXIS },
    yAxis: { type: "value", name: "计数", ...DARK_AXIS },
    series: [
      { name: "真实直方图", type: "bar", data: res.true, itemStyle: { color: "#5eead4" }, barGap: "-100%" },
      { name: "加噪直方图", type: "bar", data: res.noisy, itemStyle: { color: "rgba(125,211,252,0.55)" } },
    ],
  }, true);
});

/* ---------------- 初始化 ---------------- */
(async function init() {
  await loadDataset();
  addFilterRow();
  evalQueryRow({ type: "count" });
  evalQueryRow({ type: "mean", field: "sepal_length" });
  evalQueryRow({ type: "most_frequent", field: "species" });
  renderBudget(await api("/api/budget"));
  loadAudit();
})();
