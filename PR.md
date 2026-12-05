# Docs overhaul and semi-automatic update infrastructure

> Working draft of this pull request's description. Delete before submitting.

## Summary

Part of #82, which has the motivation and the plan. This pull request covers the
infrastructure (phase 1) and the new structure (phase 2): a current toolchain that
fixes the `latest` build on Read the Docs, local builds and checks on Linux, macOS
and Windows through `tools/docs.py`, the reorganized site with redirects, the
Zephyr RTOS guide, and the writing rules for people, search engines and LLMs.

## Changes

- **Toolchain:** RTD on Ubuntu 24.04 and Python 3.13. Exact pins in
  `requirements.txt` (Sphinx 9.1.1, Breathe 5.1.0, ...), for Python 3.13+ (3.12
  works, but builds are slower).
- **API generation (`conf.py`):**
  - Uses the pinned submodule commit. `pjproject_tag` is removed: to release, pin
    the submodule to the pjproject tag, then tag this repository.
  - No `./configure`, and no unused Doxygen HTML or LaTeX output.
  - Runs without a shell, so it works on Windows.
  - Local full build: `-D pj_full_build=1` (was `READTHEDOCS=True`).
  - Generates into a temporary directory and rewrites only the files that changed,
    so a build after regenerating stays incremental.
  - A change to `redirects.txt` no longer forces a full re-read of every page.
- **Cleanup:** `recommonmark` removed. Google Analytics through
  `sphinxcontrib-googleanalytics`, on RTD only.
