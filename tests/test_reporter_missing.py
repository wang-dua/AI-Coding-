# -*- coding: utf-8 -*-
"""验证 reporter.py 的缺失值统计功能"""
import pandas as pd
import numpy as np
from src.reporter import generate_missing_value_statistics, generate_report

# 构造测试数据：清洗前有缺失值
df_before = pd.DataFrame({
    "name": ["Alice", "Bob", None, "David"],
    "age": [25, None, None, 30],
    "city": ["NYC", "LA", "Chicago", None]
})

# 清洗后（假设缺失值被填充或行被删除）
df_after = pd.DataFrame({
    "name": ["Alice", "Bob", "David"],
    "age": [25, 0, 30],
    "city": ["NYC", "LA", "Chicago"]
})

# 测试 generate_missing_value_statistics
result = generate_missing_value_statistics(df_before, df_after)
print("=== 缺失值统计 ===")
print("total_missing_before:", result["total_missing_before"])
print("total_missing_after:", result["total_missing_after"])
print("total_missing_reduced:", result["total_missing_reduced"])
print("total_missing_reduced_percent:", result["total_missing_reduced_percent"])
print("missing_per_column:", result["missing_per_column"])

# 验证值
assert result["total_missing_before"] == 4, "total_missing_before should be 4"
assert result["total_missing_after"] == 0, "total_missing_after should be 0"
assert result["total_missing_reduced"] == 4, "total_missing_reduced should be 4"
assert result["total_missing_reduced_percent"] == 1.0, "percent should be 1.0"
assert len(result["missing_per_column"]) == 3, "should have 3 columns"

# 测试 generate_report 集成
report = generate_report(df_before, df_after)
print()
print("=== 完整报告 ===")
print("row_statistics:", report["row_statistics"])
print("missing_value_statistics keys:", list(report["missing_value_statistics"].keys()))

assert "row_statistics" in report, "report should contain row_statistics"
assert "missing_value_statistics" in report, "report should contain missing_value_statistics"
assert report["row_statistics"]["rows_before"] == 4
assert report["row_statistics"]["rows_after"] == 3

print()
print("All tests passed!")
