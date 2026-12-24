# pjproject changes triaged for the docs

One row for every change merged into pjproject master whose triage is finished,
with one section per sync step. Changes whose doc work is still to be done are
open items in `pjproject.toml`; when the work is done, they move here, to the
section of the step that finished them. `python tools/docs.py check` fails when a
change up to `triaged` is in neither place, or in both.

- **Change**: `#NNNN` for a pull request; the commit hash (9 characters) for a
  security fix merged from a private fork.
- **Verdict**: `no doc change`; `updated` (pages in the last column);
  `new page`; `datasheet` (the features pages); `header comment` (fixed in
  pjproject); or several of them, separated by commas.
- **Pages**: page names, as in `toctree` entries.

Rows only grow: do not rewrite the verdicts of earlier steps.
