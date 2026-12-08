# Antigravity setup

How to use: open Antigravity in any folder, paste everything below the line, and answer its questions. Pick one of two modes. Full mirror copies the whole `antigravity/boey-agent-config/` plugin into `~/.gemini/config/plugins/boey-agent-config/`. Selective inspects what you have, lets you pick modules A to E from the repo, and adapts cross-references for omitted modules.

---

You are setting up my global Antigravity workflow plugin from the `antigravity/boey-agent-config/` folder in this repo. First ask me which mode I want, then follow only that mode's steps in order. Do not write, copy, back up, or otherwise change any files until I have approved that mode's plan (full mirror: M2; selective: Step 3).

Modes:
- `full mirror`: an exact copy of `antigravity/boey-agent-config/` to `~/.gemini/config/plugins/boey-agent-config/`. Steps M1 to M8 below.
- `selective`: choose modules from the checklist and read each source file from `antigravity/boey-agent-config/` in the repo. Steps 1 to 4 under "Selective mode".

## Full mirror mode

Use this mode for an exact copy of the plugin. It copies every file under `antigravity/boey-agent-config/` in the repo to the same relative path under `~/.gemini/config/plugins/boey-agent-config/`. It skips the module checklist.

M1. Get the repo. If I gave only a link, clone it into a new empty folder (for example with `mktemp -d`) and use that clone as the source. Do not write into the repo.

M2. List what will be copied: every file under `antigravity/boey-agent-config/`, with its destination under `~/.gemini/config/plugins/boey-agent-config/`. Check whether `~/.gemini/config/plugins/boey-agent-config/` already exists and list any files that would be replaced or removed. Ask me once for approval of the whole plan.

M3. After approval, if `~/.gemini/config/plugins/boey-agent-config/` already exists, back up the existing plugin folder to `~/.gemini/config/plugins/backup-boey-agent-config-<YYYY-MM-DD>/`. If that backup folder exists, use `backup-boey-agent-config-<YYYY-MM-DD>-2`, then the next unused numeric suffix. Preserve unrelated plugins and settings in `~/.gemini/config/`.

M4. Copy `antigravity/boey-agent-config/` directly into `~/.gemini/config/plugins/boey-agent-config/`, creating subfolders as needed and preserving relative paths.

M5. Check that `python` is on `PATH`. The hooks in `hooks.json` run `python -I`. If it is missing, stop and tell me. Do not install anything without my approval.

M6. Verify, and report only the checks you ran:
- Compare every file under `~/.gemini/config/plugins/boey-agent-config/` against `antigravity/boey-agent-config/`. Repo files should show no differences.
- Parse `plugin.json` and `hooks.json` as valid JSON (`python -m json.tool`).
- From `~/.gemini/config/plugins/boey-agent-config/`:
  - Pipe `{"toolCall":{"args":{"CommandLine":"git status"}}}` to `python -I hooks/git_guard.py` (expect `"decision": "allow"`) and `{"toolCall":{"args":{"CommandLine":"git -C /repo push --force origin main"}}}` (expect `"decision": "force_ask"`).
  - Pipe `{}` to `python -I hooks/wiki_session_start.py` (expect `{}` and exit code 0).
  - Pipe `{}` and `{"continuationActive": true}` to `python -I hooks/wiki_stop_check.py` (expect `{}` and exit code 0 for each).

M7. Tell me what was installed, where the backup is (if any), that changes apply from the next new Antigravity session, and how to undo: remove `~/.gemini/config/plugins/boey-agent-config/` and restore the backup folder if one was created.

M8. This mode does not set up unrelated plugins, `~/.gemini/config/config.json`, credentials, or project-scoped `.agents/` and `wiki/` folders.

## Selective mode

## Step 1: Inspect (read-only)

Inspect `~/.gemini/config/plugins/boey-agent-config/` and `~/.gemini/config/config.json` without changing anything. Report in 2 to 4 lines what exists (`plugin.json`, `hooks.json`, `rules/`, `skills/`, `hooks/`), any existing files that would be replaced, and whether `python` is available on `PATH`.

## Step 2: Choose modules

