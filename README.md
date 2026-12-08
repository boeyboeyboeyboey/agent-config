# Agent config

Global instructions, subagents, hooks, and skills for [Claude Code](claude/CLAUDE.md), [Codex](codex/AGENTS.md), and [Antigravity](antigravity/boey-agent-config/rules/AGENTS.md).

| Tool | Folder | Install | Git guard |
| --- | --- | --- | --- |
| Claude Code | [claude/](claude/) | [claude/install-prompt.md](claude/install-prompt.md) | `permissions.ask` in [settings.json](claude/settings.json) |
| Codex | [codex/](codex/) | [codex/install-prompt.md](codex/install-prompt.md) | `prefix_rule` in [default.rules](codex/rules/default.rules) |
| Antigravity | [antigravity/](antigravity/) | [antigravity/install-prompt.md](antigravity/install-prompt.md) or plugin copy | [git_guard.py](antigravity/boey-agent-config/hooks/git_guard.py) (disabled in `hooks.json`) |

## What the rules fix

- Agreeing too fast: agents must be blunt, check requests for flaws or hidden costs before acting, and state a better approach when one exists.
- Expensive main models doing busywork: planning, decisions, and final review stay on the main model while cheaper subagents handle searches, file reads, scoped edits, and commands.
- Weak self-review: delegated diffs are checked against the plan before reporting done, and visual, spatial, logic, shared-code, or larger (~80+ lines) changes go to an independent reviewer.
- Unverified claims: statements about a brief, document, or codebase require an exact quote and location (or `file:line` for code), with inferences labelled as inferences.
- Padded AI prose: a writing rule bans stock phrases, recap endings, and bold lead-in lists, backed by a `writing` skill for documents, READMEs, and slides.
- Unapproved Git or secret leaks: state-changing Git commands require explicit approval in chat, and secrets are never printed or committed.

---

## Claude Code

### Subagents

| Role | Model and effort | Scope |
| --- | --- | --- |
| Main | Your pick | Planning, decisions, final review |
| `scout` | `haiku`, `medium` | Read-only search, reading files and PDFs, web lookup, log summaries |
| `worker` | `haiku`, `medium` | Scoped edits from a spec, builds, and tests |
| `senior` | `sonnet`, `high` | Bounded work needing judgment (UI polish, debugging); 45-turn cap |
| `reviewer` | `sonnet`, `high` | Independent fixed-checklist review; never edits |

### Skills

- [handover](claude/skills/handover/SKILL.md): write a handover file and kickoff prompt for a fresh session.
- [init-project](claude/skills/init-project/SKILL.md): draft a project `CLAUDE.md` and initialize `wiki/`.
- [submissions](claude/skills/submissions/SKILL.md): track what graded or external work is judged on, keep a requirements register at `wiki/requirements.md`, and run coverage and citation checks before submission.
- [review-changes](claude/skills/review-changes/SKILL.md): verification rules and how the main agent reviews subagent changes (main agent only).
- [slides](claude/skills/slides/SKILL.md) and [slide_inventory.py](claude/skills/slides/scripts/slide_inventory.py): inspect and build `.pptx`, `.key`, and `.pdf` slide decks.
- [writing](claude/skills/writing/SKILL.md): style rules, banned phrases, and word lists for longer documents and slides.
- [wiki-init](claude/skills/wiki-init/SKILL.md), [wiki-record](claude/skills/wiki-record/SKILL.md), [wiki-ingest](claude/skills/wiki-ingest/SKILL.md), [wiki-lint](claude/skills/wiki-lint/SKILL.md): global project wiki workflow skills.

### Rules and settings

- [claude/rules/frontend.md](claude/rules/frontend.md) defines layout, responsive, and 3D checks for UI changes.
- [claude/rules/wiki.md](claude/rules/wiki.md) loads only when a `wiki/` file is read.
- [claude/output-styles/concise-plus.md](claude/output-styles/concise-plus.md) is the main-agent output style (concise chat replies and working rules). Subagents never load it.
- [claude/settings.json](claude/settings.json) sets `outputStyle` to `Concise plus`, prompts before destructive Git commands, disables commit and PR attribution, and registers three hooks: [wiki_session_start.py](claude/hooks/wiki_session_start.py) on `SessionStart`, [wiki_stop_check.py](claude/hooks/wiki_stop_check.py) on `Stop` (blocks when wiki pages change without a `wiki/log.md` entry), and [md_style_lint.py](claude/hooks/md_style_lint.py) on `PostToolUse` for `Write`, `Edit`, and `MultiEdit` (lists writing-rule breaks in Markdown).
- Targets Claude Pro with no extra paid usage.

> [!NOTE]
> A trailing flag (`git push origin main --force`) misses the prefix patterns in `settings.json` and relies on the written Git rule in `CLAUDE.md`.

---

## Codex

### Subagents

