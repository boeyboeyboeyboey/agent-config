"""Antigravity Stop hook: continue the turn if wiki pages changed without a wiki/log.md entry.

In a project with wiki/index.md, any wiki page (other than log.md) modified in the last
RECENT_SECONDS and newer than wiki/log.md means the agent edited the wiki without
following the wiki-record skill. The hook then forces continuation once with instructions.

It triggers at most once per set of edits: the newest page time it has already triggered on
is kept in a state file per project, so edits made in another app, a git pull, or an
earlier unlogged session nag once and then stay quiet until a page changes again.
continuationActive also prevents a loop within one turn.
"""
import hashlib
import json
import os
import sys
import time

RECENT_SECONDS = 6 * 3600  # ignore old edits (e.g. made before this session)
SLACK_SECONDS = 2          # page and log written in the same second count as logged
STATE_DIR = (
    os.path.join(os.environ["PLUGIN_DATA"], "wiki-stop-state")
    if os.environ.get("PLUGIN_DATA")
    else os.path.join(
        os.path.expanduser("~"),
        ".gemini",
        "config",
        "plugins",
        "boey-agent-config",
        "hooks",
        "state",
    )
)


def state_path(project):
    key = hashlib.sha1(os.path.realpath(project).encode("utf-8", "replace")).hexdigest()[:16]
    return os.path.join(STATE_DIR, f"wiki_stop_{key}.json")


def ignored(wiki, path):
    """True if path matches a line in wiki/.stop-ignore (exact file, or folder prefix ending in '/')."""
    rel = os.path.relpath(path, wiki).replace(os.sep, "/")
    try:
        with open(os.path.join(wiki, ".stop-ignore"), encoding="utf-8") as f:
            patterns = [line.strip() for line in f]
    except (OSError, UnicodeDecodeError):
        return False
    for pat in patterns:
        if not pat or pat.startswith("#"):
            continue
        if pat.endswith("/"):
            if rel.startswith(pat):
                return True
        elif rel == pat:
            return True
    return False


def read_seen(path):
    try:
        with open(path, encoding="utf-8") as f:
            return float(json.load(f).get("blocked_upto", 0))
    except (OSError, ValueError, AttributeError, TypeError):
        return 0.0


def write_seen(path, value):
    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"blocked_upto": value}, f)
    except OSError:
        pass


def main():
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    if data.get("continuationActive"):
        print("{}")
        return
    termination_reason = data.get("terminationReason")
    if termination_reason and termination_reason != "NO_TOOL_CALL":
        print("{}")
        return

    cwd = data.get("cwd") if isinstance(data.get("cwd"), str) else None
    workspaces = data.get("workspacePaths") or []
    first_ws = (
        workspaces[0]
        if isinstance(workspaces, list) and workspaces and isinstance(workspaces[0], str)
        else None
    )
    project = cwd or first_ws or os.getcwd()
    wiki = os.path.join(project, "wiki")
    if not os.path.isfile(os.path.join(wiki, "index.md")):
        print("{}")
        return

    log = os.path.join(wiki, "log.md")
    log_mtime = os.path.getmtime(log) if os.path.isfile(log) else 0
    seen_path = state_path(project)
    seen = read_seen(seen_path)
    now = time.time()
    changed, newest = [], 0.0
    for root, dirs, files in os.walk(wiki):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in files:
            if not name.endswith(".md"):
                continue
            path = os.path.join(root, name)
            if os.path.abspath(path) == os.path.abspath(log):
                continue
            if ignored(wiki, path):
                continue
            try:
                mtime = os.path.getmtime(path)
            except OSError:
                continue
            if now - mtime <= RECENT_SECONDS and mtime > log_mtime + SLACK_SECONDS:
                changed.append(os.path.relpath(path, project))
                newest = max(newest, mtime)

    if not changed or newest <= seen:
        print("{}")
        return
    write_seen(seen_path, newest)
    shown = ", ".join(sorted(changed)[:10]) + (" ..." if len(changed) > 10 else "")
    reason = (
        f"Wiki pages changed after the last wiki/log.md entry: {shown}. "
        "Load the wiki-record skill now and finish it for these changes: owning page per "
        "wiki/SCHEMA.md, `updated:` field, source citation, and a wiki/log.md entry. "
        "If you did not change these pages in this session, say so to the user and stop; "
        "this check won't fire again for them."
    )
    print(json.dumps({"decision": "continue", "reason": reason}))


if __name__ == "__main__":
    main()
