"""数据集加载与预处理

【TODO】
1. load_dataset()：先用合成数据（numpy 生成），跑通后再换 UCI Adult
   合成数据建议：
   - age: 截断正态，范围 [0, 100]
   - income: 对数正态，范围 [0, 200000]
   - disease: 伯努利 0.3（二值列，随机响应的对象）
2. 每列记录建议的 clamp 范围——敏感度推导需要
"""

import numpy as np
import pandas as pd


def load_synthetic(n: int = 10000, seed: int = 42) -> pd.DataFrame:
    """TODO: 生成 n 行合成数据"""
    raise NotImplementedError("Day 1 下午的任务：先写我，10 行以内")


def clamp_ranges() -> dict:
    """TODO: 返回 {列名: (lower, upper)}"""
    return {"age": (0, 100), "income": (0, 200000)}
