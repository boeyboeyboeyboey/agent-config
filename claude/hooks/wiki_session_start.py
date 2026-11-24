"""SessionStart hook (Claude Code; also usable by Codex): load a project wiki into context.

If <project>/wiki/index.md exists, print it, the schema path, and the last five wiki/log.md
entries. Prints nothing otherwise. Project dir: CLAUDE_PROJECT_DIR, else the hook's stdin
"cwd", else the current directory.
"""
import json
import os
import re
import sys


def project_dir():
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return env
    try:
        data = json.loads(sys.stdin.read() or "{}")
        if data.get("cwd"):
            return data["cwd"]
    except ValueError:
        pass
    return os.getcwd()


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


wiki = os.path.join(project_dir(), "wiki")
index = read(os.path.join(wiki, "index.md"))
if not index.strip():
    sys.exit(0)

entries = re.split(r"(?m)^(?=## \[)", read(os.path.join(wiki, "log.md")))[1:]
index = index[:12000]
lines = index.strip().splitlines()
if len(lines) > 150:
    lines = lines[:150] + ["", "(index truncated at 150 lines: run the wiki-lint skill to split it)"]

print("# Project wiki (auto-loaded by the wiki SessionStart hook)")
print("Read wiki/SCHEMA.md before editing the wiki. Open only the pages the task needs. "
      "Record confirmed facts with the wiki-record skill; raw sources win over pages.\n")
print("\n".join(lines))
print("\n# Last five wiki/log.md entries\n")
tail = "".join(entries[-5:]).strip() or "(no entries)"
if len(tail) > 8000:
    tail = tail[-8000:] + "\n(log tail cut to 8 KB)"
print(tail)
