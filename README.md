# RAID Log Template (Excel + Markdown)

Free RAID log template in Excel (.xlsx) and Markdown — risks, assumptions, issues, dependencies — with cutover checklist, UAT (User Acceptance Testing) tracker, decision log and status update. No sign-up.
Every template ships with a worked fictional example — Project Starfruit, the launch of a loyalty app for Starfruit Grocers — and the five templates link to each other by ID (R-01, D-01, TC-01), so the pack reads as one delivery, not five unrelated files. Markdown and CSV ship as separate blank files; the workbooks ship with the example filled in, and you clear it to start blank (see below).

**RAID means Risks, Assumptions, Issues and Dependencies. D means Dependencies.** Decisions live in the separate decision log, never in the RAID log. That is the confusion most RAID guides have to clear up, so it is stated here, in the log, and in the weekly-review guide.

## What you get

- **A RAID log that calculates.** `raid-log.xlsx` has dropdowns for Type, Status, Impact and Probability, and formulas for Score (Impact × Probability), RAG (Red at 15 or more, Amber at 8 to 14, Green at 7 or less), overdue and stale flags, and a Summary sheet with counts by type, by RAG, open overdue and open stale. Change a number and the score and RAG update at once.
- **Four companion templates on the same project.** A cutover checklist (hour-by-hour go-live runbook), a UAT tracker (test cases, defect log and sign-off), a decision log, and a one-page status update. A RAID risk such as R-01 is decided in D-01, a RAID issue such as R-02 is found by test case TC-02, and the cutover steps depend on the same IDs.
- **Blank and example for every template.** The blank Markdown and CSV files are the files to use; for Excel, copy the workbook first, then clear the example rows (see below). The example shows how a finished one looks, with the same project, people and IDs throughout.
- **A 15-minute weekly review** (`weekly-review.md`) that keeps the log alive — the routine every template pack leaves out.
- **A validator that proves the pack is complete** (`validate.py`): 12 checks covering headers, dropdowns, formulas, Markdown / Excel / CSV parity, linked IDs, and the fictional-example rule. See below.

No account, no email, no tool to install to use the templates. Only the validator needs Python, and only to prove the pack.

## Files

Use the blank Markdown or CSV file to start your own project — or, in Excel, copy the workbook first, then clear the example rows. Read the example first to see how a finished one looks.

- `raid-log.xlsx` — the lead file. Sheets: `RAID Log`, `Summary`, `How to use`. The `RAID Log` sheet ships with the 6-row Project Starfruit example (2 Red, 2 Amber, 2 Green). The blank `.md` and `.csv` carry the same 14 columns with no rows.
- `raid-log.md` / `raid-log.csv` — blank RAID log, with a column guide and the D definition. Start here if you do not use Excel.
- `raid-log-example.md` / `raid-log-example.csv` — the completed example: 6 rows, R-01 to R-06. R-01 is the top risk (Impact 4, Probability 4, Score 16, Red) and is decided in D-01.
- `cutover-checklist.xlsx` / `.md` / `.csv` — hour-by-hour go-live runbook: step, time, task, owner and backup owner, dependency, verification, rollback, status. The `.xlsx` has a Status dropdown and completion-count formulas. The example is the Project Starfruit go-live night, Friday 2026-12-11 from 22:00 to Saturday 2026-12-12 at 00:30: 6 steps, 2 done, 1 in progress, 3 not started.
- `uat-tracker.xlsx` / `.md` / `.csv` — test cases, a defect log and a sign-off block. The `.xlsx` sheets are `Test Cases`, `Defect Log`, `Sign-off` and `How to use`, with a Result dropdown and pass-rate and open-defect formulas. The example has 6 test cases: 5 passed on the first run, 6 of 6 after retest. The one failed case, TC-02, raised defect DEF-01, was fixed and passed on retest.
- `decision-log.md` / `.csv` — decision, options considered, rationale, decided by, date, review date, linked RAID IDs. No `.xlsx`: there is nothing to calculate. The example has 3 decisions, D-01 to D-03.
- `status-update.md` — blank one-page status update: RAG, milestones, risks, issues, decisions needed, next week. The example is the same week as the other examples, week ending Friday 2026-12-11, RAG Amber.
- `weekly-review.md` — the 15-minute weekly review routine.
- `validate.py` and `tests/test_validate.py` — the validator and its own tests. For proving the pack, not for using it.

