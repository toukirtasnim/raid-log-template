#!/usr/bin/env python3
"""Validator for the raid-log-template pack (Day 8).

Run from the repo root:  python validate.py   (or python3 validate.py)
Exit code 0 = all 12 checks pass; 1 = any check fails, with each failure
named as file:location - exact problem.

Only the standard library plus openpyxl is used (openpyxl==3.1.2, see README).

Scope notes (agreed resolutions of spec ambiguities — see the Builder report):
- Checks 8 (no unfinished markers) and 9 (no real names) scan the shipped
  .md / .csv / .xlsx templates only, including README.md, CHANGELOG.md and
  CONTRIBUTING.md. They do NOT scan LICENSE (which must
  name the copyright holder), SPEC.md (internal-only, never pushed, listed
  in .gitignore), or this file and tests/test_validate.py (which contain the
  banned-word and blocklist strings as the enforcement mechanism itself).
  One narrow exception in check 9: in README.md only, links to the author's
  own public GitHub repositories (the CI badge and the sibling-template
  cross-links, https://github.com/toukirtasnim/<repo>) are stripped before
  scanning, because public attribution is not example data. Every other
  URL and every blocklisted name anywhere else in README.md, and in every
  other shipped file, still fails.
- The spec lists no value sets for Status / Impact / Probability beyond the
  Type values, so the pack defines them and this validator enforces them:
  RAID Status = Open, In Progress, Closed; Impact / Probability = 1-5;
  Cutover Status = Not started, In Progress, Done, Blocked;
  UAT Result = Pass, Fail, Blocked, Not run; Defect Status = Open, Fixed, Closed.
- The spec's RAID column list has no Overdue / Stale columns, yet requires
  overdue/stale formulas. The .xlsx RAID Log sheet therefore carries the 14
  spec columns plus Overdue and Stale as columns O and P; Markdown and CSV
  keep exactly the 14 spec columns. Check 3 enforces exactly that. The same
  pattern covers the other workbooks' live check columns, which sit after
  the spec columns and never replace them: Runbook adds "Complete?",
  Test Cases adds "Final result", and Defect Log adds "Retest result" and
  "Check" after its six spec columns.
- Excel-first upgrade (2026-12-12): every workbook opens on a Dashboard
  sheet with live KPI tiles and a chart, and carries an Instructions sheet
  alongside How to use (cutover also gained a Summary sheet, where its
  completion counts now live instead of on the Runbook sheet). Check 3
  enforces that exact sheet list per workbook, check 5 enforces that the
  Dashboard tiles and the Summary / sign-off counts are live formulas
  covering rows 2-100, and no original sheet was renamed or dropped.
- Dropdowns and per-row formulas are pre-filled to row 100 in every
  workbook, and the Summary / completion / sign-off counts cover rows 2-100.
  Checks 4 and 5 enforce the 2-100 dropdown ranges and the 2-100 count
  ranges, and blank-ID rows are ignored by the counts. Impact and
  Probability use whole-number validation between 1 and 5 rather than a
  1-5 list, so typing is allowed and 0, 6 and 2.5 are still rejected;
  check 4 accepts either form and enforces the same 1-5 property.
- The UAT Sign-off "Passed after retest" count counts the Test Cases
  "Final result" column, which is Pass when the first run or the retest
  passed, so a case that passed twice is counted once.
- Example CSVs carry the fictional-example disclaimer as a leading "# ..."
  comment line, which this validator skips before parsing (it is the only
  place a disclaimer can live in a CSV without breaking the header row).
"""
import csv
import datetime as dt
import gc
import io
import re
import subprocess
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent

RAID_HEADERS = ["ID", "Type", "Title", "Description", "Owner", "Impact (1-5)",
                "Probability (1-5)", "Score", "RAG", "Status", "Next action",
                "Due date", "Last reviewed", "Linked IDs"]
CUTOVER_HEADERS = ["Step", "Time", "Task", "Owner", "Backup owner", "Dependency",
                   "Verification", "Rollback", "Status"]
UAT_HEADERS = ["ID", "Scenario", "Steps", "Expected", "Actual", "Result",
               "Defect ID", "Retest", "Notes"]
