"""Antigravity PreToolUse hook for run_command: prompt before state-changing git commands.

Matches mutating or destructive git commands (including after global flags like -C, -c,
--no-pager, or inside chained shell commands) and returns force_ask so cached approvals
cannot silently bypass confirmation. Returns {"decision": "ask"} for all other commands.
"""
import json
import re
import shlex
import sys

MUTATING_SUBCOMMANDS = {
    "commit",
    "push",
    "pull",
    "merge",
    "rebase",
    "reset",
    "switch",
    "checkout",
    "clean",
}
STASH_MUTATING = {
    "push",
    "save",
    "pop",
    "apply",
    "drop",
    "clear",
    "create",
    "store",
}
BRANCH_MUTATING_FLAGS = {"-d", "-D", "--delete", "-f", "--force", "-m", "-M", "--move"}
WORKTREE_MUTATING = {"remove", "prune"}
GIT_OPTS_WITH_ARG = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}


def is_git_binary(token):
    base = re.split(r"[/\\]", token)[-1].lower()
    return base in ("git", "git.exe")


def check_segment(segment):
    try:
        tokens = shlex.split(segment, posix=True)
    except ValueError:
        tokens = segment.split()
    if not tokens:
        return None

    for idx, tok in enumerate(tokens):
        if not is_git_binary(tok):
            continue
        i = idx + 1
        while i < len(tokens):
            t = tokens[i]
            if t in GIT_OPTS_WITH_ARG:
                i += 2
                continue
            if t.startswith("-"):
                i += 1
                continue
            sub = t.lower()
            rest = tokens[i + 1 :]
            if sub in MUTATING_SUBCOMMANDS:
                return f"git {sub}"
            if sub == "stash":
                if not rest or rest[0].lower() in STASH_MUTATING:
                    return "git stash"
            if sub == "branch":
                if any(a in BRANCH_MUTATING_FLAGS for a in rest):
                    return "git branch (delete/force/move)"
            if sub == "worktree":
                if rest and rest[0].lower() in WORKTREE_MUTATING:
                    return f"git worktree {rest[0].lower()}"
            break
    return None


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        print(json.dumps({"decision": "ask"}))
        return

    args = (payload.get("toolCall") or {}).get("args") or {}
    cmd = args.get("CommandLine") or args.get("command") or ""
    if not cmd:
        print(json.dumps({"decision": "ask"}))
        return

    for segment in re.split(r"&&|\|\||;|\||\r?\n", cmd):
        matched = check_segment(segment.strip())
        if matched:
            print(
                json.dumps(
                    {
                        "decision": "force_ask",
                        "reason": f"Requires explicit user approval before running `{matched}`.",
                    }
                )
            )
            return

    print(json.dumps({"decision": "ask"}))


if __name__ == "__main__":
    main()
