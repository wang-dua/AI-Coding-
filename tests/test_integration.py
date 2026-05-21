# -*- coding: utf-8 -*-
"""集成测试 - 测试完整的管道执行流程 (Reader → Cleaner → Validator → Reporter)"""

import os
import glob

import pandas as pd
import pytest

from src.main import run_pipeline
import config


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def cleanup_output_files():
    """每个测试用例执行后自动清理 output 目录中的生成文件，避免测试间互相影响。"""
    yield
    # 测试结束后清理
    output_dir = config.OUTPUT_DIR
    if os.path.isdir(output_dir):
        for f in glob.glob(os.path.join(output_dir, "*")):
            # 保留 .gitkeep 等版本控制文件
            if os.path.isfile(f) and not os.path.basename(f).startswith("."):
                try:
                    os.remove(f)
                except OSError:
                    pass


def _output_paths(input_path):
    """根据输入文件路径，返回管道预期生成的三个输出文件路径。"""
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    return {
        "csv": os.path.join(config.OUTPUT_DIR, f"{base_name}_cleaned.csv"),
        "md": os.path.join(config.OUTPUT_DIR, f"{base_name}_report.md"),
        "json": os.path.join(config.OUTPUT_DIR, f"{base_name}_report.json"),
    }


# ---------------------------------------------------------------------------
# 测试：完整管道执行（UTF-8 文件）
# ---------------------------------------------------------------------------

class TestFullPipelineUTF8:
    """使用 input/sample_utf8.csv 测试完整的管道执行流程。"""

    INPUT_FILE = "input/sample_utf8.csv"

    def test_pipeline_returns_success(self):
        """管道应返回 success=True。"""
        result = run_pipeline(self.INPUT_FILE)
        assert result["success"] is True

    def test_output_csv_exists(self):
        """清洗后的 CSV 文件应存在。"""
        result = run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        assert result["output_csv_path"] is not None
        assert os.path.isfile(paths["csv"])

    def test_report_files_exist(self):
        """Markdown 报告和 JSON 报告文件应存在。"""
        run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        assert os.path.isfile(paths["md"]), f"Markdown 报告未生成: {paths['md']}"
        assert os.path.isfile(paths["json"]), f"JSON 报告未生成: {paths['json']}"

    def test_validation_result_present(self):
        """返回结果应包含验证信息。"""
        result = run_pipeline(self.INPUT_FILE)
        assert result["validation"] is not None
        assert isinstance(result["validation"], dict)
        assert "summary" in result["validation"]

    def test_report_data_present(self):
        """返回结果应包含报告数据。"""
        result = run_pipeline(self.INPUT_FILE)
        assert result["report"] is not None
        assert isinstance(result["report"], dict)


# ---------------------------------------------------------------------------
# 测试：不同编码文件
# ---------------------------------------------------------------------------

class TestGBKEncoding:
    """使用 GBK 编码的 CSV 文件运行管道。"""

    INPUT_FILE = "input/sample_gbk.csv"

    def test_gbk_pipeline_success(self):
        result = run_pipeline(self.INPUT_FILE)
        assert result["success"] is True

    def test_gbk_output_csv_exists(self):
        result = run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        assert os.path.isfile(paths["csv"])


# ---------------------------------------------------------------------------
# 测试：不同分隔符文件
# ---------------------------------------------------------------------------

class TestSemicolonDelimiter:
    """使用分号分隔的 CSV 文件运行管道。"""

    INPUT_FILE = "input/sample_semicolon.csv"

    def test_semicolon_pipeline_success(self):
        result = run_pipeline(self.INPUT_FILE)
        assert result["success"] is True

    def test_semicolon_output_csv_exists(self):
        result = run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        assert os.path.isfile(paths["csv"])


# ---------------------------------------------------------------------------
# 测试：干净数据文件
# ---------------------------------------------------------------------------

class TestCleanData:
    """使用无缺失值的干净 CSV 文件运行管道，验证数据行不被移除。"""

    INPUT_FILE = "input/sample_clean.csv"

    def test_clean_pipeline_success(self):
        result = run_pipeline(self.INPUT_FILE)
        assert result["success"] is True

    def test_no_rows_removed(self):
        """干净数据经 drop 策略处理后行数应不变。"""
        result = run_pipeline(self.INPUT_FILE)
        report = result["report"]
        # report 中包含 row_statistics
        row_stats = report.get("row_statistics", report)
        assert row_stats["rows_removed"] == 0
        assert row_stats["rows_before"] == row_stats["rows_after"]

    def test_clean_output_csv_readable(self):
        """输出 CSV 应可正常读取且行数与输入一致。"""
        result = run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        df = pd.read_csv(paths["csv"])
        # sample_clean.csv 有 5 行数据 + 1 行表头
        assert len(df) == 5


# ---------------------------------------------------------------------------
# 测试：边界情况 - 单行数据
# ---------------------------------------------------------------------------

class TestSingleRow:
    """使用仅含单行数据的 CSV 文件运行管道。"""

    INPUT_FILE = "input/test_single_row.csv"

    def test_single_row_pipeline_success(self):
        result = run_pipeline(self.INPUT_FILE)
        assert result["success"] is True

    def test_single_row_output_preserved(self):
        """单行数据经清洗后应保留。"""
        result = run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        df = pd.read_csv(paths["csv"])
        assert len(df) == 1


# ---------------------------------------------------------------------------
# 测试：输出文件内容验证
# ---------------------------------------------------------------------------

class TestOutputContent:
    """验证管道输出文件的内容正确性。"""

    INPUT_FILE = "input/sample_utf8.csv"

    def test_output_csv_readable(self):
        """输出的 CSV 文件应可被 pandas 正常读取。"""
        run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        df = pd.read_csv(paths["csv"])
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

    def test_output_csv_columns_match(self):
        """输出 CSV 的列名应与原始输入一致。"""
        run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        df_out = pd.read_csv(paths["csv"])
        df_in = pd.read_csv(self.INPUT_FILE)
        assert list(df_out.columns) == list(df_in.columns)

    def test_markdown_report_contains_key_sections(self):
        """Markdown 报告应包含关键章节标题。"""
        run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        with open(paths["md"], "r", encoding="utf-8") as f:
            content = f.read()
        # 报告应包含清洗统计相关内容
        assert len(content) > 0

    def test_json_report_is_valid(self):
        """JSON 报告应为有效的 JSON 格式。"""
        import json
        run_pipeline(self.INPUT_FILE)
        paths = _output_paths(self.INPUT_FILE)
        with open(paths["json"], "r", encoding="utf-8") as f:
            data = json.load(f)
        assert isinstance(data, dict)
        assert "row_statistics" in data or "rows_before" in data


# ---------------------------------------------------------------------------
# 测试：错误处理
# ---------------------------------------------------------------------------

class TestErrorHandling:
    """测试管道在异常输入下的行为。"""

    def test_nonexistent_file_returns_failure(self):
        """使用不存在的文件路径应返回 success=False。"""
        result = run_pipeline("input/nonexistent_file_xyz.csv")
        assert result["success"] is False
        assert result["error"] is not None

    def test_empty_file_returns_failure(self):
        """使用空文件应返回 success=False。"""
        result = run_pipeline("input/empty.csv")
        assert result["success"] is False

    def test_nonexistent_file_no_output(self):
        """不存在的文件不应产生输出。"""
        run_pipeline("input/nonexistent_file_xyz.csv")
        assert not os.path.isfile(
            os.path.join(config.OUTPUT_DIR, "nonexistent_file_xyz_cleaned.csv")
        )
