"""Check that every substantive line of an original markdown file survives in a set of destination files.

Usage: python3 -I lossless_check.py <original.md> <dest1.md> [dest2.md ...]
Link targets are stripped before comparing (paths change when files move); whitespace and
leading bullet/heading markers are normalised. Prints missing lines and a summary.
"""
import re
import sys


def norm(line):
    line = re.sub(r"\]\(<[^>]*>\)", "]", line)
    line = re.sub(r"\]\([^)]*\)", "]", line)
    line = re.sub(r"^\s*(?:[-*+]|\d+\.|#+)\s*", "", line)
    return re.sub(r"\s+", " ", line).strip()


orig, dests = sys.argv[1], sys.argv[2:]
pool = "\n".join(norm(l) for d in dests for l in open(d, encoding="utf-8"))
missing = []
total = 0
for i, l in enumerate(open(orig, encoding="utf-8"), 1):
    n = norm(l)
    if len(n) < 12 or n.startswith("---") or n.startswith("|---"):
        continue
    total += 1
    if n not in pool:
        missing.append((i, n[:140]))
for i, n in missing:
    print(f"MISSING line {i}: {n}")
print(f"checked {total} lines, missing {len(missing)}")
