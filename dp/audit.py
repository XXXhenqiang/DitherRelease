"""审计日志：完整记录每次查询与预算变化。

每条记录：时间戳、事件类型、查询描述、申请 ε、是否成功、
拒绝原因（如有）、加噪结果、执行后剩余预算。
"""

from __future__ import annotations

from datetime import datetime


class AuditLog:
    def __init__(self):
        self._entries: list[dict] = []

    def record(
        self,
        event: str,
        description: str,
        epsilon: float,
        success: bool,
        result=None,
        reason: str = "",
        remaining: float = 0.0,
    ) -> dict:
        entry = {
            "seq": len(self._entries) + 1,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "event": event,            # query / reset
            "description": description,
            "epsilon": epsilon,
            "success": success,
            "result": result,
            "reason": reason,
            "remaining_after": remaining,
        }
        self._entries.append(entry)
        return entry

    def to_list(self) -> list[dict]:
        return list(self._entries)

    def clear(self) -> None:
        self._entries.clear()
