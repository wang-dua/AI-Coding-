# -*- coding: utf-8 -*-
"""Reporter 模块 - 负责收集清洗统计信息、生成清洗报告"""

import json
import os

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


def record_cleaning_operations(df_before, df_after):
    """记录清洗操作

    通过比较 df_before 和 df_after 的差异，推断并记录执行了哪些清洗操作。

    可检测的操作类型包括：
        - drop_rows: 行删除（如 dropna）
        - fill_missing_values: 缺失值填充（如均值填充、前向填充）
        - type_conversion: 列类型转换（如字符串转数值）

    Args:
        df_before (pandas.DataFrame): 清洗前的DataFrame
        df_after (pandas.DataFrame): 清洗后的DataFrame

    Returns:
        dict: 清洗操作记录，包含:
            - operations (list): 操作列表，每项包含:
                - operation (str): 操作类型
                - affected_columns (list): 受影响的列名
                - details (dict): 变化详情
    """
    operations = []
    rows_before = len(df_before)
    rows_after = len(df_after)

    # 1. 检测行删除操作（dropna）
    if rows_after < rows_before:
        affected_cols = []
        for col in df_before.columns:
            if col in df_after.columns:
                before_na = int(df_before[col].isna().sum())
                after_na = int(df_after[col].isna().sum())
                if before_na > after_na:
                    affected_cols.append(col)

        operations.append({
            "operation": "drop_rows",
            "affected_columns": affected_cols,
            "details": {
                "rows_removed": rows_before - rows_after,
                "description": f"移除了 {rows_before - rows_after} 行数据"
            }
        })

    # 2. 检测缺失值填充操作（fillna）
    #    当行数不变但缺失值减少时，推断进行了填充操作
    if rows_before == rows_after:
        filled_cols = []
        fill_details = {}
        for col in df_before.columns:
            if col in df_after.columns:
                before_na = int(df_before[col].isna().sum())
                after_na = int(df_after[col].isna().sum())
                if before_na > after_na:
                    filled_cols.append(col)
                    fill_details[col] = {
                        "before_missing": before_na,
                        "after_missing": after_na,
                        "filled_count": before_na - after_na
                    }

        if filled_cols:
            operations.append({
                "operation": "fill_missing_values",
                "affected_columns": filled_cols,
                "details": fill_details
            })

    # 3. 检测列类型转换操作（normalize_types）
    type_changed_cols = []
    type_changes = {}
    for col in df_before.columns:
        if col in df_after.columns:
            before_type = str(df_before[col].dtype)
            after_type = str(df_after[col].dtype)
            if before_type != after_type:
                type_changed_cols.append(col)
                type_changes[col] = {
                    "before_type": before_type,
                    "after_type": after_type
                }

    if type_changed_cols:
        operations.append({
            "operation": "type_conversion",
            "affected_columns": type_changed_cols,
            "details": type_changes
        })

    return {"operations": operations}


def generate_report(df_before, df_after):
    """生成完整的清洗报告

    综合清洗前后的DataFrame，生成包含行统计、缺失值统计和清洗操作记录的清洗报告。

    Args:
        df_before (pandas.DataFrame): 清洗前的DataFrame
        df_after (pandas.DataFrame): 清洗后的DataFrame

    Returns:
        dict: 清洗报告，包含:
            - row_statistics (dict): 行统计信息
            - missing_value_statistics (dict): 缺失值统计信息
            - cleaning_operations (dict): 清洗操作记录
    """
    report = {
        "row_statistics": generate_row_statistics(df_before, df_after),
        "missing_value_statistics": generate_missing_value_statistics(df_before, df_after),
        "cleaning_operations": record_cleaning_operations(df_before, df_after)
    }

    return report


