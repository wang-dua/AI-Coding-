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


def clean_missing_values(df, strategy="drop"):
    """处理缺失值

    根据指定策略对DataFrame中的缺失值进行处理。

    Args:
        df (pandas.DataFrame): 输入的DataFrame
        strategy (str): 缺失值处理策略
            - "drop": 删除包含缺失值的行

    Returns:
        pandas.DataFrame: 处理后的DataFrame

    Raises:
        ValueError: 不支持的处理策略
    """
    if strategy == "drop":
        return df.dropna().reset_index(drop=True)
    else:
        raise ValueError(f"不支持的处理策略: {strategy}")
