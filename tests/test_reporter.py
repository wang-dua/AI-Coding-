# -*- coding: utf-8 -*-
"""Reporter 模块补充测试 - 行统计、清洗操作记录、Markdown/JSON 报告导出"""

import json
import os
import sys
import tempfile

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.reporter import (
    generate_row_statistics,
    generate_missing_value_statistics,
    generate_report,
    record_cleaning_operations,
    export_json_report,
    export_markdown_report,
)
from src.cleaner import clean_missing_values, normalize_types

INPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "input")


# ============================================================
# 行统计生成测试
# ============================================================

class TestGenerateRowStatistics:
    """行统计生成测试"""

    def test_rows_removed(self):
        """测试行删除统计"""
        df_before = pd.DataFrame({"a": [1, 2, None, 4]})
        df_after = pd.DataFrame({"a": [1.0, 2.0, 4.0]})
        result = generate_row_statistics(df_before, df_after)

        assert result["rows_before"] == 4
        assert result["rows_after"] == 3
        assert result["rows_removed"] == 1
        assert result["rows_removed_percent"] == 0.25

    def test_no_rows_removed(self):
        """测试无行删除"""
        df = pd.DataFrame({"a": [1, 2, 3]})
        result = generate_row_statistics(df, df)

        assert result["rows_before"] == 3
        assert result["rows_after"] == 3
        assert result["rows_removed"] == 0
        assert result["rows_removed_percent"] == 0.0

    def test_all_rows_removed(self):
        """测试全部行被删除"""
        df_before = pd.DataFrame({"a": [None, None]})
        df_after = pd.DataFrame({"a": []})
        result = generate_row_statistics(df_before, df_after)

        assert result["rows_before"] == 2
        assert result["rows_after"] == 0
        assert result["rows_removed"] == 2
        assert result["rows_removed_percent"] == 1.0

    def test_empty_dataframe_stats(self):
        """测试空 DataFrame 的行统计"""
        df = pd.DataFrame()
        result = generate_row_statistics(df, df)

        assert result["rows_before"] == 0
        assert result["rows_after"] == 0
        assert result["rows_removed"] == 0
        assert result["rows_removed_percent"] == 0.0

    def test_row_statistics_with_real_data(self):
        """使用真实 CSV 数据测试行统计"""
        df_before = pd.read_csv(os.path.join(INPUT_DIR, "test_missing_values.csv"))
        df_after = clean_missing_values(df_before, strategy="drop")
        result = generate_row_statistics(df_before, df_after)

        assert result["rows_before"] == 7
        assert result["rows_after"] < result["rows_before"]
        assert result["rows_removed"] > 0
        assert 0 < result["rows_removed_percent"] <= 1.0


# ============================================================
# 清洗操作记录测试
# ============================================================

