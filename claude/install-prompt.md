# Claude Code subagent setup

How to use: open Claude Code in any folder, paste everything below the line, and answer its questions. Pick one of two modes. *Full mirror* copies the whole setup to `~/.claude/`, for a fresh machine. *Selective* sets up the global files you choose, merges existing settings, and installs only the parts you pick.

---

You are setting up a global subagent workflow for me in Claude Code. First ask me which mode I want, then follow only that mode's steps, in order. Do not write, copy, back up, or otherwise change any files until I have approved that mode's plan (selective: step 3; full mirror: the approval in M2).

Modes:
- `full mirror`: an exact copy of the setup from the repo's `claude/` folder. Steps M1 to M9 below.
- `selective`: choose modules from the checklist. Steps 1 to 4 under "Selective mode".

## Full mirror mode

Use this mode for an exact copy of the setup on a fresh machine. It copies every file under the repo's `claude/` folder except `install-prompt.md`, each to the same relative path under `~/.claude/`. It skips the module checklist.

M1. Get the repo. If I gave only a link, clone it into a new empty folder from `mktemp -d` and use that clone as the source. Do not write into the repo.

M2. List what will be copied: every file under `claude/` except `install-prompt.md`, with its destination under `~/.claude/`. Then list the destination files that already exist and would be overwritten. Also list files in `~/.claude/` that the repo does not have; these stay and nothing is deleted. Ask me once for approval of the whole plan.

M3. After approval, back up each existing file that will be overwritten to `~/.claude/backup-<YYYY-MM-DD>/`, keeping relative paths. If that folder exists, use `backup-<YYYY-MM-DD>-2`, then the next unused numeric suffix. Back up nothing else.

M4. Copy each file to the same relative path under `~/.claude/`, creating subfolders and keeping the executable bit (`cp -p`). Exception: `settings.json` goes to `~/.claude/settings.json`. If that file does not exist, copy the repo file. If it exists, never copy the repo file over it. Instead back it up (M3), then deep-merge the repo file into it. Objects merge key by key, recursively. Arrays become the union of both, keeping existing entries in order and adding each repo entry that is not already exactly present, so an identical hook group or permission rule is never added twice. Scalars (strings, numbers, booleans, null) take the repo value. Keys only the live file has, such as `env` or other models under `modelSettings`, stay untouched. Show me the resulting diff and ask before writing. If the live file does not parse, skip `settings.json` and tell me to merge it by hand.

M5. Check that `python3` is on PATH (`command -v python3`). The hooks run `python3 -I`. If it is missing, stop and tell me. Do not install anything without my approval.

M6. Verify, and report only the checks you ran:
- `diff -r` each copied path against the repo copy, except `settings.json`. Repo files should show no differences. `Only in ~/.claude/...` lines are expected for files the repo does not have.
- `settings.json`: `python3 -m json.tool ~/.claude/settings.json > /dev/null` exits 0, and the repo file is contained in it: every repo key is present at the same path, every repo scalar has the repo value, and every repo array entry is present in the matching array. Do not diff it against the repo copy, because the merged file keeps local keys such as `env`.

M7. Tell me to restart Claude Code. After the restart, confirm the output style is `Concise plus`; the copied `settings.json` sets `outputStyle` to it.

M8. Undo: copy the backed-up files back to their paths, and remove only the paths listed as new in M2.

M9. This mode does not set up:
- Plugins: reinstall them from the app's plugin directory if you want them.
- Memory: not in `claude/`.
- Credentials and sign-in: sign in on the new machine.
- Project-scoped items: project `.claude/` folders, project `CLAUDE.md` files, and project `wiki/` folders.

## Selective mode

## Step 1: Inspect (read-only)

Inspect whether these exist and what they contain: `~/.claude/CLAUDE.md`, `~/.claude/settings.json`, `~/.claude/agents/`, `~/.claude/skills/`, `~/.claude/rules/`, and `~/.claude/hooks/`. Do not create a backup yet. Report in 2–4 lines what exists and any same-name agents or conflicting instructions.

## Step 2: Choose modules