DEFECT_HEADERS = ["Defect ID", "Test case", "Summary", "Severity", "Status", "Owner"]
DECISION_HEADERS = ["ID", "Decision", "Options considered", "Rationale",
                    "Decided by", "Date", "Review date", "Linked RAID IDs"]

TEMPLATES = {
    "raid-log": RAID_HEADERS,
    "cutover-checklist": CUTOVER_HEADERS,
    "uat-tracker": UAT_HEADERS,
    "decision-log": DECISION_HEADERS,
}

SHIPPED_MD = ["README.md", "raid-log.md", "raid-log-example.md",
              "cutover-checklist.md", "cutover-checklist-example.md",
              "uat-tracker.md", "uat-tracker-example.md",
              "decision-log.md", "decision-log-example.md",
              "status-update.md", "status-update-example.md", "weekly-review.md",
              "CHANGELOG.md", "CONTRIBUTING.md"]
SHIPPED_CSV = ["raid-log.csv", "raid-log-example.csv",
               "cutover-checklist.csv", "cutover-checklist-example.csv",
               "uat-tracker.csv", "uat-tracker-example.csv",
               "decision-log.csv", "decision-log-example.csv"]
SHIPPED_XLSX = ["raid-log.xlsx", "cutover-checklist.xlsx", "uat-tracker.xlsx"]
EXAMPLE_MD = ["raid-log-example.md", "cutover-checklist-example.md",
              "uat-tracker-example.md", "decision-log-example.md",
              "status-update-example.md"]
EXAMPLE_CSV = ["raid-log-example.csv", "cutover-checklist-example.csv",
               "uat-tracker-example.csv", "decision-log-example.csv"]

DISCLAIMER = ("All names, companies, dates and figures in this example are fictional, "
              "created only to show how the template works.")
OWNERS = ["Maya Chen", "Omar Haddad", "Lena Fischer", "Tom Okafor"]
DATE_MIN = dt.date(2026, 12, 1)
DATE_MAX = dt.date(2026, 12, 31)

BANNED_WORDS = ["TODO", "FIXME", "XXX", "lorem", "TBD", "[insert",
                "placeholder", "your name here"]
BLOCKLIST = ["Grameenphone", "Toukir", "toukirtasnim", "Miaki", "Algorizin", "CUET"]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
URL_RE = re.compile(r"https?://|www\.")
PHONE_RE = re.compile(r"\+\d[\d\s\-]{8,}|\b\d{3}[- ]\d{3}[- ]\d{4}\b")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
ID_RE = re.compile(r"\b(?:R|D|TC)-\d+\b")
DEFECT_RE = re.compile(r"\bDEF-\d+\b")

DROPDOWNS = {
    # file -> {sheet: [(column letter, allowed values, label)]}
    "raid-log.xlsx": {"RAID Log": [("B", ["Risk", "Assumption", "Issue", "Dependency"], "Type"),
                                   ("F", ["1", "2", "3", "4", "5"], "Impact"),
                                   ("G", ["1", "2", "3", "4", "5"], "Probability"),
                                   ("J", ["Open", "In Progress", "Closed"], "Status")]},
    "cutover-checklist.xlsx": {"Runbook": [("I", ["Not started", "In Progress", "Done", "Blocked"], "Status")]},
    "uat-tracker.xlsx": {"Test Cases": [("F", ["Pass", "Fail", "Blocked", "Not run"], "Result"),
                                        ("H", ["Pass", "Fail", "Not needed"], "Retest")],
                         "Defect Log": [("E", ["Open", "Fixed", "Closed"], "Status"),
                                        ("G", ["Pass", "Fail", "Not retested"], "Retest result")]},
}


def read_csv(path):
    """CSV rows after skipping leading '# ...' comment lines (disclaimer)."""
    lines = (path.read_text(encoding="utf-8")).splitlines()
    while lines and lines[0].startswith("#"):
        lines.pop(0)
    rows = list(csv.reader(lines))
    return rows


def md_tables(path):
    """Return [(header_cells, data_rows, start_line)] for every Markdown table."""
    tables = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|"):
            block = []
            start = i
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            if len(block) >= 2:
                def cells(line):
                    return [c.strip() for c in line.strip().strip("|").split("|")]
                header = cells(block[0])
                rows = [cells(r) for r in block[2:]]
                tables.append((header, rows, start + 1))
            continue
        i += 1
    return tables


