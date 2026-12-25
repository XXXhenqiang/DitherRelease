// 指数机制实现 —— 只留骨架和提示
#include "dp/exponential.h"

namespace dp {

ExponentialMechanism::ExponentialMechanism(double epsilon)
    : epsilon_(epsilon) {}

size_t ExponentialMechanism::select(const std::vector<double>& scores,
                                    double utility_sensitivity) {
    // TODO:
    // 1. w_i = exp(epsilon_ * scores[i] / (2 * utility_sensitivity))
    //    先减去 max(scores) 再取 exp（为什么？）
    // 2. 按权重 w_i 做离散分布采样（轮盘赌 / std::discrete_distribution）
    return 0;  // 占位
}

} // namespace dp
