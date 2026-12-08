---
name: wiki-record
description: Load before editing any file in wiki/ (by write_file, edit_file or a script), in any project with wiki/index.md, unless wiki-ingest or wiki-lint is already handling the edit. Records a confirmed fact, decision, correction or progress update on its owning page and logs it. Also use whenever the user confirms or corrects something, approves wording or a design, finishes a milestone, or asks for a handover.
---

# Record in the wiki

The wiki is maintained, not rebuilt. Each confirmed change lands on the page that owns it and gets one log line.

1. Only record what the user confirmed or what a raw source shows. Never record a guess as fact.
2. Find the owning page in `wiki/SCHEMA.md`'s ownership table. If no page owns this kind of fact, create one and add it to `wiki/index.md` (one line).
3. Edit the page, update `updated:`, and cite the source: `(user, YYYY-MM-DD)` or a relative link to the raw file.
   - If the fact contradicts the page, replace the old claim. Keep a one-line "was X until DATE" only when the history matters.
   - If it contradicts a raw source, add it to the page's `## Open conflicts` and ask the user.
4. User corrections about how agents should work or write go on the project's preferences page if the schema has one. Corrections that apply to every project belong in the user's global instructions or memory, not the wiki: propose that change to the user.
5. Append to `wiki/log.md`:
   ```
   ## [YYYY-MM-DD] <update|decision|ingest|query> | <short title>
   - <page>: <what changed>
   ```
6. For a milestone or handover, add `Next:` bullets to the log entry: the exact next step, open work as small stages with pass criteria, and what isn't verified. This replaces a separate handover file in wiki projects.
7. Never write secrets, tokens or personal identifiers to the wiki.