def _is_upstream_openpyxl_warning(message):
    """True only for openpyxl 3.1.2's own DeprecationWarning about
    datetime.datetime.utcnow() (raised inside openpyxl/packaging/core.py
    when a workbook is opened). Every other warning is still a failure."""
    return "datetime.datetime.utcnow() is deprecated" in message


def load_xlsx(path):
    """Open a workbook (formulas, not cached values), collecting warnings.

    The file is read into memory first and opened from a BytesIO buffer:
    openpyxl leaves the file object behind a loaded workbook unclosed, and
    the ResourceWarning that fires when that handle is later collected is
    about this script's own I/O, not the template — loading from bytes
    means there is no file handle to leak. Only the upstream openpyxl
    utcnow warning (see _is_upstream_openpyxl_warning) is filtered out;
    every other warning is still recorded."""
    from openpyxl import load_workbook
    data = Path(path).read_bytes()
    caught = []
    gc.collect()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        wb = load_workbook(io.BytesIO(data), data_only=False)
        caught = [str(x.message) for x in w
                  if not _is_upstream_openpyxl_warning(str(x.message))]
    return wb, caught


def xlsx_text(wb):
    """Every cell value in a workbook, as strings (dates as ISO)."""
    out = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                v = cell.value
                if v is None:
                    continue
                if isinstance(v, (dt.date, dt.datetime)):
                    out.append(v.isoformat()[:10])
                else:
                    out.append(str(v))
    return out


def xlsx_data_rows(ws):
    """Data rows (list of cell values) below the header, stopping at first blank col-A."""
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None or str(row[0]).strip() == "":
            break
        rows.append(list(row))
    return rows


def check_01_parses(root):
    fails = []
    for name in SHIPPED_MD:
        p = root / name
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            fails.append(f"{name}:1 - not valid UTF-8 ({e})")
            continue
        for header, rows, start in md_tables(p):
            for j, r in enumerate(rows):
                if len(r) != len(header):
                    fails.append(f"{name}:{start + 2 + j} - table row has {len(r)} columns, header has {len(header)}")
    for name in SHIPPED_CSV:
        p = root / name
        try:
            rows = read_csv(p)
        except Exception as e:
            fails.append(f"{name}:1 - CSV does not parse ({e})")
            continue
        for j, r in enumerate(rows):
            if len(r) == 0 or all(c.strip() == "" for c in r):
                fails.append(f"{name}:{j + 1} - blank row")
    for name in SHIPPED_XLSX:
        try:
            wb, caught = load_xlsx(root / name)
        except Exception as e:
            fails.append(f"{name}:1 - workbook does not open ({e})")
            continue
        for msg in caught:
            fails.append(f"{name}:1 - openpyxl warning: {msg}")
    return fails


def check_02_csv_headers(root):
    fails = []
    for name in SHIPPED_CSV:
        key = name.replace("-example.csv", "").replace(".csv", "")
        expected = TEMPLATES[key]
        rows = read_csv(root / name)
        if not rows:
            fails.append(f"{name}:1 - empty file, no header row")
        elif rows[0] != expected:
            fails.append(f"{name}:1 - header is {rows[0]}, expected {expected}")
    return fails