- **Tools:** `tools/docs.py`, one command on any OS: `setup` (`.venv` with the
  pinned packages and Doxygen 1.9.8, the version RTD uses, from Doxygen's official
  builds, so that nothing is installed outside the repository), `build`, `serve`, `check` (nitpicky full build; no new warnings, no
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
- **Get Started:** in reading order: Getting PJSIP, Target and build platforms
  (a target × build platform × build system table to come), the target platforms
  (each to state its build platforms), Build systems (GNU, CMake, Visual Studio),
  and Start developing (which API to use, the PJSUA2 bindings, development
  guidelines). The empty `guidelines-other` page is removed, iOS push notifications
  and MinGW-w64 move in, and pages get short menu titles (page titles unchanged).
  Coding style moves to a new Contributing section. The Overview caption is
  shortened to "Overview".
- **Search-friendly file names:** the Guides pages get descriptive, hyphenated file
  names (`guides/sip/dns-srv-failover`), and every page title ends in "PJSIP
  documentation" instead of "PJSIP Project 2.18-dev documentation". MinGW-w64 moves
  into the Windows section.
- **Zephyr RTOS:** a new Get Started section, 13 pages converted from pjproject's
  `README_Zephyr.md` (#5406), linked from the platform list, Platform considerations
  and Performance. `sync/upstream-docs.toml` maps each README section to its page and
  records the pjproject commit the pages reflect; `tools/docs.py sync-status` lists
  the sections changed upstream since, and `check` fails on an unmapped one.
- **Troubleshooting:** a section of its own: logging and diagnostics first, then
  audio and video problems (symptoms, then checks) and network problems (ICE
  negotiation failure, blocked networks). 38 pages moved, with descriptive titles
  and hyphenated file names. `move` now also renames moved pages in
  `tools/known_broken_refs.txt`.
- **Contributing:** coding style, and the writing guide, moved in from "Specific
  Guides".
- **PJSUA-LIB Guide and PJSIP Guide** (placeholders): PJSUA-LIB, the flagship API,
  gets a full guide after Get Started, with chapters that mirror the PJSUA2 Guide;
  the PJSIP Guide, after the PJSUA2 Guide, is a short starting point for embedded
  and advanced use (`embedded_ua.c`), then the API reference.
- **PJSUA2 Guide:** about programming with PJSUA2 only. Building the Python, Java and
  C# bindings moves to Get Started (one page each). The guide gets a Getting started
  subsection per language (from the old Hello World page), Concepts (classes overview,
  programming guidelines: threading, GC, error handling), the chapters at the top of
  its menu, Calls, Media and Network and security subsections, descriptive titles,
  and placeholders for new pages (call control, call quality, audio devices, codecs,
  NAT traversal, TLS and SRTP, network changes, logging).
- **Redirects:** `sphinx-reredirects`, with old URLs listed in
  `docs/source/redirects.txt`. The build fails on a redirect from a page that
  still exists or to one that does not.
- **PJLIB reference:** a short index page and three pages: Key concepts and
  features, Using PJLIB (with a complete example and guidelines) and API groups (every
  group linked). They carry the text of pjproject's `doxygen.h` that is still accurate.
- **PJLIB-UTIL reference:** the same layout as PJLIB: index, key concepts and features
  (where PJSIP uses each utility), using PJLIB-UTIL (a complete JSON example), and API
  groups, now with the WebSocket client and the CLI front ends.
- **PJNATH reference:** the same layout: index, key concepts and features (sessions and
  transports, the RFCs implemented, where PJSUA-LIB uses each part), using PJNATH (a
  STUN encode and decode example), API groups (was `ref`, redirected) and samples (now
  with the TURN client and server). The NAT introduction cites the current STUN, TURN
  and ICE RFCs.
- **PJMEDIA reference:** the same layout: index, key concepts and features (ports and
  the clock, the conference bridge, streams and SDP, transports, codecs, devices, audio
  processing, where PJSUA-LIB uses each part), using PJMEDIA (a tone generator and G.711
  example), API groups (was `pjmedia`, redirected) for all four libraries, and samples
  (now every PJMEDIA sample). The codec, audio device and video device pages are checked
  against the source: what is built by default, the macros, `configure` and CMake
  options, and the backends that were missing (null devices, desktop WASAPI,
  VideoToolbox).
- **PJSIP reference:** the same layout: index, key concepts and features (the endpoint,
  modules, messages, transports and server resolution, transactions, dialogs,
  authentication, the INVITE session, events and presence, where PJSUA-LIB uses each),
  using PJSIP (an OPTIONS request sent to itself through the transaction layer), API
  groups (was `ref`, redirected) for the three libraries, and samples (`embedded_ua.c`
  added).
- **PJSUA-LIB reference:** the same layout: index, key concepts and features (the
  lifecycle, IDs, callbacks and threads, accounts, calls, media through the conference
  bridge, presence, NAT and security), using PJSUA-LIB (a call to itself with the null
  sound device), API groups (was `ref`, redirected) with the main structures and
  functions of each group, and samples (third-party media, Rust, `ipjsystest` added).
- **PJSUA2 reference:** the API reference only, since the PJSUA2 Guide covers the
  concepts and usage: index, API groups (was `ref`, redirected) with the main classes of
  each group, and samples. In the Guide, the C++ Getting Started page gets the build
  instructions and a complete, tested program, and the concept pages get object
  lifetime, thread registration and the mapping to PJSUA-LIB.
- **Porting** (`guides/porting/`), a new Guides section, written from the Zephyr port:
  Porting PJLIB (the platform layer, build systems, sizing, testing) and Porting beyond
  PJLIB (the sound device, video, codecs). Linked from Target and build platforms.
- **Submodule** moved to `1a9e3634d` (2.18 plus 30 commits), which has the Zephyr
  port. `tmp/` ignored.

## To do

- [ ] Reference (with its content, first in the content phase): PJLIB, PJLIB-UTIL, PJNATH, PJMEDIA, PJSIP, PJSUA-LIB and PJSUA2 done,
      with pjproject's Doxygen fixes in a separate pjproject pull request.
- [ ] Write the placeholder pages (listed in `OVERHAUL.md`).
- [ ] Re-check every page against the pjproject source at the pinned commit, and
      fix the 47 known broken API references.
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
- **Windows 10** (Python 3.13, Doxygen 1.9.8 from `setup`): the README steps from a
  fresh clone; `setup`, `build --full` and `check` pass. Sphinx runs parallel jobs
  only on POSIX, so builds are serial: prose build 171 s, full build 573 s, `check`
  about 10 minutes. With Doxygen 1.18, 44 more API references are unresolved, hence
  the pinned Doxygen in `.venv`.
- **Other checks:** RTD's exact command passes; an incremental prose build takes
  29 s; a missing Doxygen gives a clear error.
