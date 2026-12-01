# pjproject_docs

[![Documentation Status](https://readthedocs.org/projects/pjsip/badge/?version=latest)](https://docs.pjsip.org/en/latest/)

This repository is the source of **https://docs.pjsip.org**, the documentation of
[PJSIP](https://github.com/pjsip/pjproject). It holds:

- hand-written pages in reStructuredText (`docs/source/**/*.rst`)
- the Sphinx configuration (`docs/source/conf.py`)
- pjproject itself, as a Git submodule (`docs/source/pjproject`), from which the
  API reference is generated with Doxygen and Breathe
- the tools that build and check the docs (`tools/`), and the state for keeping
  them in step with pjproject (`sync/`)

Read the Docs (RTD) builds and publishes the site whenever `master` is pushed.

For heading levels, references to PJSIP symbols and cross-references, see the
[writing guide](docs/source/specific-guides/other/writing-guide.rst). AI agents:
see [CLAUDE.md](CLAUDE.md).

## Contents

- [Building the docs locally](#building-the-docs-locally)
  - [Two kinds of build](#two-kinds-of-build)
  - [1. Install the prerequisites](#1-install-the-prerequisites)
  - [2. Clone the repository](#2-clone-the-repository)
  - [3. Set up](#3-set-up)
  - [4. Build](#4-build)
  - [5. View the result](#5-view-the-result)
- [Checking your changes](#checking-your-changes)
- [Which pjproject the docs describe](#which-pjproject-the-docs-describe)
- [Moving, renaming or removing a page](#moving-renaming-or-removing-a-page)
- [Pages converted from pjproject files](#pages-converted-from-pjproject-files)
- [Publishing](#publishing)
  - [Releasing the docs for a PJSIP version](#releasing-the-docs-for-a-pjsip-version)

Every command below is `python tools/docs.py ...`. Run it with any Python 3.12 or
newer: `python3` on Linux and macOS, `py` on Windows, if `python` is not that.


## Building the docs locally

### Two kinds of build

| | Prose build | Full build |
|---|---|---|
| What it does | Builds the hand-written pages | Also runs Doxygen over pjproject and generates the API reference, as RTD does |
| API reference pages | Missing | Generated |
| Links to API symbols (`:cpp:any:`, `:c:macro:`) | Unresolved (plain text) | Resolved |
| Needs | Git, Python | Git, Python, Doxygen |
| Time (fresh, 4 parallel jobs) | Seconds | About 2 to 3 minutes |

Both work on Linux, macOS and Windows.

The prose build is enough to check that a page renders. After one full build,
later prose builds reuse the generated API pages, so API links resolve in them as
well, and a prose build after editing a page takes about half a minute. Repeat the
full build when the pjproject submodule has moved.

### 1. Install the prerequisites

Python 3.12 or newer is needed.

**Linux (Debian, Ubuntu)**

```sh
sudo apt install git python3 python3-venv doxygen
```

Ubuntu 24.04 and Debian 13 have a recent enough Python. On older releases, install
a newer Python first.

**Linux (Fedora)**

```sh
sudo dnf install git python3 doxygen
```

**macOS**

```sh
xcode-select --install          # Git
brew install python doxygen     # needs Homebrew: https://brew.sh
```

**Windows** (PowerShell)

```powershell
winget install Git.Git Python.Python.3.13 DimitriVanHeesch.Doxygen
```

Open a new terminal afterwards, and check that `git --version`, `py --version` and
`doxygen --version` all work. If `doxygen` is not found, add its `bin` directory
(normally `C:\Program Files\doxygen\bin`) to `PATH`.

### 2. Clone the repository

```sh
git clone --recurse-submodules https://github.com/pjsip/pjproject_docs.git
cd pjproject_docs
```

The clone is about 150 MB. Without `--recurse-submodules`, the setup step below
fetches the pjproject submodule.

### 3. Set up

```sh
python tools/docs.py setup
```

This creates a Python virtual environment in `.venv`, installs the exact package
versions RTD uses (`requirements.txt`), and says whether Doxygen was found. The
other commands run inside `.venv` by themselves; there is nothing to activate.

### 4. Build

```sh
python tools/docs.py build             # prose build
python tools/docs.py build --full      # full build, with the API reference
```

The HTML goes to `docs/build/html`. Add `--clean` to build from scratch.

### 5. View the result

```sh
python tools/docs.py serve
```

and browse to http://localhost:8000. Or open `docs/build/html/index.html` in a
browser.


## Checking your changes

Before submitting changes, run:

```sh
python tools/docs.py check
```

It does a full build that re-reads every page with all warnings on (in
`docs/build/check`), then checks that:

- the hand-written pages have no warnings, except unresolved API references listed
  in `tools/known_broken_refs.txt`. Fix a listed one and remove it from the list;
  never add one. `--update-known-refs` rewrites the list from the current build.
- every page published on `master` still exists, as a page or as a redirect to an
  existing page, and every internal link resolves
- every section of the pjproject files that pages are converted from is mapped to
  a page

The last lines show the result of each check; all must be `ok`. With `--no-api` it
reuses the generated API pages instead of running Doxygen.


## Which pjproject the docs describe

The docs describe the pjproject commit that the submodule is pinned to. The build
uses that commit as it is and never checks out anything else. To see the pin:

```sh
git submodule status
```

To move the docs to the latest pjproject:

```sh
git -C docs/source/pjproject checkout master
git -C docs/source/pjproject pull --ff-only
```

`git status` then shows `docs/source/pjproject` as modified. Commit it, together
with any doc changes for what is new in pjproject, so that the history records
which pjproject commit the docs were checked against.


## Moving, renaming or removing a page

Links to the live site must keep working. Move or rename pages with:

```sh
python tools/docs.py move guides/sip/dtmf guides/sip/sip-dtmf
```

Page names are the path below `docs/source` without `.rst`; give several OLD NEW
pairs, or `--file` with one pair per line, and `--dry-run` to see what would change.
The command moves the pages, and the images beside them, with `git mv`, rewrites
every reference to them in other pages, and adds a redirect from the old URL to
`docs/source/redirects.txt` for each page published on `master`. The old URL then
serves a small page that forwards the browser to the new one. Then give a new page
its menu entry, if its section changed, and run `check`.

To remove a page, delete it and add a line to `docs/source/redirects.txt` with its
name and the page that replaces it. The build fails if a redirected page still
exists or the page it points to does not.


## Pages converted from pjproject files

Some pages are converted from files in pjproject: the Zephyr RTOS guide from
`README_Zephyr.md`. `sync/upstream-docs.toml` maps each section of such a file to
its page, and records the pjproject commit the pages reflect. The pjproject file is
the master copy: change it there first. To see what changed upstream since the
last sync:

```sh
python tools/docs.py sync-status
```


## Publishing

RTD builds `latest` (https://docs.pjsip.org/en/latest/) from `master` on every
push. Each Git tag of this repository can be published as a version of the docs,
such as https://docs.pjsip.org/en/2.18/. RTD project settings are at
https://readthedocs.org/projects/pjsip/, and build logs at
https://readthedocs.org/projects/pjsip/builds/.

Each push starts an RTD build, so work on a branch and merge when ready.

### Releasing the docs for a PJSIP version

For example, for PJSIP 2.18:

1. Pin the submodule to the release tag:

   ```sh
   git -C docs/source/pjproject fetch --tags origin
   git -C docs/source/pjproject checkout 2.18
   ```

2. Run `python tools/docs.py check` and look at the result.
3. Commit, tag and push:

   ```sh
   git add docs/source/pjproject
   git commit -m "Pin pjproject to 2.18"
   git tag 2.18
   git push origin master 2.18
   ```

4. On https://readthedocs.org/projects/pjsip/versions/, activate version `2.18`.

`latest` then shows 2.18 as well, until the pin is next moved to a newer pjproject
(see [Which pjproject the docs describe](#which-pjproject-the-docs-describe)).

If the build of a tag fails, fix the problem on `master`, then move the tag:
`git tag -f 2.18` and `git push -f origin 2.18`.
