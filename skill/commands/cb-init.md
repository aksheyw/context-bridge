---
description: Scaffold wiki/ and append a context-bridge marked section to CLAUDE.md. Idempotent — safe to re-run.
---

# /cb-init

You are running the **context-bridge `/cb-init`** command in the user's current working directory (treat `pwd` at invocation time as the project root). Follow the steps below in order. Do not skip pre-flight. Print exactly what each step finds before acting.

## Where the wiki lives

The wiki lives in `wiki/` at the project root. Older versions of context-bridge put it in `.claude/wiki/`. Check both folders before you write anything. A page is any `.md` file. `/cb-init` is the only command that moves a wiki.

- **Only `wiki/` exists:** use it.
- **Both exist, and `.claude/wiki/` holds no page:** use `wiki/`. Mention the empty old folder. Do not touch it.
- **Both exist, and `.claude/wiki/` holds any page:** stop. Report both folders and the page count of each. Write nothing into either folder. Never create a fresh wiki in this case.
- **Only `.claude/wiki/` exists:** the wiki is in its old place. Take the inventory and build the move plan in Step 1. Show the plan in Step 2, as part of the one final confirmation for the whole init. The move runs only after that final yes, as the first action of Step 3.
- **Neither exists:** there is no wiki yet. Step 3 creates `wiki/`.

### Inventory (read-only, in Step 1)

List every file and symlink in the old folder, without following symlinks: `find .claude/wiki \( -type f -o -type l \)`. Sort them into three groups:

- **Tracked:** the paths `git ls-files -- .claude/wiki` prints.
- **Ignored:** pipe the list into `git check-ignore --stdin -v`. It prints each ignored path and the rule that hides it.
- **Untracked and not ignored:** everything else.

In a project without git, every file is in the third group.

### The move plan (shown in Step 2)

