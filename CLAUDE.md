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

## Layout

- `docs/source/**/*.rst`: the hand-written pages (reStructuredText, Sphinx).
- `docs/source/conf.py`: Sphinx configuration. A full build generates the API
  reference from the pjproject submodule (Doxygen, then breathe-apidoc).
- `docs/source/pjproject`: the pjproject submodule. Its pinned commit is the
  pjproject the docs describe; read the source there to check what a page says.
- `docs/source/api/generated/`: generated and git-ignored. Do not edit.
- `docs/source/redirects.txt`: old URLs of moved and removed pages.
- `tools/`: the build and maintenance tools, run through `tools/docs.py`.
- `sync/`: state for keeping the docs in step with pjproject.

## Starting a session

Run `python tools/docs.py setup` first (`py tools/docs.py setup` on Windows). It
checks out the pjproject submodule at its pin, which the API reference and every
check of PJSIP's behaviour need, and installs the pinned packages and Doxygen in
`.venv`. It is quick when everything is already there. Then read `OVERHAUL.md` for
where the work stands.

## Tools

Use `tools/docs.py` (Python 3.13+, or 3.12 but slower, on any OS) rather than
calling Sphinx or the scripts directly:

- `python tools/docs.py setup`: check out the submodule if missing, create
  `.venv`, and install the pinned packages and Doxygen 1.9.8 (the version Read the
  Docs uses) in it. The other commands then run inside `.venv` by themselves.
- `python tools/docs.py build [--full]`: build `docs/build/html`; `--full` also
  generates the API reference with Doxygen. After changing pages, build so that
  the reviewer's preview of `docs/build/html` is current.
- `python tools/docs.py check`: full, nitpicky build and every check. Run it
  before staging; it must pass. It fails on a new warning in a hand-written page,
  on an unresolved API reference not in `tools/known_broken_refs.txt`, on a
  published URL that no longer resolves, on a broken internal link, and on an
  unmapped section of a converted pjproject file.
- `python tools/docs.py move OLD NEW ...`: move or rename pages (see below).
- `python tools/docs.py sync-status`: what changed in the pjproject files the
  docs convert.

## Audience

The docs are read by people and by LLMs (agents fetching pages, search and
retrieval systems). Write every page for both:

- Make each page self-contained. Say which API layer it is about (PJSUA2,
  PJSUA-LIB or the lower layers) and which PJSIP versions it applies to. Do not
  rely on the reader having read another page first; link to it instead.
- Be explicit and exact. Name symbols with their roles so that they link to the
  API reference, give defaults and units, and give the release or `:pr:` that
  introduced a feature rather than "recently" or "new".
- Use descriptive page titles and headings. A menu entry may carry a shorter
  title, set in the toctree. The left menu also shows the headings inside pages;
  do not hide them with `:titlesonly:`.
- Put facts in the text, not only in images. Make code examples complete.
- Use the same term for the same thing throughout.

## Search engines

Most readers arrive from a search engine, so titles and URLs matter:

- The page title (the first heading, which also becomes the HTML title) is
  descriptive and contains the words people search for, including "PJSIP" and the
  platform or feature: "PJSIP for Android features", not "Features". Each title
  is unique. To shorten a menu entry, give it a title in the toctree; never
  shorten the page title for the menu.
- The file name is the URL. Use lowercase, descriptive words separated by hyphens
  (`dns-srv-failover.rst`). Search engines read an underscore as part of a word.
- URLs are permanent. A moved or renamed page loses some ranking even with a
  redirect, so rename only for a clear gain.

## Writing

- Follow `docs/source/specific-guides/other/writing-guide.rst`: heading levels,
  `:cpp:any:` for C and C++ symbols, `:c:macro:` for macros, `:pr:` and `:issue:`
  for pjproject pull requests and issues, `:source:` and `:sourcedir:` for links
  into the pjproject tree.
- Write plain, compact, direct sentences.
- Check every statement about PJSIP's behaviour against the pjproject source at
  the pinned commit. Cite the pull request that introduced a feature with `:pr:`.
- A page created before it is written is a placeholder: under its title and opening
  sentence, put the comment `.. PLACEHOLDER: to be written` (or `partly written`)
  and a note starting "**To be written.**" with an outline of the page. `check`
  lists these pages. Remove both when the page is written. Placeholders must not
  reach `master`.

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
document a newer pjproject, update the submodule's `master` (`checkout master`,
`pull --ff-only`) and commit the moved pin together with the doc changes it needs.

## Git

- Do not commit or push unless asked. Stage the changes for review.
- No AI attribution anywhere: no `Co-Authored-By` trailers and no "Generated
  with" lines in commit messages, pull request descriptions or files.
- Keep pull request descriptions brief: one short bullet per change or result.
- Every push to `master` starts a Read the Docs build. Work on a branch.
