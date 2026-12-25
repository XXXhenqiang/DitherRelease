"""Python 侧单元测试（pytest）

【TODO】
1. test_laplace_variance：100000 样本方差 ≈ 2b²
2. test_clamp：边界行为
3. test_accountant_refusal：预算耗尽时抛出 BudgetExhaustedError
4. test_dp_ratio：相邻数据集上重复实验，输出分布比率被 e^ε 界住
   （L3 定义的实验化验证，这张图可以进周四的 GUI 和周五的报告）
"""