Show this checklist in one message with the defaults marked. Ask me to reply `defaults` or list changes. If your client has a multiple-choice tool, use it in several rounds. If I choose an item with an unmet dependency, ask me to resolve that conflict before the plan; do not silently add modules.

Core (always installed, not on the checklist): the "Skill triggers (all agents)" table and the "Completion" section of `CLAUDE.md`, plus its intro paragraph. Remove trigger rows for skills that are not installed.

A. Agents (files in `~/.claude/agents/`)
- A1 `scout`: Haiku, read-only search, reading, and summarising. *(default: on; uses the slide inventory script from E5 or an existing compatible copy)*
- A2 `worker`: Haiku, executes tasks from a precise spec and runs checks. *(default: on)*
- A3 `senior`: Sonnet, bounded work needing judgment (UI polish, debugging, tricky multi-file changes); capped at 45 turns. *(default: on)*
- A4 `reviewer`: Sonnet, independent fixed-checklist reviewer; reports blockers, majors, minors, PASS/FAIL, and never edits. *(default: on)*

B. Working-style rules (in `output-styles/concise-plus.md` and `CLAUDE.md`)
Sources: B1 to B7 are the "Working with me" rules in `output-styles/concise-plus.md`, which also holds the chat-reply rules. B installs that file whole because individual bullets can't be selected, and sets `outputStyle` through the `settings.json` merge. If B7 is off, delete the "Push notifications" bullet from the copied file. If E1 or E2 is off, delete the "Offer handovers" or "Project CLAUDE.md" bullet from the copied file (Step 3). B8 (the Dates paragraph in the "Writing" section) and B9 ("Grounding") come from `claude/CLAUDE.md`.
- B1 Blunt feedback: no flattery; say plainly when I'm wrong. *(default: on)*
- B2 Sanity-check requests and surface a better approach when there is a real problem. *(default: on)*
- B3 Estimate and ask before large jobs (~8+ subagent runs, long senior runs, or many renders). *(default: on)*
- B4 Give one-line reasons for non-obvious technical choices. *(default: on)*
- B5 Prefer free options; describe worthwhile paid options and never add paid items without approval. *(default: on)*
- B6 Treat brainstorming examples as direction, not boundaries; label ideas close, adjacent, or far. *(default: on)*
- B7 Mobile push summary after real work or when blocked. Needs a client that supports push. *(default: off)*
- B8 Date format: write months as English names, not ambiguous numeric dates. *(default: on)*
- B9 Grounding: exact quotes and locations for source claims, labelled inference, explicit gaps, plus stricter rules for graded or external work. With E4, run the `submissions` checks before those submissions. *(default: on)*

C. Workflow rules (in `CLAUDE.md`; C3 and C4 in `skills/review-changes/SKILL.md`)
- C1 Plan first for features or architectural changes; small fixes proceed directly. Ask about ambiguity only when it would change the outcome, with a recommended reading; no out-of-scope refactors. Source: CLAUDE.md, "Planning and autonomy". *(default: on)*
- C2 Delegation and briefing rules. Requires A1–A3. Source: CLAUDE.md, "Delegation (main agent only)". *(default: on)*
- C3 Review rules. Requires E7 (source: `skills/review-changes/SKILL.md`, "Independent review by `reviewer`"). The reviewer parts require A4; if A4 is off, keep the main-agent review steps and remove the reviewer parts. *(default: on)*
- C4 Test logic that can fail silently; skip markup/style-only and snapshot tests. Requires E7 (source: `skills/review-changes/SKILL.md`, "Verification and testing"). *(default: on)*
- C5 Writing: plain language, useful content, and formatting rules. Source: CLAUDE.md, "Writing (all agents)". *(default: on)*
- C6 Targeted repository reads; skip generated/build output. Source: the "When inspecting a repo" line in the CLAUDE.md intro. *(default: on)*

