---
name: submissions
description: Track what graded or external work is judged on, and check the work against it before it goes out. Use when setting up a project with graded or external deliverables (right after wiki-init writes SCHEMA.md), when a brief, rubric, staff email or advice, feedback, model answer or senior's tip arrives, before drafting a deliverable, before submitting one, and for citation audits. Not for ungraded internal notes.
---

# Submissions

All wiki edits go through the `wiki-ingest` skill (new sources) or `wiki-record`
(everything else). Never edit a raw source. For decks, scans and lecture PDFs, extract
the text, then view image-only pages directly; text search misses them.

## Source tiers

| Tier | Sources | Weight |
|---|---|---|
| 1 Binding | Assignment or project brief, rubric or marking scheme, submission instructions, course outline, official announcements. For external work: the job post, call for proposals or client brief. | Requirements. Must be met. |
| 2 Staff guidance | Professor, TA, supervisor or client advice: emails, forum replies, consultation notes, remarks in class, FAQs, feedback on earlier work. | Treat as a requirement unless it conflicts with tier 1. |
| 3 Exemplars | Model answers, example or past high-scoring submissions, templates. | Shows the expected standard, structure and depth. Never a requirement. Never copy wording. |
| 4 Informal | Seniors, classmates, past students, online posts. | Hints only. Lowest weight. |

Ranking rules:
- A higher tier wins a conflict. One exception: a dated, written tier 2 clarification
  from whoever sets or grades the work beats tier 1 on the specific point it answers.
- Within a tier: written beats relayed by word of mouth, the grader beats other staff,
  later beats earlier.
- Record the date and course run (semester, instructor) of every tier 3 and 4 source.
  Flag any from a different run; the rubric or brief may have changed since.
- Don't resolve conflicts yourself. List both sides, quoted, under `## Open conflicts`
  on the register, say which side the ranking favours, and draft a question the user
  can send to staff.

AI-use policies and declarations stay out of the register and the checks. The user
checks those by hand.

## The register

`wiki/requirements.md` owns "what the work is judged on". Add its row to the ownership
table in SCHEMA.md and its line to index.md when you create it. Add a Tier column to
the raw-sources table in SCHEMA.md.

Page layout:
- Frontmatter `updated:` and `sources:`, as for any wiki page.
- A section "All deliverables" for course-wide rules, then one section per
  deliverable, headed with its deadline and submission method.
- In each section, one table:

| ID | Requirement (quoted) | Source | Tier | Kind | Marks |
|---|---|---|---|---|---|

- ID: R1, R2 and so on, never reused, so checks and log entries can refer to rows.
- Requirement: the source's exact words in quotes. No quote, no row. Advice the user
  relays verbally is cited `(user, YYYY-MM-DD)` with the speaker's role.
- Source: relative link to the raw file plus page, slide or line. For emails, the
  sender's role and the date.
- Kind:
  - `hard`: measurable (word or page limit, format, file name, template, citation
    style, deadline, submission method).
  - `graded`: a rubric criterion. Quote the top band descriptor.
  - `guidance`: tier 2 advice.
  - `pattern`: what the tier 3 exemplars do (structure, depth, length of sections).
  - `tip`: tier 4.
- End the page with `## Open conflicts` and `## Questions for staff` (wording ready to
  send).
- Record staff and seniors by name and role only. No email addresses or phone numbers.

## At project setup

Run once `wiki-init` has written SCHEMA.md, for any project with graded or external
deliverables.
1. Ask the user once which of these exist, and for each deliverable and deadline:
   brief, rubric, submission instructions, course outline, staff emails or forum
   posts, consultation notes, model answers or examples, templates, seniors' advice.
   If there is no rubric, add "Is there a rubric?" to Questions for staff.
