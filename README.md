# Agent config

Global instructions, subagents, hooks, and skills for [Claude Code](claude/CLAUDE.md), [Codex](codex/AGENTS.md), and [Antigravity](antigravity/boey-agent-config/rules/AGENTS.md).

## What the rules fix

- Agreeing too fast: agents must be blunt, check requests for flaws or hidden costs before acting, and state a better approach when one exists.
- Expensive main models doing busywork: planning, decisions, and final review stay on the main model while cheaper subagents handle searches, file reads, scoped edits, and commands.
- Weak self-review: delegated diffs are checked against the plan before reporting done, and visual, spatial, logic, shared-code, or larger (~80+ lines) changes go to an independent reviewer.
- Unverified claims: statements about a brief, document, or codebase require an exact quote and location (or `file:line` for code), with inferences labelled as inferences.
- Padded AI prose: a writing rule bans stock phrases, recap endings, and bold lead-in lists, backed by a `writing` skill for documents, READMEs, and slides.
- Unapproved Git or secret leaks: state-changing Git commands require explicit approval in chat, and secrets are never printed or committed.

## Claude Code

| Role | Model and effort | Scope |
| --- | --- | --- |
| Main | Your pick | Planning, decisions, final review |
| `scout` | `haiku`, `medium` | Read-only search, reading files and PDFs, web lookup, log summaries |
| `worker` | `haiku`, `medium` | Scoped edits from a spec, builds, and tests |
| `senior` | `sonnet`, `high` | Bounded work needing judgment (UI polish, debugging); 45-turn cap |
| `reviewer` | `sonnet`, `high` | Independent fixed-checklist review; never edits |

Skills in [claude/skills/](claude/skills/): [handover](claude/skills/handover/SKILL.md), [init-project](claude/skills/init-project/SKILL.md), [citation-audit](claude/skills/citation-audit/SKILL.md), [slides](claude/skills/slides/SKILL.md) (with [slide_inventory.py](claude/skills/slides/scripts/slide_inventory.py)), [writing](claude/skills/writing/SKILL.md), and the four `wiki-*` skills.

[claude/rules/frontend.md](claude/rules/frontend.md) covers layout, responsive, and 3D checks. [claude/settings.example.json](claude/settings.example.json) prompts before destructive Git commands, disables commit and PR attribution, and runs [wiki_session_start.py](claude/hooks/wiki_session_start.py) on `SessionStart`. A trailing flag (`git push origin main --force`) misses the prefix patterns in `settings.example.json` and relies on the written rule. Runs on Claude Pro with no extra paid usage.

## Codex

| Role | Model and effort | Scope |
| --- | --- | --- |
| Main | `gpt-6.2-sol`, `medium` | Planning, decisions, final review |
| `Luna` | `gpt-6-luna`, `xhigh` / `max` | Search, commands, routine checks (`xhigh`); scoped edits and routine review (`max`) |
| `Terra` | `medium` | Visual app work, screenshot checks, and longer drafts |
| `Sol` | `gpt-6.1-sol`, `medium` / `high` | Complex engineering, architecture, and hard code review |
| `Astra` | `low` (approval-only) | Rare read-only critique when an unresolved assumption risks major rework |

[codex/config.example.toml](codex/config.example.toml) raises `project_doc_max_bytes` to `65536`, sets `[agents]` defaults (`gpt-6-luna`, `high`, max depth 1, max 6 concurrent threads), and registers [wiki_session_start.py](codex/hooks/wiki_session_start.py) on `SessionStart`. [codex/rules/default.rules](codex/rules/default.rules) prompts on mutating Git commands outside the sandbox and is tested against [verification/git-policy-cases.json](verification/git-policy-cases.json); arbitrary `-C` or `-c` flags before the subcommand and shell-wrapped chains fall back to the written Git policy.

Skills in [codex/skills/](codex/skills/): [handover](codex/skills/handover/SKILL.md), [project-agent-setup](codex/skills/project-agent-setup/SKILL.md), [citation-audit](codex/skills/citation-audit/SKILL.md), [writing](codex/skills/writing/SKILL.md), and the four `wiki-*` skills.

## Antigravity