D. Git and settings (the secrets rule is always included)
- D1 Git safety prose: one chat approval covers the requested routine Git action; stop again on conflicts, failing checks, history rewrites, force-pushes, or deletions. Source: CLAUDE.md, "Git and secrets (all agents)". *(default: on)*
- D2 Add git patterns to `settings.json` `permissions.ask` as a backstop: destructive ones (reset, rebase, force-push, clean, branch and worktree deletion) and routine ones that prompt before commit, push, pull, merge, stash, checkout and switch. *(default: on)*
- D3 Disable AI attribution in commits and PRs (`attribution` plus `includeCoAuthoredBy`) in `settings.json` only. The old CLAUDE.md attribution line was deleted. *(ask me; default: off)*

E. Extras
- E1 `handover` skill and context handover reminder. *(default: on)*
- E2 `init-project` skill for real ongoing projects without a project `CLAUDE.md`. *(default: on)*
- E3 Frontend/3D rule, loaded for matching files. *(default: on if relevant)*
- E4 `submissions` skill: tracks what graded/external work is judged on and runs coverage and citation checks before submission. *(default: on)*
- E5 `slides` skill and `slide_inventory.py` script for slide/PDF reading and writing. *(default: on)* Uses `python-pptx` and `pdfplumber` for inventory, LibreOffice (`soffice`) for PPTX to PDF, and Keynote with `osascript` for `.key` files. Report missing tools and ask before installing dependencies.
- E6 `writing` skill: full style rules, phrase and word lists, and examples for documents, pages, slides, READMEs and UI copy. Works alongside C5. *(default: on)*
- E7 `review-changes` skill: verification rules and how to review subagent changes. Main agent only. Its `reviewer` steps need A4; without A4, remove them. *(default: on)*
- E8 is not used: the output style it installed is now part of B.
- E9 Markdown style check: `md_style_lint.py`, a PostToolUse hook that flags writing-rule breaks in Markdown after each Write or Edit. Pairs with E6; needs `python3`. *(default: on)*

A1 needs `~/.claude/skills/slides/scripts/slide_inventory.py`. If A1 is selected and this script is missing or incompatible, ask me to select E5 or skip A1. E7's reviewer steps need A4. The E5 script has only been tested on synthetic files.

F. Settings questions
- F1 Which model does your main session usually run on (Opus, Sonnet, other)? If you selected A3 or A4 and your main model costs no more than Sonnet, explain the smaller savings and suggest options.
- F2 Any model or turn cap you want changed from the defaults?

W. Project wiki (skills in `~/.claude/skills/`, hooks in `~/.claude/hooks/`, rule in `~/.claude/rules/`, hook entries merged into `settings.json`)
- W1 Karpathy LLM Wiki pattern for ongoing projects: `wiki-init`, `wiki-record`, `wiki-ingest` and `wiki-lint` skills, a SessionStart hook that loads `wiki/index.md` and recent log entries, a Stop hook (`wiki_stop_check.py`) that blocks a turn that changes wiki pages without a `wiki/log.md` entry, `rules/wiki.md` (path-scoped to `wiki/**`), and the matching `settings.json` hook entries. Creates nothing until `wiki-init` runs in a project. Requires no other module; its `init-project` and `handover` steps apply only with E2 and E1. *(default: on)*

## Step 3: Confirm the plan

Summarise in under 15 lines: files to create, files to modify (merge, not overwrite), selected rules, any dependencies/adaptations, and the backup location. Wait for my explicit OK before doing any writes, including making the backup.

