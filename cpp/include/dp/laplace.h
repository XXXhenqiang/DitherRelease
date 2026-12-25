// ============================================================
// DP 数据发布系统 —— C++ 核心：拉普拉斯机制（对应 L4）
// ============================================================
//
// 【理论提示】
// 拉普拉斯机制：M(X) = f(X) + Lap(0, b)，其中 b = Δf / ε
//   - Δf 是查询 f 的 L1 敏感度：Δf = max_{X~X'} |f(X) - f(X')|
//   - 隐私证明思路：相邻数据集上，输出密度的比率
//       p(x|X)/p(x|X') = exp(|x - f(X)|/b) / exp(|x - f(X')|/b)
//     用三角不等式放缩到 ≤ exp(Δf / b) = exp(ε)
//
// 【TODO】
// 1. 实现逆变换采样：若 U ~ Uniform(-1/2, 1/2)，则
//      X = -b * sign(U) * ln(1 - 2|U|)  ~  Lap(0, b)
//    （自己推导这个公式——逆 CDF 法，L4 的隐含练习）
// 2. 实现 sensitivity 的注册/校验接口
// 3. 加一个 clamp() 工具：把数据截断到 [lower, upper]，
//    这是 sum/mean 查询能定出有限敏感度的前提（答辩高频考点）
//
// 【自测】
// 采 100000 个 Lap(0, b) 样本，验证样本方差 ≈ 2b²
// ============================================================

#pragma once

#include <random>

namespace dp {

class LaplaceMechanism {
public:
    // epsilon: 隐私预算（合理范围 0.1 ~ 5，见 L3）
    // sensitivity: 查询的 L1 敏感度 Δf
    LaplaceMechanism(double epsilon, double sensitivity);

    // 对真实值 true_value 加噪后返回
    double perturb(double true_value);

    // TODO: 静态工具函数——把 value 截断到 [lower, upper]
    static double clamp(double value, double lower, double upper);

private:
    double epsilon_;
    double sensitivity_;
    double scale_;  // b = Δf / ε，构造时计算

    // 随机数引擎：std::mt19937_64 即可
    // 注意：真实 DP 系统需要密码学安全的随机源（思考为什么），本项目先用 mt19937_64
    std::mt19937_64 rng_;
};

} // namespace dp
