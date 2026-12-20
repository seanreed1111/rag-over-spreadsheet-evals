Feature: XLSX traps
  Each trap workbook (architecture §15.4) is built from data/ into a temporary folder and loaded
  through a manifest of its own. It either reaches parity with the CSV tables, with every loaded
  cell range found again by openpyxl, or fails ingestion with an error that says what is wrong.
  Lesson 7 adds one trap at a time.

  Scenario: Amounts as real numbers and dates as real dates
    Given the trap manifest "typed_cells"
    When the trap manifest is ingested
    Then its tables are at parity with the CSV tables
    And every loaded cell range verifies against the workbook

  Scenario: A manifest naming a sheet the workbook does not have
    Given the trap manifest "typed_cells, missing sheet"
    When the trap manifest is ingested
    Then ingestion fails naming "typed_cells.xlsx!nope: the workbook has no table on sheet 'nope'"
