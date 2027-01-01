# pjproject_docs

[![Documentation Status](https://readthedocs.org/projects/pjsip/badge/?version=latest)](https://docs.pjsip.org/en/latest/)
[![Docs checks](https://github.com/pjsip/pjproject_docs/actions/workflows/check.yml/badge.svg?branch=master)](https://github.com/pjsip/pjproject_docs/actions/workflows/check.yml)

This repository is the source of **https://docs.pjsip.org**, the documentation of
[PJSIP](https://github.com/pjsip/pjproject). It holds:

- authored pages in reStructuredText (`docs/source/**/*.rst`)
- the Sphinx configuration (`docs/source/conf.py`)
- pjproject itself, as a Git submodule (`docs/source/pjproject`), from which the
  API reference is generated with Doxygen and Breathe
- the tools that build and check the docs (`tools/`), and the state for keeping
  them in step with pjproject (`sync/`)

This README has two parts:

- [Maintaining the docs with LLMs](#maintaining-the-docs-with-llms):
  how the docs are kept, when an LLM agent does the work. Read this first.
- [Reference: doing it by hand](#reference-doing-it-by-hand): every step in detail,
  for people who do not use an agent, and for the agent itself.

## Contents

- [Maintaining the docs with LLMs](#maintaining-the-docs-with-llms)
  - [Set up on a new computer](#set-up-on-a-new-computer)
  - [Get the latest changes](#get-the-latest-changes)
  - [Keep the docs up to date with pjproject](#keep-the-docs-up-to-date-with-pjproject)
  - [Release the docs for a PJSIP version](#release-the-docs-for-a-pjsip-version)
  - [Change or add pages](#change-or-add-pages)
  - [What CI checks](#what-ci-checks)
  - [How the docs are published](#how-the-docs-are-published)
- [Reference: doing it by hand](#reference-doing-it-by-hand)
  - [Building the docs locally](#building-the-docs-locally)
    - [Two kinds of build](#two-kinds-of-build)
    - [1. Install the prerequisites](#1-install-the-prerequisites)
    - [2. Clone the repository](#2-clone-the-repository)
    - [3. Set up](#3-set-up)
    - [4. Build](#4-build)
    - [5. View the result](#5-view-the-result)
  - [Checking your changes](#checking-your-changes)
  - [Which pjproject the docs describe](#which-pjproject-the-docs-describe)
  - [Syncing the docs with pjproject](#syncing-the-docs-with-pjproject)
  - [Moving, renaming or removing a page](#moving-renaming-or-removing-a-page)
  - [Pages converted from pjproject files](#pages-converted-from-pjproject-files)
  - [Testing the example programs](#testing-the-example-programs)
  - [Publishing](#publishing)
    - [Releasing the docs for a PJSIP version](#releasing-the-docs-for-a-pjsip-version)


## Maintaining the docs with LLMs

The work on this repository is done with an LLM agent: you ask in your own words, and it
follows this repository's instructions for agents (`CLAUDE.md` and the skills in
`.claude/skills/`). For now the only agent supported is [Claude
Code](https://claude.com/claude-code), which the steps below use. For anything beyond a
trivial fix, it first proposes what it would change and waits for your yes. It then
makes the change, builds a preview, runs the checks and stages the result for your
review. It commits and pushes only when you tell it to. Linux, macOS and Windows are
supported.

### Set up on a new computer

You need Git, Python 3.13, Claude Code and, for syncing, the GitHub CLI (`gh`),
signed in with `gh auth login`. Clone the repository and start Claude Code in it (on
Windows, run `git config --global core.longpaths true` first):

```sh
git clone --recurse-submodules https://github.com/pjsip/pjproject_docs.git
cd pjproject_docs
claude
```

Then ask it: *"Set up and build the docs."* It runs the setup command
(`python tools/docs.py setup`), which checks out pjproject at the pinned commit and
puts the pinned Python packages and Doxygen 1.9.8 in `.venv`, inside the
repository; nothing is installed elsewhere. To view the result, run
`python -m http.server` in `docs/build/html` and browse to http://localhost:8000.

### Get the latest changes

When the docs have changed on GitHub, for example after a sync or an edit made on
another computer, ask Claude: *"Pull the latest changes."* It runs `git pull` in this
repository, then the setup command again, and builds the docs.

The setup command brings the build environment in step with the pull. A pull can move
the pjproject pin, the pjproject commit the docs describe, while Git leaves the
submodule at the old commit: the setup command checks out the pinned commit and
removes the API pages generated from the old one. When nothing moved, it does
nothing. You never pull pjproject in the submodule yourself: the pin moves only with
a sync.

### Keep the docs up to date with pjproject

Start `claude` in the repository and type:

```text
/sync-pjproject
```

or ask in your own words, e.g. *"Sync the docs with pjproject up to 2026-12-31"*.

Claude lists the changes merged into pjproject since the last sync, triages each one,
and shows you a table of the doc changes it proposes. Nothing changes until you say
yes. It then moves the pjproject pin, updates the pages, runs the checks and stages
the result for your review.

When a new feature needs a new page, Claude proposes it in that table too.

### Release the docs for a PJSIP version

When pjproject has tagged a release, start `claude` in the repository and ask, e.g.:

```text
Update the docs for the 2.19 release
```

Claude syncs the docs up to the release tag, as above, and changes what the pages
call unreleased ("in pjproject `master` after 2.18") into "since 2.19". When you say
so, it commits on a branch and opens a pull request to `master`; once you have merged
it, it tags `master` as `2.19` and pushes the tag. One step stays with you:
activating version `2.19` on https://readthedocs.org/projects/pjsip/versions/, which
publishes it as https://docs.pjsip.org/en/2.19/.

### Change or add pages

For any other change, one that does not come from a change in pjproject, start
`claude` in the repository and say what you want, e.g. *"Add a section on
call transfer to the PJSUA-LIB calls page"*, or *"Fix the wrong default on the
jitter buffer page"*. Claude checks what the page says against the pjproject source,
proposes the change, edits the pages, and builds the preview in `docs/build/html`
for you to read. The rules it writes by are in the
[writing guide](docs/source/contributing/writing-guide.rst).

### What CI checks

Two GitHub Actions workflows run by themselves:

- **Docs checks** (`.github/workflows/check.yml`): its job "Build and site checks"
  runs `python tools/docs.py check`, the same checks Claude runs before staging (see
  [Checking your changes](#checking-your-changes)), on every pull request to `master`
  that is not a draft, and on every push to `master`. When it fails, the run's log
  shows the failing check, and the warnings of the build are in the run's
  `warnings-log` artifact. The release citations check runs as a job of its own in
  the same workflow, "Release citations" (`python tools/docs.py citations`), so a
  pull request lists it as a separate check, "Docs checks / Release citations", and
  its log lists each citation to fix. A ruleset on `master` requires both checks:
  changes reach `master` only through pull requests, merged once "Build and site
  checks" and "Release citations" pass. Direct pushes, force pushes and deleting
  `master` are refused, for everyone.
- **Docs behind pjproject** (`.github/workflows/sync-behind.yml`) runs every Sunday
  at 06:00 UTC and reports how far the docs are behind pjproject `master`
  (`python tools/docs.py sync-behind`). While there are changes to triage, it keeps
  one open issue, labeled `pjproject-sync`, that lists them, and closes it when the
  docs are up to date again. Its run fails when more than 60 changes are waiting, or
  the oldest has waited more than 30 days. It only reports: the sync is started by a
  person, as above.

### How the docs are published

Read the Docs builds and publishes https://docs.pjsip.org/en/latest/ on every change
to `master`. Work on a branch, and merge it with a pull request once its checks pass:
`master` accepts no direct pushes (see [What CI checks](#what-ci-checks)).


## Reference: doing it by hand

This part explains every step that the first part leaves to the agent: for people
who work without an agent, and for the agent itself.

Read the Docs (RTD) builds and publishes the site whenever `master` is pushed.

For heading levels, references to PJSIP symbols and cross-references, see the
[writing guide](docs/source/contributing/writing-guide.rst). AI agents:
see [CLAUDE.md](CLAUDE.md).

Every command below is `python tools/docs.py ...`. Run it with Python 3.13 or
newer: `python3` on Linux and macOS, `py` on Windows, if `python` is not that.
Python 3.12 also works, but builds are slower.


### Building the docs locally

#### Two kinds of build

| | Prose build | Full build |
|---|---|---|
| What it does | Builds the authored pages | Also runs Doxygen over pjproject and generates the API reference, as RTD does |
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

#### 1. Install the prerequisites

You need Git and Python 3.13 or newer (3.12 also works, but builds are slower).
Doxygen, which full builds need, is not a prerequisite: the setup step installs
it inside the repository, in the version RTD uses.

To sync the docs with pjproject (see
[Syncing the docs with pjproject](#syncing-the-docs-with-pjproject)), you also need
the GitHub CLI, `gh`, signed in to GitHub with `gh auth login`. Install it with
`sudo apt install gh` (Debian, Ubuntu), `sudo dnf install gh` (Fedora),
`brew install gh` (macOS) or `winget install GitHub.cli` (Windows).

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

#### 2. Clone the repository

```sh
git clone --recurse-submodules https://github.com/pjsip/pjproject_docs.git
cd pjproject_docs
```

The clone is about 150 MB. Without `--recurse-submodules`, the setup step below
fetches the pjproject submodule.

#### 3. Set up

```sh
python tools/docs.py setup
```

This checks out the pjproject submodule at its pin, creates a Python virtual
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

Run `setup` again after `git pull` in this repository. If the pull moved the pjproject
pin, it checks out the pinned commit in the submodule (it does not pull pjproject's
`master`) and removes the API pages generated from the old commit; run `build --full`
next. It leaves a submodule with modified files or unpushed commits
alone, and says so. To start from scratch, delete `.venv` first.

#### 4. Build

```sh
python tools/docs.py build             # prose build
python tools/docs.py build --full      # full build, with the API reference
```

The HTML goes to `docs/build/html`. Add `--clean` to build from scratch.

#### 5. View the result

```sh
python tools/docs.py serve
```

and browse to http://localhost:8000. Or open `docs/build/html/index.html` in a
browser.


### Checking your changes

Before submitting changes, run:

```sh
python tools/docs.py check
```

It does a full build that re-reads every page with all warnings on (in
`docs/build/check`), then checks that:

- the authored pages have no warnings, except unresolved API references listed
  in `tools/known_broken_refs.txt`. Fix a listed one and remove it from the list;
  never add one. `--update-known-refs` rewrites the list from the current build.
- every page published on `master` still exists, as a page or as a redirect to an
  existing page, and every internal link resolves
- every section of the pjproject files that pages are converted from is mapped to
  a page
- every change merged into pjproject `master` that the pin contains is triaged (see
  [Which pjproject the docs describe](#which-pjproject-the-docs-describe))
- every pull request cited with `:pr:` gives its release, and every change described
  as "in pjproject ``master`` after X.Y" cites its pull request, or its commit or
  advisory for a security fix (the
  [writing guide](docs/source/contributing/writing-guide.rst), "Writing"). It lists
  each problem with its page and line. `python tools/docs.py citations` runs this
  check alone, in seconds, without `.venv`.

The last lines show the result of each check; all must be `ok`. With `--no-api` it
reuses the generated API pages instead of running Doxygen.

GitHub Actions runs the same command on pull requests: see
[What CI checks](#what-ci-checks).


### Which pjproject the docs describe

The docs describe the pjproject commit that the submodule is pinned to. The build
uses that commit as it is and never checks out anything else. To see the pin:

```sh
git submodule status
```

The pin moves forward only with a sync, which brings the pages along with it: see
the next section. `check` fails when the pin contains a change merged into
pjproject `master` that has not been triaged.


### Syncing the docs with pjproject

A sync moves the pin forward one step, for example to the last change merged into
pjproject `master` on a given day, and updates the pages for what changed. Each
change in the step (a pull request, or a security fix merged from a private fork,
named by its commit hash) is triaged: does it need a doc change, and which? The
state is in `sync/`:

- `sync/pjproject.toml`: `triaged`, the `master` commit up to which every change is
  triaged, and the open items: doc work found but not done yet.
- `sync/pjproject-done.md`: one row per finished change, with its verdict and the
  pages it changed, one section per step.

`check` fails when a change up to `triaged` is in neither file, in both, or still
has the verdict `to triage`, and when the pin contains a change after `triaged`.
`sync-status` shows where the triage stands.

In Claude Code, `/sync-pjproject` runs these steps (the skill in
`.claude/skills/sync-pjproject/SKILL.md`) and stops for approval before it changes
anything. By hand:

1. **Start** from a clean tree, on a new branch from `master`, with any name, for
   example `sync/2026-12-25`. `sync-apply` refuses to run on `master`.

   ```sh
   python tools/docs.py setup
   git switch -c sync/2026-12-25 master
   ```

   `setup` leaves the submodule at the pin, on a detached HEAD. When the pin has
   commits that are not on pjproject `master` (header comment fixes whose pjproject
   pull request is still open), check out the branch that holds them, and check
   that its tip is the pin; otherwise `sync-apply` stops with "no local branch
   points at it". During the docs overhaul, that branch is `docs-overhaul`:

   ```sh
   git -C docs/source/pjproject checkout docs-overhaul
   git submodule status          # no "+": the branch's tip is the pin
   ```

2. **List the changes** of the step, up to a day, a commit or a release tag (by
   default, the tip of `master`). Keep steps to about 60 changes.

   ```sh
   python tools/docs.py sync-list --until 2026-12-10
   ```

   It changes nothing; it only fetches pjproject first (not with `--no-fetch`). It
   lists the open items from earlier steps, then the changes, with their labels and
   files, in three groups:
   - *to look at*: they touch public headers, build or configuration files, the
     applications, samples or bindings, or a converted file, or they are labeled as
     an enhancement or an API break. For a header change, it lists the names
     declared on the changed lines and the pages that mention them;
   - *to judge by title*: the rest, mostly bug fixes;
   - *tests or CI only*.

   A security fix shows its published security advisory (ID, severity, affected
   versions, workaround) when there is one. Only published advisories are used.

3. **Triage** each change. Read a pull request with `gh pr view 5474 -R
   pjsip/pjproject` and `gh pr diff 5474 -R pjsip/pjproject`, a security fix with
   `git -C docs/source/pjproject show 91d77e1b0`, and search the pages for the
   feature, its names and options. Typical doc work: a new API, option or macro (the
   page on the topic, and the features datasheet in `overview/`); a changed default
   or behaviour (every page that states the old one); a new platform or build option
   (Get Started); a pjsua command or option (`samples/pjsua-cli-manual`). A bug fix
   needs no doc change, unless a page describes the bug, its workaround or the
   limitation it removes. The verdicts: `no doc change`, `updated`, `new page`,
   `datasheet`, `header comment` (a comment fixed in pjproject), or several of them.

4. **Apply the step**, with the same `--until` or `--to`, first as a dry run:

   ```sh
   python tools/docs.py sync-apply --until 2026-12-10 --dry-run
   python tools/docs.py sync-apply --until 2026-12-10 --no-fetch
   ```

   It moves the pin to the step's end, sets `triaged`, and adds the step's section
   to `sync/pjproject-done.md` with a row per change, each with the verdict
   `to triage`. When the pin has commits not yet in pjproject (header comment fixes
   whose pjproject pull request is open), it merges the step's end into the pin's
   branch in the submodule and pins the merge instead, so the fixes stay. If that
   merge conflicts, it stops: resolve the conflicts in `docs/source/pjproject`,
   commit the merge there, and run the same `sync-apply` again.

5. **Update the pages.** Name the release and pull request of each change
   described, as in `` since 2.18 (:pr:`5278`) ``. For a change not released yet,
   write ```in pjproject ``master`` after 2.18 (:pr:`5474`)```, and keep the
   part ``` ``master`` after 2.18 ``` on one line, so that the next release finds
   it (see the writing guide). If `sync-status` shows that a converted file
   changed, port it (see [Pages converted from pjproject files](#pages-converted-from-pjproject-files)).

6. **Record the verdicts** in the step's section of `sync/pjproject-done.md`:
   replace each `to triage` and fill in the pages. A change whose work must wait
   (for example, it needs a Mac) moves from its row to the open items in
   `sync/pjproject.toml`; an open item finished in this step moves to a row.

7. **Check and commit.** After header comment changes, build with
   `python tools/docs.py build --full --clean`. Then run `python tools/docs.py check`,
   and commit the moved pin, the pages and `sync/` together, so that the history
   records which pjproject commit the docs were checked against. If the pin is a
   merge in the submodule, push the submodule's branch before this repository.

**For a release**, say 2.19 (pjproject tags its releases on `master`): sync up to
the tag (`sync-list --to 2.19`, `sync-apply --to 2.19`), then change each
phrase ``` ``master`` after 2.18 ``` to `since 2.19`, reading each sentence, and
publish the version (see [Releasing the docs for a PJSIP version](#releasing-the-docs-for-a-pjsip-version)).


### Moving, renaming or removing a page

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


### Pages converted from pjproject files

Some pages are converted from files in pjproject: the Zephyr RTOS guide from
`README_Zephyr.md`. `sync/upstream-docs.toml` maps each section of such a file to
its page, and records the pjproject commit the pages reflect. The pjproject file is
the master copy: change it there first. To see what changed upstream since the
last sync:

```sh
python tools/docs.py sync-status
```


### Testing the example programs

The steps in this section are for Linux. On Windows, follow them in WSL (Windows
Subsystem for Linux), in a clone in the Linux file system (such as your WSL home
directory, not under `/mnt/c`), set up there with `python3 tools/docs.py setup`.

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


### Publishing

RTD builds `latest` (https://docs.pjsip.org/en/latest/) from `master` on every
push. Each Git tag of this repository can be published as a version of the docs,
such as https://docs.pjsip.org/en/2.18/. RTD project settings are at
https://readthedocs.org/projects/pjsip/, and build logs at
https://readthedocs.org/projects/pjsip/builds/.

Each change to `master` starts an RTD build. `master` accepts changes only through
pull requests whose two checks pass (see [What CI checks](#what-ci-checks)): work on a
branch, and merge it with a pull request.

#### Releasing the docs for a PJSIP version

A release of the docs is a sync up to the release tag of pjproject, followed by a tag
of the same name in this repository, which RTD publishes as a version. For example,
for PJSIP 2.19:

1. Sync up to the tag, as in
   [Syncing the docs with pjproject](#syncing-the-docs-with-pjproject), with `--to`:

   ```sh
   git -C docs/source/pjproject fetch --tags origin
   python tools/docs.py sync-list --to 2.19
   python tools/docs.py sync-apply --to 2.19
   ```

   Triage every change and update the pages. Do not check out the tag in the
   submodule by hand: that skips the triage, and `check` then fails.

2. Change what the pages call unreleased to the release. Find the phrases with:

   ```sh
   grep -rn '``master`` after 2.18' docs/source --include=*.rst
   ```

   "in pjproject ``master`` after 2.18 (:pr:`N`)" becomes "since 2.19 (:pr:`N`)". Read
   each sentence; some need more than the phrase replaced.

3. Run `python tools/docs.py check`; it must pass. The build prints "Using pjproject
   version 2.19".
4. Commit on a branch, open a pull request to `master`, and merge it once both checks
   pass.
5. Tag the merged commit on `master` and push the tag:

   ```sh
   git fetch origin
   git tag 2.19 origin/master
   git push origin 2.19
   ```

6. On https://readthedocs.org/projects/pjsip/versions/, activate version `2.19`.

`latest` then shows 2.19 as well, until the next sync moves the pin to a newer
pjproject.

If the build of a tag fails, fix the problem with a pull request to `master`, then move
the tag to the new commit: `git tag -f 2.19 origin/master` (after `git fetch origin`) and
`git push -f origin 2.19`. Tags are not covered by the ruleset.

With Claude Code, ask *"Update the docs for the 2.19 release"*: it does steps 1 to 3,
commits and opens the pull request when you tell it to, tags and pushes the tag once
you have merged it, and leaves step 6 to you.
