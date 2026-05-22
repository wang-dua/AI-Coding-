# CSV 数据清洗工具

> SD-06-csv-cleaner — 轻量级命令行 CSV 数据自动化清洗工具

---

## 一、项目介绍与技术栈说明

### 1.1 项目背景

在实际的数据交换与分析工作中，CSV 文件是最常见的数据载体。然而，真实场景中的 CSV 数据集往往存在各种质量问题：

- **编码不一致**：UTF-8、GBK 等多种编码混杂
- **缺失值**：部分字段为空或使用占位符
- **无效数据格式**：数值列中混入非数字字符串
- **分隔符不统一**：逗号、分号、Tab 等不同分隔方式

手动清洗不仅效率低下，而且容易遗漏和出错。因此，本项目开发了一个**自动化 CSV 数据清洗工具**，能够一站式完成从文件读取、数据清洗、质量验证到报告生成的全流程。

### 1.2 系统架构

系统采用**模块化管道（Pipeline）架构**，处理流程为：

```
Reader → Cleaner → Validator → Reporter
```

| 模块 | 职责 | 核心接口 |
|------|------|----------|
| **Reader** | 文件编码检测、分隔符检测、安全加载 CSV | `load_csv()` / `detect_encoding()` / `detect_delimiter()` |
| **Cleaner** | 缺失值处理（drop/均值填充/前向填充）、类型标准化 | `clean_missing_values()` / `normalize_types()` |
| **Validator** | 空值验证、数值列验证、生成综合验证结果 | `validate_dataframe()` |
| **Reporter** | 行统计、缺失值统计、清洗操作记录、导出报告 | `generate_report()` / `export_markdown_report()` / `export_json_report()` |

### 1.3 技术栈

| 类别 | 技术选型 |
|------|----------|
| 语言 | Python 3.7+ |
| 数据处理 | pandas |
| 编码检测 | chardet |
| 测试框架 | pytest |
| 开发工具 | PyCharm / Git / OpenSpec |
| 运行环境 | 本地命令行 |

### 1.4 项目目录结构

```
SD-06-csv-cleaner/
├── config.py              # 全局配置（策略、目录、输出格式）
├── requirements.txt       # 依赖清单
├── src/
│   ├── main.py            # Pipeline 入口，模块编排
│   ├── reader.py          # Reader 模块
│   ├── cleaner.py         # Cleaner 模块
│   ├── validator.py       # Validator 模块
│   └── reporter.py        # Reporter 模块
├── tests/
│   ├── test_reader.py     # Reader 单元测试
│   ├── test_cleaner.py    # Cleaner 单元测试
│   ├── test_validator.py  # Validator 单元测试
│   ├── test_reporter.py   # Reporter 单元测试
│   └── test_integration.py # 集成测试
├── input/                 # 输入样本文件目录
├── output/                # 清洗结果输出目录
└── openspec/              # 需求与设计规格文档
```

---

## 二、功能演示

### 2.1 快速启动

```bash
# 安装依赖
pip install -r requirements.txt

# 运行清洗管道
python -m src.main input/sample_utf8.csv

# 运行全部测试
python -m pytest tests/ -v
```

### 2.2 演示场景一：UTF-8 编码 CSV 文件（含缺失值）

**输入文件**：`input/sample_utf8.csv`

```bash
python -m src.main input/sample_utf8.csv
```

**执行流程讲解**：

1. **Reader 阶段**：自动检测文件编码为 UTF-8，分隔符为逗号，将 CSV 加载为 DataFrame
2. **Cleaner 阶段**：
   - 按 `config.py` 中配置的 `drop` 策略删除含缺失值的行
   - 对字符串数值列执行类型标准化（如 `"25"` → `25`）
3. **Validator 阶段**：对清洗后的数据进行空值验证和数值列验证，生成验证摘要
4. **Reporter 阶段**：生成 Markdown 和 JSON 两种格式的清洗报告

**输出文件**：
- `output/sample_utf8_cleaned.csv` — 清洗后的 CSV 文件
- `output/sample_utf8_report.md` — Markdown 格式清洗报告
- `output/sample_utf8_report.json` — JSON 格式清洗报告

### 2.3 演示场景二：GBK 编码 CSV 文件

```bash
python -m src.main input/sample_gbk.csv
```

