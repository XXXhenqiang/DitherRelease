"""隐私预算管理模块（对应需求 2，Day 2）

【理论提示】
- 基础组合（L4）：k 次查询各花 εᵢ，总消耗 = Σεᵢ
- 并行组合（L4）：查询作用于不相交子集时，总消耗 = max εᵢ
- 高级组合（L6）：k 个 ε-DP 机制，整体满足 (ε', δ)-DP，
  ε' ≈ √(2k·ln(1/δ))·ε + k·ε·(e^ε - 1) —— 从 O(kε) 降到 O(√k·ε)

【TODO】
1. PrivacyAccountant 类：
   - __init__(total_epsilon, total_delta=0)
   - spend(epsilon)：检查余额，不够则拒绝（raise BudgetExhaustedError）
   - remaining()：剩余预算
   - history：记录每次查询（类型、ε、时间戳）——GUI 里画消耗曲线
2. 预留 advanced composition 接口（Day 3 补）

【答辩问题预演】
为什么预算要"先扣后答"？如果先答后扣会发生什么攻击？
"""

from dataclasses import dataclass, field


class BudgetExhaustedError(Exception):
    pass


@dataclass
class QueryRecord:
    query_type: str
    epsilon: float
    timestamp: float


@dataclass
class PrivacyAccountant:
    total_epsilon: float
    total_delta: float = 0.0
    history: list = field(default_factory=list)

    def spend(self, epsilon: float, query_type: str = "") -> None:
        """TODO: 检查 + 扣减 + 记录"""
        raise NotImplementedError

    def remaining(self) -> float:
        """TODO"""
        raise NotImplementedError
