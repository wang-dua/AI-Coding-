# Reader Specification

## Requirement: Encoding Detection

The system SHALL automatically detect CSV file encoding.

### Scenario: UTF-8 File

- GIVEN a UTF-8 encoded CSV file
- WHEN the system loads the file
- THEN the encoding SHALL be detected as UTF-8

### Scenario: GBK File

- GIVEN a GBK encoded CSV file
- WHEN the system loads the file
- THEN the encoding SHALL be detected as GBK

---

## Requirement: Delimiter Detection

The system SHALL automatically detect common delimiters.

### Scenario: Comma Delimiter

- GIVEN a CSV file separated by commas
- WHEN the file is analyzed
- THEN the delimiter SHALL be detected as ","

### Scenario: Tab Delimiter

- GIVEN a tab-separated CSV file
- WHEN the file is analyzed
- THEN the delimiter SHALL be detected as "\t"

---

## Requirement: Exception Handling

The system SHALL safely handle invalid input files.

### Scenario: File Not Found

- GIVEN a non-existing file path
- WHEN the system attempts to load the file
- THEN an exception message SHALL be returned

### Scenario: Empty File

- GIVEN an empty CSV file
- WHEN the system loads the file
- THEN the system SHALL report the file as invalid