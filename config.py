# -*- coding: utf-8 -*-
"""CSV Cleaner 全局配置文件"""

# 输入输出目录
INPUT_DIR = "input"
OUTPUT_DIR = "output"

# 缺失值处理策略: "drop" | "mean_imputation" | "forward_fill"
MISSING_VALUE_STRATEGY = "drop"

# 支持的编码列表（按优先级排序）
SUPPORTED_ENCODINGS = ["utf-8", "gbk", "gb2312", "latin1"]

# 报告输出格式: "markdown" | "json"
REPORT_FORMAT = "markdown"

# 默认输出文件名
OUTPUT_FILENAME = "cleaned_output.csv"
REPORT_FILENAME = "cleaning_report.md"
