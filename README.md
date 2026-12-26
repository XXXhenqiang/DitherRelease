# DitherRelease —— 基于差分隐私的数据发布系统

在保护个体隐私的前提下，允许第三方通过 COUNT / SUM / MEAN 等统计查询对数据进行分析，并提供隐私预算管理与数据效用评估的可视化交互界面。

理论参考：Dwork & Roth, *The Algorithmic Foundations of Differential Privacy*；CS860 (Kamath, UWaterloo, Fall 2020) L1–L9。

---

## 核心功能

- **核心差分隐私机制**
  - **拉普拉斯机制**（数值型结果）：`M(x) = f(x) + Lap(0, Δf/ε)`，支持 COUNT（Δ=1）、SUM（裁剪到公开值域后 Δ=hi−lo）、MEAN（ε/2 分给带噪和、ε/2 分给带噪计数）
  - **指数机制**（分类型选择）：`P(选 r) ∝ exp(ε·u(r)/(2Δu))`，效用 u = 各类别计数，Δu = 1，单独展示候选集与选择概率
- **隐私预算管理**：基础组合定理（每次查询 ε 线性累加），先扣后答；预算不足时拒绝查询、不扣预算，并在查询面板就地给出拒绝原因；支持重置预算
- **审计日志**：完整记录每次查询与预算变化的详情、消耗 ε、加噪结果、成功/拒绝状态及原因
- **效用评估（控制变量）**
  - 固定查询集，重复 N 次取平均，输出平均绝对/相对误差与误差棒
  - 图 A：初始 ε vs 平均误差；图 B：查询次数 / 剩余预算 vs 平均误差（k 次平均展示噪声按 1/√k 平均化而预算按 k·ε 消耗）
  - 指数机制单独按「正确选择率」评估；直方图加噪前后分布对比

## 目录结构

```
├── app.py              # Flask 入口 + API 路由（GET /api/dataset、POST /api/query、预算与审计接口、POST /api/experiment）
├── dp/
│   ├── __init__.py
│   ├── mechanisms.py   # 拉普拉斯机制、指数机制、值域裁剪
│   ├── budget.py       # 隐私预算管理器（校验、扣减、重置）
│   └── audit.py        # 审计日志
├── data/
│   └── iris.csv        # 内置公开数据集 Iris（150 行 × 5 字段，含公开值域元数据）
├── static/             # 前端（单页四面板书签切换，ECharts 图表）
│   ├── index.html
│   ├── app.js
│   └── style.css
├── docs/               # CS860 学习笔记与项目交接文档
├── requirements.txt
└── pyproject.toml      # uv 管理（含 flask、numpy、pandas）
```

## 运行方式

```bash
# 安装依赖（uv 管理）
uv sync

# 启动服务（默认 http://localhost:5000）
uv run python app.py
```

或直接安装依赖后运行：

```bash
pip install -r requirements.txt
python app.py
```

浏览器打开 `http://localhost:5000` 即可使用四个书签面板：**① 数据面板 → ② 查询面板 → ③ 结果面板 → ④ 效用评估**。界面只暴露统计结果与分布，不展示任何单条原始记录。

## 已知说明

Iris 的 `species` 三个类别各 50 条（效用平局），因此指数机制在纯众数选择上概率恒为 (1/3, 1/3, 1/3)，直观展示「平局时隐私机制退化为均匀猜测」。若要观察指数机制随 ε 提升正确率，可在查询面板为指数机制添加过滤条件（如 `petal_length > 2`）使类别计数不平衡。