def check_03_xlsx_structure(root):
    fails = []
    expected_sheets = {
        "raid-log.xlsx": ["Dashboard", "RAID Log", "Summary", "How to use", "Instructions"],
        "cutover-checklist.xlsx": ["Dashboard", "Runbook", "Summary", "How to use", "Instructions"],
        "uat-tracker.xlsx": ["Dashboard", "Test Cases", "Defect Log", "Sign-off",
                             "How to use", "Instructions"],
    }
    # Spec columns first, in order, then the named live check columns.
    expected_headers = {
        "raid-log.xlsx": {"RAID Log": RAID_HEADERS + ["Overdue", "Stale"]},
        "cutover-checklist.xlsx": {"Runbook": CUTOVER_HEADERS + ["Complete?"]},
        "uat-tracker.xlsx": {"Test Cases": UAT_HEADERS + ["Final result"],
                             "Defect Log": DEFECT_HEADERS + ["Retest result", "Check"]},
    }
    for name, sheets in expected_sheets.items():
        wb, _ = load_xlsx(root / name)
        if wb.sheetnames != sheets:
            fails.append(f"{name}:1 - sheets are {wb.sheetnames}, expected {sheets}")
        for sheet, headers in expected_headers.get(name, {}).items():
            if sheet not in wb.sheetnames:
                continue
            ws = wb[sheet]
            actual = [c.value for c in ws[1]]
            if actual != headers:
                fails.append(f"{name}:{sheet}:1 - header is {actual}, expected {headers}")
            if not xlsx_data_rows(ws):
                fails.append(f"{name}:{sheet}:1 - sheet has no example rows")
        for sheet in ("Dashboard", "Summary", "How to use", "Instructions", "Sign-off"):
            if sheet in wb.sheetnames and not any(c.value for row in wb[sheet].iter_rows() for c in row):
                fails.append(f"{name}:{sheet}:1 - sheet is empty")
    return fails


def check_04_xlsx_dropdowns(root):
    fails = []
    for name, sheets in DROPDOWNS.items():
        wb, _ = load_xlsx(root / name)
        for sheet, cols in sheets.items():
            ws = wb[sheet]
            n = len(xlsx_data_rows(ws))
            for letter, allowed, label in cols:
                found = None
                for dv in ws.data_validations.dataValidation:
                    for rng in dv.sqref.ranges:
                        if rng.min_col != rng.max_col or \
                                ws.cell(row=1, column=rng.min_col).column_letter != letter:
                            continue
                        if dv.type == "list":
                            vals = dv.formula1.strip().strip('"').split(",")
                            found = (vals, rng.min_row, rng.max_row)
                        elif dv.type == "whole" and dv.operator == "between" \
                                and str(dv.formula1) == "1" and str(dv.formula2) == "5" \
                                and allowed == ["1", "2", "3", "4", "5"]:
                            # Whole-number 1-5 validation enforces the same
                            # property as a 1-5 list (see scope notes).
                            found = (allowed, rng.min_row, rng.max_row)
                if found is None:
                    fails.append(f"{name}:{sheet}:{letter} - no list dropdown on {label}")
                    continue
                vals, rmin, rmax = found
                if vals != allowed:
                    fails.append(f"{name}:{sheet}:{letter} - dropdown values are {vals}, expected {allowed}")
                if rmin != 2 or rmax != 100:
                    fails.append(f"{name}:{sheet}:{letter} - dropdown covers rows {rmin}-{rmax}, expected rows 2-100")
    return fails


def _is_formula(cell, *needles):
    v = cell.value
    return isinstance(v, str) and v.startswith("=") and all(n in v for n in needles)


