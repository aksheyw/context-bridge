# Optional: save decisions before Claude Code compacts a chat

When a chat gets long, Claude Code compacts it: it replaces the history with one summary. Anything the summary misses is gone from the rest of the session, and from your save and sync at the end.

The [precompact-save](https://github.com/aksheyw/claude-code-precompact-save) hook closes that gap. A hook is a small script Claude Code runs automatically at a fixed moment. This one runs just before compaction and does two things:

1. It tells the summary to keep your decisions, open requests, file paths and numbers.
2. It has a model write a short note of decisions, findings and open items, in the background, to `_local/precompact-notes/` in your project. That folder ignores itself in git.

## How it fits context-bridge

- `/cb-save-sync` step 6 reads `_local/precompact-notes/` first (or `<PRECOMPACT_SAVE_DIR>/precompact-notes/` if you changed that setting). Each note is a list of claims. You approve, edit or skip each one, like any other wiki candidate. Then the note is deleted.
- The notes never sit inside `wiki/`, so the wiki lint and your commits never see them.

## Install

Follow the install steps in the [precompact-save README](https://github.com/aksheyw/claude-code-precompact-save#install). Nothing in context-bridge needs to change.

Without the hook, the folder never exists and step 6 skips this check.
