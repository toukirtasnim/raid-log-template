#!/bin/sh
# One-command demo: prove the whole pack (templates + workbooks) is complete.
# Needs openpyxl (see README Install): pip install openpyxl==3.1.2
set -u
cd "$(dirname "$0")/.." || exit 2
if [ -x .venv/bin/python ]; then PY=.venv/bin/python; else PY=python3; fi
echo "== Validating the template pack (expect: all checks passed) =="
$PY validate.py
status=$?
echo "exit code: $status"
exit $status
