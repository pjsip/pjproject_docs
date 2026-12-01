# Docs infrastructure: modern toolchain, local builds on Linux, macOS and Windows

> Working draft of this pull request's description. Delete before submitting.

## Summary

The `latest` docs have not built since 2026-11-25. This moves the build to a
current toolchain, which fixes that, makes local builds work on Linux, macOS and
Windows without Docker, and pins the pjproject version the docs describe.

## Motivation

- **`latest` is broken.** 6 of the last 12 builds on Read the Docs (RTD) timed out.
  RTD's Python 3.7 caps Sphinx at 5.3, which is slow to resolve C++ references.
- **RTD and local builds differ.** Unpinned requirements give Sphinx 5.3 on RTD and
  Sphinx 9 locally.
- **Local setup is hard.** It relies on Docker, and the full build needs
  `./configure`.
- **The documented pjproject is not recorded.** The build checks out pjproject
  `master` at build time and ignores the submodule pin.

## Changes

- **Toolchain:** RTD on Ubuntu 24.04 and Python 3.13. Exact pins in
  `requirements.txt` (Sphinx 9.1.1, Breathe 5.1.0, ...), usable with Python 3.12+.
- **API generation (`conf.py`):**
  - Uses the pinned submodule commit. `pjproject_tag` is removed: to release, pin
    the submodule to the pjproject tag, then tag this repository.
  - No `./configure`, and no unused Doxygen HTML or LaTeX output.
  - Runs without a shell, so it works on Windows.
  - Local full build: `-D pj_full_build=1` (was `READTHEDOCS=True`).
- **Cleanup:** `recommonmark` removed. Google Analytics through
  `sphinxcontrib-googleanalytics`, on RTD only.
- **New README** (`README.new.md`, replaces `README.md` later): setup for Linux,
  macOS and Windows, the submodule pin, and releasing.
- **Submodule** moved to `4b4026905` (2.18 plus 14 commits). `tmp/` ignored.

## To do

- [ ] CI for pull requests: fail on warnings in hand-written pages and on new
      unresolved API references.
- [ ] `sphinx-reredirects` for redirects of moved pages.
- [ ] Remove stray files, replace `README.md`.
- [ ] Build the branch on RTD; test on Windows and macOS.

## Testing

On Linux, Doxygen 1.9.8:

- **Speed:** full build in 120 s with `-j 4` on Python 3.13 (172 s on 3.12), versus
  over 810 s on RTD's current toolchain.
- **Same output:** 507 of 509 pages are identical to the old build of the same
  pjproject commit. The other 2 differ only in which of two duplicate declarations
  gets the anchor, which varies with parallel builds.
- **`./configure` is not needed:** with and without it, the Doxygen group XML that
  Breathe renders is identical.
- **Other checks:** RTD's exact command passes; an incremental prose build takes
  29 s; a missing Doxygen gives a clear error.
