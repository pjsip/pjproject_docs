# pjproject_docs

[![Documentation Status](https://readthedocs.org/projects/pjsip/badge/?version=latest)](https://docs.pjsip.org/en/latest/)

> **Draft.** This file replaces `README.md` at the end of the docs overhaul. It
> describes the setup as it works on this branch.

This repository is the source of **https://docs.pjsip.org**, the documentation of
[PJSIP](https://github.com/pjsip/pjproject). It holds:

- hand-written pages in reStructuredText (`docs/source/**/*.rst`)
- the Sphinx configuration (`docs/source/conf.py`)
- pjproject itself, as a Git submodule (`docs/source/pjproject`), from which the
  API reference is generated with Doxygen and Breathe

Read the Docs (RTD) builds and publishes the site whenever `master` is pushed.

For heading levels, references to PJSIP symbols and cross-references, see the
[writing guide](docs/source/specific-guides/other/writing-guide.rst).

## Contents

- [Building the docs locally](#building-the-docs-locally)
  - [Two kinds of build](#two-kinds-of-build)
  - [1. Install the prerequisites](#1-install-the-prerequisites)
  - [2. Clone the repository](#2-clone-the-repository)
  - [3. Create a Python virtual environment](#3-create-a-python-virtual-environment)
  - [4. Build](#4-build)
  - [5. View the result](#5-view-the-result)
  - [Checking your setup](#checking-your-setup)
  - [Notes](#notes)
- [Which pjproject the docs describe](#which-pjproject-the-docs-describe)
- [Moving, renaming or removing a page](#moving-renaming-or-removing-a-page)
- [Publishing](#publishing)
  - [Releasing the docs for a PJSIP version](#releasing-the-docs-for-a-pjsip-version)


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

The prose build is enough to check that a page renders. Do a full build before
you submit changes that link to API symbols, or that touch the build itself.

After one full build, later prose builds reuse the generated API pages, so API
links resolve in prose builds as well, and a prose build after editing a page takes
about half a minute. Repeat the full build when the pjproject submodule has moved.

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

The pjproject submodule is required by both builds (the docs read the PJSIP version
from it), so clone with submodules:

```sh
git clone --recurse-submodules https://github.com/pjsip/pjproject_docs.git
cd pjproject_docs
```

The clone is about 150 MB. If you cloned without `--recurse-submodules`, run
`git submodule update --init` in the clone.

### 3. Create a Python virtual environment

Linux and macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell refuses to run `Activate.ps1`, allow local scripts once with
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

Activate the environment again in every new terminal before building.
`requirements.txt` pins the exact versions RTD uses, so local pages render as on
the live site.

### 4. Build

Run the build from the `docs` directory, with the virtual environment active. The
commands are the same on every OS.

**Prose build:**

```sh
cd docs
python -m sphinx -j auto -b html source build/html
```

**Full build:**

```sh
cd docs
python -m sphinx -j auto -D pj_full_build=1 -b html source build/html
```

RTD always does a full build; `pj_full_build` is only needed locally.

To start from a clean state, delete `docs/build`.

### 5. View the result

Open `docs/build/html/index.html` in a browser, or serve the directory:

```sh
python -m http.server -d build/html 8000
```

and browse to http://localhost:8000.

### Checking your setup

These are the results of a working setup. Use them to confirm an installation,
whether you are a person or an agent following these steps.

- Either build prints `Using pjproject version 2.18-dev (2.18-14-g4b4026905)` near
  the start (with the version and commit of the pinned submodule), and ends with
  `build succeeded` and `The HTML pages are in build/html.`
- A prose build in a fresh clone reports about 440 warnings, nearly all
  `unknown document: '/api/generated/...'`. These come from the missing API pages
  and are expected.
- A full build prints a `==>` line for each step it runs: `doxygen` for each of
  pjlib, pjlib-util, pjnath, pjmedia and pjsip, then `breathe.apidoc` for each.
  It reports about 50 warnings, mostly from the generated API pages. A warning
  that names a hand-written page should be fixed.
- After a full build, `docs/source/api/generated/` holds a directory for each
  library, and `git status` shows no changes in the submodule.

Verified on Linux (Ubuntu, Python 3.12 and 3.13, Doxygen 1.9.8) on 2026-12-01.
Not yet verified on macOS or Windows: if you set up on one of them, please report
what differed.

### Notes

- The full build writes Doxygen's XML into `docs/xml/` of each pjproject component.
  pjproject's `.gitignore` covers it, so the submodule stays clean.
- If a full build fails with `Doxygen is needed for a full build, but it is not on
  PATH`, install Doxygen or fix `PATH` (see step 1).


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

Links to the live site must keep working. When you move, rename or remove a page,
add a line to `docs/source/redirects.txt` with the old and the new page name,
without `.rst`:

```
specific-guides/sip/dtmf    guides/sip/dtmf
```

A removed page redirects to the page that replaces it. The old URL then serves a
small page that forwards the browser to the new one. The build fails if the old
page still exists or the new one does not.

Then fix the references to the page. Sphinx warns about each one it cannot
resolve (`unknown document`, or `reference target not found` with `-n`).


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

2. Do a full build and check the result.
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