Reader 模块通过 chardet 自动检测 GBK 编码，正确加载中文内容，后续流程与场景一一致。

### 2.4 演示场景三：分号分隔的 CSV 文件

```bash
python -m src.main input/sample_semicolon.csv
```

Reader 模块通过 csv.Sniffer 自动检测分号分隔符，无需用户手动指定。

### 2.5 演示场景四：错误处理

```bash
# 不存在的文件
python -m src.main input/nonexistent.csv
# → Pipeline 优雅退出，返回错误信息

# 空文件
python -m src.main input/empty.csv
# → Pipeline 返回 success=False，提示文件为空
```

### 2.6 配置说明

在 `config.py` 中可调整以下配置：

```python
MISSING_VALUE_STRATEGY = "drop"        # 缺失值策略：drop / mean_imputation / forward_fill
SUPPORTED_ENCODINGS = ["utf-8", "gbk", "gb2312", "latin1"]
REPORT_FORMAT = "markdown"             # 报告格式：markdown / json
```

### 2.7 测试覆盖

```bash
python -m pytest tests/ -v
```

项目包含 **103 个测试用例**，全部通过，覆盖：

| 测试文件 | 测试数量 | 覆盖范围 |
|----------|----------|----------|
| `test_reader.py` | 12 | 编码检测、分隔符检测、CSV 加载、异常处理 |
| `test_cleaner.py` | 31 | 缺失值统计、drop/fillna 策略、类型标准化、空数据集、超大整数 |
| `test_validator.py` | 13 | 空值验证、数值列验证、综合验证流程、issues 格式 |
| `test_reporter.py` | 22 | 行统计、缺失值统计、清洗操作记录、Markdown/JSON 报告导出 |
| `test_integration.py` | 25 | 完整管道执行、不同编码/分隔符、错误处理、输出内容验证 |

---

## 三、SDD 过程回顾

### 3.1 遇到的挑战

**挑战一：编码检测的兼容性**

GBK 编码文件在 chardet 中可能被识别为 GB18030 或 GB2312，需要在 Reader 模块中做编码族的统一处理，确保所有 GBK 系列编码都能正确加载。

**挑战二：缺失值策略的边界情况**

空 DataFrame、有列名但无数据的 DataFrame、全缺失行等边界场景，需要每个策略（drop / mean_imputation / forward_fill）都能安全返回而不崩溃。

**挑战三：数值列中混合类型的处理**

当一列中同时存在有效数字字符串（如 `"123"`）和无效字符串（如 `"abc"`）时，`normalize_types()` 需要判断该列是否可安全转换——只有全部值均可转换时才执行类型变更，避免部分转换导致数据丢失。

**挑战四：超大整数的精度问题**

超过 int64 范围的数字（如 `99999999999999999999`）如果被转换为 float 会丢失精度。解决方案是在类型标准化时检测转换结果是否与原始值一致，不一致则保持原字符串不变。

### 3.2 AI 使用心得

**AI 辅助的有效场景**：

- **需求到设计的转化**：通过 OpenSpec 规格文档驱动开发，AI 帮助将自然语言需求快速转化为模块化的设计文档（proposal → design → tasks）
- **测试用例生成**：AI 能根据函数签名和返回结构快速生成边界条件的测试用例，例如空 DataFrame、超大整数、混合类型列等场景
- **代码审查与冗余发现**：AI 协助识别测试文件夹中的冗余文件，将非标准脚本风格的测试迁移为 pytest 格式

**使用 AI 的注意事项**：

- AI 生成的代码需要**人工验证**逻辑正确性，特别是涉及 pandas 类型转换等细节时
- AI 生成的测试需要**实际运行**确认覆盖率，不能仅看测试数量
- 需要给 AI **清晰的上下文**（如项目结构、模块职责），否则容易产生不相关的代码

---

## 四、总结

本项目实现了一个完整的 CSV 数据清洗工具，具备以下核心能力：

✅ 自动检测文件编码（UTF-8、GBK 等）
✅ 自动检测分隔符（逗号、分号、Tab）
✅ 多种缺失值处理策略（删除、均值填充、前向填充）
✅ 自动类型标准化
✅ 数据质量验证（空值检查、数值列检查）
✅ 清洗报告生成（Markdown + JSON）
✅ 103 个测试用例全部通过

