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
  title, set in the toctree.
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
  redirect, so rename only for a clear gain, and always add the redirect.

## Writing

- Follow `docs/source/specific-guides/other/writing-guide.rst`: heading levels,
  `:cpp:any:` for C and C++ symbols, `:c:macro:` for macros, `:pr:` and `:issue:`
  for pjproject pull requests and issues, `:source:` and `:sourcedir:` for links
  into the pjproject tree.
- Write plain, compact, direct sentences.
- Check every statement about PJSIP's behaviour against the pjproject source at
  the pinned commit. Cite the pull request that introduced a feature with `:pr:`.

## Moving pages

When moving, renaming or removing a page, add an "old new" line to
`docs/source/redirects.txt` so that the old URL keeps working, and fix the
references to it. Build with `-E -n` (a full re-read; an incremental build does
not repeat warnings of unchanged pages) to find the references left.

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
- To sync: move the pin, run `python sync/check_upstream_docs.py`, port each
  changed section to its page by meaning (not line by line), map new sections in
  the manifest, then set `synced` to the pin.

## The pjproject pin

`conf.py` uses the submodule as pinned and never checks out another commit. To
document a newer pjproject, update the submodule's `master` (`checkout master`,
`pull --ff-only`) and commit the moved pin together with the doc changes it needs.

## Git

- Do not commit or push unless asked. Stage the changes for review.
- No AI attribution anywhere: no `Co-Authored-By` trailers and no "Generated
  with" lines in commit messages, pull request descriptions or files.
- Every push to `master` starts a Read the Docs build. Work on a branch.