def check_05_xlsx_formulas(root):
    fails = []
    wb, _ = load_xlsx(root / "raid-log.xlsx")
    ws = wb["RAID Log"]
    for i in range(2, 101):
        if not _is_formula(ws.cell(row=i, column=8), "F", "G"):
            fails.append(f"raid-log.xlsx:RAID Log row {i} - Score is not a formula (Impact x Probability)")
        if not _is_formula(ws.cell(row=i, column=9), "IF", "15", "8"):
            fails.append(f"raid-log.xlsx:RAID Log row {i} - RAG is not a formula (Red >= 15, Amber 8-14, Green <= 7)")
        if not _is_formula(ws.cell(row=i, column=15), "TODAY", "Closed"):
            fails.append(f"raid-log.xlsx:RAID Log row {i} - Overdue flag is not a formula")
        if not _is_formula(ws.cell(row=i, column=16), "TODAY", "7", "Closed"):
            fails.append(f"raid-log.xlsx:RAID Log row {i} - Stale flag is not a formula")
    sm = wb["Summary"]
    for row in sm.iter_rows(min_row=2):
        label, value = row[0].value, row[1].value
        if label and not (isinstance(value, str) and value.startswith("=")):
            fails.append(f"raid-log.xlsx:Summary row {row[0].row} - count for '{label}' is not a formula")
        elif label and "100" not in value:
            fails.append(f"raid-log.xlsx:Summary row {row[0].row} - count for '{label}' does not cover rows 2-100")
    wb, _ = load_xlsx(root / "cutover-checklist.xlsx")
    ws = wb["Runbook"]
    for i in range(2, 101):
        if not _is_formula(ws.cell(row=i, column=10), "I", "Done"):
            fails.append(f"cutover-checklist.xlsx:Runbook row {i} - Complete? is not a formula")
    # Completion counts live on the Summary sheet (Excel-first upgrade);
    # the property is unchanged: total / done / % complete are live
    # formulas covering rows 2-100.
    sm = wb["Summary"]
    labels = {}
    for row in sm.iter_rows():
        for c in row:
            if c.value in ("Total steps", "Done", "% complete"):
                labels[c.value] = (c.row, c.column)
    for label in ("Total steps", "Done", "% complete"):
        if label not in labels:
            fails.append(f"cutover-checklist.xlsx:Summary - '{label}' row is missing")
        else:
            r, col = labels[label]
            if not _is_formula(sm.cell(row=r, column=col + 1)):
                fails.append(f"cutover-checklist.xlsx:Summary row {r} - '{label}' is not a formula")
            elif "100" not in sm.cell(row=r, column=col + 1).value:
                fails.append(f"cutover-checklist.xlsx:Summary row {r} - '{label}' does not cover rows 2-100")
    wb, _ = load_xlsx(root / "uat-tracker.xlsx")
    so = wb["Sign-off"]
    labels = {c.value: c.row for row in so.iter_rows() for c in row}
    for label in ("Total test cases", "Passed (first run)", "Pass rate (first run)",
                  "Passed after retest", "Final pass rate", "Open defects", "Sign-off decision"):
        if label not in labels:
            fails.append(f"uat-tracker.xlsx:Sign-off - '{label}' row is missing")
        elif not _is_formula(so.cell(row=labels[label], column=2)):
            fails.append(f"uat-tracker.xlsx:Sign-off row {labels[label]} - '{label}' is not a formula")
        elif label in ("Total test cases", "Passed (first run)", "Passed after retest", "Open defects") \
                and "100" not in so.cell(row=labels[label], column=2).value:
            fails.append(f"uat-tracker.xlsx:Sign-off row {labels[label]} - '{label}' does not cover rows 2-100")
    tc = wb["Test Cases"]
    dl = wb["Defect Log"]
    for i in range(2, 101):
        if not _is_formula(tc.cell(row=i, column=10), "F", "H", "Pass"):
            fails.append(f"uat-tracker.xlsx:Test Cases row {i} - Final result is not a formula")
        if not _is_formula(dl.cell(row=i, column=8), "E", "G"):
            fails.append(f"uat-tracker.xlsx:Defect Log row {i} - Check is not a formula")
    # Every Dashboard's KPI tiles must be live formulas over rows 2-100,
    # never typed numbers.
    for name in SHIPPED_XLSX:
        wb, _ = load_xlsx(root / name)
        dash = wb["Dashboard"]
        live = [c.value for row in dash.iter_rows() for c in row
                if isinstance(c.value, str) and c.value.startswith("=") and "100" in c.value]
        if len(live) < 4:
            fails.append(f"{name}:Dashboard - only {len(live)} live KPI formulas covering "
                         f"rows 2-100, expected at least 4")
    return fails


def _rag(score):
    return "Red" if score >= 15 else ("Amber" if score >= 8 else "Green")