| Role | Model and effort | Scope |
| --- | --- | --- |
| Main | `gpt-6.2-sol`, `medium` | Planning, decisions, final review |
| `Luna` | `gpt-6-luna`, `xhigh` / `max` | Search, commands, routine checks (`xhigh`); scoped edits and routine review (`max`) |
| `Terra` | `medium` | Visual app work, screenshot checks, and longer drafts |
| `Sol` | `gpt-6.1-sol`, `medium` / `high` | Complex engineering, architecture, and hard code review |
| `Astra` | `low` (approval-only) | Rare read-only critique when an unresolved assumption risks major rework |

### Skills

Installed to `~/.agents/skills/<name>/`, the user skills folder in the Codex docs. Earlier installs used `~/.codex/skills/`; move any old copy aside so a skill name is not loaded twice.

- [handover](codex/skills/handover/SKILL.md): write a handover file and kickoff prompt for a fresh session.
- [project-agent-setup](codex/skills/project-agent-setup/SKILL.md): draft a project `AGENTS.md` and initialize `wiki/`.
- [submissions](codex/skills/submissions/SKILL.md): track what graded or external work is judged on and run coverage and citation checks before submission.
- [review-changes](codex/skills/review-changes/SKILL.md): verification rules and how the main agent reviews subagent changes (main agent only).
- [writing](codex/skills/writing/SKILL.md): style rules, banned phrases, and word lists for longer documents and slides.
- [wiki-init](codex/skills/wiki-init/SKILL.md), [wiki-record](codex/skills/wiki-record/SKILL.md), [wiki-ingest](codex/skills/wiki-ingest/SKILL.md), [wiki-lint](codex/skills/wiki-lint/SKILL.md): global project wiki workflow skills.

### Config and rules

- [codex/config.example.toml](codex/config.example.toml) raises `project_doc_max_bytes` to `65536`, sets `[agents]` defaults (`gpt-6-luna`, `high`, max depth 1, max 6 concurrent threads), and registers three hooks: [wiki_session_start.py](codex/hooks/wiki_session_start.py) on `SessionStart`, [wiki_stop_check.py](codex/hooks/wiki_stop_check.py) on `Stop`, and [md_style_lint.py](codex/hooks/md_style_lint.py) on `PostToolUse` for `apply_patch`. Codex requires you to review new hooks with `/hooks` in the CLI before they run.
- [codex/rules/default.rules](codex/rules/default.rules) prompts on mutating Git commands outside the sandbox and is tested against [verification/git-policy-cases.json](verification/git-policy-cases.json).

> [!NOTE]
> Literal prefix rules in `default.rules` do not match arbitrary `-C` or `-c` flags before the subcommand or shell-wrapped chains; those fall back to the written Git rule in `AGENTS.md`.

---

## Antigravity

Packaged as a self-contained plugin at [antigravity/boey-agent-config/](antigravity/boey-agent-config/) for `~/.gemini/config/plugins/boey-agent-config/`.

### Subagent tiers

Antigravity's `invoke_subagent` tool selects one of four tier aliases rather than a pinned model ID:

| Tier alias | Built-in meaning |
| --- | --- |
| `inherit` | Default when omitted; runs on the main session's active model |
| `flash_lite` | Lightest, fastest model for trivial or high-volume tasks |
| `flash` | Lighter, faster model for simple tasks |
| `pro` | Larger model for complex work |

Built-in subagents (`research`, `browser`, `self`) do not pin a model by themselves; they default to `inherit` unless the caller passes `Model`. [AGENTS.md](antigravity/boey-agent-config/rules/AGENTS.md) overrides that default so bulk work routes to `flash` while judgment-heavy work and review stay on `inherit` or `pro`.

> [!NOTE]
> The Antigravity setup defines no custom or plugin subagents. Google's reply on Antigravity bug report [#1890](https://github.com/google-antigravity/antigravity-cli/issues/1890) says conversations run by a custom agent (`.agents/agents/*`, plugin agents, and their subagents) "are billed as custom-agent requests, which draw quota at a higher rate than the default agent", while built-in agents are unchanged. Independent review therefore runs as a built-in `self` subagent following the `review` skill.

### Subagents

| Role | Model tier | Scope |
| --- | --- | --- |
| Main | Your pick | Architecture, planning, decisions, final review |
| `research` (built-in) | `flash` | Read-only codebase search, reading 3+ files, doc and log summaries |
| `browser` (built-in) | `flash` | Live web pages, UI interaction, console and visual QA |
| `self` (built-in) | `flash` / `inherit` / `pro` | Mechanical 1-3 file edits and checks (`flash`); bounded judgment and independent non-editing review via the `review` skill (`inherit` or `pro`) |

### Skills