class TestRecordCleaningOperations:
    """清洗操作记录测试"""

    def test_record_drop_rows(self):
        """测试记录行删除操作"""
        df_before = pd.DataFrame({"a": [1, None, 3], "b": [None, 5, 6]})
        df_after = pd.DataFrame({"a": [3.0], "b": [6.0]})
        result = record_cleaning_operations(df_before, df_after)

        ops = result["operations"]
        drop_op = next((o for o in ops if o["operation"] == "drop_rows"), None)
        assert drop_op is not None
        assert drop_op["details"]["rows_removed"] == 2

    def test_record_fill_missing_values(self):
        """测试记录缺失值填充操作"""
        df_before = pd.DataFrame({"a": [1, None, 3], "b": [4, 5, 6]})
        df_after = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
        result = record_cleaning_operations(df_before, df_after)

        ops = result["operations"]
        fill_op = next((o for o in ops if o["operation"] == "fill_missing_values"), None)
        assert fill_op is not None
        assert "a" in fill_op["affected_columns"]

    def test_record_type_conversion(self):
        """测试记录类型转换操作"""
        df_before = pd.DataFrame({"a": ["1", "2", "3"], "b": ["x", "y", "z"]})
        df_after = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        result = record_cleaning_operations(df_before, df_after)

        ops = result["operations"]
        type_op = next((o for o in ops if o["operation"] == "type_conversion"), None)
        assert type_op is not None
        assert "a" in type_op["affected_columns"]
        assert "b" not in type_op["affected_columns"]

    def test_record_no_operations(self):
        """测试无操作记录（数据未变化）"""
        df = pd.DataFrame({"a": [1, 2, 3]})
        result = record_cleaning_operations(df, df)

        assert len(result["operations"]) == 0

    def test_record_operations_with_real_data(self):
        """使用真实 CSV 数据测试清洗操作记录"""
        df_before = pd.read_csv(os.path.join(INPUT_DIR, "test_missing_values.csv"))
        df_after = clean_missing_values(df_before, strategy="drop")
        result = record_cleaning_operations(df_before, df_after)

        ops = result["operations"]
        # drop 操作
        drop_op = next((o for o in ops if o["operation"] == "drop_rows"), None)
        assert drop_op is not None
        assert drop_op["details"]["rows_removed"] > 0


# ============================================================
# Markdown 报告导出测试
# ============================================================

