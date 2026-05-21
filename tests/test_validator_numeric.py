# -*- coding: utf-8 -*-
"""数值列验证功能的测试脚本"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
from src.validator import validate_empty_values, validate_numeric_columns, validate_dataframe


def test_numeric_columns_with_invalid_strings():
    """测试 1: 数值列中包含无效字符串"""
    print("=== 测试 1: 数值列中包含无效字符串 ===")
    df = pd.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "age": ["25", "abc", "30"],
        "score": ["90.5", "85", "xyz"],
        "city": ["NYC", "LA", "Chicago"]
    })
    result = validate_numeric_columns(df)

    assert "age" in result["numeric_columns"], f"age 应为数值列, 实际: {result['numeric_columns']}"
    assert "score" in result["numeric_columns"], f"score 应为数值列, 实际: {result['numeric_columns']}"
    assert "name" not in result["numeric_columns"], "name 不应为数值列"
    assert "city" not in result["numeric_columns"], "city 不应为数值列"

    assert result["has_invalid"] is True
    assert result["total_invalid"] == 2

    invalid_cols = {iv["column"] for iv in result["invalid_values"]}
    assert "age" in invalid_cols
    assert "score" in invalid_cols

    # 检查具体的无效值
    for iv in result["invalid_values"]:
        assert "column" in iv
        assert "row" in iv
        assert "value" in iv
        if iv["column"] == "age":
            assert iv["value"] == "abc"
            assert iv["row"] == 1
        if iv["column"] == "score":
            assert iv["value"] == "xyz"
            assert iv["row"] == 2

    print("  通过!")


def test_pure_numeric_columns():
    """测试 2: 纯数值列 (dtype 已是 numeric)"""
    print("=== 测试 2: 纯数值列 ===")
    df = pd.DataFrame({
        "a": [1, 2, 3],
        "b": [1.1, 2.2, 3.3],
        "c": ["x", "y", "z"]
    })
    result = validate_numeric_columns(df)

    assert "a" in result["numeric_columns"]
    assert "b" in result["numeric_columns"]
    assert "c" not in result["numeric_columns"]
    assert result["has_invalid"] is False
    assert result["total_invalid"] == 0

    print("  通过!")


def test_validate_dataframe_combined():
    """测试 3: validate_dataframe 综合验证"""
    print("=== 测试 3: validate_dataframe 综合验证 ===")
    df = pd.DataFrame({
        "name": ["Alice", "Bob", None],
        "age": ["25", "abc", "30"]
    })
    result = validate_dataframe(df)

    # 空值验证
    assert result["empty_validation"]["has_empty"] is True
    assert result["empty_validation"]["total_empty"] == 1

    # 数值验证
    assert result["numeric_validation"]["has_invalid"] is True
    assert result["numeric_validation"]["total_invalid"] == 1

    # 综合结果
    assert result["is_valid"] is False

    print("  通过!")


def test_all_valid_data():
    """测试 4: 全部有效的数据"""
    print("=== 测试 4: 全部有效 ===")
    df = pd.DataFrame({"x": [1, 2, 3], "y": [4.0, 5.0, 6.0]})
    result = validate_dataframe(df)

    assert result["empty_validation"]["has_empty"] is False
    assert result["numeric_validation"]["has_invalid"] is False
    assert result["is_valid"] is True

    print("  通过!")


def test_empty_dataframe():
    """测试 5: 空 DataFrame"""
    print("=== 测试 5: 空 DataFrame ===")
    df = pd.DataFrame()
    result = validate_dataframe(df)

    assert result["empty_validation"]["has_empty"] is False
    assert result["numeric_validation"]["has_invalid"] is False
    assert result["is_valid"] is True

    print("  通过!")


if __name__ == "__main__":
    test_numeric_columns_with_invalid_strings()
    test_pure_numeric_columns()
    test_validate_dataframe_combined()
    test_all_valid_data()
    test_empty_dataframe()
    print("\n所有测试通过!")
