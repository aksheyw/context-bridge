#!/usr/bin/env python3
"""
context-bridge — wiki lint (the v0.2 lint specced in skill/references/wiki-structure.md).

Flag-only. Reports issues; never edits. Lints a `wiki/` tree against the
context-bridge conventions:

  ERRORS  (exit 1) — unambiguous breakage:
    1. Missing/malformed required frontmatter (`title:` + ISO `updated:`) on every page.
    2. Broken [[wiki-links]] — a [[target]] with no matching page in the wiki.
    3. Finding IDs in _findings.md not monotonic (duplicate or out-of-order F<n>).

  WARNINGS (exit 0) — advisory, surfaced but non-blocking:
    4. Stale `updated:` (> STALE_DAYS) on root `_*.md` files. (suppressed by --no-stale)
    5. Orphan pages — no inbound reference from any other page.
    6. Gaps in the finding-ID sequence (F1, F3, ...).

Usage:
    wiki-lint.py [WIKI_DIR] [--no-stale] [--stale-days N]

WIKI_DIR defaults to `wiki` under the current directory. That is where the wiki
lives, at the project root. Older versions kept it in `.claude/wiki`. If `wiki` is
not a folder and `.claude/wiki` is, the script prints one line saying the wiki is in
its old place (or that a file named `wiki` blocks the move), then lints the old
folder in place. If both are folders and `.claude/wiki` holds pages, it prints
both page counts and exits 1: pass one path to choose. It never moves anything.
Finding IDs and [[links]] are read from visible text only: fenced code (backticks
or tildes) is removed first, then HTML comments, then inline code.
Exit: 0 = no errors (warnings allowed), 1 = errors found or both wiki folders
hold pages, 2 = usage/IO error.

Stdlib only — no PyYAML — so adopters can run it with a bare python3.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

STALE_DAYS = 30
DEFAULT_WIKI_DIR = "wiki"
OLD_WIKI_DIR = ".claude/wiki"  # where the wiki lived before it moved to the project root
ROOT_PREFIX = "_"  # files like _hot.md / _log.md / _findings.md / _schema.md

FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
FENCE_CLOSE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})[ \t]*$")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
MAX_GAPS_SHOWN = 20
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
FINDING_ID_RE = re.compile(r"^##\s+F(\d+)\b", re.MULTILINE)


# --- small helpers -----------------------------------------------------------

def strip_fences(text: str) -> str:
    """Blank out fenced code blocks, line by line.

    A fence is 3 or more backticks or tildes. It closes only on a line holding a
    fence of the same character that is at least as long. An unclosed fence runs
    to the end of the page, as in CommonMark.
    """
    kept: list[str] = []
    fence: tuple[str, int] | None = None
    for line in text.split("\n"):
        if fence is None:
            opened = FENCE_OPEN_RE.match(line)
            if opened:
                marker = opened.group(1)
                fence = (marker[0], len(marker))
                kept.append("")
            else:
                kept.append(line)
            continue
        closed = FENCE_CLOSE_RE.match(line)
        if closed and closed.group(1)[0] == fence[0] and len(closed.group(1)) >= fence[1]:
            fence = None
        kept.append("")
    return "\n".join(kept)


def visible_text(text: str) -> str:
    """The text a reader sees: no fenced code, no HTML comments, no inline code.

    Fences go first, so a literal `<!--` inside a code block cannot hide text
    after the block. Hidden or documented examples (a template's commented-out
    `## F1`, a [[link]] in a code block) must not count as real findings or links.
    """
    text = HTML_COMMENT_RE.sub("", strip_fences(text))
    return INLINE_CODE_RE.sub("", text)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Return the leading --- ... --- block as a dict, or None if absent."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        key, sep, value = line.partition(":")
        if sep and key.strip():
            fields[key.strip()] = value.strip()
    return None  # no closing fence -> treat as no frontmatter


def link_target(raw: str) -> str:
    """Normalise [[target|alias]] / [[target#heading]] to the bare target stem."""
    return raw.split("|", 1)[0].split("#", 1)[0].strip()


# --- the checks --------------------------------------------------------------

def collect_pages(wiki_dir: Path) -> list[Path]:
    # _inbox/ holds unmerged notes from the optional precompact-save hook; they are not wiki pages yet.
    return sorted(p for p in wiki_dir.rglob("*.md") if "_inbox" not in p.relative_to(wiki_dir).parts)


def check_frontmatter(page: Path, fm: dict[str, str] | None) -> list[str]:
    if fm is None:
        return [f"{page.name}: missing YAML frontmatter (need `title:` + `updated:`)"]
    errors = []
    if not fm.get("title"):
        errors.append(f"{page.name}: frontmatter missing required `title:`")
    updated = fm.get("updated")
    if not updated:
        errors.append(f"{page.name}: frontmatter missing required `updated:`")
    else:
        try:
            dt.date.fromisoformat(updated)
        except ValueError:
            errors.append(f"{page.name}: `updated: {updated}` is not an ISO date (YYYY-MM-DD)")
    return errors


def check_broken_links(page: Path, body: str, stems: set[str]) -> list[str]:
    errors = []
    for raw in WIKILINK_RE.findall(visible_text(body)):
        target = link_target(raw)
        if target and target not in stems:
            errors.append(f"{page.name}: broken [[link]] → [[{target}]] (no such page)")
    return errors


def check_finding_ids(wiki_dir: Path) -> tuple[list[str], list[str]]:
    """Monotonic + unique = error; gaps = warning."""
    findings = wiki_dir / "_findings.md"
    if not findings.exists():
        return [], []
    visible = visible_text(findings.read_text(encoding="utf-8"))
    ids = [int(n) for n in FINDING_ID_RE.findall(visible)]
    if not ids:
        return [], []
    errors, warnings = [], []
    seen: set[int] = set()
    prev = None
    for fid in ids:
        if fid in seen:
            errors.append(f"_findings.md: duplicate finding ID F{fid}")
        elif prev is not None and fid < prev:
            errors.append(f"_findings.md: finding ID F{fid} is out of order (after F{prev})")
        seen.add(fid)
        prev = fid
    gaps = finding_gaps(sorted(seen))
    if gaps:
        warnings.append("_findings.md: gap in finding-ID sequence, missing " + ", ".join(gaps))
    return errors, warnings


def finding_gaps(ordered: list[int]) -> list[str]:
    """Gaps between adjacent sorted IDs, as `F5` or `F5-F9`. At most MAX_GAPS_SHOWN entries.

    Never builds the full ID range, so a typo like F1000000000 stays cheap.
    """
    gaps: list[str] = []
    for low, high in zip(ordered, ordered[1:]):
        if high - low < 2:
            continue
        if len(gaps) == MAX_GAPS_SHOWN:
            gaps.append("and more")
            break
        first, last = low + 1, high - 1
        gaps.append(f"F{first}" if first == last else f"F{first}-F{last}")
    return gaps


def check_stale(page: Path, fm: dict[str, str], today: dt.date, stale_days: int) -> list[str]:
    if not page.name.startswith(ROOT_PREFIX):
        return []  # spec: staleness applies to root files only
    updated = fm.get("updated", "")
    try:
        age = (today - dt.date.fromisoformat(updated)).days
    except ValueError:
        return []  # malformed date already reported by frontmatter check
    if age > stale_days:
        return [f"{page.name}: `updated: {updated}` is {age} days old (> {stale_days})"]
    return []


def check_orphans(pages: list[Path], bodies: dict[Path, str]) -> list[str]:
    """A page is orphaned if its stem is referenced by no other page (any link style)."""
    warnings = []
    for page in pages:
        if page.name.startswith(ROOT_PREFIX):
            continue  # root files are entry points, never orphans
        stem = page.stem
        referenced = any(stem in body for other, body in bodies.items() if other != page)
        if not referenced:
            warnings.append(f"{page.name}: orphan — no inbound reference from any other page")
    return warnings


# --- orchestration -----------------------------------------------------------

def lint(wiki_dir: Path, *, check_staleness: bool, stale_days: int, today: dt.date):
    pages = collect_pages(wiki_dir)
    if not pages:
        return [f"{wiki_dir}: no markdown pages found"], []
    bodies = {p: p.read_text(encoding="utf-8") for p in pages}
    stems = {p.stem for p in pages}

    errors: list[str] = []
    warnings: list[str] = []

    for page in pages:
        fm = parse_frontmatter(bodies[page])
        fm_errors = check_frontmatter(page, fm)
        errors += fm_errors
        errors += check_broken_links(page, bodies[page], stems)
        if check_staleness and fm and not fm_errors:
            warnings += check_stale(page, fm, today, stale_days)

    id_errors, id_warnings = check_finding_ids(wiki_dir)
    errors += id_errors
    warnings += id_warnings
    warnings += check_orphans(pages, bodies)

    return errors, warnings


def count_pages(folder: Path) -> int:
    return sum(1 for p in folder.rglob("*.md") if p.is_file())


def resolve_wiki_dir(given: str | None) -> Path | None:
    """Pick the folder to lint. Read-only: this never moves or writes anything.

    An explicit path always wins. Otherwise use `wiki`. If `wiki` is not a folder
    and `.claude/wiki` is, lint the old folder in place and say why. If both are
    folders and the old one holds pages, return None: the user must pick one.
    """
    if given is not None:
        return Path(given)
    default, old = Path(DEFAULT_WIKI_DIR), Path(OLD_WIKI_DIR)
    if default.is_dir():
        if old.is_dir() and count_pages(old) > 0:
            print(f"wiki-lint: both {DEFAULT_WIKI_DIR} ({count_pages(default)} pages) and "
                  f"{OLD_WIKI_DIR} ({count_pages(old)} pages) exist. Pass one path to choose "
                  f"which to lint, for example: wiki-lint.py {DEFAULT_WIKI_DIR}")
            return None
        return default
    if not old.is_dir():
        return default
    if default.exists():
        print(f"wiki-lint: {DEFAULT_WIKI_DIR} exists but is not a folder, so the wiki in "
              f"{OLD_WIKI_DIR} cannot be moved there. Linting {OLD_WIKI_DIR} in place.")
    else:
        print(f"wiki-lint: the wiki is in its old place ({OLD_WIKI_DIR}). "
              f"Run /cb-init to see a plan for moving it to {DEFAULT_WIKI_DIR}. "
              f"Linting {OLD_WIKI_DIR} in place.")
    return old


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint a context-bridge wiki/ tree.")
    parser.add_argument("wiki_dir", nargs="?", default=None,
                        help=f"path to the wiki directory (default: {DEFAULT_WIKI_DIR})")
    parser.add_argument("--no-stale", action="store_true",
                        help="skip the stale-date check (use when linting a frozen fixture)")
    parser.add_argument("--stale-days", type=int, default=STALE_DAYS,
                        help=f"days before a root file is stale (default: {STALE_DAYS})")
    args = parser.parse_args()

    wiki_dir = resolve_wiki_dir(args.wiki_dir)
    if wiki_dir is None:
        return 1
    if not wiki_dir.is_dir():
        sys.stderr.write(f"wiki-lint: not a directory: {wiki_dir}\n")
        return 2

    try:
        errors, warnings = lint(
            wiki_dir,
            check_staleness=not args.no_stale,
            stale_days=args.stale_days,
            today=dt.date.today(),
        )
    except OSError as exc:
        sys.stderr.write(f"wiki-lint: {exc}\n")
        return 2

    page_count = len(collect_pages(wiki_dir))
    print(f"wiki-lint — {wiki_dir}  ({page_count} pages)")
    for err in errors:
        print(f"  ERROR  {err}")
    for warn in warnings:
        print(f"  WARN   {warn}")
    if not errors and not warnings:
        print("  OK — no issues")
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
