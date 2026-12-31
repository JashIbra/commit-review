# commit-review — commit-by-commit branch review for Claude Code

A Claude Code plugin and skill that turns the commits of a branch into a short numbered review list. Every
commit is told in plain product language: what changed for people, with a real example where a rule is not
obvious, and the file and line to open in the diff. Tests, docs and refactors are left out and named in one
closing line. Made for reviewing a branch before a merge, and for reusing the wording later as user documentation.

- `/commit-review` reviews the current branch against `origin/develop`; a base branch or commit range can be given.
- Topics group related commits; each commit line carries its hash, the file and the line numbers of its own diff.
- Changes of an existing behaviour are told as «Было / Стало / Зачем»; new things as «Добавлено / Зачем».
- Every commit line carries a mark of risk (🔴 great damage, 🟡 medium impact, 🟢 small impact), explained at the top of the page.
- After the list is saved, the skill builds an HTML review page (`build_review_page.py`, `review_template.html`):
  a checkbox per topic, a ticked topic folds to its title, a counter of checked topics, a click on a hash copies it.
  Each commit has a checkbox of its own, and its changed code opens under it, coloured as in an IDE (`commit_code.py`).
- `reference-example.md` is the approved sample list; the skill copies its shape exactly. The sample is in Russian,
  the list, the page and the reply are in the language you write in.
- Needs `git` and `python3`.

## Install

```
/plugin marketplace add JashIbra/commit-review
/plugin install commit-review@commit-review-marketplace
```

Or copy `plugins/commit-review/skills/commit-review/` into `~/.claude/skills/`.

If the skill is useful to you, a star on [the repository](https://github.com/JashIbra/commit-review) helps others find it.

## License

See [LICENSE](LICENSE).
