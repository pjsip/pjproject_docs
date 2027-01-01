# CLAUDE.md

Guidance for AI agents working in this repository, the source of
https://docs.pjsip.org. Setup, builds and publishing are in `README.md`. The
docs overhaul in progress, its plan and status, is in `OVERHAUL.md`.

## Working with the maintainer

- Propose before changing. For anything beyond a trivial fix, describe the
  concrete changes (which pages move, merge, split or get rewritten, and what
  else is affected) and wait for the maintainer's go-ahead.
- Agreement with a proposal is not a go-ahead. Once the maintainer agrees, ask
  whether to start, and start only on a yes.
- A general "okay" to a large plan does not approve every item in it. Go through
  each part (for the reorganization, each menu section) before changing it.
- When done, build the preview and stage the changes for review (see "Tools" and
  "Git"). Commit or push only when asked.
- In a merge between this repository's `master` and a branch, lose nothing that
  `master` added. Where the branch rewrote, moved or removed the page, move `master`'s
  additions to the page that now covers the topic, rather than keeping the branch's
  version alone.

## Layout

- `docs/source/**/*.rst`: the authored pages (reStructuredText, Sphinx).
- `docs/source/conf.py`: Sphinx configuration. A full build generates the API
  reference from the pjproject submodule (Doxygen, then breathe-apidoc).
- `docs/source/pjproject`: the pjproject submodule. Its pinned commit is the
  pjproject the docs describe; read the source there to check what a page says.
- `docs/source/api/generated/`: generated and git-ignored. Do not edit.
- `docs/source/redirects.txt`: old URLs of moved and removed pages.
- `tools/`: the build and maintenance tools, run through `tools/docs.py`.
- `sync/`: state for keeping the docs in step with pjproject.

## Starting a session

Run `python tools/docs.py setup` first (`python3` on Linux and macOS if there is no
`python`, `py` on Windows). It
checks out the pjproject submodule at its pin, which the API reference and every
check of PJSIP's behaviour need, and installs the pinned packages and Doxygen in
`.venv`. It is quick when everything is already there. Then read `OVERHAUL.md` for
where the work stands.

## Pulling the latest changes

"Pull the latest changes" (`README.md`, "Get the latest changes") means all three
steps: `git pull` in this repository, `python tools/docs.py setup`, then build the
docs, so that the maintainer's preview in `docs/build/html` shows what was pulled.
When `setup` says the pin moved, build with `build --full --clean`: the API pages
must be generated again, and the build state left from the old pin can make Breathe
fail. Otherwise `build` is enough.

## Tools

Use `tools/docs.py` (Python 3.13+, or 3.12 but slower, on any OS) rather than
calling Sphinx or the scripts directly:

- `python tools/docs.py setup`: check out the submodule at its pin (run it again after
  `git pull` in this repository; it checks out the pinned commit and does not pull
  pjproject; it leaves modified files and unpushed commits alone), create
  `.venv`, and install the pinned packages and Doxygen 1.9.8 (the version Read the
  Docs uses) in it. The other commands then run inside `.venv` by themselves.
- `python tools/docs.py build [--full]`: build `docs/build/html`; `--full` also
  generates the API reference with Doxygen. After changing pages, build so that
  the reviewer's preview of `docs/build/html` is current. After changing
  pjproject's header comments, use `build --full --clean`: `--full` alone regenerates
  the API pages but keeps the cached ones, so the preview still shows the old text,
  and `--clean` alone does not run Doxygen.
- `python tools/docs.py check`: full, nitpicky build and every check. Run it
  before staging; it must pass. It fails on a new warning in an authored page,
  on an unresolved API reference not in `tools/known_broken_refs.txt`, on a
  published URL that no longer resolves, on a broken internal link, on an
  unmapped section of a converted pjproject file, on a pjproject change in the
  pin that is not triaged, and on a release citation that breaks the writing guide's
  rules.
- `python tools/docs.py citations`: the release citations check alone (every `:pr:`
  gives its release; every "``master`` after X.Y" cites its pull request, commit or
  advisory). It runs in seconds without `.venv`; CI runs it as a job of its own.
- `python tools/docs.py move OLD NEW ...`: move or rename pages (see below).
- `python tools/docs.py sync-status`: what changed in the pjproject files the
  docs convert, and where the triage of pjproject changes stands.
- `python tools/docs.py sync-list [--until YYYY-MM-DD | --to REF]`: the pjproject
  changes to triage before the pin moves; changes nothing (see "The pjproject pin").
