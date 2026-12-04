# Using your wiki with Obsidian

context-bridge's wiki is plain markdown with `[[wiki-links]]`, so it doubles as an [Obsidian](https://obsidian.md) vault. There is no conversion and no plugin. This page shows how to open it and what works.

> context-bridge is **not** a note-taking app (see [`what-this-is-not.md`](what-this-is-not.md)). This is compatibility, not a pivot: if Obsidian is already your PKM, your project wiki shows up there too. The wiki concept itself comes from [Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).

## Open `wiki/` as the vault

The wiki lives in `wiki/` at your project root. It is a normal folder, not a hidden one, so Obsidian and your file picker show it.

In Obsidian: **Open folder as vault**, then select `<your-project>/wiki/`.

Opening the `wiki/` folder keeps the vault to wiki pages only. You can open the whole project root instead. Then Obsidian also lists your code and other files, and it writes its `.obsidian/` folder at the project root. Add `.obsidian/` to the project's own `.gitignore` if you do this.

> **Wiki still in `.claude/wiki/`?** Older versions of context-bridge kept it there, and Obsidian hides dot-folders. Move it first: run any `/cb-*` command and say yes when it offers, or run `mv .claude/wiki wiki` yourself. See [`migration-from-existing.md`](../skill/references/migration-from-existing.md).

## What works out of the box

| Feature | Works? | Notes |
|---|---|---|
| Reading pages | ✅ | Plain markdown. |
| `[[wiki-links]]` in the body | ✅ | Resolve by filename; keep the default "Shortest path when possible" ([link settings](https://help.obsidian.md/links)). |
| Graph view | ✅ | Edges come from **body** `[[links]]`. |
| `tags:` frontmatter | ✅ | First-class Obsidian property → tag pane. |
| `aliases:` frontmatter | ✅ | First-class property → `[[alias]]` resolves. |
| `related: [[...]]` frontmatter | ⚠️ | May not render as graph edges depending on your Obsidian version ([forum](https://forum.obsidian.md/t/wiki-links-in-properties-not-working/89237)). Use body links for anything you want in the graph. |

## The `.obsidian/` config folder

When you open the vault, Obsidian writes a `.obsidian/` config folder into it (here: `wiki/.obsidian/`). It changes constantly (`workspace.json`) and should not be committed. context-bridge gitignores it for you:

- This repo and `/cb-init`-scaffolded projects ship a `.gitignore` rule for `.obsidian/`.
- Committed it by accident already? `git rm -r --cached wiki/.obsidian` then commit.
- Renamed your config folder (Obsidian Settings → "Override config folder")? The default `.obsidian/` rule won't match a custom name — add it (e.g. `.obsidian-work/`) to `wiki/.gitignore` too.

## What NOT to do

This is read + navigate, not two-way authoring. Don't write Obsidian-only syntax into wiki pages — callouts (`> [!note]`), embeds (`![[...]]`), or nested tags (`#area/sub`). context-bridge's `wiki-lint.py` and the model that resumes from the wiki expect plain markdown; Obsidian-only syntax can break the lint or confuse the resume. Author in plain markdown; browse in Obsidian.

## Verify it yourself

Open the shipped example — `examples/ExampleApp/wiki/` — as a vault, and confirm:

1. The file explorer shows `_hot.md`, `_log.md`, `_findings.md`, `decisions/`, `gotchas/`.
2. Graph view shows edges between pages that link each other in the body.
3. `git status` stays clean — the `.obsidian/` folder is ignored.
