"""效用评估模块（对应需求 4，Day 4）

【要产出的两张图】
1. RMSE–ε 权衡曲线：固定查询，扫描 ε ∈ {0.05,...,5}，
   每个 ε 重复 500 次实验，画 RMSE 随 ε 变化
   （理论预期：RMSE ∝ 1/ε，对照 L3 随机响应的 O(1/(ε√n))）
2. 加噪前后分布对比：直方图叠加 / KS 距离随 ε 变化

【TODO】
1. rmse_over_epsilon(query_fn, epsilons, n_trials) -> DataFrame
2. compare_distributions(true_hist, noisy_hist) -> ks_statistic
3. 区分 bias 和 variance：clamping 引入的是 bias 还是 variance？

【汇报金句准备】
"ε 从 1 降到 0.1，RMSE 大约变成 __ 倍" —— 用实验数据填
"""

import numpy as np


def rmse_over_epsilon(query_fn, epsilons, n_trials: int = 500):
    raise NotImplementedError("Day 4 的任务")


def compare_distributions(true_hist, noisy_hist) -> float:
    """KS 距离或卡方距离，TODO"""
    raise NotImplementedError
