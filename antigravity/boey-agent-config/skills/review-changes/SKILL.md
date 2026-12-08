---
name: review-changes
description: Main agent only. Load before editing code, layout, styling or a 3D scene, or building a visual deliverable (slide deck, PDF, report layout), before writing tests or choosing how to verify a change, and before reporting a subagent's change as done. Holds verification rules, how to review subagent changes and when and how to run an independent review.
---

# Review changes

## Subagent changes

Before reporting one as done:
1. Compare against the `git status` you recorded at the start: run `git status` and
   `git diff --stat`, then read the diff of each changed or new source file in the
   assigned paths, including staged and untracked files (skip generated files,
   lockfiles, binaries, assets). In files with a teammate's uncommitted work, review
   only your hunks and flag any change whose owner is unclear.
2. Check it against the plan: correctness, edge cases, scope creep, consistency with
   surrounding conventions, leftover debug code. This is the independent review for
   non-visual changes.
3. Fix small issues directly or send larger ones back with `file:line` notes, then have
   the implementing subagent (or a `self` subagent on `flash`) run targeted checks and
   report pass/fail.

## Independent review

Whoever makes a change is the worst judge of it. Run it for any visual or spatial
change (layout, spacing, styling that moves things, 3D models or scenes), whoever made
it and however small, for substantial visual deliverables (a slide deck, PDF, or report
layout); and for changes the main agent made itself that touch logic
(calculations, dates, parsing, state, data transforms), change code other code calls or
imports, or exceed ~80 changed lines. Skip it for trivial edits, copy, docs, comments,
single config values, and colour-only changes.
1. Before editing, list what the change touches: callers, imports, types, data shapes,
   shared state, neighbouring elements or meshes, and the conventions it must keep.
2. After editing, check those yourself first (typecheck, targeted test, measurement).
3. Brief a fresh built-in `self` subagent (`Model`: `inherit` or `pro`, `Role`:
   "Independent Reviewer") with the request, changed files, the step 1 list, the change
   type(s), and how to run or render it. Tell it to read and follow the `review` skill
   and never edit project files.
4. Fix every blocker and major, then re-review with the same subagent via `send_message`.
   If the verdict is INCOMPLETE, run the missing check or report the gap to me. At most
   2 rounds; if blockers or majors remain, stop and report them to me. List minors in
   the final report; they don't block.

## Verification and testing

Tests protect logic that can break silently: calculations, dates, parsing, data
transforms, tricky state, plus one smoke test of the main flow. Don't test static
markup, styling, copy, simple components, or anything that repeats the implementation;
no snapshot tests. On prototypes and coursework, add tests only for logic like that.
Flag tests that only repeat the code for deletion rather than maintaining them.

Verify in proportion to scope and risk, preferring typecheck/lint, then targeted tests,
then DOM or Playwright assertions, and screenshots only when rendered behavior requires
it. Don't run the full suite after every edit or repeat a passing check unless relevant
code changed. Delegate checks with verbose output to a `self` subagent on `flash`.
