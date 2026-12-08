# Codex setup

Open a new Codex session, paste everything below the line, and answer its questions.

---

Set up my global Codex instructions, skills, Git rules and config from the source
blocks below. Follow the steps in order. Wait for the explicit approval in step 3
before writing any files, including scratch files and backups.

## Step 1. Inspect read-only

Inspect `~/.codex/AGENTS.md`, `~/.codex/config.toml`, `~/.codex/rules/`,
`~/.agents/skills/` (the user skills folder), and `~/.codex/hooks/`. Skip auth files, backups and `~/.codex/skills/.system`, which Codex manages. Check for conflicting
instructions, existing config keys or incompatible TOML tables, overlapping rules
across rule files, and same-name skills. Flag symlinks or paths that resolve outside
`~/.codex/` and leave those paths out of the plan. If the session uses a different
Codex home, report it and pause for a decision before planning any writes.

Report what exists and any conflicts by path and section or key. Do not print
config contents or expose secrets. Report parse errors without echoing sensitive
lines. Check whether a local TOML parser and `codex execpolicy check` are available.
Do not install tools or run any Git commands from the verification cases.

## Step 2. Choose modules

Show this checklist and ask me to reply `defaults` or list changes. For dependencies,
accept an existing compatible skill or rule. Ask before adding a module to resolve
a dependency. If a skill already exists in `~/.agents/skills/`, keep it by default. Offer to skip that
skill or replace its `SKILL.md` with approval in step 3.

| Module | Default | Content and dependencies |
| --- | --- | --- |
| A1 | On | Working with me. The handover reminder uses S2. |
| A2 | On | Writing. The skill reference uses S4. |
| A3 | On | Planning, authorization, and safety. Includes written Git authorization and secrets rules. |
| A4 | On | Delegation and context protection. Needs working subagents and compatible routing from A5 or existing instructions. |
| A5 | On if subagents are available | Model and task routing. Confirm models and efforts first. |
| A6 | On | Implementation review. The rules now live in `review-changes` (S5), and the Skills table in AGENTS.md points to it. Independent review needs subagents and compatible routing from A5 or existing instructions. |
| A7 | On | Repository inspection and verification. Visual and deterministic assignments use the selected routing. |
| A8 | On | Grounding. The source-checking requirement uses S1 (`submissions`). |
| A9 | On | Dates. Now a bullet in the Writing section, so it comes with A2. |
| A10 | On | Completion. Slide rules are in the `writing` skill (S4). The project setup offer uses S3. |
| S1 | On | `submissions` replaces `citation-audit`. It tracks what graded or external work is judged on and checks citations against their sources. |
| S2 | On | `handover` prepares a fresh session to continue the work. |
| S3 | On | `project-agent-setup` drafts a project `AGENTS.md`. Uses confirmed subagents for discovery and checks when available. |
| S4 | On | `writing` holds the style rules and examples. With A2 or an existing Writing section, use both together. It also holds the slide rules and installs the `md_style_lint.py` PostToolUse hook. |
| S5 | On | `review-changes` holds the implementation review and verification rules moved out of AGENTS.md. Main agent only. Independent review needs subagents and the routing from A5, as in A6. |
| G1 | On | Git approval prompts in `rules/default.rules`. Use with A3 or equivalent written Git authorization rules. |
| C1 | Off | Main `model` and `model_reasoning_effort`. Confirm both before adding. |
| C2 | Off | `sandbox_mode` from the config example. |
| C3 | Off | `[agents]` default subagent model and effort, concurrency and depth. Confirm support in this client before adding. |
| W1 | On | Project wiki for ongoing projects. Creates nothing until `wiki-init` runs in a project. Installs four wiki skills, the `wiki_session_start.py` and `wiki_stop_check.py` hooks, their `config.toml` entries and `project_doc_max_bytes`, plus the wiki parts of AGENTS.md. The project-agent-setup part needs S3 and the handover part needs S2. |

Ask which models, reasoning efforts and subagent controls this client and account
actually offer, and which main model and effort I want to use. The source model IDs
and efforts are examples. Map each routing role to an available model and effort I
confirm. If C3 is selected, confirm the fallback model and effort separately from
the per-task routing. Use explicit IDs where supported. If the client inherits the
main model for subagents or lacks a role's required capability, explain the
consequence and agree on a fallback or omit the assignment. Keep exceptional
critique approval-only. If subagents are unavailable, agree on which main-agent
checks to keep and which tasks still need independent review. Do not describe a
self-check as independent review.

## Step 3. Confirm the plan

Show a plan of fewer than 15 lines. List the selected modules, paths to create or
merge, conflicts and their resolutions, routing adaptations, skipped settings, and
the exact backup directory. Wait for my explicit approval of that plan. If the
inputs change before the first write, show the revised plan and ask again.

- Merge selected sections of the repo's `codex/AGENTS.md` into existing instructions. Keep existing rules,
  skip duplicates and resolve contradictions with me by adapting or omitting the
  incoming text. Keep the secrets rule whenever adding instructions. If a skill is
  skipped and no compatible copy exists, drop its callout. Apply the confirmed model
  routing to every installed section and skill that assigns work. If S3 has no
  subagents, assign discovery and safe checks to the main agent and disclose that
  the checks are self-checks. If S4 has no companion Writing section, adapt its
  opening so it can be used on its own.
- Add only selected, supported TOML keys that are missing. Preserve existing values,
  tables, comments and unrelated settings. If an existing value differs, show the
  key and keep its value. If a model and effort would form an unsupported pair or a
  table has an incompatible shape, skip the affected additions and explain why.