Show this checklist in one message with the defaults marked. Ask me to reply `defaults` or list changes. If I pick an option with an unmet dependency, ask me how to resolve it before drafting the plan; do not silently add modules.

A. Plugin manifest
- A1 `plugin.json`: plugin metadata for `boey-agent-config`. *(default: on)*

B. Rules
- B1 `rules/AGENTS.md`: working-style rules, chat reply rules, git and secrets policy, subagent routing for built-in `research`, `browser`, and `self`, writing, grounding, and skill triggers. *(default: on)*
- B2 `rules/frontend.md`: UI layout, responsive, and 3D checks rule (points to `review-changes`). *(default: on)*

C. Git safety hook
- C1 `hooks/git_guard.py` + `hooks.json` `PreToolUse` entry: matches destructive git commands (`push --force/-f/--force-with-lease/--force-if-includes`, `reset --hard`, `clean -f/-fd`, `rebase`, `branch -D/-f/--force`, `worktree remove/prune`), including after `-C`/`-c`/`--no-pager`, in chained commands, or inside `sh`/`bash`/`zsh`/`cmd`/`powershell`/`pwsh` wrappers, and returns `force_ask`. Ships with `"enabled": false` in `hooks.json` because Antigravity's `PreToolUse` contract has no pass-through decision, so returning `{"decision": "allow"}` for non-matching commands auto-approves non-git `run_command` calls when enabled. *(default: on, disabled in `hooks.json`; requires `python`)*

D. Project wiki
- D1 `rules/wiki.md` (`trigger: glob` for `wiki/**, **/wiki/**`), `wiki-init` (with `scripts/lossless_check.py`), `wiki-record`, `wiki-ingest`, `wiki-lint`, `hooks/wiki_session_start.py`, `hooks/wiki_stop_check.py`, and `hooks.json` `SessionStart` + `Stop` entries: Karpathy LLM Wiki pattern for ongoing projects. `wiki_stop_check.py` blocks ending a turn when wiki pages change without a `wiki/log.md` entry. Creates nothing in a repo until `wiki-init` runs. *(default: on; requires `python` for the hooks)*

E. Extra skills
- E1 `handover`: write a handover file and kickoff prompt to continue in a fresh session. *(default: on)*
- E2 `init-project`: draft a project-level `AGENTS.md` for ongoing projects. *(default: on)*
- E3 `submissions`: track what graded or external work is judged on, keep a requirements register at `wiki/requirements.md`, and run coverage and citation checks before submission. *(default: on)*
- E4 `slides` + `scripts/slide_inventory.py`: inspect and build `.pptx`, `.key`, and `.pdf` slide decks. *(default: on; uses `python-pptx`, `pdfplumber`, and LibreOffice `soffice` when present)*
- E5 `writing`: full style rules (including length and structure), banned phrases, and word lists for longer documents and slides. *(default: on)*
- E6 `review`: independent fixed-checklist review skill for a built-in `self` subagent; reports blockers, majors, minors, and `PASS`/`FAIL`/`INCOMPLETE` without editing. Uses no custom plugin agent, which draws quota at a higher rate. *(default: on)*
- E7 `review-changes`: main-agent rules for reviewing subagent diffs, verifying changes, and deciding when to invoke a built-in `self` subagent with `review`. *(default: on)*

## Step 3: Confirm the plan

Summarise in under 15 lines: files to create or replace under `~/.gemini/config/plugins/boey-agent-config/`, any omitted modules and adapted cross-references, and the backup path (`~/.gemini/config/plugins/backup-boey-agent-config-<YYYY-MM-DD>/`). Wait for my explicit OK before creating backups or writing files.

