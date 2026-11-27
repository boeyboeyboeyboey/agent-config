"""Antigravity SessionStart hook: load a project wiki into context.

If <project>/wiki/index.md exists, inject it and the last five wiki/log.md
entries as a systemMessage step. Outputs {} when no project wiki exists.
"""
import json
import os
import re
import sys


def project_dir():
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        data = {}
    if data.get("cwd"):
        return data["cwd"]
    workspaces = data.get("workspacePaths") or []
    if workspaces:
        return workspaces[0]
    return os.getcwd()


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def main():
    wiki = os.path.join(project_dir(), "wiki")
    index = read(os.path.join(wiki, "index.md"))
    if not index.strip():
        print("{}")
        return

    entries = re.split(r"(?m)^(?=## \[)", read(os.path.join(wiki, "log.md")))[1:]
    index = index[:12000]
    lines = index.strip().splitlines()
    if len(lines) > 150:
        lines = lines[:150] + [
            "",
            "(index truncated at 150 lines: run the wiki-lint skill to split it)",
        ]

    tail = "".join(entries[-5:]).strip() or "(no entries)"
    if len(tail) > 8000:
        tail = tail[-8000:] + "\n(log tail cut to 8 KB)"

    body = (
        "# Project wiki (auto-loaded by the wiki SessionStart hook)\n"
        "Read wiki/SCHEMA.md before editing the wiki. Open only the pages the task needs. "
        "Record confirmed facts with the wiki-record skill; raw sources win over pages.\n\n"
        + "\n".join(lines)
        + "\n\n# Last five wiki/log.md entries\n\n"
        + tail
    )
    print(
        json.dumps(
            {
                "injectSteps": [
                    {"systemMessage": {"systemMessage": body}}
                ]
            }
        )
    )


if __name__ == "__main__":
    main()
