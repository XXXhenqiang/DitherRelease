"""拉普拉斯机制（Python 参考实现，对应需求 1）

【理论提示】对应 L4：
    M(X) = f(X) + Lap(0, Δf/ε)
    Δf = max_{X~X'} ||f(X) - f(X')||_1

【TODO】
1. sample_laplace(scale): 用 numpy 逆变换法或 np.random.laplace
2. 与 C++ 版（dp_core.LaplaceMechanism）对拍：同样本数下分布是否一致

【自测】
采 100000 个样本，样本方差应 ≈ 2 * scale**2
"""

import numpy as np


def sample_laplace(scale: float, size: int = 1) -> np.ndarray:
    """从 Lap(0, scale) 采样。

    TODO: 实现。提示：np.random.laplace(0, scale, size)
    进阶：自己写逆变换法 U ~ U(-1/2, 1/2), X = -b*sign(U)*ln(1-2|U|)
    """
    raise NotImplementedError("Day 1 下午的任务：实现我")


class LaplaceMechanism:
    """对单个数值查询加噪。

    TODO:
    - 构造时存 epsilon、sensitivity，算 scale
    - perturb(true_value) 返回加噪结果
    """

    def __init__(self, epsilon: float, sensitivity: float):
        raise NotImplementedError

    def perturb(self, true_value: float) -> float:
        raise NotImplementedError