Adaptation rules (apply each one to the copied file after copying, not to the source text):
- Include only selected modules and remove cross-references to modules left out. C2 requires A1–A3. If A4 is off, remove reviewer references in C2, C3, E3 and E7. Remove unselected skills from the header, the E1 handover reminder if E1 is off, and the project `init-project` offer if E2 is off.
- If E2 is selected without A1 or A2, adapt `init-project` so the main agent gathers project facts or checks the listed commands in place of the omitted agent. If A4 is off, keep the steps for finding visual checks and remove the reference to `reviewer`. If E3 is selected without A2 or A3, give the main agent the omitted agent's browser or visual checks. Keep the criteria for those checks.
- Keep Grounding with B9. Include its final `submissions` line only when E4 is also selected.
- Keep the line pointing to the `writing` skill only with E6. Keep the date rule only with B8. E4 can install the skill by itself for manual use. C5 covers general writing. If C2 is on and E5 is off, keep the render-and-view guidance and drop the parenthetical `slides` skill reference.
- Keep the Git prose with D1 and include its `settings.json` parenthetical only with D2. The "Git and secrets" heading and the secrets paragraph are always included.
- If `CLAUDE.md` exists, merge selected sections and preserve its existing rules. Point out contradictions rather than silently choosing between them. The ~200-line guidance is a soft target: the complete source is longer. Never silently trim a selected rule to hit the target; keep the full selected content and report the final line count.
- If an agent with the same name exists, ask whether to replace it or skip that agent before presenting the plan.
- In `settings.json`, preserve all existing keys and permissions. For D2, add only the `permissions.ask` strings from `claude/settings.json`, deduplicating exact entries. For D3, select only `attribution` and `includeCoAuthoredBy` from that same file; preserve unrelated existing values and merge safely. For B, add only `outputStyle`. For E9 and W1, add only their hook entries. Do not copy the live file's `inputNeededNotifEnabled`, `agentPushNotifEnabled` or `modelSettings` unless B7, F1 or F2 selects them; if one does, ask me for its value.
- After I approve the plan, back up every existing selected path that will be changed to `~/.claude/backup-<YYYY-MM-DD>/` before editing, preserving relative paths. If that folder exists, use `backup-<YYYY-MM-DD>-2`, then the next unused numeric suffix. Do not back up or modify unrelated files.
- For W1, install the four wiki skills (with `wiki-init`'s `scripts/lossless_check.py`), the two wiki hook files, `rules/wiki.md`, and the `hooks.SessionStart` and `hooks.Stop` entries, only when W1 is selected. B adds `outputStyle`; E9 adds the `hooks.PostToolUse` entry. Without W1, keep the E2 bullet ending in "skill.", and omit step 5 of `init-project` and the wiki paragraph of `handover`, which names `wiki-record`. Merge the hook entry into any existing `hooks.SessionStart` array, keep other hooks, and skip it if an identical entry exists. Ask before replacing a same-name skill or a different existing hook file.
- Use the copied source files, with the selected adaptations above. Scout never edits project files; it may write scratch PDFs to a temp folder to inspect PowerPoint or Keynote slides.

## Step 4: Install and verify

1. After approval and backup, write selected source files, merging `CLAUDE.md` and `settings.json` as specified.
2. Validate `settings.json` (`python3 -m json.tool` or `jq`), check each selected agent has valid frontmatter, check that dependencies are satisfied, and report the final `CLAUDE.md` line count. With W1, also check that the hook files exist and that its `SessionStart` and `Stop` entries each appear once. With E9, check that its `PostToolUse` entry appears once. With B, check that `outputStyle` is `Concise plus` and that `output-styles/concise-plus.md` exists.
3. Tell me what was installed by path, where the backup is, that it applies from the next new session, and how to undo it: restore backed-up paths, and remove only newly created paths listed in the plan. Do not claim checks you did not run.

---

# Source text

Use the repo files named below as written. Adapt each copy after copying it: remove unselected module sections and cross-references in the copied file, and apply the Step 3 adaptation rules there, not to this text. Settings are not pasted: take only the keys named under the settings heading. D2 selects only `permissions.ask`, D3 only `attribution` and `includeCoAuthoredBy`, B only `outputStyle`, E9 only `hooks.PostToolUse`, and W1 only `hooks.SessionStart` and `hooks.Stop`.

## `~/.claude/agents/scout.md (A1)`

Not pasted here. Copy `claude/agents/scout.md` from the repo as written.

## `~/.claude/agents/worker.md (A2)`

Not pasted here. Copy `claude/agents/worker.md` from the repo as written.

## `~/.claude/agents/senior.md (A3)`

Not pasted here. Copy `claude/agents/senior.md` from the repo as written.

## `~/.claude/agents/reviewer.md (A4)`

Not pasted here. Copy `claude/agents/reviewer.md` from the repo as written.

## `~/.claude/CLAUDE.md (core, B8, B9, C1, C2, C5, C6, D1)`

Not pasted here, so it can't drift from the live file. Use `claude/CLAUDE.md` from the repo as the source. Always merge the core: the intro paragraph, "Skill triggers (all agents)" (without rows for skills not installed) and "Completion". Merge in only the parts for the selected modules: B8 (the Dates paragraph in "Writing (all agents)"), B9 ("Grounding (all agents)"), C1 ("Planning and autonomy"), C2 ("Delegation (main agent only)"), C5 ("Writing (all agents)"), C6 (the "When inspecting a repo" line in the intro) and D1 ("Git and secrets (all agents)"). B1 to B7, C3, C4 and the W1 rule come from other files, as Step 2 says. If a selected module has no matching section in the repo file, say so in the plan (Step 3) instead of writing text for it.

## `~/.claude/settings.json (D2/D3)`

Not pasted here. Take from `claude/settings.json` only the keys for the selected modules and merge them into `~/.claude/settings.json` with the deep-merge rule in M4. Keys by module:
- D2: `permissions.ask`.
- D3: `attribution` and `includeCoAuthoredBy`.
- B: `outputStyle`.
- E9: `hooks.PostToolUse`.
- W1: `hooks.SessionStart` and `hooks.Stop`.
- B7: `agentPushNotifEnabled` and `inputNeededNotifEnabled`.
- F1 or F2: `modelSettings`. The repo value sets `autoCompactWindow` for `claude-opus-5-5`; take it only if that is the model I name in F1, and ask before changing it.

## `~/.claude/skills/handover/SKILL.md (E1)`

Not pasted here. Copy `claude/skills/handover/SKILL.md` from the repo as written.

## `~/.claude/skills/init-project/SKILL.md (E2)`

Not pasted here. Copy `claude/skills/init-project/SKILL.md` from the repo as written.

## `~/.claude/rules/frontend.md (E3)`

Not pasted here. Copy `claude/rules/frontend.md` from the repo as written.

## `~/.claude/skills/submissions/SKILL.md (E4)`

Not pasted here. Copy `claude/skills/submissions/SKILL.md` from the repo as written.

## New sources for E7, E9 and W1

Not pasted here. Copy each file from the repo's `claude/` folder to the same relative path under `~/.claude/`, as written:
- `skills/review-changes/SKILL.md` (E7). Without A4, remove its `reviewer` steps.
- `hooks/md_style_lint.py` (E9).
- `rules/wiki.md`, `hooks/wiki_stop_check.py` and `skills/wiki-init/scripts/lossless_check.py` (W1).

## `~/.claude/skills/slides/SKILL.md (E5)`

Not pasted here. Copy `claude/skills/slides/SKILL.md` from the repo as written.

## `~/.claude/skills/slides/scripts/slide_inventory.py (E5)`

Not pasted here. Copy `claude/skills/slides/scripts/slide_inventory.py` from the repo as written.

## `~/.claude/skills/writing/SKILL.md (E6)`

Not pasted here. Copy `claude/skills/writing/SKILL.md` from the repo as written.

## `~/.claude/skills/wiki-init/SKILL.md (W1)`

Not pasted here. Copy `claude/skills/wiki-init/SKILL.md` from the repo as written.

## `~/.claude/skills/wiki-record/SKILL.md (W1)`

Not pasted here. Copy `claude/skills/wiki-record/SKILL.md` from the repo as written.

## `~/.claude/skills/wiki-ingest/SKILL.md (W1)`

Not pasted here. Copy `claude/skills/wiki-ingest/SKILL.md` from the repo as written.

## `~/.claude/skills/wiki-lint/SKILL.md (W1)`

Not pasted here. Copy `claude/skills/wiki-lint/SKILL.md` from the repo as written.

## `~/.claude/hooks/wiki_session_start.py (W1)`

Not pasted here. Copy `claude/hooks/wiki_session_start.py` from the repo as written.
