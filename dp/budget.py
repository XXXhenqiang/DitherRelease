"""隐私预算管理器：校验、扣减、重置。

- 基础组合定理（CS860 L4）：每次查询的 ε 线性累加。
- 先扣后答：spend() 校验通过才允许执行查询；余额不足返回拒绝原因，
  由上层在查询面板展示（不抛 HTTP 错误码）。
"""


class PrivacyBudget:
    def __init__(self, total_epsilon: float = 3.0):
        if total_epsilon <= 0:
            raise ValueError("总预算必须为正")
        self.total = float(total_epsilon)
        self.spent = 0.0

    @property
    def remaining(self) -> float:
        return round(self.total - self.spent, 10)

    def check(self, epsilon: float) -> tuple[bool, str]:
        """只校验不扣减。返回 (是否允许, 拒绝原因)。"""
        if epsilon <= 0:
            return False, f"申请的 ε 必须为正（收到 {epsilon}）"
        if epsilon > self.remaining + 1e-12:
            return False, (
                f"预算不足：本次申请 ε={epsilon:.3f}，"
                f"剩余 {self.remaining:.3f}（总预算 {self.total:.3f}，"
                f"已消耗 {self.spent:.3f}）。请减小 ε 或重置预算。"
            )
        return True, ""

    def spend(self, epsilon: float) -> tuple[bool, str]:
        """校验并扣减。成功返回 (True, "")，失败不扣减并返回原因。"""
        ok, reason = self.check(epsilon)
        if not ok:
            return False, reason
        self.spent = round(self.spent + epsilon, 10)
        return True, ""

    def reset(self, total_epsilon: float | None = None) -> None:
        """重置消耗；可同时设置新的总预算。"""
        if total_epsilon is not None:
            if total_epsilon <= 0:
                raise ValueError("总预算必须为正")
            self.total = float(total_epsilon)
        self.spent = 0.0

    def snapshot(self) -> dict:
        return {
            "total": self.total,
            "spent": self.spent,
            "remaining": self.remaining,
        }