a. **Ignore lines.** Write one line per ignored file, for its new path. Example: `.claude/wiki/notes/a-private.md` needs `/wiki/notes/a-private.md`. Never write one blanket `wiki/` line. It would hide pages that are tracked or visible today. Also run `git check-ignore --no-index -v` on the new path of every file that is NOT ignored today. If an existing rule would hide one of them after the move, list it in the plan.
b. **Relative links and symlinks that leave the wiki.** Check each relative link, and each relative symlink target, in the moved files. If it points outside `.claude/wiki/`, work out the file it points at today. Then write the new relative path to that SAME file from the new place. Example: in `.claude/wiki/topic.md`, `../rules.md` points at `.claude/rules.md`, so after the move it becomes `../.claude/rules.md`. Links that stay inside the wiki do not change.
c. **CLAUDE.md paths.** List every `.claude/wiki/` in the project's CLAUDE.md. Each one becomes `wiki/`.
d. **Backup.** The backup folder is `_local/backups/<YYYY-MM-DD>-claude-wiki/` (today's date). If it already exists, stop and tell the user. Change nothing. In a git repo, run `git check-ignore -q _local/backups/<YYYY-MM-DD>-claude-wiki/x` on that exact path, so a negation rule cannot slip through. If it is not ignored, list one change in the plan: add `/_local/` on its own line to the root `.gitignore`. Nothing is written yet.

In a project without git, skip every `git` command in this plan, and plan no `.gitignore` change at all: no ignore lines in (a), no `/_local/` line in (d), and no `git check-ignore`.

### Doing the move (first action of Step 3, only after the final yes)

1. Check again that `wiki/` does not exist, that the backup folder from (d) does not exist, and list `.claude/wiki/` again. If `wiki/` or the backup folder exists now, or the file list differs from the one in the approved plan (a note was added, removed or renamed meanwhile), stop. Change nothing, show the difference, and offer a fresh plan.
2. Back up, as (d) planned. Add the `/_local/` line first if the plan has it. Then copy the old folder's contents without following symlinks: `mkdir -p _local/backups/<YYYY-MM-DD>-claude-wiki && cp -RP .claude/wiki/. _local/backups/<YYYY-MM-DD>-claude-wiki/`. Count the entries in both folders with a trailing `/.`, so a symlinked root is followed: `find .claude/wiki/. \( -type f -o -type l \)` and `find _local/backups/<YYYY-MM-DD>-claude-wiki/. \( -type f -o -type l \)`. If the counts differ, stop. Change nothing else, and report it.
3. Add the ignore lines from (a) to the project's root `.gitignore`.
4. Move the folder. In a git repo where `git ls-files -- .claude/wiki` lists any file, run `git mv .claude/wiki wiki`, so tracked files stay tracked as renames. Otherwise run `mv .claude/wiki wiki`.
5. Apply the changes from (b) and (c).
6. Verify. If any check fails, stop and report it. Name the backup folder in the report, so the user can restore from it:
   - `wiki/` holds the same page count the old folder had.
   - There is no `wiki/wiki/` folder. If there is one, another session created `wiki/` during the move: do not write anything more, and tell the user to move `wiki/wiki/` back to `.claude/wiki/` before anything else.
   - Every file that was ignored is still ignored at its new path (`git check-ignore`).
   - Every file that was tracked is still tracked at its new path (`git ls-files`).
7. Show `git status --untracked-files=all`.

In a project without git, nothing is tracked or ignored. Skip every `git` command in this section: run `mv`, and skip the two git checks and the `git status`. The page count and `wiki/wiki/` checks still run.

Then the rest of Step 3 runs on `wiki/`. Keep the backup. Tell the user where it is, and that they can delete it once the wiki works.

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
2. **Existing wiki.** Use the folder that "Where the wiki lives" found: `wiki/`, or `.claude/wiki/` when only the old place exists. Count its pages. If both folders hold pages, stop as that section says. If the wiki is in the old place, take the inventory and build the move plan now (read-only). Then, if a wiki is present, determine its shape.
   - If it contains `_hot.md` AND `_findings.md` AND a `context-bridge` marker line — treat as already initialised. If the wiki is in the old place, go through Step 2 and the move in Step 3 first. Then jump to Step 5 (idempotent re-run).
   - If it contains [Karpathy LLMwiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)-style files (`_log.md` + `_schema.md`) but no `_hot.md` — offer migration (Step 3, "existing-wiki path").
   - Anything else — offer migration (Step 3, "existing-wiki path").
3. **Existing `CLAUDE.md`.** Note whether it exists. If yes, search it for the marker `<!-- context-bridge:begin -->`. If marker found — already initialised in CLAUDE.md (Step 4 will skip append).
4. **Git status.** If the project is not a git repo, report `no git` and skip this check. Otherwise run `git status --porcelain`. If there are uncommitted changes, mention them. Do NOT abort — adopters may legitimately be mid-work — but flag for awareness.

Print a single summary block:

```
context-bridge /cb-init pre-flight
  project root        : <pwd>
  templates source    : <resolved templates dir>
  /cb-* collisions    : <none | list>
  wiki/               : <missing | already cb | needs migration | other>
  .claude/wiki/       : <missing | N pages, old place | N pages, both folders exist>
  CLAUDE.md           : <missing | exists, no cb marker | exists, cb marker present>
  uncommitted changes : <count | 'none' | 'no git'>
```

## Step 2 — Confirm with user before any write

Ask the user to confirm proceeding. Phrase based on the pre-flight result:

- **Both folders hold pages:** stop. Report both with their page counts. Ask which one to keep. Ask nothing else.
- **Wiki only in `.claude/wiki/`:** show the inventory (the three groups) and the move plan. In the same message, ask the question for the wiki's shape from the bullets below. This one answer is the final confirmation for the whole init, move included. If the user says no, or chooses refuse, nothing moves and nothing changes.
- **Greenfield (no `wiki/`, no `.claude/wiki/`, no CLAUDE.md marker):** "Scaffold `wiki/` and append the context-bridge section to CLAUDE.md. Proceed?"
- **Idempotent re-run (cb marker present):** "Wiki is already initialised. Re-running is safe but no-op for existing files. Proceed?"
- **Migration needed:** "Existing wiki found. Choose: (1) **migrate** — add `_hot.md` + `_findings.md`, preserve existing files; (2) **adopt as-is** — record current shape in `_schema.md`, no new files; (3) **refuse** — abort." Name every file each choice will create. If the wiki has no `_schema.md`, list it as a file both migrate and adopt will create from the template.

Wait for the user's answer. Do not proceed without it.

## Step 3 — Scaffold the wiki

If the user chose **refuse**, stop now. Print "Aborted. No files changed." Nothing moves.

If the wiki is in the old place, do the move first, as "Doing the move" describes. Continue below only if every check there passed.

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
- If user chose **refuse**: the top of this step already stopped. Nothing was moved or written.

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
