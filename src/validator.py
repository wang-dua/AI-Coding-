# -*- coding: utf-8 -*-
"""Validator 模块 - 负责数据验证"""

import pandas as pd


def validate_empty_values(df):
    """验证DataFrame中的空值

    检测并报告各列中的缺失值统计信息。

    Args:
        df (pandas.DataFrame): 待验证的DataFrame

    Returns:
        dict: 空值验证结果，包含:
            - has_empty (bool): 是否存在空值
            - total_empty (int): 总空值数量
            - empty_per_column (dict): 各列空值数量
    """
    empty_counts = df.isnull().sum()
    total_empty = int(empty_counts.sum())
    empty_per_column = {str(col): int(count) for col, count in empty_counts.items() if count > 0}

    return {
        "has_empty": total_empty > 0,
        "total_empty": total_empty,
        "empty_per_column": empty_per_column
    }
