<div align="center">

# 🌉 context-bridge: a Claude Code skill for cross-session continuity

### Resume any session in 30 seconds, not 30 minutes.

![requires](https://img.shields.io/badge/requires-Claude%20Code-D97757) ![install](https://img.shields.io/badge/install-one%20command-blue) ![wiki](https://img.shields.io/badge/wiki-3%20core%20files-0E9384) ![resume](https://img.shields.io/badge/resume-30%20seconds-1B2A4A) ![license](https://img.shields.io/badge/license-MIT-green)

</div>

---

Claude Code is Anthropic's AI assistant for writing software, and it starts every conversation
knowing nothing about the last one. This skill, a markdown file of instructions it loads, gives each
project a small wiki, then writes a paste-and-resume note when you finish, so the next one starts warm.

I've been running it on my own work since December 2025. It's now the convention in 16 of my projects,
the biggest of those wikis at 358 pages. It's for solo work that runs across many sessions.

<img src="docs/assets/cold-start-vs-warm-start.svg" width="100%"
     alt="Without context-bridge: you close a session on Friday, nothing carries over, and Monday costs 20 to 30 minutes re-reading the same five files. With context-bridge: you say save and sync on Friday, which writes _hot.md, _log.md and _findings.md plus a paste-and-resume prompt, and Monday starts warm in 30 seconds.">

## Every Monday used to cost me half an hour

I'd close a session on Friday, sit back down on Monday, and burn 20 to 30 minutes re-loading the same
five files just to remember where the work was. Sometimes Claude would fill the gap by inventing the
missing context instead of asking, which was worse. Either way the productive time was gone before any
work started.

I tried snapshot tools, manual TODO files, and pasting old conversations back in. None of them
compounded, so every session started cold and the same gotchas got rediscovered weekly. Saving whole
transcripts is too noisy and hand-written summaries decay in a week. What finally worked was two things
bolted together: a small structured wiki that captures decisions and bugs rather than transcripts, and
a handoff prompt generated at session close. The wiki idea comes from
[Andrej Karpathy's LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).
What I added to it is `_hot.md`, `_findings.md`, `decisions/` and `gotchas/`, plus the handoff, the
protocol and the honesty rules below.

## Installing it takes one command

```bash
npx skills add aksheyw/context-bridge
```

One time per machine, and every project on it can use the skill. It lands in
`~/.claude/skills/context-bridge/`, which is the folder Claude Code keeps its own settings in. Then,
in a Claude Code session inside any project, type:

```
/cb-init
```

That scaffolds the wiki and appends a marked section to your `CLAUDE.md`, which is the per-project
instructions file Claude Code always reads. It never overwrites what's already there and it's safe to
re-run. Work normally, and at the end say **"save and sync"**.

<details>
<summary><b>🚀 What the five commands do, and what happens at save and sync</b></summary>

<br>

`/cb-init` is one of five *slash commands*, which are short typed shortcuts the skill registers so you
don't have to describe the whole job in a sentence.

| Command | What it does |
|---|---|
| `/cb-init` | Scans for collisions, scaffolds `wiki/`, appends the marked `CLAUDE.md` section. Idempotent. |
| `/cb-save-sync` | The 11-step session-close protocol. Updates the wiki with your approval per item. |
| `/cb-handoff` | Writes the handoff doc and prints the paste-and-resume prompt. |
| `/cb-status` | The read-only version, for a mid-day "where was I" check. No files written. |
| `/cb-ingest` | Files a non-obvious learning into the right place: a gotcha, a finding, or the log. |

The wiki itself is a handful of small markdown files: `_hot.md` for what's live right now, `_log.md`
for the session-by-session record, `_findings.md` for open bugs, plus `decisions/` and `gotchas/`.
The next session reads the first three and is current in under 30 seconds.

**Check it worked.** In a fresh session, `/cb-init` should autocomplete and all five `cb-*` commands
should show up in the slash-command list. After it runs you should have a `wiki/` folder plus a
marked section in your `CLAUDE.md`.

Five-minute quickstart: [`docs/getting-started.md`](docs/getting-started.md). If `npx skills add`
doesn't work on your runtime, there's a verified manual-clone fallback in
[`docs/install-verification.md`](docs/install-verification.md), which also covers how to check the
install actually took.

</details>

## The honesty rules are what stop the wiki rotting

This is the part I'd point at if you only look at one thing. A notebook that accumulates
confident-sounding wrong claims is worse than no notebook, because you stop trusting it and the whole
system becomes dead weight. So `/cb-init` writes this into your project's `CLAUDE.md`:

```markdown
## Honesty (inherited from context-bridge)

### Never fabricate
No file paths, function names, line numbers, or API signatures stated without
verification via Read / Grep / Glob. If you don't have it, say so plainly.

### Earned confidence (95% gate)
"95% confident" requires full end-to-end homework. Default to a verbal hedge.
```

Read, Grep and Glob are just the assistant's own tools for opening a file and searching the project,
so the rule is telling it to go and look before it claims anything. That section travels with the
wiki, and every future session inherits it.

<details>
<summary><b>💾 Optional: keep decisions when Claude compacts a long chat</b></summary>

When a chat gets long, Claude Code replaces its history with one summary, and details can drop out before you save and sync. The [precompact-save](https://github.com/aksheyw/claude-code-precompact-save) hook runs just before that. It saves a short note of decisions and open items to `_local/precompact-notes/`, and `/cb-save-sync` merges it into the wiki with your approval. Details: [docs/precompact-save.md](docs/precompact-save.md).

</details>

<details>
<summary><b>📄 What a handoff actually looks like</b></summary>

<br>

Abbreviated `/cb-handoff` output from the end of a session. Full version at
[`examples/ExampleApp/SESSION_HANDOFF_2026-05-25.md`](examples/ExampleApp/SESSION_HANDOFF_2026-05-25.md).

```
context-bridge /cb-handoff: ExampleApp @ 2026-05-25 evening

Wrote: SESSION_HANDOFF_2026-05-25.md (113 lines)

✂---- copy below this line ----✂

I'm continuing the ExampleApp work. Last session closed 2026-05-25.

Read these in order, fast:
1. wiki/_hot.md
2. wiki/_log.md (most recent session entry only)
3. wiki/_findings.md
4. SESSION_HANDOFF_2026-05-25.md (full handoff)

Then summarize back to me in 5 bullets:
- What we're building + who it's for + who it's NOT for
- What's pending and priority (top 3-5 items)
- Top 3 risks
- Today's first task: a concrete 60-min plan
- The killer demo or output for the next session

After your summary, ask me:
1. Should `list` accept a `--all` flag to also show done tasks?
2. Task IDs: sequential ints or short hashes?
3. Co-pilot mode: A (standby) / B (active co-pilot) / C (code reviewer) / D (build for me)?

Honesty: 95% confidence gate. Never fabricate paths or commands. Use Read/Grep/Glob to verify.
Velocity: speed + usefulness wins. Cut scope when a gate is at risk.

✂---- copy above this line ----✂
```

The next session pastes that block, reads three small files, and answers the open questions before
touching any code. Asking it to summarize back is deliberate: it surfaces a misread immediately,
while it's still cheap to fix.

</details>

<details>
<summary><b>🧪 See it work without installing anything</b></summary>

<br>

[`examples/ExampleApp/`](examples/ExampleApp/) is a complete worked example: a fictional todo CLI with
3 session snapshots, a real decision capture, a bug going through its whole lifecycle
(`OPEN → RESOLVED → promoted to gotcha`), and the handoff doc that session 3 starts from.

```bash
git clone https://github.com/aksheyw/context-bridge.git
cd context-bridge

# see how the wiki grew between two sessions
diff -ru examples/ExampleApp/snapshots/session-1/wiki \
         examples/ExampleApp/snapshots/session-2/wiki

# read the actual handoff that warm-started session 3
cat examples/ExampleApp/SESSION_HANDOFF_2026-05-25.md
```

ExampleApp, ExampleService and ExampleUser aren't real, so you can judge the workflow without
installing anything.

</details>

## It's not for weekend scripts

Skip it on single-session scripts and throwaway prototypes, where there's no next session to warm up.
Skip it if your team already runs Confluence plus architecture decision records, because you have most
of this already. And if Cursor or Aider or Codex is your main tool rather than Claude Code, the convention still
ports, but see [`docs/adapting-to-other-tools.md`](docs/adapting-to-other-tools.md) rather than
installing this.

It also won't fix a conversation that's got too long mid-session. That's a different job, and
`/strategic-compact` is the skill for it.

More on all of that in [`docs/when-not-to-use.md`](docs/when-not-to-use.md) and
[`docs/what-this-is-not.md`](docs/what-this-is-not.md), and
[`docs/vs-other-skills.md`](docs/vs-other-skills.md) if you want the comparison against neighbouring
tools.

<details>
<summary><b>📦 What's in this repo</b></summary>

<br>

| Path | Purpose | Lines |
|------|---------|-------|
| `skill/SKILL.md` | The skill body: drop into `~/.claude/skills/context-bridge/` | 169 |
| `skill/commands/` | 5 slash commands: `cb-init`, `cb-status`, `cb-ingest`, `cb-save-sync`, `cb-handoff` | 606 |
| `skill/templates/` | 7 scrubbed templates: `_hot`, `_log`, `_findings`, `_schema`, `decision`, `gotcha`, `CLAUDE.md.snippet` | 293 |
| `skill/references/` | 8 deep references loaded on demand: protocol canon, handoff template, wiki structure, honesty rules, findings register, secret-scan guidance, migration playbook, Karpathy schema delta | 1,176 |
| `.githooks/pre-commit` | Opt-in secret scan, plus a `.cb-scrub-list` proper-noun scan; written for bash 3.2 so it runs anywhere | 163 |
| `.github/workflows/pii-scrub-check.yml` | CI mirror of the hook + SKILL.md 200-line budget check | 132 |
| `examples/ExampleApp/` | Fictional todo CLI with 3 session snapshots + full finding-lifecycle demo | ~1,100 |
| `docs/` | 11 spillover docs: why, getting-started, install-verification, what-this-is-not, when-not-to-use, adapting-to-other-tools, vs-other-skills, compatibility, faq, success-criteria, obsidian | ~1,150 |
| `LICENSE` | MIT | n/a |

The `pre-commit` row is a check that runs on your own machine before a commit is recorded, so you
can't commit a password or an API key by accident. It only flags a string random-looking enough to be
a real key, so ordinary words don't trip it. Bash 3.2 is the old version of bash that macOS still
ships, which is why the hook is written against it. The `pii-scrub-check.yml` row is a GitHub
Actions workflow, which is a script GitHub runs for you on its own machines. PII, in its name, means
personally identifiable information: names, and anything else that identifies a person.

</details>

<details>
<summary><b>🔧 Troubleshooting</b></summary>

<br>

- **`/cb-init` complains about collisions.** Another tool registered a `/cb-*` command. The command
  lists the collision and stops, so rename the other command or accept the warning to proceed.
- **`_hot.md` keeps growing past 50 lines.** That's the signal to archive older content into
  `_log.md`. `_hot.md` is "now", not "everything".
- **The pre-commit hook blocks a commit you know is clean.** Either tighten the failing pattern, or
  use `git commit --no-verify` for that one commit, which tells git to skip the check just this once.
  Don't disable the hook globally.

Install issues (autocomplete, templates path):
[`docs/install-verification.md`](docs/install-verification.md). Full FAQ and edge cases:
[`docs/faq.md`](docs/faq.md). Compatibility matrix across OS, tool and git host:
[`docs/compatibility.md`](docs/compatibility.md).

</details>

<details>
<summary><b>🙏 Credits: Karpathy, Jesse Vincent, Anthropic, Kent Beck. Plus licence and contributing</b></summary>

<br>

context-bridge stands on shoulders. Full register: [`CREDITS.md`](CREDITS.md).

- **LLM Wiki pattern:** Andrej Karpathy ([gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)), the wiki-as-compounding-knowledge concept
- **Superpowers ecosystem:** Jesse Vincent ([@obra](https://github.com/obra), [sponsor](https://github.com/sponsors/obra)), workflow patterns + the "skill that explains how to use skills" idea
- **Claude Code + Skills format:** Anthropic
- **TDD discipline:** Kent Beck. TDD is test-driven development, where you write the test before the code it's meant to check.
- **Original additions by Akshey Walia:** the 11-step save and sync protocol, the `_hot.md` / `_findings.md` / `decisions/` / `gotchas/` wiki extensions, the handoff prompt template, and the honesty rules.

MIT ([`LICENSE`](LICENSE)). Vulnerability disclosure via GitHub Security Advisories on this repo
([`SECURITY.md`](SECURITY.md)). Code of Conduct: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)
(Contributor Covenant 2.1).

Contributing: [`CONTRIBUTING.md`](CONTRIBUTING.md) has the flow and the 8 gates every pull request
must pass. `scripts/verify.sh` runs all 8 locally with one command.

</details>

---

Built by [Akshey Walia](https://github.com/aksheyw). I built this for my own projects first and it's
been running on them for months, so if it doesn't survive contact with the way you work, open an issue
and tell me where it broke.