Packaged as a self-contained plugin at [antigravity/boey-agent-config/](antigravity/boey-agent-config/) for `~/.gemini/config/plugins/boey-agent-config/`.

| Role | Model and effort | Scope |
| --- | --- | --- |
| Main | Your pick | Architecture, planning, decisions, final review |
| `research` (built-in) | `flash` | Read-only codebase search, reading 3+ files, doc and log summaries |
| `browser` (built-in) | `flash` | Live web pages, UI interaction, console and visual QA |
| `self` (built-in) | `flash` / `inherit` / `pro` | Mechanical 1-3 file edits and checks (`flash`); bounded judgment (`inherit` or `pro`) |
| `reviewer` (custom) | `inherit` or `pro` | Fixed-checklist review in [reviewer.md](antigravity/boey-agent-config/agents/reviewer.md); reports `PASS`, `FAIL`, or `INCOMPLETE` and never edits |

[hooks.json](antigravity/boey-agent-config/hooks.json) registers two Python hooks:

- [git_guard.py](antigravity/boey-agent-config/hooks/git_guard.py) (`PreToolUse` on `run_command`) splits chained commands, skips global Git options (`-C`, `-c`, `--git-dir`, `--work-tree`, `--namespace`, `--no-pager`), and returns `force_ask` on mutating Git subcommands so cached approvals cannot skip confirmation.
- [wiki_session_start.py](antigravity/boey-agent-config/hooks/wiki_session_start.py) (`SessionStart`) injects `wiki/index.md` and the last five `wiki/log.md` entries into the session when a project has a wiki.

Rules live in [AGENTS.md](antigravity/boey-agent-config/rules/AGENTS.md) and [frontend.md](antigravity/boey-agent-config/rules/frontend.md). Skills in [antigravity/boey-agent-config/skills/](antigravity/boey-agent-config/skills/) match the Claude set (`handover`, `init-project`, `citation-audit`, `slides` with [slide_inventory.py](antigravity/boey-agent-config/skills/slides/scripts/slide_inventory.py), `writing`, and the four `wiki-*` skills), adapted for Antigravity tool names (`read_file`, `research`, `self`).

## Project wiki

Ongoing projects keep a `wiki/` folder built on Andrej Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) pattern so session knowledge accumulates instead of going stale in one-off handover files.

| File | Purpose |
| --- | --- |
| `wiki/index.md` | Page catalog read at session start, kept under ~100 lines |
| `wiki/log.md` | Append-only history with `## [YYYY-MM-DD] <ingest\|decision\|update\|query\|lint> \| <title>` entries |
| `wiki/SCHEMA.md` | Raw sources, page types, ownership table, and project wiki rules |

Rules across all three setups:

- Raw sources win over wiki pages. Fix the page on any conflict and never edit raw sources to match summaries.
- Handovers in wiki projects go in `wiki/log.md` with `Next:` bullets rather than creating separate handover files.
- The main agent reads and updates `wiki/`. Subagents receive page paths and report new facts back.
- Scratch folders and one-off tasks get no wiki. Existing projects are ported only when asked.

All three tools install the four global skills (`wiki-init`, `wiki-record`, `wiki-ingest`, `wiki-lint`) and a `SessionStart` hook (`wiki_session_start.py`). Project `wiki/` folders are created per repo by `wiki-init` and never stored here. The `claude/` and `codex/` wiki skill files are identical; `antigravity/` adapts `wiki-init` and `wiki-ingest` wording for `AGENTS.md`, `init-project`, and ASCII arrows.

## Installing

Each tool has an interactive install prompt that inspects existing files read-only, asks which modules you want, and waits for approval before backing up or writing anything:

- Claude Code: paste [claude/install-prompt.md](claude/install-prompt.md) into a Claude Code session.
- Codex: paste [codex/install-prompt.md](codex/install-prompt.md) into a Codex session.
- Antigravity: paste [antigravity/install-prompt.md](antigravity/install-prompt.md) into an Antigravity session, or copy [antigravity/boey-agent-config/](antigravity/boey-agent-config/) directly to `~/.gemini/config/plugins/boey-agent-config/`.

Model selection rationale and sources: [docs/model-routing.md](docs/model-routing.md). [MIT license](LICENSE).
