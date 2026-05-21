# -*- coding: utf-8 -*-
"""Reader 模块单元测试 - 编码检测、分隔符检测、CSV 文件加载"""

import os
import sys

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.reader import detect_encoding, detect_delimiter, load_csv

INPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "input")


# ============================================================
# 编码检测测试
# ============================================================

class TestDetectEncoding:
    """编码检测测试"""

    def test_detect_utf8(self):
        """UTF-8 编码检测"""
        file_path = os.path.join(INPUT_DIR, "sample_utf8.csv")
        encoding = detect_encoding(file_path)
        assert encoding.lower() == "utf-8"

    def test_detect_gbk(self):
        """GBK 编码检测"""
        file_path = os.path.join(INPUT_DIR, "sample_gbk.csv")
        encoding = detect_encoding(file_path)
        # GBK / GB18030 / GB2312 均应被标准化为 gbk
        assert encoding.lower() in ("gbk", "gb18030", "gb2312")

    def test_detect_encoding_file_not_found(self):
        """不存在的文件应抛出 FileNotFoundError"""
        with pytest.raises(FileNotFoundError):
            detect_encoding(os.path.join(INPUT_DIR, "nonexistent_file.csv"))


# ============================================================
# 分隔符检测测试
# ============================================================

class TestDetectDelimiter:
    """分隔符检测测试"""

    def test_detect_comma(self):
        """逗号分隔符检测"""
        file_path = os.path.join(INPUT_DIR, "sample_utf8.csv")
        delimiter = detect_delimiter(file_path, encoding="utf-8")
        assert delimiter == ","

    def test_detect_semicolon(self):
        """分号分隔符检测"""
        file_path = os.path.join(INPUT_DIR, "sample_semicolon.csv")
        delimiter = detect_delimiter(file_path, encoding="utf-8")
        assert delimiter == ";"

    def test_detect_tab(self):
        """Tab 分隔符检测"""
        file_path = os.path.join(INPUT_DIR, "sample_tab.csv")
        delimiter = detect_delimiter(file_path, encoding="utf-8")
        assert delimiter == "\t"

    def test_detect_delimiter_file_not_found(self):
        """不存在的文件应抛出 FileNotFoundError"""
        with pytest.raises(FileNotFoundError):
            detect_delimiter(os.path.join(INPUT_DIR, "nonexistent_file.csv"))


# ============================================================
# CSV 文件加载测试
# ============================================================

class TestLoadCsv:
    """CSV 文件加载测试"""

    def test_load_utf8_csv(self):
        """正常加载 UTF-8 编码的 CSV"""
        file_path = os.path.join(INPUT_DIR, "sample_utf8.csv")
        df = load_csv(file_path)
        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        # 检查列名
        assert "姓名" in df.columns or "年龄" in df.columns

    def test_load_gbk_csv(self):
        """正常加载 GBK 编码的 CSV"""
        file_path = os.path.join(INPUT_DIR, "sample_gbk.csv")
        df = load_csv(file_path)
        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

    def test_load_semicolon_csv(self):
        """正常加载分号分隔的 CSV"""
        file_path = os.path.join(INPUT_DIR, "sample_semicolon.csv")
        df = load_csv(file_path)
        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        # 验证列数（产品;数量;单价;总价 → 4 列）
        assert len(df.columns) == 4

    def test_load_tab_csv(self):
        """正常加载 Tab 分隔的 CSV"""
        file_path = os.path.join(INPUT_DIR, "sample_tab.csv")
        df = load_csv(file_path)
        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        # 验证列数（id	name	score → 3 列）
        assert len(df.columns) == 3

    def test_load_empty_file(self):
        """加载空文件应返回 None"""
        file_path = os.path.join(INPUT_DIR, "empty.csv")
        df = load_csv(file_path)
        assert df is None

    def test_load_nonexistent_file(self):
        """加载不存在的文件应返回 None"""
        file_path = os.path.join(INPUT_DIR, "nonexistent_file.csv")
        df = load_csv(file_path)
        assert df is None

    def test_load_empty_path(self):
        """空路径应抛出 ValueError"""
        with pytest.raises(ValueError, match="文件路径不能为空"):
            load_csv("")

    def test_load_none_path(self):
        """None 路径应抛出 ValueError"""
        with pytest.raises(ValueError):
            load_csv(None)

    def test_load_whitespace_path(self):
        """纯空格路径应抛出 ValueError"""
        with pytest.raises(ValueError, match="文件路径不能为空"):
            load_csv("   ")