- [handover](antigravity/boey-agent-config/skills/handover/SKILL.md): write a handover file and kickoff prompt for a fresh session.
- [init-project](antigravity/boey-agent-config/skills/init-project/SKILL.md): draft a project `AGENTS.md` and initialize `wiki/`.
- [submissions](antigravity/boey-agent-config/skills/submissions/SKILL.md): track what graded or external work is judged on, keep a requirements register at `wiki/requirements.md`, and run coverage and citation checks before submission.
- [review](antigravity/boey-agent-config/skills/review/SKILL.md): independent fixed-checklist review run by a built-in `self` subagent; reports `PASS`, `FAIL`, or `INCOMPLETE` and never edits.
- [review-changes](antigravity/boey-agent-config/skills/review-changes/SKILL.md): verification rules and how the main agent reviews subagent changes (main agent only).
- [slides](antigravity/boey-agent-config/skills/slides/SKILL.md) and [slide_inventory.py](antigravity/boey-agent-config/skills/slides/scripts/slide_inventory.py): inspect and build `.pptx`, `.key`, and `.pdf` slide decks.
- [writing](antigravity/boey-agent-config/skills/writing/SKILL.md): style rules, banned phrases, and word lists for longer documents and slides.
- [wiki-init](antigravity/boey-agent-config/skills/wiki-init/SKILL.md) (with [lossless_check.py](antigravity/boey-agent-config/skills/wiki-init/scripts/lossless_check.py)), [wiki-record](antigravity/boey-agent-config/skills/wiki-record/SKILL.md), [wiki-ingest](antigravity/boey-agent-config/skills/wiki-ingest/SKILL.md), [wiki-lint](antigravity/boey-agent-config/skills/wiki-lint/SKILL.md): global project wiki workflow skills.

### Rules and hooks

- [AGENTS.md](antigravity/boey-agent-config/rules/AGENTS.md) and [frontend.md](antigravity/boey-agent-config/rules/frontend.md) hold the workflow, safety, writing, grounding, and UI/3D rules.
- [wiki.md](antigravity/boey-agent-config/rules/wiki.md) (`trigger: glob` for `wiki/**, **/wiki/**`) loads the project wiki rules when matching `wiki/` files are touched.
- [hooks.json](antigravity/boey-agent-config/hooks.json) registers [wiki_session_start.py](antigravity/boey-agent-config/hooks/wiki_session_start.py) on `SessionStart` (injects `wiki/index.md` and the last five `wiki/log.md` entries when a project has a wiki) and [wiki_stop_check.py](antigravity/boey-agent-config/hooks/wiki_stop_check.py) on `Stop` (blocks when wiki pages change without a `wiki/log.md` entry).
- [git_guard.py](antigravity/boey-agent-config/hooks/git_guard.py) (`PreToolUse` on `run_command`) detects destructive Git commands (`push --force/-f/--force-with-lease/--force-if-includes`, `reset --hard`, `clean -f/-fd`, `rebase`, `branch -D/-f/--force`, `worktree remove/prune`), including after `-C`/`-c`/`--no-pager`, in chained commands, or inside `sh`/`bash`/`zsh`/`cmd`/`powershell`/`pwsh` wrappers, and returns `force_ask`. Non-matching commands return `{"decision": "allow"}`.

> [!WARNING]
> `git-safety-guard` ships with `"enabled": false` in [hooks.json](antigravity/boey-agent-config/hooks.json). Antigravity's `PreToolUse` contract requires a `decision` (`allow`, `deny`, `ask`, or `force_ask`) and has no pass-through value, so returning `{"decision": "allow"}` for non-matching commands auto-approves non-git shell commands when enabled. Leave it disabled unless you want that behavior; the written Git rules in `AGENTS.md` stay active either way.

---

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

All three tools install the four global skills (`wiki-init`, `wiki-record`, `wiki-ingest`, `wiki-lint`) plus two hooks: `wiki_session_start.py` on `SessionStart` and `wiki_stop_check.py` on `Stop`. Project `wiki/` folders are created per repo by `wiki-init` and never stored here. The `claude/` and `codex/` wiki skills differ only where they point to `submissions` (Codex gives the `~/.agents/skills/` path) and in the `wiki-record` description; `antigravity/` adapts `wiki-init` and `wiki-ingest` wording for `AGENTS.md`, `init-project`, and ASCII arrows.

---

## Installing

Each tool has an interactive install prompt that inspects existing files read-only, asks which modules you want, and waits for approval before backing up or writing anything:

- Claude Code: paste [claude/install-prompt.md](claude/install-prompt.md) into a Claude Code session.
- Claude Code full mirror: to reproduce the exact Claude setup on a fresh machine, paste the repo link into a fresh Claude session and ask for the full mirror install. The `full mirror` mode in [claude/install-prompt.md](claude/install-prompt.md) then copies the whole `claude/` config, including `settings.json`, the output style, rules, and hooks.
- Codex: paste [codex/install-prompt.md](codex/install-prompt.md) into a Codex session.
- Antigravity: paste [antigravity/install-prompt.md](antigravity/install-prompt.md) into an Antigravity session, or copy the plugin folder directly:

```bash
cp -r antigravity/boey-agent-config ~/.gemini/config/plugins/boey-agent-config
```

Model selection rationale and sources: [docs/model-routing.md](docs/model-routing.md). [MIT license](LICENSE).
