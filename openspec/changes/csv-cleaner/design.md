# Design: CSV Data Cleaning Tool

## Architecture Overview

The system adopts a modular pipeline architecture.

The processing flow is:

Reader → Cleaner → Validator → Reporter

Each module is responsible for a single stage of the CSV cleaning workflow.

---

## Module Design

### Module 1: Reader

Responsibilities:

- detect file encoding
- detect delimiter
- safely load CSV files

Interfaces:

- detect_encoding(file_path)
- detect_delimiter(file_path)
- load_csv(file_path)

---

### Module 2: Cleaner

Responsibilities:

- process missing values
- perform basic type conversion
- clean invalid data

Interfaces:

- clean_missing_values(df)
- normalize_types(df)

---

### Module 3: Validator

Responsibilities:

- validate empty values
- validate numeric columns
- generate validation results

Interfaces:

- validate_dataframe(df)

---

### Module 4: Reporter

Responsibilities:

- collect cleaning statistics
- generate cleaning reports
- export reports

Interfaces:

- generate_report(df_before, df_after)

---

### Module 5: Main Pipeline

Responsibilities:

- organize execution flow
- coordinate modules
- manage configurations

Interfaces:

- run_pipeline(input_path)

---

## Data Flow

1. User provides input CSV file
2. Reader loads CSV into DataFrame
3. Cleaner processes missing values
4. Validator checks cleaned data
5. Reporter generates summary report
6. Cleaned CSV is exported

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