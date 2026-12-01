# Docs overhaul: keep docs.pjsip.org in step with pjproject

> Working draft of this pull request's description. Delete before submitting.

## Summary

The docs are written by hand and drift from the code. This work builds the
infrastructure to keep them in step with the pjproject source tree
semi-automatically, from any machine, and restructures the site and its writing
rules so that the docs read well for people, search engines and LLMs. Bringing the
site up to date is one outcome; preventing it from falling behind again is the
goal.

## Motivation

- **Sync the docs from the source tree, semi-automatically.** Nothing ties a page
  to the code it describes, so pages fall behind unnoticed: right after 2.18
  shipped, some still called 2.18 features "unreleased", and the DNS SRV failover
  page described a limitation that #5293 had removed. The infrastructure here
  (pinned pjproject version, tools, checks, state in `sync/`) lets an agent update
  the docs from pjproject's changes, so that this does not happen again.
- **Run from any machine.** Building, checking and syncing work on Linux, macOS and
  Windows, by a person or an agent, with every tool and all state in this
  repository and one setup command.
- **A structure that reads well.** Pages grouped by what the reader is doing, with
  short menu titles and descriptive, search-friendly titles and URLs; old URLs
  redirect.
- **Content checked against the source.** Each page re-checked against the
  pjproject source at the pinned commit (not done yet).
- **Writing guidelines for human and LLM writers,** so that pages read well, rank
  in search engines, and serve LLMs that fetch them.
- **The immediate problem:** `latest` no longer builds on Read the Docs (6 of the
  last 12 builds timed out on Python 3.7 and Sphinx 5.3). The new toolchain fixes
  it.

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
- **Tools:** `tools/docs.py`, one command on any OS: `setup` (`.venv` and the pinned
  packages), `build`, `serve`, `check` (nitpicky full build; no new warnings, no
  unlisted broken API reference, every URL published on `master` still resolves,
  no broken internal link, converted pages mapped), `move` (moves pages, rewrites
  references, adds redirects for published pages) and `sync-status`.
- **New README**, rewritten from scratch without Docker: setup for Linux, macOS and
  Windows with `tools/docs.py`, checking changes, moving pages, the submodule pin,
  and releasing.
- **For AI agents:** `CLAUDE.md` (layout, tools, writing and Git rules, and the
  site's audiences: LLMs as well as people, and search engines), `AGENTS.md`
  pointing to it, and `OVERHAUL.md` with the plan and status of this work.
- **Removed:** `Dockerfile`, `trac2down.py`, the SEO keyword tool
  (`count-keywords.sh`, `android/KEYWORDS`), and three leftovers in `docs/source`.
  `api/samples.rst` and `samples/pjsua.rst`, reached only by links, are marked
  `:orphan:`, which clears the last warnings in hand-written pages.
- **New structure** (in progress): the Guides section replaces most of "Specific
  Guides", split into SIP, Network and NAT, Security, Audio, Video, Media,
  Third-party libraries, Performance and footprint, and Programming and internals.
  Each has a section page with short menu titles. 56 pages moved; 3 stubs removed
  (`sip_tcp_tls`, `webrtc`, `rtcp_fb`); the NAT introduction and the PJSIP
  Developer's Guide links moved out of the API section.
- **Get Started:** the "General guidelines" level is removed (its pages move up),
  the empty `guidelines-other` page is removed, iOS push notifications moves into
  the iOS section, and the Android, iOS, Windows and CMake pages get short menu
  titles (page titles unchanged). Coding style moves to a new Contributing section.
  The Overview caption is shortened to "Overview".
- **Search-friendly file names:** the Guides pages get descriptive, hyphenated file
  names (`guides/sip/dns-srv-failover`), and every page title ends in "PJSIP
  documentation" instead of "PJSIP Project 2.18-dev documentation". MinGW-w64 moves
  into the Windows section.
- **Zephyr RTOS:** a new Get Started section, 13 pages converted from pjproject's
  `README_Zephyr.md` (#5406), linked from the platform list, Platform considerations
  and Performance. `sync/upstream-docs.toml` maps each README section to its page and
  records the pjproject commit the pages reflect; `tools/docs.py sync-status` lists
  the sections changed upstream since, and `check` fails on an unmapped one.
- **Redirects:** `sphinx-reredirects`, with old URLs listed in
  `docs/source/redirects.txt`. The build fails on a redirect from a page that
  still exists or to one that does not.
- **Submodule** moved to `1a9e3634d` (2.18 plus 30 commits), which has the Zephyr
  port. `tmp/` ignored.

## To do

- [ ] Move the remaining sections: PJSUA2 Guide, Troubleshooting, Reference,
      Contributing.
- [ ] Re-check every page against the pjproject source at the pinned commit, and
      fix the 71 known broken API references.
- [ ] The sync process: triage of pjproject's merged pull requests and releases,
      its state in `sync/`, and an agent skill that runs it.
- [ ] Build the branch on RTD; test on Windows and macOS.
- [ ] CI for pull requests (added last, once the rest of the overhaul is done).

## Testing

On Linux, Doxygen 1.9.8:

- **Speed:** full build in 120 s with `-j 4` on Python 3.13 (172 s on 3.12), versus
  over 810 s on RTD's current toolchain.
- **Same output:** 507 of 509 pages are identical to the old build of the same
  pjproject commit. The other 2 differ only in which of two duplicate declarations
  gets the anchor, which varies with parallel builds.
- **`./configure` is not needed:** with and without it, the Doxygen group XML that
  Breathe renders is identical.
- **Reorganization:** every page of the old site still resolves (as a page or a
  redirect), all internal links in the built HTML resolve, and the hand-written
  pages have no new warnings (the same 85 unresolved API references as before).
- **Zephyr conversion:** every sentence of `README_Zephyr.md` appears on its mapped
  page, except the "section N" references, which became links.
- **Tools:** `setup`, `build`, `check` and a trial `move` in a fresh copy of the
  repository; `check` passes on this branch.
- **Other checks:** RTD's exact command passes; an incremental prose build takes
  29 s; a missing Doxygen gives a clear error.
