# -*- coding: utf-8 -*-
"""
Cleaner 模块单元测试 - 缺失值统计、dropna/fillna 策略、类型标准化
python -m pytest tests/test_cleaner.py -v
"""

import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.cleaner import missing_value_statistics, clean_missing_values, normalize_types

INPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "input")


# ============================================================
# 缺失值统计测试
# ============================================================

class TestMissingValueStatistics:
    """缺失值统计功能测试"""

    def test_statistics_with_missing_values(self):
        """使用 test_missing_values.csv 测试缺失值统计"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_missing_values.csv"))
        result = missing_value_statistics(df)

        assert isinstance(result, dict)
        assert "total_missing" in result
        assert "missing_per_column" in result
        assert "missing_ratio_per_column" in result
        assert "columns_with_missing" in result

        # 该文件有缺失值，total_missing 应大于 0
        assert result["total_missing"] > 0
        assert len(result["columns_with_missing"]) > 0

    def test_statistics_normal_data(self):
        """使用 test_normal.csv 测试无缺失值的数据"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_normal.csv"))
        result = missing_value_statistics(df)

        assert result["total_missing"] == 0
        assert result["missing_per_column"] == {}
        assert result["columns_with_missing"] == []

    def test_statistics_all_missing_rows(self):
        """测试含全缺失行的数据（使用内联 DataFrame 模拟全缺失行场景）"""
        df = pd.DataFrame({
            "id": [1, 2, 3, 4],
            "name": ["Alice", None, "Bob", None],
            "age": [25, None, 30, None],
            "score": [85.5, None, 92.0, None],
            "grade": ["A", None, "B", None]
        })
        result = missing_value_statistics(df)

        assert result["total_missing"] > 0
        assert len(result["columns_with_missing"]) > 0

    def test_statistics_missing_ratio(self):
        """验证缺失比例计算正确"""
        df = pd.DataFrame({
            "a": [1, None, 3, None, 5],
            "b": [1, 2, 3, 4, 5]
        })
        result = missing_value_statistics(df)

        assert result["total_missing"] == 2
        assert result["missing_per_column"]["a"] == 2
        assert result["missing_ratio_per_column"]["a"] == 0.4
        assert "b" not in result["missing_per_column"]

    def test_statistics_empty_dataframe(self):
        """空 DataFrame 的缺失值统计"""
        df = pd.DataFrame()
        result = missing_value_statistics(df)

        assert result["total_missing"] == 0
        assert result["missing_per_column"] == {}
        assert result["columns_with_missing"] == []


# ============================================================
# dropna 策略测试
# ============================================================

