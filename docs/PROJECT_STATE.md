# PROJECT STATE —— DitherRelease 项目交接文档

> 本文档供开启新对话时使用：新对话的 AI 助手读完本文 + `docs/study-notes/` 下的文件，即可完整接手项目。
> 最后更新：2026-12-25（Day 1 结束）

---

## 1. 项目目标（导师要求）

设计并实现一个**差分隐私数据发布系统**：通过添加可控噪声对原始数据集进行扰动，在保护个体隐私的前提下，允许第三方进行统计分析。

五项硬性要求：

1. 实现差分隐私核心机制：拉普拉斯机制（数值型）+ 指数机制（分类型）
2. 设计隐私预算管理模块，跟踪并限制每次查询的隐私消耗
3. 支持常见统计查询（求和、均值、计数）的隐私化处理
4. 评估数据效用性：对比原始结果与加噪结果，分析隐私预算与准确性的权衡关系
5. 提供图形界面，展示数据加噪前后的分布变化

## 2. 背景学习计划（CS860, Kamath, UWaterloo, Fall 2020）

课程主页：http://www.gautamkamath.com/CS860-fa2020.html
项目基于该课程 L1–L9 的理论，对应关系与逐日安排见
`docs/study-notes/CS860学习计划与DP发布系统方案.md`。

已完成串讲（讲稿在 `docs/study-notes/`）：

- Day 1：L1 匿名化失败案例 / L2 Dinur-Nissim 重构攻击 / L3 DP 定义与随机化响应
- Day 2：L4 拉普拉斯机制（敏感度、隐私证明、三大性质）/ L5 (ε,δ)-DP 与高斯机制
- Day 3：L6 高级组合定理（√k 改进）/ L7 指数机制

理论部分至此已覆盖项目所需全部内容；L8（私有乘法权重）、L9（SVT）为选读加分项。

## 3. 技术架构与约定

- 仓库：https://github.com/XXXhenqiang/DitherRelease
- 本地路径：`E:\dp-release-system`
- 环境：**uv** 管理（Python 3.12，`.venv`，`pyproject.toml` + `uv.lock`）
  - 运行代码：`uv run python <文件>`
  - 跑测试：`uv run pytest python/tests/`
  - GUI（待做）：`uv run streamlit run python/app.py`
- 架构：C++ 核心机制（`cpp/`，pybind11 暴露）+ Python 应用层（`python/`）
  - **C++ 部分不阻塞进度**：先用纯 Python 跑通全流程，C++ 版作为后续优化
- 提交规范：英文祈使句，每天收尾整理成有意义的提交（如 `Implement Laplace mechanism with variance self-test`）

## 4. 当前进度（截至 Day 1 结束）

### 已完成 ✅

| 项目 | 状态 |
|---|---|
| 项目骨架（18 文件，hint-only） | ✅ 已推送 GitHub |
| uv 环境 + pyproject + uv.lock | ✅ |
| `python/dp_release/dataset.py` | ✅ 用户已实现 |
| `python/experiments/day1_randomized_response.py` | ✅ 用户已实现并跑通（随机化响应实验） |
| 理论学习 L1–L7 + 串讲笔记 | ✅ |

### 进行中 / 待办 ⏳

| 项目 | 状态 | 备注 |
|---|---|---|
| `python/dp_release/mechanisms/laplace.py` | ⏳ **仍是骨架** | Day 2 第一件事：实现 `sample_laplace()` + `LaplaceMechanism`，自测 10⁵ 样本方差 ≈ 2b² |
| `python/dp_release/queries.py` | ⏳ 骨架 | Day 2 主任务：count(Δ=1) / histogram(Δ=2) / sum(clamp 后 Δ=hi−lo) / mean(带噪和÷带噪数) |
| `python/dp_release/accountant.py` | ⏳ 骨架 | Day 2 主任务：基础组合（线性扣减、先扣后答）；高级组合接口（解 √(2k·ln(1/δ′))·ε 反查剩余次数） |
| `python/dp_release/mechanisms/exponential.py` | ⏳ 骨架 | Day 3 任务：`select()` + `private_mode()`（Δu=1，自测 e⁵/(e⁵+2)≈99.3%） |
| `python/dp_release/evaluation.py` | ⏳ 骨架 | Day 4：RMSE–ε 曲线、分布对比（KS 距离） |
| `python/app.py` | ⏳ 骨架 | Day 4：Streamlit GUI |
| C++ 机制 + pybind11 | 选做 | 纯 Python 跑通后再做 |

## 5. Day 2 的任务定义（新对话从这里开始）

上午理论已完成（L4–L5 串讲已讲），Day 2 纯编码日：

1. **先补 Day 1 欠账**：`laplace.py`（15 分钟）
2. **`queries.py`**：敏感度推导已在文件注释里，关键提醒：
   - sum/mean 必须先 clamp 到 [lo, hi]（否则敏感度无界——答辩高频考点）
   - mean = noisy_sum / noisy_count，预算怎么拆要自己想清楚
   - histogram 的 Δ=2 **与桶数无关**（L4 最漂亮的结论）
3. **`accountant.py`**：基础组合 = 线性扣减、先扣后答、超预算抛 `BudgetExhaustedError`；记录查询历史供 GUI 画消耗曲线
4. 每个文件写完跑 `uv run pytest` 或自测脚本验证，然后单独 commit

## 6. 协作方式约定

- 用户希望自己动手写代码，AI 的角色是：**讲解理论、review 代码、指出卡点对应哪个公式/讲座，不直接给完整实现**（除非用户明确要求）
- 每个模块的自测标准都写在骨架文件的注释里，完成即验证
- 关键概念检查点（Checkpoint）形式的学习确认

## 7. 关键文件索引

```
docs/study-notes/CS860学习计划与DP发布系统方案.md   # 总计划
docs/study-notes/第一天串讲笔记-L1-L3.md
docs/study-notes/第二天串讲笔记-L4-L5.md            # Day 2 编码的理论依据
docs/study-notes/第三天串讲笔记-L6-L7.md            # Day 3 编码的理论依据
python/dp_release/mechanisms/laplace.py            # ⏳ Day 2 先做我
python/dp_release/queries.py                       # ⏳ Day 2 主任务
python/dp_release/accountant.py                    # ⏳ Day 2 主任务
```