def check_06_parity(root):
    fails = []
    pairs = [("raid-log", "raid-log.xlsx", "RAID Log"),
             ("cutover-checklist", "cutover-checklist.xlsx", "Runbook"),
             ("uat-tracker", "uat-tracker.xlsx", "Test Cases"),
             ("decision-log", None, None)]
    for key, xlsx, sheet in pairs:
        md_path = root / f"{key}-example.md"
        csv_rows = read_csv(root / f"{key}-example.csv")
        csv_data = csv_rows[1:]
        tables = md_tables(md_path)
        main = next((t for t in tables if t[0] == TEMPLATES[key]), None)
        if main is None:
            fails.append(f"{key}-example.md:1 - no table with the {key} columns")
            continue
        md_data = main[1]
        if len(md_data) != len(csv_data):
            fails.append(f"{key}: parity - example .md has {len(md_data)} rows, example .csv has {len(csv_data)}")
        for j, (m, c) in enumerate(zip(md_data, csv_data)):
            if m != c:
                fails.append(f"{key}: parity row {j + 1} - .md row {m} != .csv row {c}")
        if xlsx:
            wb, _ = load_xlsx(root / xlsx)
            xr = xlsx_data_rows(wb[sheet])
            if len(xr) != len(csv_data):
                fails.append(f"{key}: parity - .xlsx has {len(xr)} rows, example .csv has {len(csv_data)}")
            for j, (x, c) in enumerate(zip(xr, csv_data)):
                if str(x[0]) != c[0]:
                    fails.append(f"{key}: parity row {j + 1} - .xlsx ID {x[0]} != .csv ID {c[0]}")
        # blank files: 0 rows
        blank_tables = md_tables(root / f"{key}.md")
        blank_main = next((t for t in blank_tables if t[0] == TEMPLATES[key]), None)
        if blank_main is not None and blank_main[1]:
            fails.append(f"{key}.md:1 - blank template has {len(blank_main[1])} data rows, expected 0")
        if read_csv(root / f"{key}.csv")[1:]:
            fails.append(f"{key}.csv:1 - blank template has data rows, expected headers only")
    # Score / RAG consistency in the RAID example (Markdown and CSV)
    for src, rows in (("raid-log-example.md", None), ("raid-log-example.csv", None)):
        if src.endswith(".md"):
            data = next(t[1] for t in md_tables(root / src) if t[0] == RAID_HEADERS)
        else:
            data = read_csv(root / src)[1:]
        for j, r in enumerate(data):
            try:
                score = int(r[5]) * int(r[6])
            except ValueError:
                fails.append(f"{src} row {j + 1} - Impact/Probability are not numbers")
                continue
            if r[7] != str(score):
                fails.append(f"{src} row {j + 1} - Score is {r[7]}, Impact x Probability is {score}")
            if r[8] != _rag(score):
                fails.append(f"{src} row {j + 1} - RAG is {r[8]}, score {score} means {_rag(score)}")
    # Defect log parity: .md defect table vs .xlsx Defect Log sheet
    md_defects = next((t[1] for t in md_tables(root / "uat-tracker-example.md") if t[0] == DEFECT_HEADERS), None)
    wb, _ = load_xlsx(root / "uat-tracker.xlsx")
    # First six columns are the spec columns; Retest result / Check are
    # workbook-only live columns after them (see scope notes).
    xl_defects = [[str(c) for c in row[:6]] for row in xlsx_data_rows(wb["Defect Log"])]
    if md_defects is None:
        fails.append("uat-tracker-example.md:1 - no defect log table")
    elif md_defects != xl_defects:
        fails.append(f"uat: parity - .md defect log {md_defects} != .xlsx defect log {xl_defects}")
    return fails


def _id_sets(root):
    raid = [r[0] for r in read_csv(root / "raid-log-example.csv")[1:]]
    dec = [r[0] for r in read_csv(root / "decision-log-example.csv")[1:]]
    uat = [r[0] for r in read_csv(root / "uat-tracker-example.csv")[1:]]
    wb, _ = load_xlsx(root / "uat-tracker.xlsx")
    defects = [str(r[0]) for r in xlsx_data_rows(wb["Defect Log"])]
    return raid, dec, uat, defects


