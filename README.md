# Agent config

My instructions, subagents and skills for [Claude Code](claude/CLAUDE.md) and [Codex](codex/AGENTS.md).

## What the setup fixes

Most rules here exist because an agent got something wrong by default.

- **Agents agree too easily**: They're told to be blunt, sanity-check requests, and say so before building a bad idea.
- **The main model is the expensive one**: It plans, decides and reviews; cheaper subagents do the searching, reading, editing and test runs.
- **Agents are bad judges of their own work**: Delegated changes get read before they're reported done, and anything visual or logic-heavy goes to a separate reviewer.
- **Agents make up what sources say**: Any claim about a doc, brief or codebase needs an exact quote and location, and guesses are labelled as guesses.
- **AI writing is padded:** A short writing section asks for the answer first and bans filler; a `writing` skill holds the full phrase and word lists for longer documents.
- **Agents act without asking**: Every commit, push, merge or branch switch needs a yes in chat, and secrets never get printed or committed.

Both setups share these rules, but differ in which models do the work.

## Claude Code

| Agent | Model | Does |
| --- | --- | --- |
| Main | Your pick | Plans, makes decisions, reviews |
| `scout` | Haiku | Finds and reads files, docs and web pages |
| `worker` | Haiku | Edits from an exact spec, runs builds and tests |
| `senior` | Sonnet | Bounded work that needs judgment: UI polish, debugging, writing |
| `reviewer` | Sonnet | Reviews changes it didn't make; never edits |

Skills: [handover](claude/skills/handover/SKILL.md) (hand off to a fresh chat), [init-project](claude/skills/init-project/SKILL.md) (draft a project `CLAUDE.md`), [citation-audit](claude/skills/citation-audit/SKILL.md) (check citations before submitting), [slides](claude/skills/slides/SKILL.md) (read and write decks), [writing](claude/skills/writing/SKILL.md) (style rules for documents, pages and slides).

Also in [`claude/`](claude/): a [frontend rule](claude/rules/frontend.md) and a [settings example](claude/settings.example.json) that prompts before destructive Git commands. This runs on Claude Pro with no extra paid usage.

One known gap: a trailing force flag (`git push origin main --force`) gets past the settings patterns, so only the written rule catches it.

## Codex

| Agent | Model | Does |
| --- | --- | --- |
| Main | Sol `medium` | Plans, makes decisions, reviews |
| Subagents | Luna | Search, commands, scoped edits, routine review |
| | Terra | Visual and app work, longer drafts |
| | Sol | Complex engineering, architecture, hard review |
| | Astra | Rare read-only critique, only with approval |

Also in [`codex/`](codex/): a [config example](codex/config.example.toml), [Git rules](codex/rules/default.rules) with [test cases](verification/git-policy-cases.json), and [skills](codex/skills/) for handovers, project setup, citation audits and writing.

## Project wiki

Long projects lose context between sessions: each new chat re-reads raw files or relies on a handover file that goes stale. Both setups use Andrej Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) pattern instead. The agent keeps a `wiki/` folder of short, linked markdown pages built from the project's raw sources, so knowledge builds up instead of being rediscovered. The gist calls the wiki "a persistent, compounding artifact".

Each ongoing project gets three files in `wiki/`:

| File | Holds |
| --- | --- |
| `index.md` | Catalog of pages, read first every session; kept under ~100 lines |
| `log.md` | Append-only history, one `## [YYYY-MM-DD] <ingest\|decision\|update\|query\|lint> \| <title>` entry per change |
| `SCHEMA.md` | The project's raw sources, page types, which page owns which kind of fact, and project rules |

Rules added on top of the gist:

- Raw sources win. When a page disagrees with its source, the page gets fixed; the source is never edited.
- In wiki projects a handover is a log entry with `Next:` bullets, not a new file.
- The main agent reads and records. Subagents get page paths and report facts back.
- Scratch folders and one-off tasks get no wiki. Existing projects are ported only on request.

### What's global and what's per project

Global (installed once, in both `claude/` and `codex/`):

- Four skills: `wiki-init` (set up a project's wiki), `wiki-record` (record a confirmed fact or decision and log it), `wiki-ingest` (turn a new source into pages), `wiki-lint` (check pages against sources, links, orphans and staleness). The Claude and Codex copies are identical, so one `SCHEMA.md` works for both tools.
- A SessionStart hook ([`wiki_session_start.py`](claude/hooks/wiki_session_start.py)) that prints `wiki/index.md` and the last five log entries when a session starts, and nothing in folders without a wiki. It's the one part that runs automatically; the rest are instructions. Subagents don't get it, which is why they're briefed with page paths.
- A "Project wiki" section in `CLAUDE.md` and `AGENTS.md`, plus wiki steps in the `handover`, `init-project` and `project-agent-setup` skills.

Per project (created by `wiki-init`, never in this repo): the `wiki/` folder and its pages.

Optional per-project add-on: a PreToolUse hook that blocks Write and Edit on raw source files, so the agent can only change wiki pages. It's worth adding when raw files are records you never want rewritten.

To keep the two skill copies in sync, run `diff -r claude/skills/wiki-init codex/skills/wiki-init` (and the same for the other three) after editing either.

## Using it

For Claude Code, paste [install-prompt.md](claude/install-prompt.md) into a session. It shows a plan and waits for your approval before writing anything.
For Codex, paste the [Codex install prompt](codex/install-prompt.md) into a session to choose modules and approve the install plan.

Why each model and effort level was picked, with sources: [docs/model-routing.md](docs/model-routing.md).

[MIT license](LICENSE).
