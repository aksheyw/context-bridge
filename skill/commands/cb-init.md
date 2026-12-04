---
description: Scaffold wiki/ and append a context-bridge marked section to CLAUDE.md. Idempotent — safe to re-run.
---

# /cb-init

You are running the **context-bridge `/cb-init`** command in the user's current working directory (treat `pwd` at invocation time as the project root). Follow the steps below in order. Do not skip pre-flight. Print exactly what each step finds before acting.

## Where the wiki lives

The wiki lives in `wiki/` at the project root. Older versions of context-bridge put it in `.claude/wiki/`. Check both folders before you write anything. A page is any `.md` file.

- **Only `wiki/` exists:** use it.
- **Both exist, and `.claude/wiki/` holds no page:** use `wiki/`. Mention the empty old folder. Do not touch it.
- **Both exist, and `.claude/wiki/` holds any page:** stop. Report both folders and the page count of each. Write nothing into either folder until the user says which one to keep. Never create a fresh wiki in this case.
- **Only `.claude/wiki/` exists:** the wiki is in its old place. Finish Step 0 and Step 1 first. Show the move plan in Step 2. Then show the move plan below. Do nothing until the user says yes. If they say no, stop.
- **Neither exists:** there is no wiki yet. Step 3 creates `wiki/`.

### The move plan

Show the user ONE plan with three parts:

a. **Files git ignores today.** Run `find .claude/wiki -type f | git check-ignore --stdin -v`. It lists each ignored file and the rule that hides it. For each one, give the line to add to `.gitignore` so the file stays ignored under `wiki/`. Example: `.claude/wiki/*-private.md` needs `wiki/*-private.md`. If the project ignores all of `.claude/`, the line is `wiki/`. These lines go in BEFORE the move. Also run `git check-ignore -v wiki/_hot.md`. If it prints a rule, the project already ignores `wiki/`, and the plan must say so. In a project without git, part (a) is empty.
b. **Relative links that leave the wiki.** List links in the moved pages that start with `../` and point outside the wiki. Each needs one fewer `../` after the move, because `wiki/` sits one folder higher than `.claude/wiki/`. A link that stays inside the wiki, such as `../_hot.md` from `decisions/`, does not change.
c. **CLAUDE.md paths.** List every `.claude/wiki/` in the project's CLAUDE.md. Each one becomes `wiki/`.

After the user says yes:

1. Add the ignore lines from (a).
2. Run `mv .claude/wiki wiki`.
3. Apply the link changes from (b) and the path changes from (c).
4. Show `git status`. Check that no file from (a) shows up as untracked.

## Step 0 — Verify environment + locate templates

1. Confirm project root via `pwd`. If the user is clearly not in their intended project (e.g., home directory, a system path, no git repo), STOP and ask for confirmation before continuing.
2. Locate the context-bridge templates directory. Try in order:
   - `~/.claude/skills/context-bridge/templates/` (default `npx skills add` install path)
   - `~/.claude/plugins/cache/*/context-bridge/*/skill/templates/` (plugin cache install path)
   - `$CB_TEMPLATES_DIR` if set in the environment
3. If no templates directory is found, STOP and tell the user:
   > "I can't find context-bridge templates. Run `npx skills add aksheyw/context-bridge` or set `CB_TEMPLATES_DIR` to the skill's `templates/` directory."

## Step 1 — Pre-flight collision scan

Check and report ALL of the following before changing anything:

1. **Slash command collisions.** List files in `~/.claude/commands/` and `<project>/.claude/commands/` matching `cb-*.md`. If any exist that are NOT from context-bridge (no `context-bridge` line in frontmatter or body), warn the user and ask whether to continue.
2. **Existing wiki.** Use the folder that "Where the wiki lives" found: `wiki/`, or `.claude/wiki/` when only the old place exists. Count its pages. If both folders hold pages, stop as that section says. Otherwise, if a wiki is present, determine its shape. If it is in the old place, Step 2 still shows the move plan before anything else, even on a re-run.
   - If it contains `_hot.md` AND `_findings.md` AND a `context-bridge` marker line — treat as already initialised; jump to Step 5 (idempotent re-run).
   - If it contains [Karpathy LLMwiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)-style files (`_log.md` + `_schema.md`) but no `_hot.md` — offer migration (Step 3, "existing-wiki path").
   - Anything else — offer migration (Step 3, "existing-wiki path").
3. **Existing `CLAUDE.md`.** Note whether it exists. If yes, search it for the marker `<!-- context-bridge:begin -->`. If marker found — already initialised in CLAUDE.md (Step 4 will skip append).
4. **Git status.** Run `git status --porcelain`. If there are uncommitted changes, mention them. Do NOT abort — adopters may legitimately be mid-work — but flag for awareness.

Print a single summary block:

```
context-bridge /cb-init pre-flight
  project root        : <pwd>
  templates source    : <resolved templates dir>
  /cb-* collisions    : <none | list>
  wiki/               : <missing | already cb | needs migration | other>
  .claude/wiki/       : <missing | N pages, old place | N pages, both folders exist>
  CLAUDE.md           : <missing | exists, no cb marker | exists, cb marker present>
  uncommitted changes : <count or 'none'>
```

## Step 2 — Confirm with user before any write

Ask the user to confirm proceeding. Phrase based on the pre-flight result:

