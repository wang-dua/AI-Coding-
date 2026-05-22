# Design: CSV 数据清洗工具

## 架构概述

系统采用模块化管道架构。

处理流程为：

Reader → Cleaner → Validator → Reporter

每个模块负责 CSV 清洗工作流中的单个阶段。

---

## 模块设计

### 模块 1：Reader

职责：

- 检测文件编码
- 检测分隔符
- 安全加载 CSV 文件

接口：

- detect_encoding(file_path)
- detect_delimiter(file_path)
- load_csv(file_path)

---

### 模块 2：Cleaner

职责：

- 处理缺失值
- 执行基本类型转换
- 清洗无效数据

接口：

- clean_missing_values(df)
- normalize_types(df)

---

### 模块 3：Validator

职责：

- 验证空值
- 验证数值列
- 生成验证结果

接口：

- validate_dataframe(df)

---

### 模块 4：Reporter

职责：

- 收集清洗统计信息
- 生成清洗报告
- 导出报告

接口：

- generate_report(df_before, df_after)

---

### 模块 5：Main Pipeline

职责：

- 组织执行流程
- 协调各模块
- 管理配置

接口：

- run_pipeline(input_path)

---

## 数据流

1. 用户提供输入 CSV 文件
2. Reader 将 CSV 加载为 DataFrame
3. Cleaner 处理缺失值
4. Validator 检查清洗后的数据
5. Reporter 生成汇总报告
6. 导出清洗后的 CSV 文件

---

## Project Structure
项目目录
│
├── 已有其他目录
│
├── src/
│   ├── main.py
│   ├── reader.py
│   ├── cleaner.py
│   ├── validator.py
│   └── reporter.py
├──config.py
│
├── tests/
│
├── input/
├── output/
│
├── requirements.txt
└── README.md