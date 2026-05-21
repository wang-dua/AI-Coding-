# Reporter Specification

## Requirement: Cleaning Report Generation

The system SHALL generate a cleaning report.

### Scenario: Generate Markdown Report

- GIVEN a completed cleaning task
- WHEN report generation is executed
- THEN a Markdown report SHALL be exported

### Scenario: Generate Statistics

- GIVEN a cleaned DataFrame
- WHEN report generation is executed
- THEN row count and missing value statistics SHALL be included

### Scenario: Empty Cleaning Result

- GIVEN an empty cleaned DataFrame
- WHEN report generation is executed
- THEN the system SHALL still generate a valid report

### Scenario: Invalid Output Path

- GIVEN an invalid report output path
- WHEN report export is executed
- THEN the system SHALL report the export failure safely