# Docs infrastructure: modern toolchain, local builds on Linux, macOS and Windows

> Working draft of this pull request's description, kept in the branch to track how
> it changes. Delete this file before the pull request is submitted.

## Summary

The `latest` docs at https://docs.pjsip.org/en/latest/ have not built since
2026-11-25. This pull request moves the docs build to a current toolchain, which
fixes that, makes local builds work on Linux, macOS and Windows without Docker,
and adds checks to catch broken pages before they reach the live site.

## Motivation

- **`latest` is broken.** 6 of the last 12 `latest` builds on Read the Docs (RTD)
  failed, including the most recent one. They time out: RTD's Python 3.7 caps Sphinx
  at 5.3, whose C++ cross-reference resolution is slow, and the build is stopped at
  the 810 second limit set in #78 while still resolving references. The 2.18 build
  passed in 650 seconds, close to the limit.
- **RTD and local builds use different toolchains.** `requirements.txt` has no
  upper bounds, so RTD resolves Sphinx 5.3 on Python 3.7 while a current local
  setup gets Sphinx 9.
- **Setting up a local build is hard.** The README centres on a Docker image based
  on Ubuntu 22.04, and the full build only works where `./configure` runs.
- **Broken API links go unnoticed.** A `:cpp:any:` or `:c:macro:` reference that
  does not resolve renders as plain text without a warning. There are 90 of them in
  the hand-written pages, and nothing checks pull requests.

## Changes

- **New README** (`README.new.md`, to replace `README.md`): local setup written
  from scratch, without Docker. It covers a prose-only build (Python only, any OS)
  and a full build with the API reference, prerequisites for Linux, macOS and
  Windows, and the expected output of a working setup.
- **pjproject submodule** moved from `19c04d9b4` (2026-09-30) to `4b4026905`
  (2.18 plus 14 commits).
- **`.gitignore`**: ignore `tmp/`, a scratch directory for local files.

## Planned in this pull request

- [ ] Build the API reference from the pinned pjproject submodule commit instead
      of checking out `pjproject_tag` at build time. The docs repository then records
      exactly which pjproject it documents: `latest` follows the pin, which is moved
      when the docs are synced with pjproject, and a release is made by moving the
      pin to the pjproject release tag before tagging the docs repository.
- [ ] Move RTD to Ubuntu 24.04 and a current Python, and pin the exact package
      versions in `requirements.txt`.
- [ ] Remove `./configure` from the API generation, so the full build needs only
      Python and Doxygen on any OS.
- [ ] Turn off Doxygen's HTML output, which is generated on every build but not used.
- [ ] Remove `recommonmark` (there are no Markdown pages) and replace the deprecated
      `analytics_id` with `sphinxcontrib-googleanalytics`.
- [ ] Add a clearer switch than `READTHEDOCS=True` for local full builds.
- [ ] CI for pull requests: a full build that fails on warnings in hand-written pages
      and on unresolved API references not on a known list.
- [ ] Add `sphinx-reredirects`, so redirects for moved pages are kept in the repository.
- [ ] Clean up stray files, and replace `README.md` with the new one.

## Testing

All on Linux (56 cores, Python 3.13, Doxygen 1.9.8), from a fresh clone of `master`:

- **Fresh setup and full build:** clone 12 s, virtual environment 14 s, full build
  89 s (configure 7 s, Doxygen about 15 s, Sphinx about 63 s with `-j auto`),
  with Sphinx 9.2 and Breathe 5.1.
- **Sphinx at RTD's parallelism:** 111 s with `-j 4`. RTD's current toolchain does
  not finish within 810 s.
- **`./configure` and the API reference:** Doxygen XML was generated from the same
  pjproject commit with and without `./configure` and compared after removing
  checkout paths. Every group page, which is what Breathe renders, is identical.
  The only additions from `./configure` are file pages for three generated headers
  (`pjmedia/config_auto.h`, `pjmedia-codec/config_auto.h`, `pjsip/sip_autoconf.h`),
  which belong to no group and are not rendered. pjlib's Doxygen configuration
  already excludes `*/compat/*`, where `os_auto.h` and `m_auto.h` are generated.

## Before merging

- [ ] Build the branch on RTD (a pull request build or an activated branch version)
      and check the build time and the rendered pages.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
