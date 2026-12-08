---
name: review-changes
description: Main agent only. Use before editing code, layout, styling or a 3D scene, building a visual deliverable (slide deck, PDF, report layout), writing tests or choosing how to verify a change, and before reporting a delegated change as done. Holds the implementation review rules, the reviewer checklist, and verification rules.
---

# Review changes

## Implementation review

Review every delegated code change yourself before reporting it complete: inspect the
diff and scope, correctness, edge cases, conventions, and debug leftovers. Skip generated
files, lockfiles, binaries, and assets. Reuse the implementing agent for focused
targeted checks after review. For delegated non-visual code, the main agent's diff
review counts as the independent review. Run a separate non-editing reviewer for visual
or spatial changes, substantial visual deliverables (slide decks, PDFs, report layouts),
and logic, shared-code, or larger-than-80-line changes the main agent made itself.

Require one non-editing independent review when a change:

- changes layout, spacing, navigation, forms, interaction, 3D models/scenes, or other
  spatial presentation, including small spatial tweaks;
- touches logic such as calculations, dates, parsing, state, or data transforms, and the
  main agent made the change itself;
- changes code imported or called elsewhere, or exceeds about 80 changed lines, and the
  main agent made the change itself; or
- creates a user-facing interface or substantially changes a visual artifact such as a
  slide deck, PDF, document, spreadsheet, diagram, or marketing asset.

Skip independent review for trivial edits, copy-only changes, docs/comments, single
configuration values, and colour-only changes. A change can still need verification.

Before editing, note affected callers, imports, types, data shapes, shared state, visual
neighbors, and conventions. After editing, perform appropriate self-checks first, then
brief the reviewer with the request, changed files, affected areas, change type, test or
render instructions, and the checklist below. The reviewer must not edit. Choose one
reviewer by the main difficulty: Terra `medium` for visual/spatial work; Luna `max` for
routine code review; Sol `medium` or `high` when independent engineering judgment is the
main difficulty. A visual review may also inspect relevant code when that helps explain
a defect; reuse current evidence and do not repeat visual passes or add a second reviewer
unless the parts are independently useful.

Review checklist:

- Confirm the request is met without out-of-scope changes; affected touchpoints work;
  relevant empty, missing, boundary, and error cases are covered; conventions hold and
  no debug code remains.
- For layout, measure alignment and spacing against siblings and the existing scale;
  check overlap, overflow, clipping, and readability. For 3D, check intersections,
  grounding, scale, attachment points, and at least two views.
- For logic/data, trace realistic inputs and relevant boundaries, including dates,
  rounding, off-by-one, and empty collections; run covering tests. For UI behavior,
  inspect loading/error/empty states, keyboard/focus,
  accessible names, validation, and affected flows.
- For visual artifacts, check hierarchy, reference fidelity, missing content, crop,
  factual claims, and numbers against their sources or deterministic checks.

Use severity: blocker (wrong result, crash, data loss, breaks another feature, or request
not met); major (visible defect, likely edge case, or convention break likely to cause
bugs); minor (polish or preference). Fix blockers and majors and have the same reviewer
check them, for at most 2 rounds. After round 2, report unresolved blockers/majors rather
than starting a third. Re-reviews cover earlier blockers/majors and affected fixes; do
not reopen settled items or raise new minors. Report minors separately. Return actionable
findings with evidence and file/line or screen/state references; distinguish defects
from preferences. Verdict: **FAIL** on any blocker or major; **INCOMPLETE** if a check
needed to establish the requested outcome couldn't run; otherwise **PASS**. The main
agent adjudicates findings and assigns fixes. If INCOMPLETE, run the missing check or
report the gap to me.

## Verification (software projects)

Tests protect logic that can fail silently: calculations, dates, parsing, transforms,
tricky state, and the main flow. Do not add tests for static markup, styling, copy, simple
components, or anything that only repeats the implementation. Never add snapshot tests. On
prototypes/coursework, add tests only for relevant logic. Flag an existing test for
deletion if it merely repeats the implementation.

Use the narrowest appropriate checks that show the behavior works and directly affected
behavior has not regressed. Prefer typecheck/static analysis/lint,
then targeted tests, targeted DOM/Playwright assertions, and rendered inspection only
when needed. Do not rerun a passing check unless relevant code changes. Do not run the
full suite after every edit.

For frontend work, use visual/browser verification only when rendering or interaction
matters, the visual/responsive requirement changed, deterministic checks are insufficient,
or browser reproduction is needed. One targeted pass is the default; do one targeted
recheck after a defect. Test multiple viewport sizes only when responsiveness changed.
Keep visual inspection with Terra and deterministic browser checks with Luna. Escalate a
visual decision to the main agent only for product/architecture judgment, materially
ambiguous acceptance criteria, or a scope/design decision. Do not claim full accessibility
compliance; state what was and was not inspected.
