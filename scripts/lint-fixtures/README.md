# wiki-lint fixtures

Small wikis that `scripts/verify.sh` (gate 8) and CI run `scripts/wiki-lint.py` against. Each one pins one parsing rule.

- `fence-comment/`: a literal `<!--` inside a code fence must not hide a real broken link after the fence. Lint must FAIL here, naming `[[missing-page]]`.
- `tilde-finding/`: a `## F1` inside a tilde fence is code, not a finding. One real `## F1` must lint clean.
