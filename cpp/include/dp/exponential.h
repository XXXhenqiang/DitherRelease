// ============================================================
// DP 数据发布系统 —— C++ 核心：指数机制（对应 L7）
// ============================================================
//
// 【理论提示】
// 指数机制用于"从离散集合 R 中选一个答案"的场景（分类型数据）。
//   - 效用函数 u(D, r)：数据集 D 下选 r 有多好
//   - 效用的敏感度：Δu = max_{D~D'} max_r |u(D, r) - u(D', r)|
//   - 以正比于 exp(ε * u(D, r) / (2Δu)) 的概率输出 r
//
// 【TODO】
// 1. 给定 (r, score) 列表，按上述概率分布采样。
//    注意数值稳定性：先减去 max(score) 再取 exp，防溢出。
// 2. 实现一个典型应用：分类型字段的"私有众数"
//    （u(D, r) = 类别 r 的计数，思考 Δu 等于几）
//
// 【自测】
// 构造 score 差距明显的例子，跑 10000 次采样，
// 检查选中高分项的频率是否 ≈ exp(ε·Δscore/2Δu) 倍于低分项
// ============================================================

#pragma once

#include <vector>
#include <string>

namespace dp {

class ExponentialMechanism {
public:
    explicit ExponentialMechanism(double epsilon);

    // scores[i] 是候选 i 的效用 u(D, r_i)
    // utility_sensitivity 是 Δu
    // 返回被选中的候选下标
    size_t select(const std::vector<double>& scores,
                  double utility_sensitivity);

private:
    double epsilon_;
};

} // namespace dp
