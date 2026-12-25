// 拉普拉斯机制实现 —— 只留骨架和提示
#include "dp/laplace.h"

namespace dp {

LaplaceMechanism::LaplaceMechanism(double epsilon, double sensitivity)
    : epsilon_(epsilon), sensitivity_(sensitivity) {
    // TODO: 计算 scale_ = ?
    // TODO: 用随机设备初始化 rng_（std::random_device）
}

double LaplaceMechanism::perturb(double true_value) {
    // TODO: 生成 U ~ Uniform(-0.5, 0.5)
    // TODO: 用逆变换公式得到 Lap(0, scale_) 样本
    //       X = -b * sign(U) * ln(1 - 2|U|)
    // TODO: 返回 true_value + 噪声
    return true_value;  // 占位
}

double LaplaceMechanism::clamp(double value, double lower, double upper) {
    // TODO: 一行实现
    return value;
}

} // namespace dp
