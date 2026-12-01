# CLAUDE.md

Guidance for AI agents working in this repository, the source of
https://docs.pjsip.org. Setup, builds and publishing are in `README.new.md`, which
replaces the outdated `README.md` at the end of the docs overhaul.

## Layout

- `docs/source/**/*.rst`: the hand-written pages (reStructuredText, Sphinx).
- `docs/source/conf.py`: Sphinx configuration. A full build generates the API
  reference from the pjproject submodule (Doxygen, then breathe-apidoc).
- `docs/source/pjproject`: the pjproject submodule. Its pinned commit is the
  pjproject the docs describe; read the source there to check what a page says.
- `docs/source/api/generated/`: generated and git-ignored. Do not edit.

## Building

With the virtual environment active, from `docs/`:

- Prose build: `python -m sphinx -j auto -b html source build/html`
- Full build: add `-D pj_full_build=1` (needs Doxygen).
- Sphinx does not warn about unresolved `:cpp:any:` or `:c:macro:` references
  unless `-n` is given. Use `-n` after a full build to check API links.
- A change must not add warnings in hand-written pages.

## Writing

- Follow `docs/source/specific-guides/other/writing-guide.rst`: heading levels,
  `:cpp:any:` for C and C++ symbols, `:c:macro:` for macros, `:pr:` and `:issue:`
  for pjproject pull requests and issues, `:source:` and `:sourcedir:` for links
  into the pjproject tree.
- Write plain, compact, direct sentences.
- Check every statement about PJSIP's behaviour against the pjproject source at
  the pinned commit. Cite the pull request that introduced a feature with `:pr:`.

## The pjproject pin

`conf.py` uses the submodule as pinned and never checks out another commit. To
document a newer pjproject, update the submodule's `master` (`checkout master`,
`pull --ff-only`) and commit the moved pin together with the doc changes it needs.

## Git

- Do not commit or push unless asked. Stage the changes for review.
- No AI attribution anywhere: no `Co-Authored-By` trailers and no "Generated
  with" lines in commit messages, pull request descriptions or files.
- Every push to `master` starts a Read the Docs build. Work on a branch.
