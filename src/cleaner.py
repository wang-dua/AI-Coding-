# -*- coding: utf-8 -*-
"""Cleaner 模块 - 负责缺失值处理和类型标准化"""

import pandas as pd
import numpy as np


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
            - "mean_imputation": 用均值填充数值列的缺失值
            - "forward_fill": 前向填充缺失值

    Returns:
        pandas.DataFrame: 处理后的DataFrame

    Raises:
        ValueError: 不支持的处理策略
    """
    if strategy == "drop":
        return df.dropna().reset_index(drop=True)
    elif strategy == "mean_imputation":
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols ]= df[numeric_cols].fillna(df[numeric_cols].mean())
        return df
    elif strategy == "forward_fill":
        return df.ffill()
    else:
        raise ValueError(f"不支持的处理策略: {strategy}")


def normalize_types(df):
    """对DataFrame进行基本类型标准化

    尝试将可以转换为数值类型的列进行转换。
    对于超大整数（超过 int64 范围），跳过转换以避免精度丢失。

    Args:
        df (pandas.DataFrame): 输入的DataFrame

    Returns:
        pandas.DataFrame: 类型标准化后的DataFrame
    """
    for col in df.columns:
        try:
            converted = pd.to_numeric(df[col])
            # 检测超大整数精度丢失：如果转换结果为 float64 且原始值为整数字符串，
            # 则检查是否存在超过 float53 精度的大整数
            if pd.api.types.is_float_dtype(converted) and converted.notna().any():
                originals = df[col].astype(str)
                is_integer_string = originals.str.match(r'^-?\d+$', na=False)
                if is_integer_string.any():
                    float_vals = converted[is_integer_string]
                    # float64 可精确表示的整数范围为 ±2^53
                    if (float_vals.abs() > 2**53).any():
                        # 跳过转换，保留原始字符串以避免精度丢失
                        continue
            df[col] = converted
        except (ValueError, TypeError):
            pass
    return df
