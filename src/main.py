# -*- coding: utf-8 -*-
"""CSV Cleaner 主入口 - Pipeline编排"""

import os
import sys

import config
from src.reader import load_csv
from src.cleaner import clean_missing_values, normalize_types
from src.validator import validate_dataframe
from src.reporter import generate_report, export_markdown_report, export_json_report


def run_pipeline(input_path):
    """执行完整的CSV数据清洗管道

    按照 Reader → Cleaner → Validator → Reporter 的流程，
    将四个模块连接起来，完成从加载到导出的全部操作。

    Args:
        input_path (str): 输入CSV文件的路径

    Returns:
        dict: 管道执行结果，包含:
            - success (bool): 管道是否成功执行
            - input_path (str): 输入文件路径
            - output_csv_path (str): 清洗后的CSV输出路径
            - validation (dict): 验证结果
            - report (dict): 报告数据
            - error (str): 错误信息（仅在失败时存在）
    """
    result = {
        "success": False,
        "input_path": input_path,
        "output_csv_path": None,
        "validation": None,
        "report": None
    }

    # 从输入文件路径提取基础文件名（不含目录和扩展名）
    base_name = os.path.splitext(os.path.basename(input_path))[0]

    print("=" * 60)
    print("CSV Data Cleaning Pipeline")
    print("=" * 60)

    # ========== Step 1: Reader - 加载CSV文件 ==========
    print("\n[Step 1] 正在加载CSV文件...")
    try:
        df = load_csv(input_path)
    except Exception as e:
        error_msg = f"加载文件时发生异常: {type(e).__name__}: {e}"
        print(f"[Error] {error_msg}")
        result["error"] = error_msg
        return result

    if df is None:
        error_msg = "加载文件失败，请检查文件路径和格式"
        print(f"[Error] {error_msg}")
        result["error"] = error_msg
        return result

    print(f"  文件加载成功: {input_path}")
    print(f"  行数: {len(df)}, 列数: {len(df.columns)}")

    # ========== Step 2: Cleaner - 数据清洗 ==========
    print("\n[Step 2] 正在清洗数据...")

    # 保存清洗前的DataFrame副本
    df_before = df.copy()

    # 2.1 处理缺失值
    print(f"  缺失值处理策略: {config.MISSING_VALUE_STRATEGY}")
    try:
        df = clean_missing_values(df, strategy=config.MISSING_VALUE_STRATEGY)
        print(f"  缺失值处理完成，剩余行数: {len(df)}")
    except Exception as e:
        error_msg = f"缺失值处理失败: {type(e).__name__}: {e}"
        print(f"[Error] {error_msg}")
        result["error"] = error_msg
        return result

    # 2.2 类型标准化
    print("  正在进行类型标准化...")
    try:
        df = normalize_types(df)
        print("  类型标准化完成")
    except Exception as e:
        error_msg = f"类型标准化失败: {type(e).__name__}: {e}"
        print(f"[Error] {error_msg}")
        result["error"] = error_msg
        return result

    df_after = df.copy()

    # ========== Step 3: Validator - 数据验证 ==========
    print("\n[Step 3] 正在验证清洗后的数据...")
    try:
        validation_result = validate_dataframe(df_after)
    except Exception as e:
        error_msg = f"数据验证失败: {type(e).__name__}: {e}"
        print(f"[Error] {error_msg}")
        result["error"] = error_msg
        return result

    summary = validation_result.get("summary", {})
    print(f"  验证完成: {summary.get('passed_checks', 0)}/{summary.get('total_checks', 0)} 项通过")
    if not validation_result.get("is_valid", False):
        issues = validation_result.get("issues", [])
        print(f"  发现 {len(issues)} 个问题:")
        for issue in issues:
            print(f"    - {issue.get('detail', '未知问题')}")

    # ========== Step 4: Reporter - 生成报告 ==========
    print("\n[Step 4] 正在生成清洗报告...")
    try:
        report_data = generate_report(df_before, df_after)
    except Exception as e:
        error_msg = f"生成报告失败: {type(e).__name__}: {e}"
        print(f"[Error] {error_msg}")
        result["error"] = error_msg
        return result

    # 确保输出目录存在
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)

    # 导出Markdown报告
    report_md_path = os.path.join(config.OUTPUT_DIR, f"{base_name}_report.md")
    try:
        export_markdown_report(report_data, report_md_path)
        print(f"  Markdown报告已导出: {report_md_path}")
    except Exception as e:
        print(f"  [Warning] Markdown报告导出失败: {type(e).__name__}: {e}")

    # 导出JSON报告
    report_json_path = os.path.join(config.OUTPUT_DIR, f"{base_name}_report.json")
    try:
        export_json_report(report_data, report_json_path)
        print(f"  JSON报告已导出: {report_json_path}")
    except Exception as e:
        print(f"  [Warning] JSON报告导出失败: {type(e).__name__}: {e}")

    # ========== Step 5: Export - 导出清洗后的CSV ==========
    print("\n[Step 5] 正在导出清洗后的CSV文件...")
    output_csv_path = os.path.join(config.OUTPUT_DIR, f"{base_name}_cleaned.csv")
    try:
        df_after.to_csv(output_csv_path, index=False, encoding="utf-8")
        print(f"  清洗后的CSV已导出: {output_csv_path}")
    except Exception as e:
        error_msg = f"导出CSV失败: {type(e).__name__}: {e}"
        print(f"[Error] {error_msg}")
        result["error"] = error_msg
        return result

    # ========== 完成 ==========
    result["success"] = True
    result["output_csv_path"] = output_csv_path
    result["validation"] = validation_result
    result["report"] = report_data

    print("\n" + "=" * 60)
    print("Pipeline 执行完成!")
    print("=" * 60)

    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python -m src.main <input_csv_path>")
        print("示例: python -m src.main input/sample_utf8.csv")
        sys.exit(1)

    input_file = sys.argv[1]
    if not os.path.isfile(input_file):
        print(f"[Error] 文件不存在: {input_file}")
        sys.exit(1)

    pipeline_result = run_pipeline(input_file)
    if not pipeline_result["success"]:
        print(f"\n[Error] Pipeline执行失败: {pipeline_result.get('error', '未知错误')}")
        sys.exit(1)
