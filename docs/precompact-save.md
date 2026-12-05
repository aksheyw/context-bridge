# Optional: save decisions before Claude Code compacts a chat

When a chat gets long, Claude Code compacts it: it replaces the history with one summary. Anything the summary misses is gone from the rest of the session, and from your save and sync at the end.

The [precompact-save](https://github.com/aksheyw/claude-code-precompact-save) hook closes that gap. A hook is a small script Claude Code runs automatically at a fixed moment. This one runs just before compaction and does two things:

1. It tells the summary to keep your decisions, open requests, file paths and numbers.
2. It has a model write a short note of decisions, findings and open items, in the background. In a context-bridge project the note goes to `wiki/_inbox/`.

## How it fits context-bridge

- `/cb-save-sync` step 6 reads `wiki/_inbox/` first. Each note is a list of claims. You approve, edit or skip each one, like any other wiki candidate. Then the note is deleted.
- Step 2 never stages `wiki/_inbox/`. To be safe, also add this line to your project's `.gitignore`:

  ```
  wiki/_inbox/
  ```

- `scripts/wiki-lint.py` skips `_inbox/`, because its notes are not wiki pages yet.

## Install

Follow the install steps in the [precompact-save README](https://github.com/aksheyw/claude-code-precompact-save#install). Nothing in context-bridge needs to change. The hook finds `wiki/` on its own.

Without the hook, `_inbox/` never exists and step 6 skips the inbox check.