- **Both folders hold pages:** stop. Report both with their page counts. Ask which one to keep. Ask nothing else.
- **Wiki only in `.claude/wiki/`:** show the move plan from "Where the wiki lives". In the same message, say what comes after the move, based on the shape from Step 1. If the user says no to the move, stop. Nothing has changed.
- **Greenfield (no `wiki/`, no `.claude/wiki/`, no CLAUDE.md marker):** "Scaffold `wiki/` and append the context-bridge section to CLAUDE.md. Proceed?"
- **Idempotent re-run (cb marker present):** "Wiki is already initialised. Re-running is safe but no-op for existing files. Proceed?"
- **Migration needed:** "Existing wiki found. Choose: (1) **migrate** — add `_hot.md` + `_findings.md`, preserve existing files; (2) **adopt as-is** — record current shape in `_schema.md`, no new files; (3) **refuse** — abort." Name every file each choice will create. If the wiki has no `_schema.md`, list it as a file both migrate and adopt will create from the template.

Wait for the user's answer. Do not proceed without it.

## Step 3 — Scaffold the wiki

Greenfield path:

1. Create `wiki/` at the project root (`mkdir -p wiki`). Do this only when neither `wiki/` nor `.claude/wiki/` exists.
2. For each of `_hot.md`, `_log.md`, `_findings.md`, `_schema.md`:
   - Read the template from the resolved templates dir.
   - Substitute placeholders:
     - `<project-name>` → repo dirname or the value of the local git config `cb.projectName` if set.
     - `YYYY-MM-DD` → today's date (ISO).
   - Write to `wiki/<filename>`.
   - If file already exists, **skip and report**. Never overwrite.
3. Write `wiki/.gitignore` with the single line `.obsidian/` (so opening the wiki as an Obsidian vault never commits Obsidian's config — see context-bridge's `docs/obsidian.md`). If the file already exists, **skip and report**. Never overwrite.

Existing-wiki path (when Step 1 detected a prior wiki):

- Always preserve existing files. Only add what's missing.
- Never rewrite an existing `_log.md`, and never change its format.
- If user chose **migrate**: scaffold `_hot.md` + `_findings.md` only if absent. If `_schema.md` is absent, create it from the template first. Then update `_schema.md` to note both the prior convention (e.g. [Karpathy LLMwiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)) and the context-bridge additions. Also write `wiki/.gitignore` (`.obsidian/`) if absent — same skip-if-exists rule.
- If user chose **adopt as-is**: write `_schema.md` only, from the template, and only if absent. No other wiki files (the `.obsidian/` guardrail `.gitignore` is still written in Step 5 — it's infrastructure, not wiki content).
- If user chose **refuse**: stop here. Print "Aborted. No files changed." If the wiki was moved earlier in this run, print "Aborted. The wiki was moved to `wiki/` as you approved. Nothing else changed." instead.

## Step 4 — Append CLAUDE.md marked section

Skip if the marker `<!-- context-bridge:begin -->` is already in CLAUDE.md.

1. Read the snippet from the resolved templates dir: `CLAUDE.md.snippet`.
2. If CLAUDE.md does NOT exist, create it with:
   ```
   # <project-name>

   <one-line description; user can edit later>

   ```
   followed by the snippet content.
3. If CLAUDE.md exists, append the snippet content (with one blank line before the marker). Never overwrite existing content.
4. Report the byte count appended.

## Step 5 — Backfill the Obsidian guardrail + print the 5-line tour

First, if `wiki/.gitignore` is absent, write it now with the single line `.obsidian/` (backfills the Obsidian guardrail for projects initialised before it existed; on the greenfield/migrate paths Step 3 already wrote it, so this is a no-op). This runs after the user's Step 2 confirmation, so it never writes during pre-flight.

Then print exactly this (substituting `<project-name>`):

```
✅ context-bridge initialised in <project-name>.

  • Edit wiki/_hot.md with your current focus before next session-close.
  • Capture learnings mid-session with /cb-ingest "<one-line learning>".
  • At session close say "save and sync" → /cb-save-sync runs the 11-step protocol.
  • /cb-handoff prints a paste-and-resume prompt for the next session.
  • Read CLAUDE.md → the appended block is your at-a-glance protocol reminder.

Next: open wiki/_hot.md and replace the placeholders with this project's reality.
```

## Step 6 — Safety reminders (only on first init, not idempotent re-run)

Remind the user:

- The wiki travels with git. Never paste API keys, tokens, or production IDs into wiki files.
- Consider enabling the local pre-commit hook for proper-noun + secret scanning: `git config core.hooksPath .githooks` (after installing the hook — see context-bridge `.githooks/pre-commit`, opt-in).
- This skill solves cross-session amnesia. For mid-session bloat, use `/strategic-compact` or native compaction — see SKILL.md "What this skill does NOT do".

## Honesty rules for this command

- **Never fabricate** template content. If a template can't be read, say so and abort — do not invent content.
- **Never overwrite** existing files. Always read first, skip if present, report skip.
- **Idempotency:** the marker `<!-- context-bridge:begin -->` is the source of truth for "already initialised in CLAUDE.md". The presence of `_hot.md` + `_findings.md` is the source of truth for "wiki already initialised".
- If any step fails partway (e.g. write permission denied), STOP, print what was done, and leave the project in a recoverable state — do not attempt rollback.
