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


def validate_numeric_columns(df):
    """验证DataFrame中的数值列

    检测数值列中包含的非法值（如字符串出现在应该是数值的列中）。

    识别逻辑：
    - dtype 为数值类型（int、float 等）的列直接标记为数值列
    - dtype 为 object 的列，若超过半数非空值可转换为数值，则视为数值列
    - 对识别为数值列的 object 列，报告无法转换为数值的值

    Args:
        df (pandas.DataFrame): 待验证的DataFrame

    Returns:
        dict: 数值验证结果，包含:
            - has_invalid (bool): 是否存在无效数值
            - total_invalid (int): 总无效数值数量
            - invalid_values (list): 无效值详情列表，每项包含:
                - column (str): 列名
                - row (int): 行号（0-based）
                - value (str): 无效值内容
            - numeric_columns (list): 被识别为数值列的列名列表
    """
    invalid_values = []
    numeric_columns = []

    for col in df.columns:
        # 已经是数值类型的列，无需检查无效值
        if pd.api.types.is_numeric_dtype(df[col]):
            numeric_columns.append(str(col))
            continue

        # 对 object 类型的列，尝试识别是否为数值列
        series = df[col]
        non_null = series.dropna()

        if len(non_null) == 0:
            continue

        converted = pd.to_numeric(non_null, errors='coerce')
        valid_count = int(converted.notna().sum())

        # 超过半数非空值可转换为数值 → 视为数值列
        if valid_count > 0 and valid_count >= len(non_null) / 2:
            numeric_columns.append(str(col))

            # 找出无法转换的值并报告
            invalid_mask = converted.isna()
            for idx in non_null[invalid_mask.values].index:
                invalid_values.append({
                    "column": str(col),
                    "row": int(df.index.get_loc(idx)),
                    "value": str(series.at[idx])
                })

    total_invalid = len(invalid_values)

    return {
        "has_invalid": total_invalid > 0,
        "total_invalid": total_invalid,
        "invalid_values": invalid_values,
        "numeric_columns": numeric_columns
    }


def _build_check(name, passed, message):
    """构建单项验证检查结果

    Args:
        name (str): 检查项名称
        passed (bool): 是否通过
        message (str): 描述信息

    Returns:
        dict: 单项检查结果
    """
    return {
        "name": name,
        "passed": passed,
        "message": message
    }


def _collect_issues(empty_result, numeric_result):
    """汇总所有验证问题为统一的 issues 列表

    将空值验证和数值验证中发现的问题聚合为结构化列表，
    便于 Reporter 模块直接使用。

    Args:
        empty_result (dict): 空值验证结果
        numeric_result (dict): 数值列验证结果

    Returns:
        list: 问题列表，每项包含:
            - type (str): 问题类型（empty_value / invalid_numeric）
            - column (str): 所在列名
            - row (int, optional): 所在行号（仅数值验证问题）
            - value (str, optional): 无效值内容（仅数值验证问题）
            - detail (str): 问题描述
    """
    issues = []

    # 汇总空值问题
    for col, count in empty_result.get("empty_per_column", {}).items():
        issues.append({
            "type": "empty_value",
            "column": col,
            "detail": f"列 '{col}' 包含 {count} 个空值"
        })

    # 汇总数值无效值问题
    for iv in numeric_result.get("invalid_values", []):
        issues.append({
            "type": "invalid_numeric",
            "column": iv["column"],
            "row": iv["row"],
            "value": iv["value"],
            "detail": f"列 '{iv['column']}' 第 {iv['row']} 行存在无效数值 '{iv['value']}'"
        })

    return issues


def validate_dataframe(df):
    """验证DataFrame

    执行空值验证和数值列验证，生成包含完整汇总信息的综合验证结果。
    结果为结构化字典，便于后续 Reporter 模块直接使用。

    Args:
        df (pandas.DataFrame): 待验证的DataFrame

    Returns:
        dict: 综合验证结果，包含:
            - empty_validation (dict): 空值验证结果
            - numeric_validation (dict): 数值列验证结果
            - is_valid (bool): 数据是否通过全部验证
            - summary (dict): 验证摘要，包含:
                - total_rows (int): 总行数
                - total_columns (int): 总列数
                - columns (list): 列名列表
                - total_checks (int): 总验证项数
                - passed_checks (int): 通过的验证项数
                - failed_checks (int): 失败的验证项数
                - checks (list): 各验证项详细结果列表
            - issues (list): 所有验证问题的统一列表
    """
    empty_result = validate_empty_values(df)
    numeric_result = validate_numeric_columns(df)

    # 构建各项检查结果
    checks = [
        _build_check(
            name="empty_value_validation",
            passed=not empty_result["has_empty"],
            message="空值验证通过" if not empty_result["has_empty"]
            else f"发现 {empty_result['total_empty']} 个空值"
        ),
        _build_check(
            name="numeric_validation",
            passed=not numeric_result["has_invalid"],
            message="数值验证通过" if not numeric_result["has_invalid"]
            else f"发现 {numeric_result['total_invalid']} 个无效数值"
        )
    ]

    passed_checks = sum(1 for c in checks if c["passed"])
    failed_checks = len(checks) - passed_checks
    is_valid = failed_checks == 0

    # 汇总所有问题
    issues = _collect_issues(empty_result, numeric_result)

    return {
        "empty_validation": empty_result,
        "numeric_validation": numeric_result,
        "is_valid": is_valid,
        "summary": {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": [str(col) for col in df.columns],
            "total_checks": len(checks),
            "passed_checks": passed_checks,
            "failed_checks": failed_checks,
            "checks": checks
        },
        "issues": issues
    }
