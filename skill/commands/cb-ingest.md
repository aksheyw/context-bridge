---
description: Capture a non-obvious learning into the wiki. Routes to gotchas/, _findings.md, or _log.md based on what was learned.
---

# /cb-ingest

You are running the context-bridge `/cb-ingest` command. The user has surfaced a non-obvious insight mid-session and wants it preserved. Decide where it belongs, write it, confirm.

## Where the wiki lives

The wiki lives in `wiki/` at the project root. Older versions of context-bridge put it in `.claude/wiki/`. Check both folders before you write anything. A page is any `.md` file.

- **Only `wiki/` exists:** use it.
- **Both exist, and `.claude/wiki/` holds no page:** use `wiki/`. Mention the empty old folder. Do not touch it.
- **Both exist, and `.claude/wiki/` holds any page:** stop. Report both folders and the page count of each. Write nothing into either folder until the user says which one to keep. Never create a fresh wiki in this case.
- **Only `.claude/wiki/` exists:** the wiki is in its old place. Finish Step 1 and Step 2 first. Show the move plan before Step 3. Then show the move plan below. Do nothing until the user says yes. If they say no, stop.
- **Neither exists:** there is no wiki. Say so, suggest `/cb-init`, and stop.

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

## The bar — what to ingest

Only NON-OBVIOUS, DURABLE knowledge. If a future session can re-derive it from code or `git log`, **skip**. Decline gracefully:

> "That looks re-derivable from <code-file or git history>. Want to skip, or insist on capturing?"

What qualifies:
- A bug with a non-obvious root cause + the fix that worked.
- An architectural decision and why alternatives were rejected.
- A gotcha in an external tool / API / lib that bit us.
- A constraint discovered (rate limit, schema invariant, race condition).
- A finding that needs tracking but isn't fixed yet.

What does NOT qualify:
- Implementation details visible in the code itself.
- "What we did today" (use `/cb-save-sync` → `_log.md` for session summaries).
- Personal preferences (use `~/.claude/projects/.../memory/` instead).
- Secrets, tokens, real project IDs — REFUSE outright.

## Step 1 — Parse the input

The user invoked: `/cb-ingest <free-text>` (single argument, may be multi-sentence).

If the input is empty, ask:
> "What did you learn? One sentence is fine. I'll decide where it lands."

## Step 2 — Refuse if it contains secrets

Scan the input for common secret patterns BEFORE writing anything:
- `sk-` / `sk-or-v1-` / `ghp_` / `gho_` (API keys)
- JWT-shaped strings (`eyJ...`)
- Telegram-bot-token shapes (`<digits>:<base62>`)
- Patterns like `password=`, `secret=`, `token=` with non-trivial values

On hit, STOP and say:
> "That looks like it contains a secret. The wiki is plain markdown and travels with git. Rewrite without the secret value, then re-ingest."

Do NOT write the input anywhere — not even temporarily.

## Step 3 — Classify

Ask the user once (or infer if obvious from the input):

- **gotcha** → external surprise + fix. Write a new file under `wiki/gotchas/gotcha-<slug>.md`.
- **decision** → architectural choice. Write a new file under `wiki/decisions/d-YYYY-MM-DD-<slug>.md`.
- **finding** → known issue, not yet resolved. Append to `wiki/_findings.md`.
- **log-note** → small contextual note. Append to today's session entry in `wiki/_log.md` under a `**Notes:**` subsection (create the subsection if absent).

If user-typed input clearly fits (e.g. "decision: we picked Postgres over Mongo because…"), use that classification without asking.

## Step 4 — Write

Create or append the appropriate file. **Never overwrite** existing content.

For `gotcha` and `decision` types, read the canonical template and fill in placeholders — do not paste the format from memory (the templates are the source of truth and may evolve).

### gotcha format

- **Template:** read `~/.claude/skills/context-bridge/templates/gotcha.md` (or wherever the skill is installed; see `/cb-init` step 0 for templates-locate logic).
- **Substitutions:** `<short title>` → user's summary; `YYYY-MM-DD` → today.
- **Status:** the shipped template defaults to `status: resolved`. If the user is capturing a gotcha that's still being investigated (rare — usually that's a `finding`, not a gotcha), change to `status: open` after writing.
- **Path:** `wiki/gotchas/gotcha-<slug>.md` where `<slug>` is a 2-4 word kebab-case summary.

### decision format

- **Template:** read `~/.claude/skills/context-bridge/templates/decision.md`.
- **Substitutions:** `<decision title>` → user's summary; `YYYY-MM-DD` → today.
- **Status:** the shipped template defaults to `status: accepted`. Use `proposed` if the decision is still pending team-or-future-self review; `superseded` only when retiring an older decision.
- **Path:** `wiki/decisions/d-YYYY-MM-DD-<slug>.md`.

### finding format (append to `_findings.md`)

Below the last `## F<N>` entry (auto-increment N):

```markdown
---

## F<N+1> — <short title>
**Severity:** 🔴 CRITICAL / 🟡 HIGH / 🟢 MEDIUM / 🟢 LOW
**Status:** OPEN
**Phase to fix:** <e.g. before-v0.1-ship>
**Detail:** <what is wrong, where, what the impact is>
**Mitigation:** <interim mitigation, or "none yet">
```

### log-note format (append under today's session in `_log.md`)

If a session section for today exists, append under it. If not, create a new session header at the top using today's date.

```markdown
**Notes:**
- YYYY-MM-DD HH:MM — <learning text>
```

## Step 5 — Confirm

After writing, print:

```
📝 ingested → <relative path written>
```

Then a one-line recap of what was captured. Do not paste the full content back unless the user asks.

## Honesty + safety

- **Never fabricate** missing fields. If the user didn't specify severity or status, ask — don't guess.
- **Never overwrite** existing files. New gotcha/decision files use unique slugs; if a slug collides, append a `-2` suffix.
- **Never write** secrets even if the user insists they're "fake" or "test" values. Refuse.
- If unsure where it belongs, ask the user before writing — better one extra question than a wrong placement.
