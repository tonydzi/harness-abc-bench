"""Check that the schedule table in REPRODUCE.md is a 3x3 Latin square."""
import pathlib
import re
import sys

ARMS = {"A", "B", "C"}
text = pathlib.Path(__file__).resolve().parent.parent.joinpath("REPRODUCE.md").read_text(encoding="utf-8")

rows = []
labels = []
for line in text.splitlines():
    m = re.match(r"^\|\s*(\d+)\s*\|\s*([A-C])\s*\|\s*([A-C])\s*\|\s*([A-C])\s*\|\s*$", line)
    if m:
        labels.append(m.group(1))
        rows.append(list(m.groups()[1:]))

errors = []
if labels != ["1", "2", "3"]:
    errors.append(f"task labels must be 1, 2, 3 once each, found {labels}")
if len(rows) != 3:
    errors.append(f"expected 3 task rows, found {len(rows)}")
for i, row in enumerate(rows, 1):
    if set(row) != ARMS:
        errors.append(f"task {i}: arms {row} are not A, B, C once each")
for j in range(3):
    col = [row[j] for row in rows if len(row) == 3]
    if set(col) != ARMS or len(col) != 3:
        errors.append(f"run position {j + 1}: arms {col} are not A, B, C once each")

if errors:
    print("FAIL")
    print("\n".join(errors))
    sys.exit(1)
print("OK: 3x3 Latin square, 9 (task, arm) pairs, each arm once per row and column")