class TestExportMarkdownReport:
    """Markdown 报告导出测试"""

    def test_export_markdown_creates_file(self):
        """测试 Markdown 报告文件创建"""
        df_before = pd.DataFrame({"a": [1, None, 3]})
        df_after = pd.DataFrame({"a": [1.0, 3.0]})
        report = generate_report(df_before, df_after)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test_report.md")
            abs_path = export_markdown_report(report, output_path)

            assert os.path.exists(abs_path)

    def test_export_markdown_content(self):
        """测试 Markdown 报告内容"""
        df_before = pd.DataFrame({"a": [1, None, 3]})
        df_after = pd.DataFrame({"a": [1.0, 3.0]})
        report = generate_report(df_before, df_after)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test_report.md")
            abs_path = export_markdown_report(report, output_path)

            with open(abs_path, "r", encoding="utf-8") as f:
                content = f.read()

            assert "# CSV 数据清洗报告" in content
            assert "## 1. 行统计" in content
            assert "## 2. 缺失值统计" in content
            assert "## 3. 清洗操作记录" in content
            assert "清洗前行数" in content
            assert "清洗后行数" in content

    def test_export_markdown_with_real_data(self):
        """使用真实 CSV 数据测试 Markdown 报告"""
        df_before = pd.read_csv(os.path.join(INPUT_DIR, "test_normal.csv"))
        df_after = df_before.copy()
        report = generate_report(df_before, df_after)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test_report.md")
            abs_path = export_markdown_report(report, output_path)

            assert os.path.exists(abs_path)
            with open(abs_path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "无清洗操作记录" in content or "清洗操作记录" in content

    def test_export_markdown_nested_directory(self):
        """测试输出到嵌套目录"""
        report = generate_report(
            pd.DataFrame({"a": [1]}),
            pd.DataFrame({"a": [1]})
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "sub", "dir", "report.md")
            abs_path = export_markdown_report(report, output_path)
            assert os.path.exists(abs_path)


# ============================================================
# JSON 报告导出测试
# ============================================================

class TestExportJsonReport:
    """JSON 报告导出测试"""

    def test_export_json_creates_file(self):
        """测试 JSON 报告文件创建"""
        report = generate_report(
            pd.DataFrame({"a": [1, 2]}),
            pd.DataFrame({"a": [1]})
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test_report.json")
            abs_path = export_json_report(report, output_path)

            assert os.path.exists(abs_path)

    def test_export_json_valid_content(self):
        """测试 JSON 报告内容可解析"""
        report = generate_report(
            pd.DataFrame({"a": [1, None, 3]}),
            pd.DataFrame({"a": [1.0, 3.0]})
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test_report.json")
            abs_path = export_json_report(report, output_path)

            with open(abs_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            assert "row_statistics" in data
            assert "missing_value_statistics" in data
            assert "cleaning_operations" in data
            assert data["row_statistics"]["rows_before"] == 3
            assert data["row_statistics"]["rows_after"] == 2

    def test_export_json_with_real_data(self):
        """使用真实 CSV 数据测试 JSON 报告"""
        df_before = pd.read_csv(os.path.join(INPUT_DIR, "test_missing_values.csv"))
        df_after = clean_missing_values(df_before, strategy="drop")
        report = generate_report(df_before, df_after)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test_report.json")
            abs_path = export_json_report(report, output_path)

            with open(abs_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            assert data["row_statistics"]["rows_before"] > data["row_statistics"]["rows_after"]

    def test_export_json_nested_directory(self):
        """测试输出到嵌套目录"""
        report = generate_report(
            pd.DataFrame({"a": [1]}),
            pd.DataFrame({"a": [1]})
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "nested", "path", "report.json")
            abs_path = export_json_report(report, output_path)
            assert os.path.exists(abs_path)

    def test_export_json_chinese_content(self):
        """测试 JSON 报告中的中文内容正确输出"""
        report = generate_report(
            pd.DataFrame({"姓名": ["张三", None], "年龄": [25, 30]}),
            pd.DataFrame({"姓名": ["张三"], "年龄": [25]})
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test_chinese.json")
            abs_path = export_json_report(report, output_path)

            with open(abs_path, "r", encoding="utf-8") as f:
                content = f.read()
                data = json.loads(content)

            # 报告中应包含中文列名（在缺失值统计和清洗操作中）
            assert "姓名" in content
            # 验证 JSON 结构完整且可解析
            assert "row_statistics" in data
            assert "missing_value_statistics" in data
            assert data["row_statistics"]["rows_before"] == 2


# ============================================================
# 缺失值统计测试（迁移自 test_reporter_missing.py）
# ============================================================

class TestGenerateMissingValueStatistics:
    """缺失值统计功能测试（generate_missing_value_statistics）"""

    def test_missing_stats_basic(self):
        """测试基本的缺失值统计（有缺失值被清洗）"""
        df_before = pd.DataFrame({
            "name": ["Alice", "Bob", None, "David"],
            "age": [25, None, None, 30],
            "city": ["NYC", "LA", "Chicago", None]
        })
        df_after = pd.DataFrame({
            "name": ["Alice", "Bob", "David"],
            "age": [25, 0, 30],
            "city": ["NYC", "LA", "Chicago"]
        })

        result = generate_missing_value_statistics(df_before, df_after)

        assert result["total_missing_before"] == 4
        assert result["total_missing_after"] == 0
        assert result["total_missing_reduced"] == 4
        assert result["total_missing_reduced_percent"] == 1.0
        assert len(result["missing_per_column"]) == 3

    def test_missing_stats_no_missing(self):
        """无缺失值时统计应为零"""
        df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
        result = generate_missing_value_statistics(df, df)

        assert result["total_missing_before"] == 0
        assert result["total_missing_after"] == 0
        assert result["total_missing_reduced"] == 0
        assert result["total_missing_reduced_percent"] == 0.0

    def test_missing_stats_in_report(self):
        """generate_report 的结果应包含 missing_value_statistics"""
        df_before = pd.DataFrame({
            "name": ["Alice", "Bob", None, "David"],
            "age": [25, None, None, 30],
            "city": ["NYC", "LA", "Chicago", None]
        })
        df_after = pd.DataFrame({
            "name": ["Alice", "Bob", "David"],
            "age": [25, 0, 30],
            "city": ["NYC", "LA", "Chicago"]
        })

        report = generate_report(df_before, df_after)
        assert "missing_value_statistics" in report
        assert report["row_statistics"]["rows_before"] == 4
        assert report["row_statistics"]["rows_after"] == 3
