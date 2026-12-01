# pjproject_docs

> **Draft.** This file is being written to replace `README.md`. It describes the
> setup as it works today and is updated as the docs infrastructure changes.

This repository is the source of **https://docs.pjsip.org**, the documentation of
[PJSIP](https://github.com/pjsip/pjproject). It holds:

- hand-written pages in reStructuredText (`docs/source/**/*.rst`)
- the Sphinx configuration (`docs/source/conf.py`)
- pjproject itself, as a Git submodule (`docs/source/pjproject`), from which the
  API reference is generated with Doxygen and Breathe

Read the Docs (RTD) builds and publishes the site whenever `master` is pushed.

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


## Building the docs locally

### Two kinds of build

| | Prose build | Full build |
|---|---|---|
| What it does | Builds the hand-written pages | Also runs Doxygen over pjproject and generates the API reference, as RTD does |
| API reference pages | Missing | Generated |
| Links to API symbols (`:cpp:any:`, `:c:macro:`) | Unresolved (plain text) | Resolved |
| Needs | Git, Python | Git, Python, Doxygen, a C compiler and `make` |
| Linux | Yes | Yes |
| macOS | Yes | Yes |
| Windows | Yes | Through WSL 2 (see below) |
| Time (fresh, 8+ cores) | Seconds | About 1.5 minutes |

The prose build is enough to check that a page renders. Do a full build before
you submit changes that link to API symbols, or that touch the build itself.

After one full build, later prose builds reuse the generated API pages, so API
links resolve in prose builds as well and they stay fast. Repeat the full build
when you want the API reference to follow a newer pjproject.

### 1. Install the prerequisites

Python 3.11 or newer is recommended (tested with 3.13).

**Linux (Debian, Ubuntu)**

```sh
sudo apt install git python3 python3-venv doxygen build-essential
```

**Linux (Fedora)**

```sh
sudo dnf install git python3 doxygen gcc make
```

**macOS**

```sh
xcode-select --install          # Git, C compiler and make
brew install python doxygen     # needs Homebrew: https://brew.sh
```

**Windows**

For the prose build, install Git and Python natively, for example in PowerShell:

```powershell
winget install Git.Git Python.Python.3.13
```

For the full build, use WSL 2 for now: install it with `wsl --install`, open the
Ubuntu shell, and follow the Linux instructions from there. Keep the clone in the
Linux file system (for example `~/pjproject_docs`), not under `/mnt/c`, which is
much slower. The full build needs WSL because `conf.py` currently runs pjproject's
`./configure`. Removing that step is planned, after which Windows only needs
Doxygen for the full build.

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

### 4. Build

Run the build from the `docs` directory, with the virtual environment active.

**Prose build**, on any OS:

```sh
cd docs
python -m sphinx -j auto -b html source build/html
```

**Full build**, on Linux, macOS or WSL:

```sh
cd docs
READTHEDOCS=True python -m sphinx -j auto -b html source build/html
```

`READTHEDOCS=True` is what makes `conf.py` run the API generation. Leave it unset
for prose builds.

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

- The output of either build ends with `build succeeded` and `The HTML pages are in
  build/html.`
- A prose build in a fresh clone reports about 440 warnings, nearly all
  `unknown document: '/api/generated/...'`. These come from the missing API pages
  and are expected.
- A full build prints a `==>` line for each step it runs (`git checkout`,
  `./configure`, `doxygen` for each of pjlib, pjlib-util, pjnath, pjmedia and
  pjsip, then `breathe-apidoc`), and reports about 60 warnings, mostly from the
  generated API pages. A warning that names a hand-written page should be fixed.
- After a full build, `docs/source/api/generated/` holds a directory for each
  library.

Verified on Linux (Ubuntu, Python 3.13, Doxygen 1.9.8, Sphinx 9.2) on 2026-12-01.
Not yet verified on macOS or Windows: if you set up on one of them, please report
what differed.

### Notes

- **The full build modifies the submodule.** It checks out the pjproject version set
  by `pjproject_tag` in `conf.py` (normally `master`) and runs `./configure` in it,
  which leaves generated files there. Git will show the submodule as modified; this
  is harmless, and these changes are not committed.
- **Which pjproject gets documented.** The full build checks out the submodule's
  local `master` branch, which is only as new as your last pull. To document the
  latest pjproject, update that branch first:

  ```sh
  git -C docs/source/pjproject checkout master
  git -C docs/source/pjproject pull --ff-only
  ```

- **Read the Docs uses a different toolchain** (Python 3.7, older Sphinx) for now.
  Upgrading it to match the versions above is planned, so a page can occasionally
  render differently on the live site than locally.
