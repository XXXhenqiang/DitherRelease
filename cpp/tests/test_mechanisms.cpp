// C++ 侧自测（也可以用 Python 写测试，二选一）
// 【TODO】
// 1. Laplace: 采 100000 个样本，验证均值 ≈ 0，方差 ≈ 2b²
// 2. Exponential: 构造 [10, 0, 0] 的 score，验证选中第 0 项的频率
// 3. DP 性质粗验：对两个相邻"数据集"（差一条记录），
//    分别采 100000 次，比较输出分布的比率是否被 e^ε 界住
//    （这个实验正是 L3 定义的可视化，结果可以放进周四的 GUI）
#include "dp/laplace.h"
#include "dp/exponential.h"
#include <iostream>

int main() {
    // TODO: 写上面的三个实验
    std::cout << "tests not implemented yet\n";
    return 0;
}
