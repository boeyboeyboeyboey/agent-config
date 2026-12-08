"""Codex PostToolUse hook (apply_patch): flag mechanical writing-rule breaks in Markdown.

Port of the Claude Code md_style_lint.py. Codex sends file edits as tool_name "apply_patch"
with the patch text in tool_input.command. Only the added lines ("+" lines) of each patch
are checked, so existing text in the file isn't re-flagged. Paths in the patch are
resolved against the stdin "cwd" (a "*** Move to:" target is linted as the file that
lands). Skips YAML frontmatter, code blocks, inline code, URLs and link targets, HTML
comments, quoted "..." text, blockquotes, and config/instruction files (~/.claude,
~/.codex, .claude/ or .codex/ folders, SKILL.md, CLAUDE.md, AGENTS.md, GEMINI.md).

On hits, prints {"hookSpecificOutput": {"hookEventName": "PostToolUse",
"additionalContext": ...}} and exits 0. No "decision" is set, so the tool result is not
replaced; the edit has already landed. Only high-signal patterns are checked; tone and
specificity still need the `writing` skill itself.
"""
import json
import os
import re
import sys

MD_EXT = (".md", ".mdx", ".markdown")
SKIP_NAMES = {"skill.md", "claude.md", "agents.md", "claude.local.md", "gemini.md"}
SKIP_DIRS = [os.path.expanduser("~/.claude"), os.path.expanduser("~/.codex")]
MAX_HITS = 15

# Words that are almost always AI filler in prose. Ambiguous ones (landscape, foster,
# unlock, enhance, align with) are left to the skill to avoid constant false alarms.
WORDS = [
    "delve", "delves", "delved", "delving", "tapestry", "testament", "leverage",
    "leverages", "leveraged", "leveraging", "robust", "seamless", "seamlessly",
    "elevate", "elevates", "pivotal", "crucial", "garner", "garners", "showcase",
    "showcases", "showcasing", "underscore", "underscores", "underscoring", "bolster",
    "bolsters", "intricate", "interplay", "meticulous", "meticulously", "vibrant",
    "multifaceted", "utilize", "utilized", "utilizes", "utilizing", "utilise", "utilised",
]
PHRASES = [
    "it's worth noting", "it is worth noting", "let's dive in", "let's delve",
    "in summary,", "in conclusion,", "plays a vital role", "plays a crucial role",
    "marks a pivotal", "sets the stage for", "despite these challenges", "looking ahead,",
    "i hope this helps", "great question", "stands as a", "nestled in the heart",
    "rich history", "diverse array", "here's the thing", "below is a breakdown",
    "in this section we",
]
WORD_RE = re.compile(r"\b(" + "|".join(map(re.escape, WORDS)) + r")\b", re.I)
PHRASE_RE = re.compile("|".join(r"\b" + re.escape(p) for p in PHRASES), re.I)
NOT_X_ITS_Y = re.compile(r"\bit(?:'s| is) not [^.\n]{1,60}[,;:]\s*it(?:'s| is)\b", re.I)
NOT_JUST_BUT = re.compile(r"\bnot (?:just|only) [^.\n]{1,80}\bbut(?: also)?\b", re.I)
PLACEHOLDER = re.compile(
    r"\[(?:your|insert|add|todo)\b[^\]]*\]|\((?:add|insert) [^)]*here\)", re.I)
