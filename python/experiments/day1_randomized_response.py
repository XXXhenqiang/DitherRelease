"""Day 1 热身实验：随机化响应（对应 L3）

10 行 numpy，验证讲义里的两个结论：
  1. p̂ 是 p 的无偏估计
  2. |p̂ - p| = O(1/(γ√n))

【TODO】
1. 生成 n 个 Bernoulli(p) 比特（p=0.3，n 从 100 扫到 100000）
2. 按 γ 翻转（γ=0.25 → 3/4 概率保持原值）
3. 计算 p̂ = mean((Y - 1/2 + γ) / (2γ))，画误差随 n 的曲线
4. 思考：这和拉普拉斯机制的误差曲线形状有何异同？
     （提示：随机响应是 local DP，拉普拉斯是 central DP，
       误差分别是 O(1/(ε√n)) 和 O(1/(εn)) 量级——为什么差一个 √n？）
"""

import numpy as np


def randomized_response(bits: np.ndarray, gamma: float) -> np.ndarray:
    """TODO: 以 1/2+γ 概率返回原比特，否则翻转"""
    raise NotImplementedError("Day 1 热身：实现我")


if __name__ == "__main__":
    # TODO: 跑实验、画图（matplotlib）
    pass
