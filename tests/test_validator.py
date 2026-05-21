# -*- coding: utf-8 -*-
"""Validator 模块补充测试 - 空值验证综合测试、综合验证流程（使用真实 CSV 数据）"""

import os
import sys

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.validator import validate_empty_values, validate_numeric_columns, validate_dataframe

INPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "input")


# ============================================================
# 空值验证综合测试（使用真实 CSV 数据）
# ============================================================

class TestEmptyValuesWithRealData:
    """使用真实 CSV 数据测试空值验证"""

    def test_validate_empty_with_invalid_numeric_csv(self):
        """使用 test_invalid_numeric.csv 进行空值验证"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_invalid_numeric.csv"))
        result = validate_empty_values(df)

        assert isinstance(result, dict)
        assert "has_empty" in result
        assert "total_empty" in result
        assert "empty_per_column" in result
        # 注意: "N/A" 被 pandas 默认识别为 NaN，因此该文件含有空值
        assert result["has_empty"] is True
        assert result["total_empty"] > 0

    def test_validate_empty_with_normal_csv(self):
        """使用 test_normal.csv 进行空值验证"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_normal.csv"))
        result = validate_empty_values(df)

        assert result["has_empty"] is False
        assert result["total_empty"] == 0

    def test_validate_empty_with_all_missing_data(self):
        """测试含全缺失行的数据（使用内联 DataFrame 模拟全缺失行场景）"""
        df = pd.DataFrame({
            "id": [1, 2, 3, 4],
            "name": ["Alice", None, "Bob", None],
            "age": [25, None, 30, None],
        })
        result = validate_empty_values(df)

        assert result["has_empty"] is True
        assert result["total_empty"] > 0
        assert len(result["empty_per_column"]) > 0

    def test_validate_empty_with_missing_values_csv(self):
        """使用 test_missing_values.csv 进行空值验证"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_missing_values.csv"))
        result = validate_empty_values(df)

        assert result["has_empty"] is True
        assert result["total_empty"] > 0

        # 验证每列空值统计正确
        for col, count in result["empty_per_column"].items():
            assert isinstance(col, str)
            assert isinstance(count, int)
            assert count > 0

    def test_validate_empty_with_sample_utf8(self):
        """使用 sample_utf8.csv 进行空值验证（含中文列名和缺失值）"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "sample_utf8.csv"))
        result = validate_empty_values(df)

        assert result["has_empty"] is True
        assert result["total_empty"] > 0


# ============================================================
# 数值验证综合测试（使用真实 CSV 数据）
# ============================================================

class TestNumericValidationWithRealData:
    """使用真实 CSV 数据测试数值验证"""

    def test_validate_numeric_invalid_csv(self):
        """使用 test_invalid_numeric.csv 检测无效数值"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_invalid_numeric.csv"))
        result = validate_numeric_columns(df)

        assert result["has_invalid"] is True
        assert result["total_invalid"] > 0
        assert len(result["invalid_values"]) > 0

        # 验证每个无效值记录的结构
        for iv in result["invalid_values"]:
            assert "column" in iv
            assert "row" in iv
            assert "value" in iv

    def test_validate_numeric_normal_csv(self):
        """使用 test_normal.csv 无无效数值"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_normal.csv"))
        result = validate_numeric_columns(df)

        # 正常数据中 age 和 score 列已为数值类型
        assert isinstance(result["numeric_columns"], list)

    def test_validate_numeric_columns_structure(self):
        """验证 numeric_columns 字段包含正确的数值列"""
        df = pd.DataFrame({
            "id": [1, 2, 3],
            "name": ["Alice", "Bob", "Charlie"],
            "score": [85.5, 92.0, 78.3],
            "grade": ["A", "B", "A"]
        })
        result = validate_numeric_columns(df)

        assert "id" in result["numeric_columns"]
        assert "score" in result["numeric_columns"]
        assert "name" not in result["numeric_columns"]
        assert "grade" not in result["numeric_columns"]
        assert result["has_invalid"] is False


# ============================================================
# 综合验证流程测试（使用真实 CSV 数据）
# ============================================================

class TestValidateDataframeIntegration:
    """validate_dataframe 综合验证流程测试"""

    def test_full_validation_with_invalid_numeric_csv(self):
        """使用 test_invalid_numeric.csv 进行完整验证流程"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_invalid_numeric.csv"))
        result = validate_dataframe(df)

        # 验证返回结构完整
        assert "empty_validation" in result
        assert "numeric_validation" in result
        assert "is_valid" in result
        assert "summary" in result
        assert "issues" in result

        # 验证 summary 结构
        s = result["summary"]
        assert "total_rows" in s
        assert "total_columns" in s
        assert "columns" in s
        assert "total_checks" in s
        assert "passed_checks" in s
        assert "failed_checks" in s
        assert "checks" in s

        # 含无效数值时 is_valid 为 False
        assert result["is_valid"] is False

        # issues 列表不为空
        assert len(result["issues"]) > 0

    def test_full_validation_with_normal_csv(self):
        """使用 test_normal.csv 进行完整验证流程"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_normal.csv"))
        result = validate_dataframe(df)

        # 正常数据应通过验证
        assert result["is_valid"] is True
        assert result["empty_validation"]["has_empty"] is False
        assert result["summary"]["passed_checks"] == result["summary"]["total_checks"]

    def test_validation_with_all_missing_data(self):
        """测试含全缺失行的完整验证（使用内联 DataFrame）"""
        df = pd.DataFrame({
            "id": [1, 2, 3, 4],
            "name": ["Alice", None, "Bob", None],
            "age": [25, None, 30, None],
        })
        result = validate_dataframe(df)

        assert result["empty_validation"]["has_empty"] is True
        assert result["is_valid"] is False
        # issues 中应有空值类型的问题
        empty_issues = [i for i in result["issues"] if i["type"] == "empty_value"]
        assert len(empty_issues) > 0

    def test_validation_issues_format(self):
        """验证 issues 列表中每个元素的格式"""
        df = pd.DataFrame({
            "name": ["Alice", None],
            "age": ["25", "abc"]
        })
        result = validate_dataframe(df)

        for issue in result["issues"]:
            assert "type" in issue
            assert "column" in issue
            assert "detail" in issue
            assert issue["type"] in ("empty_value", "invalid_numeric")

    def test_validation_checks_format(self):
        """验证 checks 列表中每个检查项的格式"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_normal.csv"))
        result = validate_dataframe(df)

        for check in result["summary"]["checks"]:
            assert "name" in check
            assert "passed" in check
            assert "message" in check
            assert isinstance(check["passed"], bool)