Adaptation rules (apply each rule to the copied file after copying from the repo, never to the repo source):
- If `hooks.json` includes only C1 or only D1, include only the selected hook objects (`git-safety-guard` for C1; `wiki-session-start` and `wiki-stop-check` for D1) inside `hooks.json`.
- If E6 (`review`) is off, remove `review` skill references from `skills/review-changes/SKILL.md` (keep main-agent self-check and subagent-diff review rules), `rules/frontend.md`, `skills/init-project/SKILL.md`, and the `review` row in `rules/AGENTS.md`.
- If E7 (`review-changes`) is off, remove the `review-changes` reference from `rules/frontend.md` and the `review-changes` row in `rules/AGENTS.md`.
- If D1 is off, omit `rules/wiki.md`, `hooks/wiki_session_start.py`, `hooks/wiki_stop_check.py`, the four `wiki-*` skills (`wiki-init`, `wiki-record`, `wiki-ingest`, `wiki-lint`), and the `wiki-session-start` and `wiki-stop-check` entries in `hooks.json`. Remove `wiki-*` rows, `wiki.md`, and the `wiki_stop_check.py` note from `rules/AGENTS.md`, and remove the wiki steps from `skills/init-project/SKILL.md` and `skills/handover/SKILL.md`.
- Remove rows and callouts in `rules/AGENTS.md` (including its intro paragraph and "Skill triggers" table) for any omitted rule (`frontend.md`, `wiki.md`) or skill (`handover`, `init-project`, `submissions`, `slides`, `writing`, `review`, `review-changes`, `wiki-init`, `wiki-record`, `wiki-ingest`, `wiki-lint`).
- Preserve unrelated plugins and settings in `~/.gemini/config/`.

## Step 4: Back up, install, and verify

1. If `~/.gemini/config/plugins/boey-agent-config/` already exists, back up every file that will be replaced to `~/.gemini/config/plugins/backup-boey-agent-config-<YYYY-MM-DD>/`, preserving relative paths (use `-2`, `-3` if that folder already exists).
2. Copy the selected source files from `antigravity/boey-agent-config/` in the repo (listed under `# Source files` below), applying the Step 3 adaptation rules to the copied files.
3. Verify, and report only the checks you ran:
   - Parse `plugin.json` and `hooks.json` (if installed) as valid JSON (`python -m json.tool`).
   - If C1 is installed, from `~/.gemini/config/plugins/boey-agent-config/`, pipe `{"toolCall":{"args":{"CommandLine":"git status"}}}` to `python -I hooks/git_guard.py` (expect `"decision": "allow"`) and `{"toolCall":{"args":{"CommandLine":"git -C /repo push --force origin main"}}}` (expect `"decision": "force_ask"`).
   - If D1 is installed, from `~/.gemini/config/plugins/boey-agent-config/`:
     - Pipe `{}` to `python -I hooks/wiki_session_start.py` (expect `{}` and exit code 0).
     - Pipe `{}` and `{"continuationActive": true}` to `python -I hooks/wiki_stop_check.py` (expect `{}` and exit code 0 for each).
4. Report installed file paths, backup path, verification outputs, how to undo (restore backed-up paths and remove newly created paths listed in the plan), and note that changes apply from the next new Antigravity session.

---

# Source files

Read each selected file from `antigravity/boey-agent-config/` in the repo and copy it to the matching relative path under `~/.gemini/config/plugins/boey-agent-config/`. Never edit the repo source files; apply Step 3 adaptations only to the copied destination files.

- A1: `plugin.json`
- B1: `rules/AGENTS.md`
- B2: `rules/frontend.md`
- C1: `hooks/git_guard.py`, and the `git-safety-guard` entry in `hooks.json`
- D1: `rules/wiki.md`, `hooks/wiki_session_start.py`, `hooks/wiki_stop_check.py`, `skills/wiki-init/SKILL.md`, `skills/wiki-init/scripts/lossless_check.py`, `skills/wiki-record/SKILL.md`, `skills/wiki-ingest/SKILL.md`, `skills/wiki-lint/SKILL.md`, and the `wiki-session-start` and `wiki-stop-check` entries in `hooks.json`
- E1: `skills/handover/SKILL.md`
- E2: `skills/init-project/SKILL.md`
- E3: `skills/submissions/SKILL.md`
- E4: `skills/slides/SKILL.md`, `skills/slides/scripts/slide_inventory.py`
- E5: `skills/writing/SKILL.md`
- E6: `skills/review/SKILL.md`
- E7: `skills/review-changes/SKILL.md`