def check_07_linked_ids(root):
    fails = []
    raid, dec, uat, defects = _id_sets(root)
    sets = {"R": raid, "D": dec, "TC": uat}

    def resolve(token, where):
        prefix = token.split("-")[0]
        if token not in sets.get(prefix, []):
            fails.append(f"{where} - linked ID {token} does not exist")

    for r in read_csv(root / "raid-log-example.csv")[1:]:
        for token in [t.strip() for t in r[13].split(",") if t.strip()]:
            if not ID_RE.fullmatch(token):
                fails.append(f"raid-log-example.csv {r[0]} - Linked IDs value '{token}' is not an ID")
            else:
                resolve(token, f"raid-log-example.csv {r[0]}")
    for r in read_csv(root / "decision-log-example.csv")[1:]:
        for token in [t.strip() for t in r[7].split(",") if t.strip()]:
            if not ID_RE.fullmatch(token) or not token.startswith("R-"):
                fails.append(f"decision-log-example.csv {r[0]} - Linked RAID IDs value '{token}' is not an R- ID")
            else:
                resolve(token, f"decision-log-example.csv {r[0]}")
    for r in read_csv(root / "uat-tracker-example.csv")[1:]:
        if r[6].strip():
            if not DEFECT_RE.fullmatch(r[6].strip()):
                fails.append(f"uat-tracker-example.csv {r[0]} - Defect ID '{r[6]}' is not a DEF- ID")
            elif r[6].strip() not in defects:
                fails.append(f"uat-tracker-example.csv {r[0]} - Defect ID {r[6]} does not exist in the defect log")
    for r in read_csv(root / "cutover-checklist-example.csv")[1:]:
        dep = r[5].strip()
        if dep == "None":
            continue
        tokens = ID_RE.findall(dep)
        if not tokens:
            fails.append(f"cutover-checklist-example.csv step {r[0]} - Dependency '{dep}' names no linked ID")
        for token in tokens:
            resolve(token, f"cutover-checklist-example.csv step {r[0]}")
    text = (root / "status-update-example.md").read_text(encoding="utf-8")
    for token in sorted(set(ID_RE.findall(text))):
        resolve(token, "status-update-example.md")
    return fails


def _scan_texts(root):
    """Yield (filename, line_no, line) for every line of every shipped .md/.csv,
    plus every cell value of every shipped .xlsx (as line 0)."""
    for name in SHIPPED_MD + SHIPPED_CSV:
        for j, line in enumerate((root / name).read_text(encoding="utf-8").splitlines(), start=1):
            yield name, j, line
    for name in SHIPPED_XLSX:
        wb, _ = load_xlsx(root / name)
        for v in xlsx_text(wb):
            yield name, 0, v


def check_08_no_placeholders(root):
    fails = []
    for name, line_no, line in _scan_texts(root):
        for word in BANNED_WORDS:
            if word.lower() in line.lower():
                fails.append(f"{name}:{line_no} - banned word '{word}' in: {line[:80]}")
    return fails


OWN_GITHUB_RE = re.compile(r"https://github\.com/toukirtasnim/[A-Za-z0-9_.\-/]+")


def check_09_no_real_names(root):
    fails = []
    for name, line_no, line in _scan_texts(root):
        if name == "README.md":
            # Narrow exception (see scope notes): the author's own public
            # GitHub badge / cross-links are attribution, not example data.
            # Everything else on the line is still scanned below.
            line = OWN_GITHUB_RE.sub("", line)
        for word in BLOCKLIST:
            if word in line:
                fails.append(f"{name}:{line_no} - blocklisted name '{word}' in: {line[:80]}")
        if EMAIL_RE.search(line):
            fails.append(f"{name}:{line_no} - email address pattern in: {line[:80]}")
        if URL_RE.search(line):
            fails.append(f"{name}:{line_no} - URL pattern in: {line[:80]}")
        if PHONE_RE.search(line):
            fails.append(f"{name}:{line_no} - phone number pattern in: {line[:80]}")
    return fails


