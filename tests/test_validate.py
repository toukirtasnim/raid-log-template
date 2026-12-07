#!/usr/bin/env python3
"""Tests for validate.py (stdlib unittest only).

Each test builds a fresh copy of the shipped repo in a temp dir, mutates
one thing, and asserts the validator catches it. The clean-copy test asserts
checks 1-11 all pass. Check 12 (self-tests) is excluded here to avoid
recursion: validate.py runs this suite, it does not run itself.
"""
import csv
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import validate  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SHIPPED = (validate.SHIPPED_MD + validate.SHIPPED_CSV + validate.SHIPPED_XLSX
           + ["LICENSE", ".gitignore", "validate.py"])


def fresh_copy():
    tmp = Path(tempfile.mkdtemp(prefix="raid-log-test-"))
    for name in SHIPPED:
        shutil.copy2(REPO / name, tmp / name)
    return tmp


def check(root, num):
    fn = dict((n, f) for n, _label, f in validate.CHECKS)[num]
    return fn(root)


class TestValidatorClean(unittest.TestCase):
    def test_clean_tree_passes_checks_1_to_11(self):
        root = fresh_copy()
        for num in range(1, 12):
            with self.subTest(check=num):
                self.assertEqual(check(root, num), [], f"check {num} failed on clean tree")


class TestValidatorBrokenFixtures(unittest.TestCase):
    def test_bad_csv_header_caught(self):
        root = fresh_copy()
        p = root / "raid-log-example.csv"
        rows = validate.read_csv(p)
        rows[0][0] = "Ref"
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write("# " + validate.DISCLAIMER + "\n")
            csv.writer(f, lineterminator="\n").writerows(rows)
        fails = check(root, 2)
        self.assertTrue(fails, "bad CSV header was not caught")
        self.assertTrue(any("raid-log-example.csv" in x for x in fails))

    def test_missing_dropdown_caught(self):
        root = fresh_copy()
        from openpyxl import load_workbook
        wb = load_workbook(root / "raid-log.xlsx")
        ws = wb["RAID Log"]
        ws.data_validations.dataValidation = []
        wb.save(root / "raid-log.xlsx")
        fails = check(root, 4)
        self.assertTrue(fails, "missing dropdown was not caught")
        self.assertTrue(any("dropdown" in x for x in fails))

    def test_typed_value_instead_of_formula_caught(self):
        root = fresh_copy()
        from openpyxl import load_workbook
        wb = load_workbook(root / "raid-log.xlsx")
        wb["RAID Log"]["H2"] = 16
        wb.save(root / "raid-log.xlsx")
        fails = check(root, 5)
        self.assertTrue(fails, "typed Score value was not caught")
        self.assertTrue(any("Score is not a formula" in x for x in fails))

    def test_dangling_linked_id_caught(self):
        root = fresh_copy()
        p = root / "raid-log-example.csv"
        rows = validate.read_csv(p)
        rows[1][13] = "D-99"
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write("# " + validate.DISCLAIMER + "\n")
            csv.writer(f, lineterminator="\n").writerows(rows)
        fails = check(root, 7)
        self.assertTrue(fails, "dangling linked ID was not caught")
        self.assertTrue(any("D-99" in x for x in fails))

    def test_placeholder_text_caught(self):
        root = fresh_copy()
        p = root / "raid-log.md"
        p.write_text(p.read_text(encoding="utf-8") + "\nTODO fix this later.\n",
                     encoding="utf-8")
        fails = check(root, 8)
        self.assertTrue(fails, "placeholder text was not caught")
        self.assertTrue(any("TODO" in x for x in fails))

    def test_blocklisted_name_caught(self):
        root = fresh_copy()
        p = root / "weekly-review.md"
        p.write_text(p.read_text(encoding="utf-8") + "\nWorked at Grameenphone.\n",
                     encoding="utf-8")
        fails = check(root, 9)
        self.assertTrue(fails, "blocklisted name was not caught")
        self.assertTrue(any("Grameenphone" in x for x in fails))

    def test_parity_break_caught(self):
        root = fresh_copy()
        p = root / "uat-tracker-example.csv"
        rows = validate.read_csv(p)
        rows[2][0] = "TC-99"
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write("# " + validate.DISCLAIMER + "\n")
            csv.writer(f, lineterminator="\n").writerows(rows)
        fails = check(root, 6)
        self.assertTrue(fails, "parity break was not caught")

    def test_bad_score_caught(self):
        root = fresh_copy()
        p = root / "raid-log-example.csv"
        rows = validate.read_csv(p)
        rows[1][7] = "99"
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write("# " + validate.DISCLAIMER + "\n")
            csv.writer(f, lineterminator="\n").writerows(rows)
        fails = check(root, 6)
        self.assertTrue(fails, "wrong Score was not caught")
        self.assertTrue(any("Score is 99" in x for x in fails))

    def test_missing_disclaimer_caught(self):
        root = fresh_copy()
        p = root / "decision-log-example.md"
        text = p.read_text(encoding="utf-8").replace(validate.DISCLAIMER, "")
        p.write_text(text, encoding="utf-8")
        fails = check(root, 10)
        self.assertTrue(fails, "missing disclaimer was not caught")
        self.assertTrue(any("disclaimer" in x for x in fails))

    def test_missing_threshold_caught(self):
        root = fresh_copy()
        p = root / "README.md"
        text = p.read_text(encoding="utf-8").replace("95%", "most")
        p.write_text(text, encoding="utf-8")
        fails = check(root, 11)
        self.assertTrue(fails, "missing UAT threshold was not caught")
        self.assertTrue(any("README" in x for x in fails))


if __name__ == "__main__":
    unittest.main()