- `python tools/docs.py sync-apply [--until ... | --to ...] [--dry-run]`: move the pin
  to the end of a sync step and record the step in `sync/`.
- `python tools/docs.py sync-behind [--report FILE]`: how far the docs are behind
  pjproject `master`; changes nothing. The weekly workflow
  `.github/workflows/sync-behind.yml` runs it.
- `python tools/docs.py extract PAGE DIR [--lang cpp]`: write a page's code
  blocks to files, to build and run them (see "Example programs" in the writing guide).

## Writing pages

Read `docs/source/contributing/writing-guide.rst` before writing or changing a page,
and follow it: the audience (people and LLMs), titles and URLs, the writing rules
(roles, checking against the source, releases and `:pr:`, trac links, the features
datasheet, placeholders) and the rules for example programs and output excerpts. It is
the one place for these rules, for people and agents alike. Pages that still have
complete programs are listed in `OVERHAUL.md`.

## Editing pjproject

Changes to pjproject's header comments are documentation work. Changes to its
code are not: report them instead (`OVERHAUL.md` lists those found).

- Commit comment fixes on the submodule's `docs-overhaul` branch (`OVERHAUL.md`,
  "Phase 3"). `setup` leaves the submodule at the pin on a detached HEAD: first run
  `git -C docs/source/pjproject checkout docs-overhaul`, and check that the pin is
  the branch's tip.

- A header comment is the specification. Do not rewrite it to match what the
  implementation does today: the code may cover only part of what the comment
  promises. Where the code falls short, describe the actual behaviour in the
  guide page and report the gap.
- Fix only what is wrong as text: a value that differs from the code (a stated
  default that is not the `#define`'s value), something the interface makes
  impossible (NULL for a parameter passed by value), and garbled text (remove
  only the broken words; do not replace the comment with its PJSUA-LIB
  counterpart's). A note on current support may be widened, never narrowed. When
  unsure, list the candidate and ask.
- Keep comments minimal. Set the end year of the Teluu copyright line of each
  file you touch to the current year.
- Check the changed headers compile without warnings, as C and as C++11.

## Moving pages

Move or rename pages with `python tools/docs.py move OLD NEW ...` (page names
without `.rst`; `--dry-run` shows what would change). It moves the pages and the
images beside them with `git mv`, rewrites every reference to them, and updates
`docs/source/redirects.txt`: a redirect for each page published on `master`,
none for a page that exists only on the branch. Then give new pages a menu entry
and run `check`. To remove a page, delete it and add its "old new" line to
`redirects.txt` by hand, pointing to the page that replaces it.

## Pages converted from pjproject files

Some pages are converted from files in pjproject, listed in
`sync/upstream-docs.toml` with the section-to-page mapping and the pjproject
commit they were last synced from (`get-started/zephyr/` from `README_Zephyr.md`).
Each such page says so in a comment at its top.

- The pjproject file is the master copy. Do not change a converted page's content
  without the same change upstream.
- The conversion keeps the upstream text. The only differences allowed: links to
  pages instead of "section N", links into the pjproject tree for repository paths,
  note boxes for GitHub notes, list tables for Markdown tables, a short opening
  paragraph and the availability note on each page, and headings that split long
  sections.
- To sync: move the pin, run `python tools/docs.py sync-status`, port each changed
  section to its page by meaning (not line by line), map new sections in the
  manifest, then set `synced` to the pin.

## The pjproject pin

`conf.py` uses the submodule as pinned and never checks out another commit. To
document a newer pjproject, follow the `sync-pjproject` skill
(`.claude/skills/sync-pjproject/SKILL.md`): triage the changes merged since the last
sync (`sync-list`), propose the doc work, then move the pin (`sync-apply`) and update
the pages together with `sync/pjproject.toml` and `sync/pjproject-done.md`. `check` fails when
the pin contains a change on `master` that is not triaged.

## Git

- Do not commit or push unless asked. Stage the changes for review.
- An approval to commit covers only the work it was given for. Stage later work and
  ask again.
- Write to GitHub only when asked: pull request descriptions, review replies,
  comments, and opening or closing issues and pull requests.
- Commit messages: a subject line, a blank line, then one bullet per change.
- Keep pull request descriptions brief: one short bullet per change or result.
- Every change to `master` starts a Read the Docs build. Work on a branch. `master`
  accepts changes only through pull requests whose two checks pass ("Build and site
  checks" and "Release citations"); direct pushes are refused. Tags can still be
  pushed.
