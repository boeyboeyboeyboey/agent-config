---
name: wiki-ingest
description: Add a new source (document, page, dataset, brief, meeting notes, code area) to the project wiki. Use in any project with wiki/index.md when the user adds or points to a new source and wants it taken in, summarised or filed.
---

# Ingest a source into the wiki

1. Keep the source as raw: save it under the project's raw-source location from `wiki/SCHEMA.md` if it isn't already there. Never edit it afterwards.
2. Read it, or delegate the reading for long sources and ask for a distilled report with quotes and locations. Tell the user the 3–5 key takeaways and anything that contradicts the wiki.
3. Write or update a summary page for the source (as the schema says), with a link to the raw file. If the source sets or advises on what a deliverable is judged on (brief, rubric, submission instructions, staff email or advice, feedback, model answer, senior's tip), also read `~/.agents/skills/submissions/SKILL.md` to give it a tier and update `wiki/requirements.md`.
4. Update every page the source affects: entities, concepts, decisions, comparisons. One source often touches 5–15 pages; touch only the ones with real new facts.
5. Add contradictions to the affected pages' `## Open conflicts`, quoting both sides.
6. Add new pages to `wiki/index.md` and update summaries whose meaning changed.
7. Append to `wiki/log.md`: `## [YYYY-MM-DD] ingest | <source title>` with one bullet per page touched.
8. Ingest one source at a time with the user watching, unless they ask for a batch.

Good answers to the user's questions can be filed back too: if a query answer will be useful again (a comparison, an analysis), save it as a page, index it, and log `query | <title>`.
