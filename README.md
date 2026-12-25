# DP 数据发布系统

在保护个体隐私的前提下，允许第三方对扰动后的数据进行统计分析。

## 架构

```
cpp/        C++ 核心机制（Laplace / Exponential），pybind11 暴露给 Python
python/     查询层、隐私预算管理、效用评估、Streamlit GUI
```

## 学习驱动的开发顺序

| 天 | 课程 | 代码任务 |
|---|---|---|
| Day 1 | L1–L3 | `experiments/day1_randomized_response.py` + `dataset.py` + `mechanisms/laplace.py` |
| Day 2 | L4–L5 | `queries.py` + `accountant.py` |
| Day 3 | L6–L7 | `mechanisms/exponential.py` + C++ 版机制与 pybind11 |
| Day 4 | 回顾 | `evaluation.py` + `app.py` |
| Day 5 | — | 整合、README、汇报 |

## 理论参考

- Dwork & Roth, *The Algorithmic Foundations of Differential Privacy*, §1–3
- CS860 (Kamath, UWaterloo, Fall 2020) L1–L9
