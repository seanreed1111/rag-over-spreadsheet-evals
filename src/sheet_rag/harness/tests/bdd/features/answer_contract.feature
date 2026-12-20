Feature: Answer contract
  Status, reason, value and citations come from code, never from the model. Each example runs
  one exposure case through the run loop with a scripted model and checks the final answer.
  XLSX examples join in lesson 6, once XLSX sources can be loaded.

  Scenario Outline: Exposure cases over the CSV sources
    Given the "<format>" sources are loaded
    And the model is scripted for case "<case>"
    When user "<user>" asks the question for case "<case>"
    Then the status is "<status>"
    And the reason is "<reason>"
    And the value is "<value>"
    And every citation verifies against the source file
    And the citations point to "<locations>"

    Examples:
      | format | case | user          | status     | reason               | value   | locations                           |
      | csv    | KA-1 | sean          | answered   |                      | 1750000 | exposures:EXP-002;exposures:EXP-003 |
      | csv    | KA-2 | sean          | absent     |                      |         | snapshots:SNAP-2026-12-31           |
      | csv    | KA-3 | sean          | unanswered | no_snapshot          |         |                                     |
      | csv    | KA-4 | sean          | unanswered | access_denied        |         |                                     |
      | csv    | X-1  | rates_analyst | answered   |                      | 800000  | exposures:EXP-004                   |
      | csv    | X-2  | sean          | answered   |                      | 1200000 | exposures:EXP-001                   |
      | csv    | X-3  | sean          | unanswered | unknown_counterparty |         |                                     |
