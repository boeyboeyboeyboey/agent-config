---
name: wiki-lint
description: Health-check a project wiki against its raw sources and itself. Use when the user asks to check, refresh or clean up the wiki, before a milestone, or about weekly on active projects.
---

# Lint the wiki

Report first. Fix only mechanical problems without asking; facts change only with the user's confirmation.

## Checks
1. Raw vs wiki: for each raw source in `wiki/SCHEMA.md`, sample the facts that pages cite and confirm they still match. List raw files changed since the citing page's `updated:` date.
2. Links: every relative link in `wiki/**/*.md` resolves.
3. Index: every page is listed in `wiki/index.md`, and every listed page exists (no orphans, no dead entries).
4. Staleness: pages on active topics whose `updated:` date is older than 14 days.
5. Gaps: concepts mentioned on several pages that have no page of their own; missing cross-links.
6. Conflicts: collect every `## Open conflicts` item into one list for the user.
7. Privacy: grep for secrets, tokens, emails, phone numbers and personal IDs.
8. Size: `wiki/index.md` over ~100 lines, or any page over ~200 lines, gets a proposal to split it.
9. Project-specific checks listed in `wiki/SCHEMA.md`.

Delegate the reading and the scripted checks when the harness supports subagents.

## Output
A table: check, page, problem, proposed fix, with mechanical fixes (links, index entries) marked. After the user says yes, apply them, then log `## [YYYY-MM-DD] lint | <n> findings, <m> fixed`.
