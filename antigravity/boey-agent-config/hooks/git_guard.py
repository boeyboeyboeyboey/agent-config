"""Antigravity PreToolUse hook for run_command: prompt before destructive git commands.

Matches only destructive or history-rewriting git commands (push --force/-f,
reset --hard, clean -f/-fd, rebase, branch -D/--force, worktree remove/prune),
including after global flags (-C, -c, --no-pager), inside chained shell commands,
or wrapped in sh/bash/cmd/pwsh -c. Normal git commands (commit, push, pull, merge,
switch, checkout, stash) and non-git commands return {"decision": "allow"}.
"""
import json
import re
import shlex
import sys

PUSH_FORCE_FLAGS = {"-f", "--force", "--force-with-lease", "--force-if-includes"}
BRANCH_FORCE_FLAGS = {"-D", "-f", "--force"}
WORKTREE_DESTRUCTIVE = {"remove", "prune"}
GIT_OPTS_WITH_ARG = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
SHELL_WRAPPERS = {"sh", "bash", "zsh", "cmd", "cmd.exe", "powershell", "powershell.exe", "pwsh", "pwsh.exe"}
SHELL_CMD_FLAGS = {"-c", "-lc", "/c", "-command"}


def basename_lower(token):
    return re.split(r"[/\\]", token)[-1].lower()


def has_clean_force_flag(args):
    for a in args:
        if a == "--force":
            return True
        if a.startswith("-") and not a.startswith("--") and "f" in a[1:]:
            return True
    return False


def check_segment(segment):
    try:
        tokens = shlex.split(segment, posix=True)
    except ValueError:
        tokens = segment.split()
    if not tokens:
        return None

    idx = 0
    while idx < len(tokens) and (tokens[idx] == "&" or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tokens[idx])):
        idx += 1
    if idx >= len(tokens):
        return None

    cmd_name = basename_lower(tokens[idx])

    if cmd_name in SHELL_WRAPPERS:
        for j in range(idx + 1, len(tokens) - 1):
            if tokens[j].lower() in SHELL_CMD_FLAGS:
                return check_command(tokens[j + 1])
        return None

    if cmd_name not in ("git", "git.exe"):
        return None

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
        if sub == "push" and any(a in PUSH_FORCE_FLAGS for a in rest):
            return "git push --force"
        if sub == "reset" and "--hard" in rest:
            return "git reset --hard"
        if sub == "clean" and has_clean_force_flag(rest):
            return "git clean -f"
        if sub == "rebase":
            return "git rebase"
        if sub == "branch" and any(a in BRANCH_FORCE_FLAGS for a in rest):
            return "git branch -D/--force"
        if sub == "worktree" and rest and rest[0].lower() in WORKTREE_DESTRUCTIVE:
            return f"git worktree {rest[0].lower()}"
        break
    return None


def check_command(cmd):
    for segment in re.split(r"&&|\|\||;|\||\r?\n", cmd):
        matched = check_segment(segment.strip())
        if matched:
            return matched
    return None


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        print('{"decision": "allow"}')
        return

    args = (payload.get("toolCall") or {}).get("args") or {}
    cmd = args.get("CommandLine") or args.get("command") or ""
    if not cmd:
        print('{"decision": "allow"}')
        return

    matched = check_command(cmd)
    if matched:
        print(
            json.dumps(
                {
                    "decision": "force_ask",
                    "reason": f"Destructive git command (`{matched}`) requires explicit approval.",
                }
            )
        )
        return

    print('{"decision": "allow"}')


if __name__ == "__main__":
    main()
