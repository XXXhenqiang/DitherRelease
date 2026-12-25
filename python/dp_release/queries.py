"""隐私化统计查询（对应需求 3，Day 2）

【敏感度速查表（先自己推导再对照）】
    count:        Δf = 1（一个人最多贡献一条记录）
    sum:          先 clamp 到 [lo, hi]，Δf = ?（思考增删一人 vs 改一人）
    mean:         用 noisy_sum / noisy_count 组合，两个查询各花一半预算？
                  还是有更好的分配？（提示：count 更"便宜"）
    histogram:    每个桶是 count，一个查询加一份噪声（并行组合，L4）

【TODO】
1. dp_count / dp_sum / dp_mean / dp_histogram
2. 每个函数接收 accountant 参数，先扣预算再回答（Day 2 下午接上）
3. clamp 逻辑放在这里还是 mechanisms？想想分层

【易错点】
- mean 的分母也必须是带噪的，否则会泄露（为什么？）
- clamp 边界会引入偏差（bias），评估时要区分偏差和噪声方差
"""

import numpy as np


def dp_count(data: np.ndarray, epsilon: float, accountant=None) -> float:
    raise NotImplementedError


def dp_sum(data: np.ndarray, epsilon: float, lower: float, upper: float,
           accountant=None) -> float:
    raise NotImplementedError


def dp_mean(data: np.ndarray, epsilon: float, lower: float, upper: float,
            accountant=None) -> float:
    raise NotImplementedError


def dp_histogram(data: np.ndarray, epsilon: float, bins: int = 10,
                 accountant=None) -> tuple[np.ndarray, np.ndarray]:
    """返回 (带噪计数, 桶边界)——需求 5 的分布对比图就画它。"""
    raise NotImplementedError