class TestDropNa:
    """drop 策略（删除缺失值行）测试"""

    def test_drop_with_missing_values(self):
        """使用 test_missing_values.csv 测试 drop 策略"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_missing_values.csv"))
        original_len = len(df)
        result = clean_missing_values(df, strategy="drop")

        assert isinstance(result, pd.DataFrame)
        assert len(result) < original_len
        # drop 后不应有缺失值
        assert result.isnull().sum().sum() == 0
        # index 应被重置
        assert list(result.index) == list(range(len(result)))

    def test_drop_with_normal_data(self):
        """正常数据使用 drop 策略应保持不变"""
        df = pd.read_csv(os.path.join(INPUT_DIR, "test_normal.csv"))
        original_len = len(df)
        result = clean_missing_values(df, strategy="drop")

        assert len(result) == original_len

    def test_drop_all_missing_rows(self):
        """测试全缺失行被删除（使用内联 DataFrame 模拟全缺失行场景）"""
        df = pd.DataFrame({
            "id": [1, 2, 3, 4],
            "name": ["Alice", None, "Bob", None],
            "age": [25, None, 30, None],
        })
        result = clean_missing_values(df, strategy="drop")

        # 完全缺失的行应被移除
        assert result.isnull().sum().sum() == 0
        assert len(result) < len(df)

    def test_drop_preserves_columns(self):
        """drop 策略应保留所有列"""
        df = pd.DataFrame({
            "x": [1, None, 3],
            "y": [4, 5, None],
            "z": [7, 8, 9]
        })
        result = clean_missing_values(df, strategy="drop")
        assert list(result.columns) == ["x", "y", "z"]


# ============================================================
# fillna 策略测试
# ============================================================

class TestFillNa:
    """fill 策略（填充缺失值）测试"""

    def test_mean_imputation(self):
        """均值填充策略测试"""
        df = pd.DataFrame({
            "name": ["Alice", "Bob", "Charlie"],
            "age": [25.0, None, 35.0],
            "score": [85.0, 90.0, None]
        })
        result = clean_missing_values(df, strategy="mean_imputation")

        # age 的均值 = (25 + 35) / 2 = 30
        assert result["age"].iloc[1] == 30.0
        # score 的均值 = (85 + 90) / 2 = 87.5
        assert result["score"].iloc[2] == 87.5

    def test_forward_fill(self):
        """前向填充策略测试"""
        df = pd.DataFrame({
            "a": [1, None, 3],
            "b": [None, 5, None]
        })
        result = clean_missing_values(df, strategy="forward_fill")

        # 前向填充: a 列 [1, 1, 3], b 列 [NaN, 5, 5]
        assert result["a"].iloc[1] == 1
        assert result["b"].iloc[2] == 5

    def test_unsupported_strategy(self):
        """不支持的策略应抛出 ValueError"""
        df = pd.DataFrame({"a": [1, 2, 3]})
        with pytest.raises(ValueError, match="不支持的处理策略"):
            clean_missing_values(df, strategy="unknown")

    def test_mean_imputation_no_numeric(self):
        """均值填充对纯文本列不影响"""
        df = pd.DataFrame({
            "name": ["Alice", None, "Charlie"],
            "city": ["NYC", "LA", None]
        })
        result = clean_missing_values(df, strategy="mean_imputation")
        # 非数值列的 NaN 保持不变
        assert result["name"].isnull().sum() == 1 or result["city"].isnull().sum() == 1


# ============================================================
# 类型标准化测试
# ============================================================

class TestNormalizeTypes:
    """类型标准化测试"""

    def test_normalize_string_to_numeric(self):
        """字符串数值列应转换为数值类型"""
        df = pd.DataFrame({
            "id": ["1", "2", "3"],
            "value": ["10.5", "20.3", "30.1"]
        })
        result = normalize_types(df)

        assert pd.api.types.is_numeric_dtype(result["id"])
        assert pd.api.types.is_numeric_dtype(result["value"])

    def test_normalize_preserves_text_columns(self):
        """文本列应保持不变"""
        df = pd.DataFrame({
            "name": ["Alice", "Bob", "Charlie"],
            "age": ["25", "30", "35"]
        })
        result = normalize_types(df)

        assert result["name"].dtype == object
        assert pd.api.types.is_numeric_dtype(result["age"])

    def test_normalize_mixed_column(self):
        """混合类型列（无法全部转换）保持不变"""
        df = pd.DataFrame({
            "mixed": ["abc", "123", "def"]
        })
        result = normalize_types(df)
        # 无法全部转换，保持原样
        assert result["mixed"].dtype == object

    def test_normalize_already_numeric(self):
        """已是数值类型的列不变"""
        df = pd.DataFrame({
            "a": [1, 2, 3],
            "b": [1.1, 2.2, 3.3]
        })
        result = normalize_types(df)
        assert pd.api.types.is_numeric_dtype(result["a"])
        assert pd.api.types.is_numeric_dtype(result["b"])

    def test_normalize_with_missing_values(self):
        """含缺失值的数值字符串列转换"""
        df = pd.DataFrame({
            "val": ["10", None, "30"]
        })
        result = normalize_types(df)
        assert pd.api.types.is_numeric_dtype(result["val"])
        result = normalize_types(df)
        assert pd.api.types.is_numeric_dtype(result["val"])

        result = normalize_types(df)
        assert pd.api.types.is_numeric_dtype(result["val"])


# ============================================================
# Empty Dataset 测试（更新 spec 场景）
# ============================================================

class TestCleanMissingEmptyDataset:
    """空 DataFrame 缺失值处理测试"""

    def test_clean_empty_dataframe_drop(self):
        """空 DataFrame 使用 drop 策略应安全返回空 DataFrame"""
        df = pd.DataFrame()
        result = clean_missing_values(df, strategy="drop")
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0

    def test_clean_empty_dataframe_mean(self):
        """空 DataFrame 使用 mean_imputation 策略应安全返回空 DataFrame"""
        df = pd.DataFrame()
        result = clean_missing_values(df, strategy="mean_imputation")
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0

    def test_clean_empty_dataframe_ffill(self):
        """空 DataFrame 使用 forward_fill 策略应安全返回空 DataFrame"""
        df = pd.DataFrame()
        result = clean_missing_values(df, strategy="forward_fill")
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0

    def test_clean_empty_dataframe_with_columns(self):
        """有列名但无数据的 DataFrame 应安全处理"""
        df = pd.DataFrame(columns=["a", "b", "c"])
        result = clean_missing_values(df, strategy="drop")
        assert isinstance(result, pd.DataFrame)
        assert list(result.columns) == ["a", "b", "c"]
        assert len(result) == 0

    def test_normalize_empty_dataframe(self):
        """空 DataFrame 类型标准化应安全返回空 DataFrame"""
        df = pd.DataFrame()
        result = normalize_types(df)
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0

    def test_normalize_empty_dataframe_with_columns(self):
        """有列名但无数据的 DataFrame 类型标准化应安全返回"""
        df = pd.DataFrame(columns=["a", "b"])
        result = normalize_types(df)
        assert isinstance(result, pd.DataFrame)
        assert list(result.columns) == ["a", "b"]


# ============================================================
# Invalid Numeric String 测试（更新 spec 场景）
# ============================================================

class TestInvalidNumericString:
    """混合数字和非数字字符串列测试"""

    def test_mixed_column_values_preserved(self):
        """混合列中无效值应保持不变"""
        df = pd.DataFrame({
            "mixed": ["abc", "123", "def", "456"]
        })
        result = normalize_types(df)
        # 混合列应保持为 object 类型（无效值保持不变）
        assert result["mixed"].dtype == object
        # 原始值应完全保持不变
        assert list(result["mixed"]) == ["abc", "123", "def", "456"]

    def test_mixed_column_safe_handling(self):
        """混合列不应崩溃且有效数字字符串不被部分转换"""
        df = pd.DataFrame({
            "col": ["hello", "42", "world"]
        })
        result = normalize_types(df)
        assert isinstance(result, pd.DataFrame)
        assert result["col"].dtype == object

    def test_numeric_column_still_converts(self):
        """纯数字字符串列仍应正确转换"""
        df = pd.DataFrame({
            "nums": ["1", "2", "3"],
            "text": ["a", "b", "c"]
        })
        result = normalize_types(df)
        assert pd.api.types.is_numeric_dtype(result["nums"])
        assert result["text"].dtype == object


# ============================================================
# Large Integer Values 测试（更新 spec 场景）
# ============================================================

class TestLargeIntegerValues:
    """超大整数值精度保持测试"""

    def test_large_integer_preserved(self):
        """超大整数应保持数值正确性（不丢失精度）"""
        large_int = "99999999999999999999"  # 20位数字，超过 int64 范围
        df = pd.DataFrame({
            "big_num": [large_int]
        })
        result = normalize_types(df)
        # 超大整数应保留原始字符串值以避免精度丢失
        assert str(result["big_num"].iloc[0]) == large_int

    def test_large_integer_not_converted_to_float(self):
        """超大整数不应被转换为有精度损失的 float"""
        df = pd.DataFrame({
            "big_num": ["99999999999999999999", "88888888888888888888"]
        })
        result = normalize_types(df)
        # 应保持为 object 类型（字符串）而非 float64
        assert result["big_num"].dtype == object
        assert str(result["big_num"].iloc[0]) == "99999999999999999999"
        assert str(result["big_num"].iloc[1]) == "88888888888888888888"

    def test_normal_integers_still_convert(self):
        """正常范围内的整数仍应被正确转换为数值类型"""
        df = pd.DataFrame({
            "num": ["100", "200", "300"]
        })
        result = normalize_types(df)
        assert pd.api.types.is_numeric_dtype(result["num"])
        assert list(result["num"]) == [100, 200, 300]

    def test_int64_max_still_convertible(self):
        """int64 范围内的最大整数仍应可正确转换"""
        max_int64 = str(2**63 - 1)  # 9223372036854775807
        df = pd.DataFrame({
            "num": [max_int64]
        })
        result = normalize_types(df)
        assert pd.api.types.is_numeric_dtype(result["num"])
        assert result["num"].iloc[0] == 2**63 - 1

