"""PostToolUse hook (Write|Edit|MultiEdit): flag mechanical writing-rule breaks in Markdown.

Checks only the text this tool call wrote (Write content, Edit/MultiEdit new_string), so
existing text in the file isn't re-flagged. Skips YAML frontmatter, code blocks, inline
code, URLs and link targets, HTML comments, quoted "..." text, blockquotes, and
config/instruction files (~/.claude, ~/.codex, .claude/ folders, SKILL.md, CLAUDE.md,
AGENTS.md, GEMINI.md). On hits, exits 2 so Claude sees the list; the edit has already
landed. Only high-signal patterns are checked; tone and specificity still need the
`writing` skill itself.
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


def written_text(tool, inp):
    def s(v):
        return v if isinstance(v, str) else ""
    if tool == "Write":
        return s(inp.get("content"))
    if tool == "Edit":
        return s(inp.get("new_string"))
    if tool == "MultiEdit":
        edits = inp.get("edits")
        if not isinstance(edits, list):
            return ""
        return "\n".join(s(e.get("new_string")) for e in edits if isinstance(e, dict))
    return ""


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


def main():
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return
    if not isinstance(data, dict):
        return
    inp = data.get("tool_input")
    if not isinstance(inp, dict):
        return
    path = inp.get("file_path")
    if not isinstance(path, str) or not path.lower().endswith(MD_EXT):
        return
    if os.path.basename(path).lower() in SKIP_NAMES:
        return
    real = os.path.realpath(path)
    if any(real.startswith(os.path.realpath(d) + os.sep) for d in SKIP_DIRS):
        return
    if f"{os.sep}.claude{os.sep}" in real or f"{os.sep}.codex{os.sep}" in real:
        return

    hits = []
    for line in prose_lines(written_text(data.get("tool_name"), inp)):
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

    if not hits:
        return
    more = f"\n...and {len(hits) - MAX_HITS} more" if len(hits) > MAX_HITS else ""
    sys.stderr.write(
        f"Writing-rule check on {os.path.basename(path)} (see the `writing` skill):\n- "
        + "\n- ".join(hits[:MAX_HITS]) + more
        + "\nFix these now. Keep one only if it is quoted material or the precise "
          "technical term, and say which you kept.\n"
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