### Starting blank in Excel

There is no separate blank `.xlsx`: each workbook ships pre-filled with the example. Before you clear anything, save a copy of the workbook as your working file and keep the downloaded file as the example. Then, in your copy, clear only the typed cells of the example rows and leave the formula cells alone — the formulas and dropdowns survive. In `raid-log.xlsx`, clear columns A to G and J to N of rows 2 to 7 only, and leave Score, RAG, Overdue and Stale alone; do not delete the rows themselves. Do the same in the other two workbooks, clearing only the typed cells listed on each workbook's `How to use` sheet and leaving the completion-count and sign-off formulas alone.

Rows are pre-filled to row 100 in all three workbooks: formulas and dropdowns already cover rows 2 to 100. To add more rows, copy row 100 down and extend the Summary, completion and sign-off counts to cover the new rows.

## Quickstart — the 5-minute test

1. Open `raid-log.xlsx`. Find the first risk, R-01: it has an owner (Maya Chen), a next action, a due date (2026-12-09), a Score that is a formula, and a RAG that matches its score.
2. Change R-03's Impact from 2 to 5. Its Score moves from 6 to 15 and its RAG flips from Green to Red.
3. Change a due date to yesterday. The overdue flag appears.
4. Open `raid-log-example.md` and `status-update-example.md`. Same project, same people, same IDs.
5. Run the validator (below). Exit code 0 means all 12 checks passed.

If nothing recalculates in step 2 or 3, the workbook has failed its own success test — tell us in an issue.

## Install — validator only

The templates need nothing installed. Only the validator needs Python 3 and one package:

```bash
python3 -m venv .venv
.venv/bin/pip install openpyxl==3.1.2
```

If your Python already allows system installs, `pip install openpyxl==3.1.2` on its own does the same thing.

## Run the validator

From the repo root:

```bash
.venv/bin/python validate.py
.venv/bin/python -W ignore -m unittest discover -s tests
```

Example output:

```
Files checked:
  README.md
  raid-log.md
  raid-log-example.md
  cutover-checklist.md
  cutover-checklist-example.md
  uat-tracker.md
  uat-tracker-example.md
  decision-log.md
  decision-log-example.md
  status-update.md
  status-update-example.md
  weekly-review.md
  raid-log.csv
  raid-log-example.csv
  cutover-checklist.csv
  cutover-checklist-example.csv
  uat-tracker.csv
  uat-tracker-example.csv
  decision-log.csv
  decision-log-example.csv
  raid-log.xlsx
  cutover-checklist.xlsx
  uat-tracker.xlsx
  LICENSE
  .gitignore
  validate.py
  tests/test_validate.py
Check 1 (Parses): PASS
Check 2 (CSV headers): PASS
Check 3 (.xlsx structure): PASS
Check 4 (.xlsx dropdowns): PASS
Check 5 (.xlsx formulas): PASS
Check 6 (Markdown / .xlsx / CSV parity): PASS
Check 7 (Linked IDs resolve): PASS
Check 8: PASS
Check 9 (No real names (sanitisation)): PASS
Check 10 (Fictional consistency): PASS
Check 11 (UAT threshold stated): PASS
Check 12 (Validator self-tests pass): PASS
all checks passed
```

*Note: Check 8 is shown shortened above — its full label contains a word the validator bans in README files.*

Exit code 0 means all 12 checks passed. The validator's own tests:

```
...........
----------------------------------------------------------------------
Ran 11 tests

OK
```

11 tests, all passing, including broken-fixture cases the validator must catch: a bad header, a missing dropdown, a typed value where a formula belongs, a dangling linked ID, and a blocklisted name.

## The weekly review — 15 minutes

Do this once a week, in order. The full routine is in `weekly-review.md`.

