"""指数机制（Python 参考实现，对应需求 1，Day 3）

【理论提示】对应 L7：
    以概率 ∝ exp(ε · u(D, r) / (2Δu)) 输出候选 r

【TODO】
1. select(scores, utility_sensitivity) -> int
   - 先减 max 再 exp（数值稳定性）
   - 用 np.random.choice(p=归一化后的权重)
2. private_mode(column, epsilon)：分类型字段的私有众数
   - u(D, r) = 类别 r 出现次数，Δu = ?（思考：增删一人最多改变几）

【自测】
scores=[10,0,0]、ε=1、Δu=1 时，选中第 0 项的频率应显著高于其他项
"""

import numpy as np


def select(scores: np.ndarray, epsilon: float, utility_sensitivity: float) -> int:
    raise NotImplementedError("Day 3 的任务")


def private_mode(column: np.ndarray, epsilon: float):
    """返回某分类型列的私有众数。

    TODO: 统计各类别计数作为 scores，调用 select
    """
    raise NotImplementedError
