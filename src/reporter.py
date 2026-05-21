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


def generate_report(df_before, df_after):
    """生成完整的清洗报告

    综合清洗前后的DataFrame，生成包含行统计等信息的清洗报告。

    Args:
        df_before (pandas.DataFrame): 清洗前的DataFrame
        df_after (pandas.DataFrame): 清洗后的DataFrame

    Returns:
        dict: 清洗报告，包含:
            - row_statistics (dict): 行统计信息
    """
    report = {
        "row_statistics": generate_row_statistics(df_before, df_after)
    }

    return report
