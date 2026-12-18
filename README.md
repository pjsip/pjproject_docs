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
[writing guide](docs/source/contributing/writing-guide.rst). AI agents:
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
- [Testing the example programs](#testing-the-example-programs)
- [Publishing](#publishing)
  - [Releasing the docs for a PJSIP version](#releasing-the-docs-for-a-pjsip-version)

Every command below is `python tools/docs.py ...`. Run it with Python 3.13 or
newer: `python3` on Linux and macOS, `py` on Windows, if `python` is not that.
Python 3.12 also works, but builds are slower.


## Building the docs locally

### Two kinds of build

| | Prose build | Full build |
|---|---|---|
| What it does | Builds the hand-written pages | Also runs Doxygen over pjproject and generates the API reference, as RTD does |
| API reference pages | Missing | Generated |
| Links to API symbols (`:cpp:any:`, `:c:macro:`) | Unresolved (plain text) | Resolved |
| Needs | Git, Python | Git, Python, Doxygen (`setup` installs it) |
| Time, fresh, on Linux and macOS (4 parallel jobs) | Seconds | About 2 to 3 minutes |
| Time, fresh, on Windows | About 3 minutes | About 10 minutes |

Both work on Linux, macOS and Windows. On Windows, builds are slower because
Sphinx runs parallel jobs only on Linux and macOS, so a Windows build uses one CPU
core. For faster builds on Windows, use WSL (Windows Subsystem for Linux): follow
the Ubuntu steps below inside WSL, and clone into the Linux file system (such as
your WSL home directory), not under `/mnt/c`.

The prose build is enough to check that a page renders. After one full build,
later prose builds reuse the generated API pages, so API links resolve in them as
well, and a prose build after editing a page takes two to three minutes. Such a
build runs as a single job: with the API reference in the build state, merging the
results of parallel jobs takes far longer than reading a few pages. Repeat the
full build when the pjproject submodule has moved.

### 1. Install the prerequisites

You need Git and Python 3.13 or newer (3.12 also works, but builds are slower).
Doxygen, which full builds need, is not a prerequisite: the setup step installs
it inside the repository, in the version RTD uses.

**Linux (Debian 13, Ubuntu 25.04 or newer)**

```sh
sudo apt install git python3 python3-venv
```

**Linux (Ubuntu 24.04)**

Ubuntu 24.04 has Python 3.12. Install Python 3.13 from the deadsnakes PPA:

```sh
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt install git python3.13 python3.13-venv
```

and run the commands below with `python3.13`.

**Linux (Fedora)**

```sh
sudo dnf install git python3
```

The setup step installs Doxygen on x86_64 only. On other machines, such as Arm,
install Doxygen 1.9.8 yourself: Ubuntu 24.04's `doxygen` package is that version.

**macOS**

```sh
xcode-select --install          # Git
brew install python             # needs Homebrew: https://brew.sh
```

**Windows** (PowerShell, as a normal user)

```powershell
winget install Git.Git Python.Python.3.13
```

Leave out `Git.Git` if Git is already installed. winget would upgrade it, running
the Git installer with its default options, which replaces your settings in Git's
system configuration (`C:\Program Files\Git\etc\gitconfig`).

The Git installer asks for administrator rights (a UAC prompt), so the command
cannot run unattended: approve the prompt when it appears. If the prompt is
declined or not answered in time, winget reports "You cancelled the
installation"; run the command again.

Open a new terminal afterwards, and check that `git --version` works and that
`py --version` shows 3.13 or newer. If it shows an older Python, use `py -3.13`
instead of `py` in the commands below.

Then let Git use long paths:

```powershell
git config --global core.longpaths true
```

pjproject has paths of up to 164 characters inside the clone, and Windows limits a
path to 260 characters. Without this setting, a clone in a directory whose path is
longer than about 95 characters fails with "Filename too long". A clone that has
failed this way cannot be repaired: delete it and clone again.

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

This checks out the pjproject submodule if it is missing, creates a Python virtual
environment in `.venv`, and installs in it:

- the exact package versions RTD uses (`requirements.txt`)
- Doxygen 1.9.8, the version RTD uses, in `.venv/doxygen`: the official build
  from Doxygen's GitHub releases (a download of 40 to 80 MB), checked against its
  SHA-256. Other Doxygen versions resolve a different set of API references, so
  `check` gives different results with them.

Nothing is installed outside the repository, and a Doxygen installed elsewhere on
the machine is not used. The other commands run inside `.venv` and use its Doxygen
by themselves; there is nothing to activate. Where no official Doxygen build
exists (Linux on Arm, for example), `setup` says so and the Doxygen on `PATH` is
used; `setup`, `build --full` and `check` warn if it is not 1.9.8.

Run `setup` again after `requirements.txt` or the Doxygen version changes. To
start from scratch, delete `.venv` first.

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


## Testing the example programs

The Getting Started pages show complete programs, built and run as
shown here; the other pages use snippets, which must compile. Both need a C and C++
compiler, Make, and the OpenSSL headers (for TLS and SRTP). On Debian and Ubuntu:

```sh
sudo apt install build-essential libssl-dev
```

The PJSUA2 bindings also need SWIG and the language's toolchain (a JDK, .NET, or
the Python headers); the language pages in Developing with PJSIP list them.

Build pjproject in the submodule, which `setup` keeps at the pin. `-fPIC` is for the
PJSUA2 bindings, whose libraries are shared:

```sh
cd docs/source/pjproject
./configure --disable-video --disable-libwebrtc CFLAGS=-fPIC
make clean
make dep
make
```

`make clean` matters when the tree was built before with other flags: `make` does not
rebuild what is up to date, so a library built without `-fPIC` would stay, and the
bindings would fail to link.

`configure` enables TLS and SRTP when it finds OpenSSL ("OpenSSL library found,
SSL support enabled"). The build's files are ignored by Git, and Doxygen and Sphinx
skip them, so the docs build as from a clean checkout. When the pin moves (after
`setup`), run `make` again. For a CMake build, put the build directory outside the
submodule.

To extract a page's code blocks into files, one per block:

```sh
python tools/docs.py extract get-started/c /tmp/ex --lang c
```

Build a C or C++ one with `tools/examples.mk`, and run it:

```sh
cd /tmp/ex
make -f /path/to/pjproject_docs/tools/examples.mk PJDIR=/path/to/pjproject_docs/docs/source/pjproject getting-started-1
./getting-started-1
```

A snippet does not build on its own: put it in a function in a scratch file with the
headers it needs, and build that file with `tools/examples.mk` in the same way.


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