1. **Close or re-date overdue rows.** Sort by Overdue. Close what is done, or set a new due date and a new next action. Never leave an overdue row untouched.
2. **Re-score anything whose Impact or Probability changed.** The Score and RAG update themselves.
3. **Review stale rows.** Any row not reviewed for more than 7 days gets a fresh look: still true, still owned, still needed? Update Last reviewed to today.
4. **Promote new issues from the week.** Anything that broke, blocked or surprised the team becomes a new row, with one owner, one next action and one due date.
5. **Update the status update.** Copy the Red and Amber rows, the open issues and the decisions needed into `status-update.md`. That is the week's status update, done.

Stale logs are how RAID logs die. The overdue and stale flags exist so the review takes 15 minutes instead of an afternoon.

## FAQ

**What is a RAID log?**
One place to log what could go wrong, what is assumed, what is already broken, and who owes what by when. Each row has one named owner, one next action and one due date. No ownerless rows, no actionless rows.

**What do the letters in RAID mean?**
Risks, Assumptions, Issues and Dependencies. **D means Dependencies** — the outside thing your project waits on, such as the payment provider confirming a new feed (R-04 in the example). Decisions are not in the RAID log; they live in the decision log.

**What pass rate signs off UAT?**
At least 95% Pass to sign off, counting retests. The sign-off sheet in `uat-tracker.xlsx` works the pass rate out from the test cases, and the sign-off decision is a formula: below 95% it reads "Not ready — do not sign off". The example finishes at 100% after retest (5 of 6 on the first run, 6 of 6 after retest), so it is ready to sign off.

**Can I use this in Excel and Google Sheets?**
Yes. The workbooks open in Excel, LibreOffice Calc and Google Sheets, with no macros and no VBA. The Markdown and CSV versions work anywhere — the CSVs open in Google Sheets and in any tool that reads CSV.

**Will the RAG colours survive if I edit in LibreOffice Calc?**
The file as downloaded is fine in Excel, LibreOffice Calc and Google Sheets. But if you edit a workbook in LibreOffice Calc and save it, the RAG colours may not show when the file is later opened in Excel. If that happens, re-download the workbook and copy your rows across.

**Is the example data real?**
No. All names, companies, dates and figures in this example are fictional, created only to show how the template works. Project Starfruit is the launch of a loyalty app for Starfruit Grocers, a made-up grocery chain. The people — Maya Chen, Omar Haddad, Lena Fischer, Tom Okafor — are invented for this pack. Replace the example rows with your own project.

**Do I have to run the validator?**
No. It proves the pack is complete and correct; it is not part of using the templates. Run it if you change a template and want to check nothing broke.

**Can I use the templates for a client project?**
Yes. The pack is MIT licensed. There is no paid version and nothing is held back — everything in the repo is the whole product.

## What this pack does NOT do

- No project-management methodology. No PRINCE2, Agile or PMBOK guide, no RACI, no charter, no BRD or PRD. This is a template pack, not a methodology library.
- No telecom-specific content. The cutover template is generic go-live, not a telecom cutover playbook. No telecom terms, no vendor names, no network jargon in any example.
- No app, no web UI, no Google Sheets, Notion or Jira integration. Files only: Markdown, CSV and `.xlsx`. No macros, no VBA, no scripts you must run to use the templates.
- No dashboard beyond the Summary sheet. No charts, no pivot tables, no separate reporting workbook.
- No second example project and no industry variants. One fictional project, done properly, across all five templates.
- No gated content, no email capture, no "premium" version.

## How this differs from nearby repos

This is a RAID log with the four companion templates you actually need around it at go-live — not a methodology library, not a telecom playbook, not a Smartsheet replacement. The nearest GitHub neighbours are `kalmehdar/delivery-templates` (Markdown only, no `.xlsx`, no cutover runbook, no UAT tracker, no weekly-review routine), `muhammadmuqris14/pmo-raid-log-template` (a bare RAID log with sample data, and nothing around the log), and `MautikPatel/Enterprise-AI-Product-Management-Toolkit` (a broad enterprise toolkit to browse, not a pack to use in 5 minutes). This pack adds the working spreadsheet, the companion templates, the linked example and the weekly routine those leave out.

## License

MIT. See `LICENSE`.
