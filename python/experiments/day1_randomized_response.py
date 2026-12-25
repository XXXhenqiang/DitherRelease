"""Day 1 热身实验：随机化响应（对应 L3）。

验证：
  1. p_hat 是 p 的无偏估计
  2. |p_hat - p| = O(1 / (gamma * sqrt(n)))
"""

import numpy as np
import matplotlib.pyplot as plt


def randomized_response(bits: np.ndarray, gamma: float) -> np.ndarray:
    """以 1/2 + gamma 的概率返回原比特，否则翻转。

    Args:
        bits: 一维 0/1 数组，长度 n。
        gamma: 翻转强度，取值 (0, 0.5]。gamma=0.25 表示 3/4 概率保持。

    Returns:
        与 bits 同形状的 0/1 数组。
    """
    bits = bits.astype(np.int8)
    n = bits.shape[0]
    keep = np.random.random(n) < (0.5 + gamma)
    return np.where(keep, bits, 1 - bits)


def plot_error_curve(ns: np.ndarray, errors: np.ndarray) -> None:
    """画 |p_hat - p| 随 n 的 loglog 曲线，并叠 O(1/sqrt(n)) 参考线。"""
    plt.figure(figsize=(8, 6))

    # 实验曲线
    plt.loglog(ns, errors, "o-", label="experiment |p_hat - p|")

    # 参考线：C / sqrt(n)，C 用中间点反推，保证中间相交
    mid = len(ns) // 2
    c = errors[mid] * np.sqrt(ns[mid])
    ref = c / np.sqrt(ns)
    plt.loglog(ns, ref, "--", label="O(1/sqrt(n)) reference")

    # 拟合斜率
    slope, _ = np.polyfit(np.log(ns), np.log(errors), 1)
    print(f"fitted slope = {slope:.3f}  (theory: -0.500)")

    plt.xlabel("n")
    plt.ylabel("|p_hat - p|")
    plt.title("Randomized Response: Error vs n")
    plt.legend()
    plt.grid(True, which="both", ls=":")
    plt.tight_layout()
    plt.savefig("day1_rr_error.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    p = 0.3
    gamma = 0.25
    ns = np.logspace(2, 5, 20).astype(int)
    n_repeats = 30

    errors = []
    for n in ns:
        errs_n = []
        for _ in range(n_repeats):
            bits = (np.random.rand(n) < p).astype(int)
            y = randomized_response(bits, gamma)
            p_hat = np.mean((y - 0.5 + gamma) / (2 * gamma))
            errs_n.append(abs(p_hat - p))
        errors.append(np.mean(errs_n))
    errors = np.array(errors)

    plot_error_curve(ns, errors)