# A bolded label ending in ":" or "." (inside or right after the bold), then more text.
BOLD_LEADIN = re.compile(
    r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?\*\*[^*\n]+?(?:[:.]\*\*|\*\*\s*[:.])\s+\S")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
PATCH_FILE = re.compile(r"^\*\*\* (Add|Update|Delete) File: (.+?)\s*$")
PATCH_MOVE = re.compile(r"^\*\*\* Move to: (.+?)\s*$")


def parse_patch(command):
    """Return [(path, move_to_or_None, added_text)] for each file section of an apply_patch."""
    files = []
    cur = None
    for line in command.splitlines():
        m = PATCH_FILE.match(line)
        if m:
            cur = {"kind": m.group(1), "path": m.group(2), "move": None, "added": []}
            files.append(cur)
            continue
        if cur is None:
            continue
        m = PATCH_MOVE.match(line)
        if m:
            cur["move"] = m.group(1)
        elif line.startswith("+"):
            cur["added"].append(line[1:])
    return [(f["path"], f["move"], "\n".join(f["added"])) for f in files if f["kind"] != "Delete"]


def prose_lines(text):
    """Yield lines of prose with code, frontmatter, comments, links and quotes removed."""
    text = text[:300000].replace("\r\n", "\n").replace("’", "'")  # cap huge input
    text = re.sub(r"(?s)\A---\n.*?\n---[ \t]*\n", "", text)   # YAML frontmatter
    text = re.sub(r"<!--[^\n]{0,2000}?-->", "", text)          # HTML comments (one line)
    fence = None
    for line in text.splitlines():
        m = FENCE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        if line.lstrip().startswith(">"):
            continue
        line = re.sub(r"`+[^`]*`+", "", line)                  # inline code
        line = re.sub(r"\]\([^)\s]{0,2000}\)", "]", line)     # link targets
        line = re.sub(r"<?https?://\S+", "", line)            # bare URLs
        line = re.sub(r"[\"“][^\"”]{0,200}[\"”]", '""', line)  # quoted material
        line = re.sub(r"\|\s*[—-]\s*(?=\|)", "|", line)   # empty table cells
        yield line


def findings_for(text):
    hits = []
    for line in prose_lines(text):
        snippet = line.strip()[:80]
        found = []
        if "—" in line:
            found.append("em dash")
        if BOLD_LEADIN.match(line):
            found.append("bold lead-in")
        found += [f"word '{m.group(0).lower()}'" for m in WORD_RE.finditer(line)]
        found += [f"phrase '{m.group(0).lower()}'" for m in PHRASE_RE.finditer(line)]
        if NOT_X_ITS_Y.search(line):
            found.append("'it's not X, it's Y' framing")
        if NOT_JUST_BUT.search(line):
            found.append("'not just X but Y' framing")
        if PLACEHOLDER.search(line):
            found.append("placeholder")
        if re.match(r"\s*Additionally\b", line) or re.search(r"[.!?]\s+Additionally\b", line):
            found.append("'Additionally' opener")
        for kind in dict.fromkeys(found):  # dedupe, keep order
            hits.append(f"{kind}: {snippet}")
    return hits


def skipped(path):
    if not path.lower().endswith(MD_EXT):
        return True
    if os.path.basename(path).lower() in SKIP_NAMES:
        return True
    real = os.path.realpath(path)
    if any(real.startswith(os.path.realpath(d) + os.sep) for d in SKIP_DIRS):
        return True
    if f"{os.sep}.claude{os.sep}" in real or f"{os.sep}.codex{os.sep}" in real:
        return True
    return False


def main():
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return
    if not isinstance(data, dict) or data.get("tool_name") != "apply_patch":
        return
    inp = data.get("tool_input")
    command = inp.get("command") if isinstance(inp, dict) else None
    if not isinstance(command, str):
        return
    cwd = data.get("cwd") if isinstance(data.get("cwd"), str) else os.getcwd()

    sections = []
    for path, move_to, added in parse_patch(command):
        target = move_to or path
        if not os.path.isabs(target):
            target = os.path.join(cwd, target)
        if skipped(target):
            continue
        hits = findings_for(added)
        if not hits:
            continue
        more = f"\n...and {len(hits) - MAX_HITS} more" if len(hits) > MAX_HITS else ""
        sections.append(
            f"Writing-rule check on {os.path.basename(target)} (see the `writing` skill):\n- "
            + "\n- ".join(hits[:MAX_HITS]) + more
        )

    if not sections:
        return
    context = "\n\n".join(sections) + (
        "\nFix these now. Keep one only if it is quoted material or the precise "
        "technical term, and say which you kept.\n"
    )
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PostToolUse",
        "additionalContext": context,
    }}))


if __name__ == "__main__":
    main()
