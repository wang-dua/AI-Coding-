# -*- coding: utf-8 -*-
"""Cleaner 模块 - 负责缺失值处理和类型标准化"""

import pandas as pd


def missing_value_statistics(df):
    """统计DataFrame中各列的缺失值情况

    Args:
        df (pandas.DataFrame): 输入的DataFrame

    Returns:
        dict: 缺失值统计结果，包含:
            - total_missing (int): 总缺失值数量
            - missing_per_column (dict): 各列缺失值数量
            - missing_ratio_per_column (dict): 各列缺失值比例
            - columns_with_missing (list): 存在缺失值的列名
    """
    total_missing = int(df.isnull().sum().sum())
    missing_per_column = {str(col): int(count) for col, count in df.isnull().sum().items() if count > 0}
    missing_ratio_per_column = {
        str(col): round(float(count / len(df)), 4)
        for col, count in df.isnull().sum().items() if count > 0
    }
    columns_with_missing = [str(col) for col in df.columns if df[col].isnull().sum() > 0]

    return {
        "total_missing": total_missing,
        "missing_per_column": missing_per_column,
        "missing_ratio_per_column": missing_ratio_per_column,
        "columns_with_missing": columns_with_missing
    }
