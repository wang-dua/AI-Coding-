# -*- coding: utf-8 -*-
"""Reporter 模块 - 负责收集清洗统计信息、生成清洗报告"""

import pandas as pd


def generate_row_statistics(df_before, df_after):
    """生成行统计信息

    计算清洗前后的行数变化统计。

    Args:
        df_before (pandas.DataFrame): 清洗前的DataFrame
        df_after (pandas.DataFrame): 清洗后的DataFrame

    Returns:
        dict: 行统计结果，包含:
            - rows_before (int): 清洗前行数
            - rows_after (int): 清洗后行数
            - rows_removed (int): 移除的行数
            - rows_removed_percent (float): 移除行数占总行数的百分比（保留2位小数）
    """
    rows_before = len(df_before)
    rows_after = len(df_after)
    rows_removed = rows_before - rows_after
    rows_removed_percent = round(rows_removed / rows_before, 4) if rows_before > 0 else 0.0

    return {
        "rows_before": rows_before,
        "rows_after": rows_after,
        "rows_removed": rows_removed,
        "rows_removed_percent": rows_removed_percent
    }


def generate_missing_value_statistics(df_before, df_after):
    """生成缺失值统计信息

    统计清洗前后每个列的缺失值数量，以及总缺失值数的变化。

    Args:
        df_before (pandas.DataFrame): 清洗前的DataFrame
        df_after (pandas.DataFrame): 清洗后的DataFrame

    Returns:
        dict: 缺失值统计结果，包含:
            - missing_per_column (list): 每列的缺失值统计，每项包含:
                - column (str): 列名
                - before (int): 清洗前缺失值数
                - after (int): 清洗后缺失值数
            - total_missing_before (int): 清洗前总缺失值数
            - total_missing_after (int): 清洗后总缺失值数
            - total_missing_reduced (int): 减少的缺失值数
            - total_missing_reduced_percent (float): 减少百分比（保留4位小数）
    """
    all_columns = list(df_before.columns)
    missing_per_column = []
    total_missing_before = 0
    total_missing_after = 0

    for col in all_columns:
        before_count = int(df_before[col].isna().sum())
        after_count = int(df_after[col].isna().sum()) if col in df_after.columns else 0
        total_missing_before += before_count
        total_missing_after += after_count
        missing_per_column.append({
            "column": col,
            "before": before_count,
            "after": after_count
        })

    total_missing_reduced = total_missing_before - total_missing_after
    total_missing_reduced_percent = (
        round(total_missing_reduced / total_missing_before, 4)
        if total_missing_before > 0 else 0.0
    )

    return {
        "missing_per_column": missing_per_column,
        "total_missing_before": total_missing_before,
        "total_missing_after": total_missing_after,
        "total_missing_reduced": total_missing_reduced,
        "total_missing_reduced_percent": total_missing_reduced_percent
    }


def generate_report(df_before, df_after):
    """生成完整的清洗报告

    综合清洗前后的DataFrame，生成包含行统计、缺失值统计等信息的清洗报告。

    Args:
        df_before (pandas.DataFrame): 清洗前的DataFrame
        df_after (pandas.DataFrame): 清洗后的DataFrame

    Returns:
        dict: 清洗报告，包含:
            - row_statistics (dict): 行统计信息
            - missing_value_statistics (dict): 缺失值统计信息
    """
    report = {
        "row_statistics": generate_row_statistics(df_before, df_after),
        "missing_value_statistics": generate_missing_value_statistics(df_before, df_after)
    }

    return report