def export_markdown_report(report_data, output_path):
    """将清洗报告导出为 Markdown 文件

    将 generate_report 返回的字典格式化为可读性好的 Markdown 报告并写入文件。

    Args:
        report_data (dict): generate_report 返回的报告数据
        output_path (str): 输出文件路径

    Returns:
        str or None: 成功时返回输出文件的绝对路径；失败时返回 None
    """
    try:
        lines = []

        # 标题
        lines.append("# CSV 数据清洗报告")
        lines.append("")

        # 1. 行统计
        lines.append("## 1. 行统计")
        lines.append("")
        row_stats = report_data.get("row_statistics", {})
        lines.append("| 指标 | 值 |")
        lines.append("|------|------|")
        lines.append(f"| 清洗前行数 | {row_stats.get('rows_before', 0)} |")
        lines.append(f"| 清洗后行数 | {row_stats.get('rows_after', 0)} |")
        lines.append(f"| 移除行数 | {row_stats.get('rows_removed', 0)} |")
        removed_pct = row_stats.get('rows_removed_percent', 0.0)
        lines.append(f"| 移除比例 | {removed_pct:.2%} |")
        lines.append("")

        # 2. 缺失值统计
        lines.append("## 2. 缺失值统计")
        lines.append("")
        missing_stats = report_data.get("missing_value_statistics", {})

        # 2.1 各列缺失值
        lines.append("### 各列缺失值")
        lines.append("")
        lines.append("| 列名 | 清洗前 | 清洗后 |")
        lines.append("|------|--------|--------|")
        for col_info in missing_stats.get("missing_per_column", []):
            lines.append(
                f"| {col_info.get('column', '')} "
                f"| {col_info.get('before', 0)} "
                f"| {col_info.get('after', 0)} |"
            )
        lines.append("")

        # 2.2 总计
        lines.append("### 总计")
        lines.append("")
        lines.append("| 指标 | 值 |")
        lines.append("|------|------|")
        lines.append(f"| 清洗前总缺失值 | {missing_stats.get('total_missing_before', 0)} |")
        lines.append(f"| 清洗后总缺失值 | {missing_stats.get('total_missing_after', 0)} |")
        lines.append(f"| 减少缺失值 | {missing_stats.get('total_missing_reduced', 0)} |")
        reduced_pct = missing_stats.get('total_missing_reduced_percent', 0.0)
        lines.append(f"| 减少比例 | {reduced_pct:.2%} |")
        lines.append("")

        # 3. 清洗操作记录
        lines.append("## 3. 清洗操作记录")
        lines.append("")
        cleaning_ops = report_data.get("cleaning_operations", {})
        operations = cleaning_ops.get("operations", [])

        if not operations:
            lines.append("无清洗操作记录。")
            lines.append("")
        else:
            for i, op in enumerate(operations, 1):
                op_name = op.get("operation", "未知操作")
                lines.append(f"### 操作 {i}: {op_name}")
                lines.append("")
                affected = op.get("affected_columns", [])
                if affected:
                    lines.append(f"- **受影响列**: {', '.join(str(c) for c in affected)}")
                details = op.get("details", {})
                if details:
                    lines.append("- **详情**:")
                    for key, value in details.items():
                        if isinstance(value, dict):
                            # 嵌套详情（如 fill_details 和 type_changes）
                            for sub_key, sub_value in value.items():
                                if isinstance(sub_value, dict):
                                    sub_items = ", ".join(
                                        f"{k}: {v}" for k, v in sub_value.items()
                                    )
                                    lines.append(f"  - {sub_key}: {sub_items}")
                                else:
                                    lines.append(f"  - {sub_key}: {sub_value}")
                        else:
                            lines.append(f"  - {key}: {value}")
                lines.append("")

        # 写入文件
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return os.path.abspath(output_path)
    except (OSError, IOError, PermissionError) as e:
        print(f"导出 Markdown 报告失败: {e}")
        return None


def export_json_report(report_data, output_path):
    """将清洗报告导出为 JSON 文件

    将 generate_report 返回的字典序列化为结构化的 JSON 文件。

    Args:
        report_data (dict): generate_report 返回的报告数据
        output_path (str): 输出文件路径

    Returns:
        str or None: 成功时返回输出文件的绝对路径；失败时返回 None
    """
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)

        return os.path.abspath(output_path)
    except (OSError, IOError, PermissionError) as e:
        print(f"导出 JSON 报告失败: {e}")
        return None