2. Ingest each with `wiki-ingest`. Save pasted text (an email, a senior's message) as
   a raw file first, as `wiki-ingest` requires.
3. Build the register and update SCHEMA.md and index.md as above.
4. Log with `wiki-record`: `decision | Requirements register created`.

## When a new source arrives

1. Ingest it with `wiki-ingest` and give it a tier.
2. Add or change register rows. Check them against existing rows for conflicts.
3. If drafting has started, list the sections the change affects and tell the user.

## While drafting

- Read a section's register rows before writing it.
- Use exemplars for structure and depth only. Never copy wording from them or from
  seniors' past work.
- Citations in graded or external work:
  - If the source doesn't say it, narrow, replace, or remove the claim. Keep it as our
    own inference only when its premises are supported and cited. Never attribute a
    combination of separate points to one source.
  - If a source quotes someone else, cite the original or write "as cited in".
  - Label checks precisely: "exists/listed", "abstract only", or "claim matched to
    quote". Never plain "verified". Treat inherited labels as unconfirmed for final
    work.

## Before submitting

Run checks 1 to 4, then steps 5 to 8.
1. Register current: ask the user whether any emails, announcements or advice arrived
   since the register's `updated:` date, and list raw requirement files changed since
   then. Ingest anything new first.
2. Hard requirements: measure each `hard` row with a command (word count with the
   brief's exclusions, page count, file type and name, citation style). Report the
   measured value next to the limit. Never estimate.
3. Coverage: brief a fresh-context (`fork_turns = "none"`), read-only subagent that did
   not write the deliverable: Luna `max`, or Sol `medium` when judging the work needs
   substantial independent judgment. Give it the register, the deliverable and any
   exemplars. Tell it to ignore report caps and return one row per requirement: ID,
   where the deliverable meets it (section, page or slide), the deliverable's words
   quoted, verdict (met, partly, missing, contradicts) and what's missing. For `graded`
   rows it adds the band the work most likely reaches, quoting the band descriptor,
   labelled as an estimate. For `pattern` rows it compares structure and depth with the
   exemplar.
4. Citations: run the citation audit below.
5. Check the subagents' quotes yourself for every high-risk row: tier 1 rows not marked
   met, and citations to the grader's own material.
6. Propose a fix for each gap. Don't apply fixes to a document the user hasn't asked
   you to edit. In group work, report gaps in teammates' sections and don't edit them.
7. Give the user one report, ordered: failed hard requirements, tier 1 gaps, open
   conflicts and unanswered staff questions, citation problems, then tier 2, 3 and 4
   rows. Ask them to read the quote column for high-risk rows before submitting, and
   end with a reminder to check the AI-use policy by hand.
8. Log with `wiki-record`: `update | Submission check: <deliverable>`, with counts per
   verdict and one bullet per open item.

## After feedback or grades

Ingest the feedback as tier 2 and add rows for any later deliverable it applies to.

## Citation audit

1. List every cited claim in scope with its source and cited page, slide, or section.
   When one citation covers several assertions, check each and give a verdict for the
   full claim. Treat claims attributed to the grader's or recipient's own material
   as high risk.
2. Read the cited passage in the supplied file or retrieve the source through available,
   authorized tools. For evidence in a slide, scan, or figure, inspect the relevant
   rendered page. Record the pages inspected and any limits such as abstract-only access
   or an unavailable source.
3. Capture a short exact excerpt and its location for each verdict. Use **supported**
   when the evidence covers the full claim, **partly supported** when it covers only
   some assertions or qualifications, and **not supported** when the checked source
   fails to support the claim. Use **unverified** when access or coverage is insufficient
   to decide. Check numbers, attribution, scope, and caveats. If a claim combines
   separate findings, flag the connection as an inference unless the source makes it.
   If the cited work quotes another author, cite the original when checked or mark the
   attribution as "as cited in."
4. For a high-risk audit, use a fresh, read-only non-author reviewer subagent who did not
   draft the document when delegation is available and authorized. Give them the claims,
   sources, and expected coverage, and tell them to ignore report caps and return one row
   per citation: claim, verbatim quote, page or slide, verdict, and what they couldn't
   check. The main agent checks the supporting passages for every high-risk
   claim directly. If no reviewer can run, perform the check directly and report coverage.
5. Report a table with claim, source and location, excerpt, verdict, and proposed fix.
   Put high-risk and unsupported claims first. Label a claim "matched to quote" only
   when an excerpt you checked directly supports the full claim. Suggest precise fixes
   such as correcting a locator, or narrowing, replacing, or removing the claim. Keep it
   as the team's own inference only when its premises are supported and cited. Call
   out high-risk excerpts for the user to check before submission. Apply edits only
   within the user's requested scope. In a full pre-submission check, these rows go
   into the single report in step 7 above.
