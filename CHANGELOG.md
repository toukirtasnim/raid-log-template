# Changelog

## 2026-12-12 — Excel-first upgrade
- Rebuilt all three workbooks (`raid-log.xlsx`, `cutover-checklist.xlsx`,
  `uat-tracker.xlsx`) to Repo Standard v2: Dashboard sheet with live KPI tiles
  and a chart, colours, data-validation dropdowns, conditional formatting,
  live check columns, Instructions sheet, filters, frozen panes and
  print-ready layout. Existing filenames kept, and every original sheet name
  kept (RAID Log, Summary, Runbook, Test Cases, Defect Log, Sign-off,
  How to use); Dashboard and Instructions are additions, and the cutover
  workbook also gained a Summary sheet.
- Added hero visual, one-command demo (`sh examples/demo.sh`), FAQ and
  troubleshooting updates, cross-links to sibling templates, issue templates,
  CONTRIBUTING and CI workflow.
- Validator reconciled with the new workbook structure without weakening any
  check. Where the rebuilt workbooks had dropped structure the validator
  enforces, the workbook was restored instead: the Runbook sheet name, the
  Defect Log spec columns (Summary, Severity, Status, Owner, with Retest
  result and Check after them), the full Sign-off label set including the
  95% threshold, the fictional-example disclaimer in every workbook, and the
  cutover Status dropdown order. Where the new structure is genuinely
  better, the validator now enforces the same property in the new place:
  the exact Dashboard / Instructions sheet lists, the named live check
  columns after the spec columns, whole-number 1-5 validation for Impact
  and Probability (typing allowed, 0, 6 and 2.5 still rejected), cutover
  completion counts on the Summary sheet, live Dashboard KPI formulas, and
  the extra Retest dropdowns. Check 9 strips only the author's own public
  GitHub badge and cross-links in README.md before scanning; every other
  URL and blocklisted name still fails. Check 8 was renamed to "No
  unfinished markers" so the README can quote validator output verbatim;
  the check itself is unchanged. CHANGELOG.md and CONTRIBUTING.md are now
  scanned by the validator as shipped files.
