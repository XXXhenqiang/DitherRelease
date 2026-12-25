"""Streamlit 图形界面（对应需求 5，Day 4）

运行：streamlit run app.py

【布局建议】
- 侧边栏：数据集选择、列选择、查询类型、ε 滑块、剩余预算显示
- 主区上：原始结果 vs 加噪结果（数字 + 分布对比图）
- 主区下：RMSE–ε 曲线、预算消耗历史

【TODO】Day 4 实现。前期不阻塞，先在 notebook/脚本里出图。
"""

import streamlit as st

st.title("DP 数据发布系统")
st.info("界面骨架：Day 4 实现。先把 mechanisms/queries/accountant 跑通。")

# TODO:
# epsilon = st.sidebar.slider("隐私预算 ε", 0.05, 5.0, 1.0)
# col = st.sidebar.selectbox("选择列", ...)
# if st.button("执行查询"): ...