- For W1, add `project_doc_max_bytes` only if no top-level key exists, and place it before the first table header. Append the `[[hooks.SessionStart]]` and `[[hooks.Stop]]` blocks only if no identical one exists, plus `[[hooks.PostToolUse]]` only with S4, and keep existing hooks. Ask before replacing a different existing hook script of the same name in `~/.codex/hooks/`. Install the wiki skills as copies, not symlinks, into `~/.agents/skills/`. Include the wiki parts of AGENTS.md, project-agent-setup and handover only with W1, and the project-agent-setup part only with S3.
- Skills install to `~/.agents/skills/<name>/`, copied whole from `codex/skills/<name>/` (skip `.DS_Store`). The Codex docs name that folder: "`USER` | `$HOME/.agents/skills`" (local copy of `build-skills.md`, line 145). Codex does not merge skills that share a name: "If two skills share the same `name`, Codex doesn't merge them" (same file, line 138). So for each skill being installed, if `~/.codex/skills/<name>/` exists, list it in the plan and move it to the backup folder (Step 4) first. Also list any old `citation-audit` folder in either location, since `submissions` replaces it.
- Keep existing rules and skip duplicate rules. Add the selected source rules to
  `rules/default.rules` only where they can coexist with the effective policy.
  Report overlapping rules with different decisions and ask which incoming rules
  to omit. The Git prefixes cover selected invocations. Keep written Git
  authorization for in-sandbox commands and forms the prefixes miss.

## Step 4. Back up, install and verify

1. After approval, back up every existing file the plan will change under
   `~/.codex/backup-<YYYY-MM-DD>/`, using today's date and preserving paths relative
   to `~/.codex/`. If the directory exists, use the next unused suffix starting at
   `-2`. Restrict backup access to the current user and preserve file permissions.
   Copy existing files directly without echoing their contents. Move, do not copy, each old skill folder such as `~/.codex/skills/<name>/` into the same backup folder under `skills/<name>/`, so the duplicate stops loading. Stop before editing
   if any backup fails.
2. Prepare the approved merges and validate the candidate TOML with a local parser
   (for example, Python 3.11+ `tomllib`) before replacing the config. If the parser
   is unavailable or the candidate fails, skip the config write and report why.
   Apply only the approved changes. Read back the changed paths and confirm that
   existing instructions, config values and rules survived. Reparse any changed
   config and check the frontmatter and dependencies of each skill in `~/.agents/skills/`.
3. If G1 was applied, run `codex execpolicy check` against the installed rules with
   the repo's `verification/git-policy-cases.json`.
   Use the fixture's command arrays as literal arguments after `--`, with
   `--rules` pointing to the installed file. Also include applicable existing rule
   files when checking for interactions. Never execute the fixture commands. For
   `prompt`, check for a matching rule and a `prompt` decision. For
   `no_matching_rule`, check for an empty `matchedRules` list. Report differences,
   including those caused by existing rules. Report `not_testable` as unchecked
   and say if the checker is unavailable.
4. Report paths created and changed, the backup path, the checks run and any
   failures or skipped steps. If a write fails, stop and list any partial changes.
   Explain how to undo the install by restoring each changed existing file from its
   backup and removing only the new files listed in the report. Ask me to start a
   fresh Codex session to use the installed instructions. If W1 was applied, check that `~/.codex/hooks/wiki_session_start.py` and `wiki_stop_check.py` exist, and that `[[hooks.SessionStart]]` and `[[hooks.Stop]]` each appear once in `config.toml` (`[[hooks.PostToolUse]]` once if S4 was applied). Then tell me that Codex needs a review before any new hook runs. Quote the local copy of `hooks.md`, lines 69 to 71: "Before a non-managed hook can run, Codex requires you to review and trust the exact hook definition." Tell me to run `/hooks` in the Codex CLI, check each new hook, and trust it. Hooks that are not trusted are skipped.

---

# Source files

Nothing is pasted here, so the text cannot drift from the repo. Copy each file from the repo as written, then apply the step 3 adaptation rules to the copy. Install only the parts for the modules you selected.

- `codex/AGENTS.md` to `~/.codex/AGENTS.md`. Sections by module: "Working with me" (A1), "Writing (all agents)" (A2, with the Dates bullet from A9), "Planning, authorization, and safety" (A3), "Delegation and context protection" (A4), "Model and task routing" (A5), "Repository inspection (software projects)" (A7), "Grounding (all agents)" (A8), "Completion" (A10), "Project wiki (all agents)" (W1). The Skills table covers S1 to S5 and the wiki skills. Drop its rows for skills that are not installed.
- `codex/skills/<name>/` to `~/.agents/skills/<name>/`, one folder per selected skill: `handover` (S2), `project-agent-setup` (S3), `writing` (S4), `submissions` (S1), `review-changes` (S5), `wiki-init` (W1, includes `scripts/`), `wiki-record`, `wiki-ingest` and `wiki-lint` (W1).
- `codex/hooks/wiki_session_start.py` and `codex/hooks/wiki_stop_check.py` (W1), and `codex/hooks/md_style_lint.py` (S4), to `~/.codex/hooks/`.
- `codex/rules/default.rules` to `~/.codex/rules/default.rules` (G1).
- `codex/config.example.toml`: take only the keys and blocks named in step 3. The hook blocks are `[[hooks.SessionStart]]` and `[[hooks.Stop]]` (W1) and `[[hooks.PostToolUse]]` (S4). Replace the `/Users/YOU` placeholder with the real absolute home path before writing.
- `verification/git-policy-cases.json`: the fixture for step 4.3. It is not installed.
