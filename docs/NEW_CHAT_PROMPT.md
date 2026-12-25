# 新对话开场 Prompt（复制以下内容发给新对话）

---

我正在做一个差分隐私数据发布系统项目（DitherRelease），代码在本地 `E:\dp-release-system`，GitHub 仓库 https://github.com/XXXhenqiang/DitherRelease 。

请先阅读项目里的 `docs/PROJECT_STATE.md` 和 `docs/study-notes/` 目录下的四份文件，了解项目的导师要求、学习计划、技术约定和当前进度。

背景摘要：

- 项目目标：实现差分隐私数据发布系统，含拉普拉斯/指数机制、隐私预算管理、统计查询隐私化、效用评估（RMSE–ε 权衡）、Streamlit 图形界面
- 理论部分（CS860 课程 L1–L7）已学完，有串讲笔记
- Day 1 已完成：合成数据集加载器、随机化响应实验
- 今天开始 Day 2 任务：先补完 `python/dp_release/mechanisms/laplace.py`（仍是骨架），然后实现 `queries.py`（count/sum/mean/histogram 的差分隐私版本）和 `accountant.py`（隐私预算管理模块）

协作约定：代码我自己写，你负责讲理论、review、指出卡点对应哪个公式，不要直接给我完整实现，除非我明确要求。环境用 uv，运行命令格式为 `uv run python <文件>`。

请先读完交接文档，然后带我开始 Day 2。

---
