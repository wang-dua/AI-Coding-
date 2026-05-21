# -*- coding: utf-8 -*-
"""验证结果生成功能的测试脚本"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
from src.validator import validate_dataframe


def test_summary_with_issues():
    """测试 1: 有问题时 summary 和 issues 的生成"""
    print("=== 测试 1: 有问题的数据 ===")
    df = pd.DataFrame({
        "name": ["Alice", "Bob", None],
        "age": ["25", "abc", "30"],
        "score": [90.5, 85.0, 88.0]
    })
    result = validate_dataframe(df)

    s = result["summary"]
    assert s["total_rows"] == 3, f"total_rows 应为 3, 实际: {s['total_rows']}"
    assert s["total_columns"] == 3, f"total_columns 应为 3, 实际: {s['total_columns']}"
    assert s["columns"] == ["name", "age", "score"], f"columns 不正确: {s['columns']}"
    assert s["total_checks"] == 2
    assert s["passed_checks"] == 0, f"passed_checks 应为 0, 实际: {s['passed_checks']}"
    assert s["failed_checks"] == 2

    # 检查每项 check
    check_names = {c["name"] for c in s["checks"]}
    assert "empty_value_validation" in check_names
    assert "numeric_validation" in check_names
    for c in s["checks"]:
        assert "passed" in c
        assert "message" in c

    # 检查 issues
    assert len(result["issues"]) == 2
    issue_types = {i["type"] for i in result["issues"]}
    assert "empty_value" in issue_types
    assert "invalid_numeric" in issue_types
    for issue in result["issues"]:
        assert "type" in issue
        assert "column" in issue
        assert "detail" in issue

    assert result["is_valid"] is False
    print("  通过!")


def test_summary_all_valid():
    """测试 2: 全部通过时 summary 和 issues 的生成"""
    print("=== 测试 2: 全部通过 ===")
    df = pd.DataFrame({"x": [1, 2, 3], "y": [4.0, 5.0, 6.0]})
    result = validate_dataframe(df)

    s = result["summary"]
    assert s["total_rows"] == 3
    assert s["total_columns"] == 2
    assert s["passed_checks"] == 2
    assert s["failed_checks"] == 0
    assert len(result["issues"]) == 0
    assert result["is_valid"] is True

    for c in s["checks"]:
        assert c["passed"] is True
    print("  通过!")


def test_summary_empty_dataframe():
    """测试 3: 空 DataFrame 的 summary"""
    print("=== 测试 3: 空 DataFrame ===")
    df = pd.DataFrame()
    result = validate_dataframe(df)

    s = result["summary"]
    assert s["total_rows"] == 0
    assert s["total_columns"] == 0
    assert s["columns"] == []
    assert s["passed_checks"] == 2
    assert s["failed_checks"] == 0
    assert len(result["issues"]) == 0
    assert result["is_valid"] is True
    print("  通过!")


def test_backward_compatibility():
    """测试 4: 向后兼容性 - 原有字段仍然存在且正确"""
    print("=== 测试 4: 向后兼容性 ===")
    df = pd.DataFrame({
        "name": ["Alice", "Bob", None],
        "age": ["25", "abc", "30"]
    })
    result = validate_dataframe(df)

    # 原有字段
    assert "empty_validation" in result
    assert "numeric_validation" in result
    assert "is_valid" in result

    # 原有字段值正确
    assert result["empty_validation"]["has_empty"] is True
    assert result["empty_validation"]["total_empty"] == 1
    assert result["numeric_validation"]["has_invalid"] is True
    assert result["numeric_validation"]["total_invalid"] == 1
    assert result["is_valid"] is False
    print("  通过!")


def test_multiple_empty_columns():
    """测试 5: 多列有空值时 issues 的汇总"""
    print("=== 测试 5: 多列空值 ===")
    df = pd.DataFrame({
        "a": [None, None, 3],
        "b": [1, None, None],
        "c": ["x", "y", "z"]
    })
    result = validate_dataframe(df)

    # issues 中应有 2 个 empty_value 类型的问题
    empty_issues = [i for i in result["issues"] if i["type"] == "empty_value"]
    assert len(empty_issues) == 2
    issue_cols = {i["column"] for i in empty_issues}
    assert "a" in issue_cols
    assert "b" in issue_cols
    print("  通过!")


if __name__ == "__main__":
    test_summary_with_issues()
    test_summary_all_valid()
    test_summary_empty_dataframe()
    test_backward_compatibility()
    test_multiple_empty_columns()
    print("\n全部测试通过!")
