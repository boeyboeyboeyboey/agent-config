---
trigger: glob
globs: "wiki/**, **/wiki/**"
---

# Project wiki

Ongoing projects keep their knowledge in `wiki/` (Karpathy's LLM Wiki pattern): short,
linked pages the agent maintains, built from raw sources that stay where they are.
- If `wiki/index.md` exists, read it, `wiki/SCHEMA.md` and the last five `wiki/log.md`
  entries before any task (a SessionStart hook loads the index and log for the main
  agent). Open only the pages the task needs. Brief subagents with page paths, not
  pasted context.
- The main agent reads and records. Subagents get page paths in their brief, report
  new facts back, and edit wiki pages only when that is their assigned task.
- Raw sources win. When a page and a raw source disagree, fix the page or list the
  conflict on it; never edit a raw source to match the wiki.
- Keep it current: record every confirmed fact, decision or correction with
  `wiki-record`, take in new sources with `wiki-ingest`, and check drift with
  `wiki-lint`. In wiki projects a handover is a `wiki/log.md` entry, not a new file.
- New ongoing projects get a wiki via `wiki-init`. Scratch folders and one-off tasks
  don't. Existing projects are ported only when I ask.
