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

Run `python tools/docs.py setup` first (`python3` on Linux and macOS if there is no
`python`, `py` on Windows). It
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
  the reviewer's preview of `docs/build/html` is current. After changing
  pjproject's header comments, use `build --clean`: `--full` regenerates the API
  pages but keeps the cached ones, so the preview still shows the old text.
- `python tools/docs.py check`: full, nitpicky build and every check. Run it
  before staging; it must pass. It fails on a new warning in a hand-written page,
  on an unresolved API reference not in `tools/known_broken_refs.txt`, on a
  published URL that no longer resolves, on a broken internal link, and on an
  unmapped section of a converted pjproject file.
- `python tools/docs.py move OLD NEW ...`: move or rename pages (see below).
- `python tools/docs.py sync-status`: what changed in the pjproject files the
  docs convert.
- `python tools/docs.py extract PAGE DIR [--lang cpp]`: write a page's code
  blocks to files, to build and run them (see "Example programs").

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

- The page title (the first heading) becomes the HTML title, with
  "— PJSIP documentation" appended, so it need not contain "PJSIP". It is
  descriptive and unique: it names the platform or feature people search for,
  "Android features" or "Building PJSIP for iOS with CMake", not "Features" or
  "Build with CMake", which other pages share. To shorten a menu entry, give it a
  title in the toctree; never shorten the page title for the menu.
- The file name is the URL. Use lowercase, descriptive words separated by hyphens
  (`dns-srv-failover.rst`). Search engines read an underscore as part of a word.
- URLs are permanent. A moved or renamed page loses some ranking even with a
  redirect, so rename only for a clear gain.

## Writing

- Follow `docs/source/contributing/writing-guide.rst`: heading levels,
  `:cpp:any:` for C and C++ symbols, `:c:macro:` for macros, `:pr:` and `:issue:`
  for pjproject pull requests and issues, `:source:` and `:sourcedir:` for links
  into the pjproject tree.
- Write plain, compact, direct sentences. `README.md` is the reference for how
  compact: the maintainer approved its register.
- For a typedef or a typedef'd struct of PJSUA2, `:cpp:any:` resolves only
  without the namespace: ``:cpp:any:`ToneDescVector` ``, not
  ``:cpp:any:`pj::ToneDescVector` ``. Classes take the namespace:
  ``:cpp:any:`pj::ToneGenerator` ``.
- Link a topic to the guide page that covers it (the PJSUA-LIB or PJSUA2 Guide, or
  Guides) rather than to its API reference group. Link the API reference only when
  no page covers it; symbols still link to it through `:cpp:any:`.
- Check every statement about PJSIP's behaviour against the pjproject source at
  the pinned commit. Cite the pull request that introduced a feature with `:pr:`.
- Do not copy lists that pjproject can print, such as every `configure` or CMake
  option: say how to list them (`./configure --help`, `cmake -LH -N <build-dir>`) and
  give one example. A copied list goes out of date.
- trac.pjsip.org is retired; its pages moved to this site. Link a trac page that did
  not move to its Internet Archive copy (`web.archive.org`), and say in the text that
  it is obsolete: what the docs link to there is obsolete.
- Keep the features datasheet complete. When a page covers a feature or an RFC that
  `overview/features.rst` and its pages (`overview/features_*.rst`, and the
  `common/common_*.rst` files they include) do not list, check it in the source and add
  it there in the same change, with its release and `:pr:`.
- A page created before it is written is a placeholder: under its title and opening
  sentence, put the comment `.. PLACEHOLDER: to be written` (or `partly written`)
  and a note starting "**To be written.**" with an outline of the page. `check`
  lists these pages. Remove both when the page is written. Placeholders must not
  reach `master`.

## Example programs

Use snippets. A complete program must keep building as pjproject changes, so there is
one only on the Getting Started pages (the language pages in "Developing with PJSIP",
`get-started/c`, `cpp`, `python`, `java-kotlin` and `csharp`, and the PJSIP Guide's),
where it shows the structure of an application: create, initialize, create transports, start, add accounts, run, destroy.
Every other page uses snippets and says where each goes in that structure: in the
settings before `pjsua_init()`, in a callback, after `pjsua_start()`, and so on (for
PJSUA-LIB, a step of the life cycle in `pjsua-lib/initialization`, label
`pjsua_lib_life_cycle`). What a program's output would show, such as the order of
states or the steps of an operation, goes in the text. Pages that still have complete
programs are listed in `OVERHAUL.md`.

Snippets:

- Every snippet compiles: put it in a function in a scratch file with the headers it
  needs, and build it without warnings (`tools/examples.mk`, as for a program).
- Every variable a snippet uses is declared in it, or the text before it says what
  the variable is and where it comes from ("``call_slot``, the call's slot from
  ``pjsua_call_get_conf_port()``"). A variable the scratch file has to supply is
  one the reader has to guess.
- A short excerpt of output, such as lines of the call report, may show a format. It
  comes from a real run.

A complete program on a Getting Started page is built and run before the page is
staged, and the page shows exactly the code that ran:

- Build pjproject in the submodule, `docs/source/pjproject`, which `setup` keeps at
  the pin (`README.md`, "Testing the example programs"), configured with the features
  the program needs (OpenSSL for TLS and SRTP), and `CFLAGS=-fPIC` for the bindings.
  The build's files are git-ignored, and Doxygen and Sphinx skip them. Put a CMake
  build directory outside the submodule. Extract the page's blocks with `python tools/docs.py extract`, and
  build C and C++ ones with `tools/examples.mk` (see the comment at its top). For
  the bindings, build them as the Get Started pages say.
- Run each program at least three times, and show output that every run gives
  (apart from times, ports and addresses).

Programs and output excerpts:

- Programs talk to themselves or to a local address (127.0.0.1, or a second
  account in the same program), never to a public server such as a public STUN
  server, which would reveal the machine's public IP address.
- Output shown on a page may contain a private LAN address (192.168.x.x), but no
  home directory paths, user names, host names or public IP addresses.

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
document a newer pjproject, update the submodule's `master` (`checkout master`,
`pull --ff-only`) and commit the moved pin together with the doc changes it needs.

## Git

- Do not commit or push unless asked. Stage the changes for review.
- No AI attribution anywhere: no `Co-Authored-By` trailers and no "Generated
  with" lines in commit messages, pull request descriptions or files.
- Commit messages: a subject line, a blank line, then one bullet per change.
- Keep pull request descriptions brief: one short bullet per change or result.
- Every push to `master` starts a Read the Docs build. Work on a branch.