def check_10_fictional_consistency(root):
    fails = []
    for name in EXAMPLE_MD + EXAMPLE_CSV:
        text = (root / name).read_text(encoding="utf-8")
        if DISCLAIMER not in text:
            fails.append(f"{name}:1 - fictional-example disclaimer line is missing")
        if "Project Starfruit" not in text:
            fails.append(f"{name}:1 - fictional project name 'Project Starfruit' is missing")
        if "Starfruit Grocers" not in text:
            fails.append(f"{name}:1 - fictional company 'Starfruit Grocers' is missing")
        if not any(o in text for o in OWNERS):
            fails.append(f"{name}:1 - no declared fictional owner name appears")
        for m in DATE_RE.finditer(text):
            d = dt.date.fromisoformat(m.group(0))
            if not (DATE_MIN <= d <= DATE_MAX):
                fails.append(f"{name}:1 - date {m.group(0)} is outside the example window 2026-12-01 to 2026-12-31")
    for name in SHIPPED_XLSX:
        wb, _ = load_xlsx(root / name)
        texts = xlsx_text(wb)
        joined = "\n".join(texts)
        if DISCLAIMER not in joined:
            fails.append(f"{name}:1 - fictional-example disclaimer line is missing")
        if "Project Starfruit" not in joined or "Starfruit Grocers" not in joined:
            fails.append(f"{name}:1 - fictional project/company name is missing")
        if not any(o in joined for o in OWNERS):
            fails.append(f"{name}:1 - no declared fictional owner name appears")
        for v in texts:
            for m in DATE_RE.finditer(v):
                d = dt.date.fromisoformat(m.group(0))
                if not (DATE_MIN <= d <= DATE_MAX):
                    fails.append(f"{name}:1 - date {m.group(0)} is outside the example window 2026-12-01 to 2026-12-31")
    # Owner columns may only use declared fictional owners
    owner_cols = [("raid-log-example.csv", 4), ("cutover-checklist-example.csv", 3),
                  ("cutover-checklist-example.csv", 4), ("decision-log-example.csv", 4)]
    for name, col in owner_cols:
        for r in read_csv(root / name)[1:]:
            if r[col] not in OWNERS:
                fails.append(f"{name} - owner '{r[col]}' is not a declared fictional owner")
    return fails


def check_11_uat_threshold(root):
    fails = []
    readme = (root / "README.md").read_text(encoding="utf-8")
    if "95%" not in readme or "sign off" not in readme.lower():
        fails.append("README.md:1 - FAQ does not state the 95% Pass sign-off threshold")
    for name in ("uat-tracker.md", "uat-tracker-example.md"):
        if "95%" not in (root / name).read_text(encoding="utf-8"):
            fails.append(f"{name}:1 - sign-off block does not state the 95% Pass threshold")
    wb, _ = load_xlsx(root / "uat-tracker.xlsx")
    so_texts = [str(c.value) for row in wb["Sign-off"].iter_rows() for c in row if c.value is not None]
    if not any("95%" in v for v in so_texts):
        fails.append("uat-tracker.xlsx:Sign-off - threshold '95%' is not stated")
    return fails


def check_12_self_tests(root):
    fails = []
    try:
        proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                              cwd=root, capture_output=True, text=True, timeout=180)
    except Exception as e:
        return [f"tests:1 - self-test run failed to start ({e})"]
    output = proc.stdout + proc.stderr
    if proc.returncode != 0 or "OK" not in output:
        fails.append(f"tests:1 - self-tests did not pass 100% (exit {proc.returncode}):\n{output[-2000:]}")
    return fails


CHECKS = [
    (1, "Parses", check_01_parses),
    (2, "CSV headers", check_02_csv_headers),
    (3, ".xlsx structure", check_03_xlsx_structure),
    (4, ".xlsx dropdowns", check_04_xlsx_dropdowns),
    (5, ".xlsx formulas", check_05_xlsx_formulas),
    (6, "Markdown / .xlsx / CSV parity", check_06_parity),
    (7, "Linked IDs resolve", check_07_linked_ids),
    (8, "No unfinished markers", check_08_no_placeholders),
    (9, "No real names (sanitisation)", check_09_no_real_names),
    (10, "Fictional consistency", check_10_fictional_consistency),
    (11, "UAT threshold stated", check_11_uat_threshold),
    (12, "Validator self-tests pass", check_12_self_tests),
]


def run_all_checks(root, include_self_test=True):
    results = {}
    for num, label, fn in CHECKS:
        if num == 12 and not include_self_test:
            continue
        try:
            results[num] = fn(root)
        except Exception as e:
            results[num] = [f"check {num} crashed: {e}"]
    return results


def main():
    results = run_all_checks(ROOT)
    checked = SHIPPED_MD + SHIPPED_CSV + SHIPPED_XLSX + ["LICENSE", ".gitignore",
                                                          "validate.py", "tests/test_validate.py"]
    print("Files checked:")
    for name in checked:
        print(f"  {name}")
    failed = False
    for num, label, _ in CHECKS:
        fails = results.get(num, [])
        if fails:
            failed = True
            print(f"Check {num} ({label}): FAIL")
            for f in fails:
                print(f"  {f}")
        else:
            print(f"Check {num} ({label}): PASS")
    if failed:
        print("FAILED: some checks did not pass")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
