---
name: wiki-init
description: Set up a project wiki (wiki/index.md, wiki/log.md, wiki/SCHEMA.md) for a real, ongoing project. Use when starting a new ongoing project, when init-project (Claude) or project-agent-setup (Codex) runs, or when the user asks to add or port a project to the wiki.
---

# Set up a project wiki

The wiki is a folder of short, linked markdown pages that agents read instead of re-deriving context. Raw sources stay where they are; the agent maintains the wiki. Skip this for scratch folders, one-off questions and throwaway prototypes.

## Layout

```
wiki/
  SCHEMA.md     # rules for this project's wiki: raw sources, page types, who owns which fact
  index.md      # catalog: one line per page, read first every session
  log.md        # append-only: one entry per ingest, decision, update, query or lint
  <pages>.md    # topic pages, in subfolders when there are more than about 10 of a kind
```

## Steps

1. Confirm the project is ongoing, then ask the user for the 3–5 facts the files can't tell you (goal, deadline, constraints, what's off-limits). For an existing project, read the folder first (delegate the reading when you can).
2. List the raw sources: files the wiki summarises but never replaces, such as briefs, specs, data, source code, saved pages and trackers. Raw sources win any disagreement with a page.
3. Write `wiki/SCHEMA.md` (under ~60 lines):
   - Purpose of the project, in one line.
   - Raw sources: paths and what each is the authority for.
   - Page types: e.g. `decisions.md`, `glossary.md`, `<entity>/<slug>.md`, `history/`.
   - An ownership table: kind of fact → the page that owns it.
   - Project rules for pages: privacy limits, citation style, what never goes in the wiki (secrets, credentials, personal IDs).
4. Write `wiki/index.md`: frontmatter `updated:`, one line of purpose, then sections listing every page as `[path](path): one-line summary`. Keep it under ~100 lines; it's loaded into every session.
5. Write `wiki/log.md` with the heading, the entry format line `## [YYYY-MM-DD] <ingest|decision|update|query|lint> | <title>`, and a first entry `decision | Wiki created`.
6. Create only the pages you have real content for. Every fact cites its source: a relative link to the raw file, or `(user, YYYY-MM-DD)`.
7. Point the project's agent files at the wiki. Add this to the project CLAUDE.md and AGENTS.md (create AGENTS.md only if the project is used with Codex):
   > Project knowledge lives in `wiki/`. Read `wiki/index.md`, `wiki/SCHEMA.md` and the last five `wiki/log.md` entries before any task. Record confirmed facts with the wiki-record skill.
8. In a Git repo, ask whether the wiki should be committed (the usual choice) or excluded via `.git/info/exclude`.

## Page conventions
- Frontmatter: `updated: YYYY-MM-DD`, plus `sources:` when the page summarises raw files.
- A one-line summary under the title, then short bullets. End with `## Open conflicts` when sources disagree; quote both sides and don't resolve them yourself.
- No secrets, tokens or personal identifiers.
