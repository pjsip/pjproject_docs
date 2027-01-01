# Docs overhaul: plan and status

> Working file for the docs overhaul on the `docs-overhaul` branch, so that any
> person or agent, on any machine, can pick up where the last session stopped.
> Delete it when the overhaul is finished, as `PR.md`.
>
> Issue: https://github.com/pjsip/pjproject_docs/issues/82 (motivation and plan).

## Goals

1. Reorganize, rewrite and polish the docs for two audiences of equal weight:
   people and LLMs. Pages must also work well with search engines. The rules are
   in the writing guide, `docs/source/contributing/writing-guide.rst` ("Audience",
   "Titles and URLs"), moved there from `CLAUDE.md` on 2026-12-23.
2. A process by which an agent updates the docs semi-automatically from changes in
   https://github.com/pjsip/pjproject (merged pull requests, releases), from any
   machine, with all tools and state in this repository.

Why: the docs drift from the code. Right after 2.18 shipped, several pages still
called 2.18 features "unreleased", and `dns-srv-failover` described a limitation
that pjproject #5293 had removed.

## Phases

| Phase | Status |
|---|---|
| 1. Infrastructure: toolchain, local builds on any OS, tools | done; CI workflow written 2026-12-27, to be confirmed by its first run on GitHub |
| 2. Structure: sections, page locations, menu, redirects | done; Reference moved to the content phase |
| 3. Content: rewrite and update pages, fix the known broken references | in progress: known broken references all fixed (2026-12-22); Reference done (all seven libraries); PJSUA2 Guide written, batches 1 to 5 of 5 done (introduction, a new features page, getting started in C++, Python, Java and Kotlin, and C#, each with the same program, built and run; the concepts, endpoint, accounts, calls, media, presence, network and security, and logging pages, rewritten and checked against the source, with tested programs); PJSUA-LIB Guide written, batches 1 to 5 of 5 done; PJSIP Guide written (introduction, and Getting Started, which walks through `embedded_ua.c` with snippets: the sample, which pjproject builds, is the complete program; built and run on Linux); Get Started placeholders written (Target and build platforms, the target index pages, the build systems pages: GNU, Visual Studio and the index, and the Java and C# binding pages, built and tested on Linux with make and CMake) |
| 4. Sync with pjproject: triage of merged pull requests, a sync skill, possibly scheduled runs | tooling built 2026-12-24 and committed; first test step (up to 2026-12-10) done 2026-12-25, committed and pushed; steps 2 and 3 (up to 2026-12-23) done 2026-12-27 (see "Phase 4: sync with pjproject") |

## Phase 2: structure

The reorganization goes one menu section at a time. For each, the concrete moves,
merges and deletions are agreed with the maintainer before any change.

| Section | Status |
|---|---|
| Overview | kept as it was; caption shortened to "Overview" |
| Get Started | done, split into two menu groups (2026-12-18). Building PJSIP: Get Started (`get-started/building`, with Getting PJSIP and Target and build platforms under it), the targets (Android, iOS, Linux, macOS and Unix, Windows, Zephyr RTOS; page titles "PJSIP on ..."), Build systems (GNU, CMake, Visual Studio). Developing with PJSIP: Get Started (`guidelines-api`, "Choosing a PJSIP API and Programming Language", with a table by language), one page per language with its first program and, for the bindings, the binding's build (`get-started/c`, `cpp`, `python`, `java-kotlin`, `csharp`, and `swift-objc`, written except its iOS app section), Development guidelines. The PJSUA-LIB and PJSUA2 Guides no longer have Getting started entries; their introductions link to the language pages |
| Guides | done: replaces "Specific Guides", nine subsections, hyphenated file names; Porting (`guides/porting/`: Porting PJLIB, and Audio, video and codecs) added in the content phase, after Performance |
| PJSUA-LIB Guide | done (placeholders): after Get Started. PJSUA-LIB is Teluu's main API, the flagship and reference API. Chapters mirror the PJSUA2 Guide: Introduction, Getting started (simple_pjsua.c; moved to `get-started/c`, 2026-12-18), Concepts, Initialization and transports, Accounts, Calls, Media (incl. video), Presence and messaging, Network and security, Logging |
| PJSIP Guide | done (placeholders): after the PJSUA2 Guide; for embedded targets such as Zephyr, an advanced audience. Introduction, and Getting started with `embedded_ua.c`; then pointers to the API reference |
| PJSUA2 Guide | done: about programming with PJSUA2 only (building is in Get Started); Getting started per language (moved to Developing with PJSIP, 2026-12-18), Concepts, chapters, Calls, Media, Network and security subsections; placeholders for the new pages |
| Troubleshooting | done: its own section after Guides: Logging and diagnostics; Audio problems and Video problems (symptoms, then a Checks subsection); Network problems (ICE negotiation failure, Blocked networks). Descriptive titles, hyphenated file names |
| Reference | first step of the content phase, structure and content together (other pages link to it). Starting proposal: caption "Reference"; PJSUA-LIB first; one page per library (merge the `ref` pages); samples on one page; pjsua page with the CLI manual under it (`samples/pjsua-cli-manual`); descriptive titles. Done 2026-12-23: the CLI manual, the last page in `specific-guides/`, moved to `samples/pjsua-cli-manual` (redirected), under `samples/pjsua` ("pjsua, the PJSUA-LIB Reference Application", no longer an orphan placeholder), which is in the All Samples menu. The manual's content is not yet checked against pjsua's CLI |
| Contributing | done: Coding style, Writing the docs (the writing guide, moved in). How to submit changes to pjproject and run its tests belongs in pjproject, not here; it is out of scope for now. Note: pjproject's PR template asks contributors to read a CONTRIBUTING document that does not exist |

Done 2026-12-23: `specific-guides/` is empty; its index page and menu caption are removed, and `specific-guides/index` redirects to the home page.

Decisions so far:

- The 9 feature pages in Overview stay separate pages (one page would be too long).
- API reference URLs (`api/...`) do not change.
- Every moved page gets a redirect; menu entries get short titles in the toctree,
  page titles stay descriptive.
- The menu shows page headings too: no toctree uses `:titlesonly:`.
- PJSUA-LIB is the flagship API. Menu order: Get Started, PJSUA-LIB Guide, PJSUA2
  Guide, PJSIP Guide.
- `guides/internals/threads-init-shutdown`, `pjsip-developer-guide` and `group-lock`
  stay in Guides; the PJSUA-LIB and PJSIP Guides link to them.
- Builds stay incremental by default, with no automatic switch to a clean build;
  use `build --clean` when many pages changed. An incremental build costs 10 to
  15 s per changed page (Sphinx's C++ domain); a clean build with the API pages
  takes about 80 s on a many-core Linux machine and about 10 minutes on Windows,
  where Sphinx builds on one core. `check` always re-reads every page. For a page with
  many API references, use `build --clean`: an incremental build of the PJLIB porting
  page (about 150 C++ references) ran over 17 minutes without finishing, against 79 s
  for a clean build.

## Phase 3: content

Starts with the Reference, one library at a time from the bottom up: PJLIB,
PJLIB-UTIL, PJNATH, PJMEDIA, PJSIP, PJSUA-LIB, PJSUA2. Each library starts only
after the maintainer confirms. For each library:

- Fix pjproject's Doxygen comments (errors, API hidden by `#if` or in no group,
  undocumented public API, spelling) on the submodule's branch `docs-overhaul`,
  pushed to pjsip/pjproject, described in the submodule's `PR.md` and to be
  submitted to pjproject as one pull request. Comment fixes found while writing
  the guides are separate commits on the same branch (the rules are in
  `CLAUDE.md`, "Editing pjproject").
- Keep both pull request descriptions in step with the work (maintainer, 2026-12-23):
  - `PR.md` at the root of this repository describes this repository's pull request,
    the whole overhaul: the Summary (the reasons, the eight main changes, the size of
    the change), "Changes" with one section per main change, "Found in the code, not
    fixed", "To do" and "Testing". Update it with each piece of work. This pull request
    is open as a draft, pjsip/pjproject_docs#89 (2027-01-01), until #5683 is merged:
    `PR.md` is the working copy of its description, with a "Draft" note above it on
    GitHub. Copy it to the pull request with `gh pr edit 89 --body-file` when the
    maintainer says so, and remove `PR.md` before the pull request is marked ready.
    The branch's preview is the `docs-overhaul` version on Read the Docs,
    https://docs.pjsip.org/en/docs-overhaul/ (activated 2027-01-01), linked at the top
    of `PR.md`.
  - The pjproject pull request is open, pjsip/pjproject#5683 (2027-01-01); its
    description, the Doxygen fixes by library and the comment fixes found while writing
    the guides, is on GitHub (the submodule's `PR.md` draft was removed). A later
    comment fix goes on its branch, with a line added to the pull request's
    description, and a summary under item 5 of the root `PR.md` if it changes what
    that says.
- The pin points to that branch (pjproject `c80f88bb7`, moved with each comment fix), so
  the reference shows the fixes. Move it only to commits pushed to pjsip/pjproject.
  Before this branch merges to `master`, the pjproject pull request must be merged
  and the pin moved to the pjproject `master` commit. Then the two
  `SANITIZE_XML_FILES` entries in `conf.py` noted in the PJNATH and PJMEDIA rows
  below can go.
- API hidden by a feature `#if` is shown with `|| defined(DOXYGEN)` (`doxygen.cfg`
  predefines `DOXYGEN`). Do not predefine the feature macro itself: that hides the
  macro's own documentation.
- Replace the `# Doxyfile 1.3-rc3` first line of the library's `doxygen.cfg` with
  `# Doxygen configuration for <LIB>, checked with Doxygen 1.9.8 (the version
  docs.pjsip.org uses)`, and remove obsolete settings with their comments.
- Move what the Doxygen pages (`doxygen.h` and the like) still say correctly to the
  library's page in `api/`, then remove them from pjproject.
- Rewrite the library's pages in `api/`: a short index page (what the library is),
  then one page each for Features (the key concepts), Using and API groups (every
  group linked), as for PJLIB. Porting is in Guides, `guides/porting/`.

| Library | Status |
|---|---|
| PJLIB | done: Doxygen fixes (warnings 194 to 130), `doxygen.h` removed; `api/pjlib/` split into index, features (key concepts), using and API groups; the porting page, written from the Zephyr port, moved to `guides/porting/porting-pjlib`; 7 known broken references fixed |
| PJLIB-UTIL | done: Doxygen fixes (warnings 92 to 0; the CLI front ends and the simple STUN helper's types back in the reference, getopt documented), main page removed; `api/pjlib-util/` split into index, features, using (JSON example) and API groups |
| PJNATH | done: Doxygen fixes (warnings 38 to 0), `doc_mainpage.h`, `doc_samples.h`, `doc_nat.h` and unused images removed; `api/pjnath/` split into index, features, using (STUN example), API groups (was `ref`, redirected) and samples; NAT introduction updated (STUN, TURN and ICE RFCs). When the pin moves past this, remove `('pjnath', 'group__nat__intro.xml')` from `SANITIZE_XML_FILES` in `conf.py` |
| PJMEDIA | done: Doxygen fixes (warnings 39 to 0): API hidden by feature `#if` blocks and 39 functions in no group now shown, the stream info members expanded (`INCLUDE_PATH`), about 130 public items documented, `doxygen.h`, the samples input and unused images removed; `api/pjmedia/` split into index, features, using (tone generator and G.711 example), API groups (was `pjmedia`, redirected), and the codec, audio device and video device pages, fact-checked against the source; samples completed. When the pin moves past this, remove `('pjmedia', 'group__PJMED__G7221__CODEC.xml')` from `SANITIZE_XML_FILES` in `conf.py` (the broken character in `g7221.h` is fixed) |
| PJSIP | done: Doxygen fixes for `pjsip`, `pjsip-ua` and `pjsip-simple` (warnings 259 to 0; the PJSUA-LIB and PJSUA2 headers, in the same Doxygen run, are left for their rows): the PJSIP-SIMPLE error codes and functions below the end of their groups now shown, SIPREC under PJSIP-UA, internals hidden, the dialog-info and PIDF APIs documented, the endpoint overview corrected, `docs/doxygen.h` and its images removed, `EXCLUDE` patterns fixed; `api/pjsip/` split into index, features, using (an OPTIONS request to itself, through the transaction layer), API groups (was `ref`, redirected) and samples (`embedded_ua.c` added). Found, not fixed (code, not documentation): `pjsip_dlg_info_local_construct()` and `pjsip_dlg_info_remote_construct()` dereference a NULL name in `xml_init_node()`, so creating a dialog-info document crashes |
| PJSUA-LIB | done: Doxygen fixes (warnings 4 to 0): the stream keep-alive members of `pjsua_acc_config` shown, the code samples of `pjsua.h` moved to the site (they could not compile; the media one had three bugs), the outdated top-level overview trimmed; `api/pjsua-lib/` split into index, features, using (a call to itself with the null sound device), API groups (was `ref`, redirected; the main structures and functions of each of the seven groups) and samples (the third-party media sample, the Rust binding and `ipjsystest` added) |
| PJSUA2 | done: Doxygen fixes (warnings 92 to 0, so PJSIP's Doxygen run, with PJSUA-LIB and PJSUA2, gives none): the deprecated API compiled out by `DEPRECATED_FOR_TICKET_2232` hidden from the reference, the stream keep-alive members shown, the `@param prm.field` lists turned into one `@param prm` each, the main page of `doxygen.hpp` removed; `api/pjsua2/` is the API reference only: index, API groups (was `ref`, redirected; adds Call Related Types, and the main classes of each group) and samples; the concepts and usage stay in the PJSUA2 Guide, where the C++ Getting Started page gets the build instructions and a complete, tested program (a call to itself), and the concept pages get object lifetime, thread registration and the mapping to PJSUA-LIB (`pjsua2_hello_reg.cpp`, the C# and Python samples, the MAUI app added; `confbot`, which uses the deprecated `pjsua` Python module, removed) |

## PJSUA2 Guide

Written in five batches (introduction and getting started; concepts, endpoint and
accounts; calls; media, devices and codecs; presence, network and security, and
logging). Every complete program was extracted from its page, built against
pjproject at the pin (configured with `--disable-video --disable-libwebrtc`, with
OpenSSL) and run three times; the snippets were compiled without warnings. The
method is in the writing guide, "Example programs".

Open questions:

- Whether the ringback example in `pjsua2/using/media_audio.rst` should link
  `ToneDescVector` too, as the beep in `audio-devices.rst` does.

Found while writing, not fixed (code, not documentation; the guide pages describe
the actual behaviour):

- `PJSUA2_MAX_SDP_BUF_LEN` is 1024: for a longer SDP, `onCallSdpCreated()` gets
  an empty `wholeSdp`.
- `PresNotifyParam` has no constructor, so its `state` and `withBody` members
  start uninitialized.
- Each account allocates RTP ports from 4000 by itself, so two accounts in one
  program collide (bind errors at log level 1) unless the second sets its own port.
- When both ends send a re-INVITE at once (after an IP change, for example), both
  get 491 and neither retries.
- `TlsInfo::protocol` (and `pj_ssl_sock_info::proto`) holds the enabled
  protocols, not the one negotiated, as their comments say.
- `on_call_tx_offer` (`Call::onCallTxOffer()`) is called only for a re-INVITE
  without SDP, not for an initial INVITE without SDP.
- `OnDtmfDigitParam::duration` is always `PJSUA_UNKNOWN_DTMF_DURATION`, since the
  callback is called at the start of the digit.
- `pjmedia_snd_port_set_ec()` (so `pjsua_set_ec()` and `setEcOptions()`) with a
  device's own echo canceller and a nonzero tail turns the canceller on, then returns
  `PJMEDIA_EAUD_INVCAP` if the device cannot set the tail length, as Core Audio
  cannot.
- `pjsip-apps/src/swig/csharp/Makefile` writes `$(AR) $(LIBPJSUA2) $(AR_FLAGS)`, the
  archive before the flags. That suits iOS, where `configure-iphone` sets `AR` to
  `libtool -static ... -o`, but on desktop Linux GNU `ar` fails ("invalid option --
  'j'"). The C# binding page sends desktop builds to CMake.
- The ipjsua Xcode project sets `VALID_ARCHS = arm64`, so Xcode on an Intel Mac offers no
  simulator for it; the two Swift sample projects do not set it. `ios/using` gives the
  workaround.
- The Visual Studio project `swig_csharp_pjsua2` does not build as shipped: no solution
  configuration builds it; it is set for the v140 toolset and the Windows 8.1 SDK; the
  SWIG wrapper needs `/bigobj` (`C1128`); and its `Release` configuration compiles with
  `/MD` but ignores `msvcrt.lib`, so it does not link (only `Debug` works). The sample
  `SimplePjsua2CS` lists the classes in its own `pjsua2` directory, which nothing fills,
  and the list is out of date (4 classes gone, 48 missing). Documented on the C# page.
- The Java binding does not build with CMake and Visual Studio for x64: the wrapper
  fails with `C1128` (too many sections) without `/bigobj`, which
  `pjsip-apps/src/swig/CMakeLists.txt` does not add (it sets options only for GCC and
  Clang; the C# wrapper is smaller and fits). The CI builds the Java binding only with
  the Visual Studio project for Win32. The Visual Studio project `swig_java_pjsua2` is
  in no solution configuration's build, names the Windows SDK 10.0.26100.0, and its
  `Release-Dynamic` ignores `msvcrt.lib`, so it does not link. Documented on the Java
  page (`-DCMAKE_CXX_FLAGS_INIT=/bigobj`, `Debug-Dynamic`).
- `make uninstall` in `pjsip-apps/src/swig/python` fails after `make install` (seen on
  MinGW-w64, not specific to it): `rm -f $(PYTHON_PKG_DIR)/pjsua2*` also matches the
  `pjsua2-*.egg-info` directory, so `rm` fails and `make` stops before removing
  `_pjsua2*`.
- `PJ_QOS_IMPLEMENTATION` set to `PJ_QOS_DUMMY` (which `qos` suggests on Windows) links
  only with the Visual Studio solution: `pjlib/CMakeLists.txt` and
  `pjlib/build/os-*.mak` do not compile `sock_qos_dummy.c` (MinGW CMake: *undefined
  reference to pj_sock_set_qos_type*). Documented on the page.
- `pjmedia/src/pjmedia-videodev/ffmpeg_dev.c:460` assigns `ctx->streams[i]->codecpar`
  (`AVCodecParameters *`) to an `AVCodecContext *`, then reads `codec->pix_fmt`, which
  `AVCodecParameters` does not have (its field is `format`). GCC 14 and
  later stop on it (*incompatible pointer type*); CMake turns the device on whenever it
  finds `avdevice` (`PJMEDIA_WITH_VIDEODEV_FFMPEG`). Workaround on `mingw`.
- `pjsip-apps/src/vidgui/vidgui.pro`: the `win32` block links
  `libpjproject-i386-Win32-vc8-*.lib` (the solution's names are
  `libpjproject-<arch>-<platform>-vc14-<config>.lib`), gives no SDL include path, and
  also applies to MinGW, where qmake's `UNICODE` hits `#error "Implement Unicode string
  functions"` in `pj/compat/string.h`. Documented on `build_instructions`.
- `configure` checks for `enum AVPixelFormat` without FFmpeg's include directory
  (`AC_CHECK_TYPES` in `aconfigure.ac` does not add `$ac_ffmpeg_cflags`), so an FFmpeg
  outside the compiler's default directories, given with `--with-ffmpeg=DIR` or found by
  pkg-config, is built as an old one (`PJMEDIA_USE_OLD_FFMPEG`) and the build fails (the
  symptom of #4046 and #4595). The FFmpeg page gives the workaround, `CPPFLAGS`.
- `pjsua_conf_adjust_conn_level()` is missing. `pjmedia_conf_adjust_conn_level()`
  sets the level of one connection (source to sink) in the bridge, but neither
  PJSUA-LIB nor PJSUA2 wraps it, as they wrap the per-port levels
  (`pjsua_conf_adjust_tx_level()`, `AudioMedia::adjustTxLevel()`). The conference
  bridge page was written expecting `pjsua_conf_adjust_conn_level()`; it now says
  neither layer wraps the PJMEDIA function.

## PJSUA-LIB Guide

Written in five batches, mirroring the PJSUA2 Guide (agreed 2026-12-15): 1.
introduction, features, getting started, and the "Which API to use" page; 2. concepts,
initialization and transports, accounts; 3. calls; 4. media; 5. presence, network and
security, and logging. Batches 1 to 4 followed the PJSUA2 pages, with a tested program in
C where the PJSUA2 page has one; batch 5 uses snippets only (see "Example programs"
below). `api/pjsua-lib/` is the API reference only, as for PJSUA2: its concepts
page moved to `pjsua-lib/concepts/overview`, and its usage page was split into Getting
Started and `concepts/programming-guidelines` (both concept pages are "partly written"
until batch 2).

| Batch | Status |
|---|---|
| 1. Introduction, features, getting started, Which API to use | done |
| 2. Concepts, initialization and transports, accounts | done |
| 3. Calls | done |
| 4. Media | done |
| 5. Presence, network and security, logging | done |

`guides/internals/` (threads-init-shutdown, group-lock, pjsip-developer-guide) stays in
Guides; `concepts/programming-guidelines` covers the PJSUA-LIB use of
threads-init-shutdown and links to it.

Header comments found in batch 5:

- `pjsua_logging_config::cb`: said "called for log messages on input verbosity level",
  but `log_writer()` in `pjsua_core.c` passes it only the lines up to `console_level`,
  instead of writing them to the console. Comment fixed.
- `pjsua_callback::on_incoming_subscribe`: issues, not to be fixed (maintainer,
  2026-12-16); the presence page describes the actual behaviour:
  - "Any code other than 200 and 202 will be treated as 200" (meaning any other 2xx),
    but `pjsua_pres.c` accepts with the code as given and sends the first NOTIFY only
    for exactly 200, so a 201 is answered with 201 and no NOTIFY. A 1xx code fails
    the 2xx assertion in `pjsip_evsub_accept()` and ends the subscription.
  - It says to call `pjsua_pres_notify()` with PENDING "IMMEDIATELY" after setting
    202, but the 202 is sent only after the callback returns, so the NOTIFY must come
    after that.

## Example programs

Decided 2026-12-16: a complete program must keep building as pjproject changes, and a
reader needs only the structure of an application (initialization, start, accounts,
shutdown) and where each snippet goes in it. So the guides have complete programs only
on their Getting Started pages (since 2026-12-18 the language pages in Developing with
PJSIP, and the PJSIP Guide's); every other page uses snippets that say where they go,
and the text says what a program's output would show. The rule is in `CLAUDE.md`,
"Example programs". The PJSUA-LIB life cycle section has the label
`pjsua_lib_life_cycle` for the snippets to point to.

The PJSUA-LIB batch 5 pages follow it. These pages still have complete programs, left as
they are for now (the maintainer chose not to convert them yet):

- PJSUA-LIB Guide: `calls/making-and-receiving-calls`, `calls/call-quality`.
- PJSUA2 Guide: `using/call`, `call-quality`, `media_audio`, `media_video`, `presence`,
  `nat-traversal`, `tls-srtp`, `network-changes`, `logging`.
- The lower layers' `api/*/using` pages (PJLIB, PJLIB-UTIL, PJNATH, PJMEDIA, PJSIP),
  each the only worked example of its library.
- `get-started/posix/using` and `get-started/build-systems/cmake/using`, whose programs test the build,
  and `guides/internals/threads-init-shutdown` and `guides/video/video-best-practices`.

## Phase 4: sync with pjproject

Agreed with the maintainer 2026-12-24. The docs follow pjproject `master` one step
at a time; each step triages the changes merged since the last one, then moves the
pin and updates the pages.

- **Changes:** a change is a commit on pjproject `master`: a pull request
  (squash-merged, "(#NNNN)" in the subject) or a security fix merged from a private
  fork ("Merge commit from fork", no PR number, named by its commit hash). From
  2026-12-01 to 2026-12-24: 124 changes, 27 of them security fixes.
- **State:** `sync/pjproject.toml` (`start`, `triaged`, and the open items: doc work
  found but not done) and `sync/pjproject-done.md` (one row per finished change, one
  section per step; option B, with the finished changes in a separate file, as the
  maintainer chose). `start` and `triaged` are `1a9e3634d`, the `master` commit the
  pages were checked against.
- **Tools** (`tools/sync_pjproject.py`; named by the maintainer, 2026-12-25):
  `python tools/docs.py sync-list [--until DATE | --to REF]` changes nothing; it
  fetches pjproject (not with `--no-fetch`) and lists the changes from `triaged`,
  sorted into to look at (public headers, build and configuration files, the
  applications, samples and bindings, converted files, the labels
  `type: enhancement` and `note:api-break`; with the names declared on changed
  header lines and the pages that mention them), to judge by title, and tests or CI
  only. A security fix shows its published security advisory (ID, severity, affected
  versions, summary, workaround), matched by the fix commit the advisory names or by
  its ID in a PR title; only published advisories are asked for (maintainer,
  2026-12-25). `sync-apply [--until | --to] [--dry-run]` moves the pin (merging into
  the pin's branch while it has commits not on master), sets `triaged`, and adds a
  row "to triage" per change to `pjproject-done.md`. `sync-status` also shows where
  the triage stands.
- **Check:** `check` fails when a change up to `triaged` is in neither file, or in
  both, or is still "to triage", and when the pin contains a change on `master` after `triaged`. The pin may
  contain commits of its own (the submodule's `docs-overhaul` branch).
- **Skill:** `.claude/skills/sync-pjproject/SKILL.md`: plan, triage, propose, then
  move the pin, update the pages and the `sync/` files, build, check and stage;
  commit only when told. A release mode for a new pjproject release, extended on
  2026-12-27 to the end: after the sync and the "since X.Y" phrases, it tags this
  repository and pushes the tag when told, and leaves activating the version on Read
  the Docs to the maintainer (not run for real yet: there is no release after 2.18). Runs on demand
  only (maintainer, 2026-12-24); the weekly GitHub Action that opens an issue with the
  changes to triage was agreed and written on 2026-12-27 ("Kept for the end",
  "Freshness check"); a scheduled agent that does the sync is not agreed.
- **Writing rule:** unreleased features are written "in pjproject ``master`` after
  X.Y" followed by `:pr:`, with "``master`` after X.Y" on one line, so that the
  release step finds them; the six existing phrases were made to match.
- **While the pjproject pull request (item 5) is open,** each step merges the
  step's `master` commit into the submodule's `docs-overhaul` branch and pins that
  merge, so the header comment fixes stay in the API reference.
- **First test:** step by step, the first up to 2026-12-10 (`sync-list --until
  2026-12-10`, 59 changes: 26 to look at, 29 by title, 4 tests or CI only), then
  later dates; the pjproject pull request's merge is picked up by a later step.
  Step 1 done 2026-12-25: triaged by three agents, every
  proposed change checked in the source; `sync-apply` merged `cd8cbc96c` into the
  submodule's `docs-overhaul` (`253d9c30d`, the new pin). 9 changes
  updated pages (#5476 configure's Apple TLS selectors, #5474 `verify_server_name`,
  #5475 the AVFoundation capture error event, #5510 and #5513 the iOS renderers,
  #5500 the default qop, #5491 the digest nonce generator, #5503 the WASAPI
  Communications category, #5443 video auto-transmit after a capture failure); 50
  need no doc change; none open. Not taken (optional, maintainer may ask): #5482 the
  ICE keep-alive op, #5468 pcaputil reading a pipe, #5498 a Java object lifetime
  note. Found: `pjsip_auth_srv_verify()` writes `status_code` though documented as
  optional (PR.md); the iOS build page still calls the Network framework TLS
  backend experimental, which the TLS page contradicts.
- **Step 2** done 2026-12-27 on Linux: `sync-list --until 2026-12-20`, 60
  changes up to 2026-12-18 (`2e7dc1614`), 12 of them security fixes. `sync-apply`
  merged it into the submodule's `docs-overhaul` (`9d9677913`, the new pin; push it
  to pjsip/pjproject before the docs commit). The merge conflicted in `dns_server.h`:
  #5563 turned its tabs into spaces on the lines of the `bound_addr` comment fix;
  both were kept. 5 changes updated pages (#5522 `pjmedia_conf_remove_port2()`,
  #5533 UBSan in the CI, #5526 the AKA AMF, #4999 and #5565 the MAUI sample on Mac
  Catalyst and Windows, written from the sample's README, not run); 55 need no doc
  change; none open. Not taken (maintainer, 2026-12-27): #5529
  `PJMEDIA_DISABLE_DENORMALS`, #5562 `PJ_ICE_DIRECT_NOMINATION_DELAY`, and a note
  from 1a5f7ddde that the AI port may be destroyed from its event callback. The
  pull request labels (`type: bug`, `type: enhancement`) agreed with the triage from
  the titles and diffs; use them as well (maintainer, 2026-12-27).
- **Step 3** done 2026-12-27 on Linux, staged: `sync-list --until 2026-12-27`, 5
  changes up to 2026-12-23 (`cd9ddf455`, the tip of master then). `sync-apply` merged
  it into the submodule's `docs-overhaul` without conflict (`c80f88bb7`, the new
  pin). 2 changes updated pages (#5588 the TCP transport's `sock_create` callback: a
  line in the datasheet that links the API reference, and no guide section, which the
  maintainer found too much for a low-level API, 2026-12-27;
  #5566 SUBSCRIBE resent after 423, on the two presence pages); 3 need no doc change;
  none open. Next: the changes merged after 2026-12-23.

## Next

State as of 2026-12-29. Where to pick up, by machine:

- **Mac:** done: the macOS pages 2026-12-29 ("macOS, tested"), the iOS pages and the Swift
  page 2026-12-30 ("iOS, tested"), which list what is left.
- **Windows:** done 2026-12-31 (item 3, and the tests recorded under it); two minor
  to-dos in "Kept for the end".
- **Any machine:** the next sync step (phase 4; see "Next sync" under "Windows setup"),
  then item 5, which comes last.
- **Done 2027-01-01, after the sync** (maintainer, 2027-01-01): merge this repository's
  `master` into `docs-overhaul`. It has six changes the branch lacks (canonical link, assertions and
  `NDEBUG`, digest server verification, the Apple TLS options, the iOS framework zip
  name); four files conflict. Keep the branch's text where it already covers a change,
  add what only `master` has (checked against the source), and write the zip name
  (pjproject #5453) as "``master`` after 2.18".

Each session reads `CLAUDE.md` first: proposals before changes, and the maintainer's
"go" before starting each one.

In this order:

1. Done 2026-12-17: the Java and C# binding pages. Done 2026-12-18: Get Started split
   into Building PJSIP and Developing with PJSIP, with one page per language (the
   binding pages merged into them; see "Phase 2").
2. Written 2026-12-29: the Swift and Objective-C page (`get-started/swift-objc`); its iOS
   app section 2026-12-30, run in the simulator (three runs each, Swift 5 and 6, with the
   XCFramework and with a source build).
   Its Swift program was extracted from the page, built with SwiftPM on the macOS
   framework and run three times, and in Swift 5 and 6 with the main actor as the default
   isolation; the registration was run against a local registrar that asks for digest
   authentication; the Objective-C and Objective-C++ code was compiled, and the PJSUA2
   wrapper run from Swift.
3. Done 2026-12-18 (maintainer's decision): one reference page per build system, and
   one build page per target. The references: `build-systems/gnu`,
   `build-systems/visual-studio`, and the CMake pages, moved from `get-started/cmake/`
   to `get-started/build-systems/cmake/` (redirected). For Linux, macOS and Unix,
   `posix/build_gnu` and `posix/build_cmake` were merged into `posix/build_instructions`
   (what is specific to these systems, and the commands of each build system, linking to
   the references) and removed, redirected to its sections; the XCFramework page is under
   it. The 2.13 `--help` copy, `make dep`, the `pkgconfig.py` output and the outdated
   host lists went with them.
   Android and iOS keep their GNU and CMake pages (maintainer, 2026-12-18): unlike the
   Unix ones, they are specific to the target, and merging would cost URLs and titles.
   Done 2026-12-18 instead: what applies to both builds moved out of the GNU page into
   the target's `build_instructions`, the pages were retitled ("Building PJSIP for
   Android with the GNU Build (configure-android)", the same for iOS with
   configure-iphone; short menu entries), and wrong or outdated text was fixed.
   - Android, tested on Linux with NDK r28c, OpenSSL 3.4.1 and Oboe 1.9.3 (both builds,
     arm64-v8a): the copy of third party libraries moved to `android/build_instructions`
     (label `android_copy_3rd_party_libs`); OpenSSL, built static as `requirements`
     says, needs no copy (the old `cp $OPENSSL_DIR/lib/*.so` failed); `--with-ssl`;
     `make` without `make dep`; 16 KB pages need nothing with NDK r28 (checked: 0x4000
     alignment), flags only with r27 (:pr:`4068` only changed the old `android_sample`).
     `requirements` now builds OpenSSL for API 23, the level `configure-android` and
     CMake default to (it said 29); both builds then need no symbol missing at API 23
     (checked with `llvm-nm`; only weak ones: `getentropy` and two MediaCodec functions
     of API 28).
   - To test Android on Linux without Android Studio: the NDK zip
     (`https://dl.google.com/android/repository/android-ndk-r28c-linux.zip`), the Oboe
     AAR from Google's Maven (`com/google/oboe/oboe/1.9.3/oboe-1.9.3.aar`, unzipped),
     OpenSSL built as `requirements` says, SWIG and a JDK from the distribution. Build in
     a `git worktree` of the submodule outside the repository, one per build system, so
     that the submodule's own build is kept; remove the worktrees afterwards. The sample
     applications need the Android SDK and Gradle and were not built.
   - iOS, not run (no Mac): TLS and video moved, text unchanged, to
     `ios/build_instructions` (labels `ios_openssl`, `videotoolbox`, new `ios_video`);
     the GNU page keeps its `configure-iphone` steps for them (new label `ios_gnu_tls`).
     Removed: the home-made XCFramework (`lipo`, armv7), Bitcode (deprecated in Xcode
     14), the libyuv notes for 2.5.1 and 2.5.5, `make dep`. Facts checked in the source:
     VideoToolbox is off with the GNU build unless `config_site.h` sets it, on with CMake.
   Done on a Mac 2026-12-30: `ios/using` ("Using PJSIP in an iOS Application"), with the GNU
     page's "Using PJSIP in your application" and the video orientation section moved to it
     (new label `ios_video_orientation`), and notes on the samples. The original text of the
     pages is kept (maintainer, 2026-12-30); only what is dead, deprecated or broken was
     changed: OpenSSL's `ios64-xcrun` and `iossimulator-*-xcrun` targets; CMake for a device
     needs `CMAKE_OSX_ARCHITECTURES=arm64` on an Intel Mac; the bridging header's include;
     Xcode menus; the configure output; armv7; the push page follows the sample's scene life
     cycle and its `USE_PUSH_NOTIFICATION`, off by default; the iOS 8 section of
     `ios/issues` is removed, and its keepalive section marked as for old iOS versions.
     What was tested: "iOS, tested".
   Windows, done 2026-12-29 (approved 2026-12-18 and 2026-12-25), the same way as
   Android and iOS: what applies to both builds moved to `windows/build_instructions`
   (requirements, the C run-time rule (new label `windows_crt`), `config_site.h`, TLS
   (label `windows_openssl`, Schannel and the Win64 OpenSSL installer), video (new labels
   `windows_video`, `windows_openh264`, `windows_libvpx`, and `ffmpeg_windows`)).
   `windows/build_vs` is retitled "Building PJSIP for Windows with Visual Studio" and
   keeps the solution's steps: preparation, adding library directories (new: the
   per-user property sheet), enabling TLS and video (new labels `windows_vs_tls`,
   `windows_vs_video`), building in the IDE or with `msbuild`, the samples and
   `sample_debug`. The versions warning, configuration table, output names and
   `BuildToolset` note are left to `build-systems/visual-studio`. `windows/build_cmake`
   lost its video list and Visual Studio requirement (new label `windows_cmake_video`).
   `windows/mingw` moved in the menu under `build_instructions`, which now introduces all
   three builds and says which sections apply to the Visual Studio builds only (all but
   `config_site.h`). Then (2026-12-29) `windows/mingw` written ("Building PJSIP for
   Windows with MinGW-w64"): MSYS2 UCRT64 and its packages, CMake and the GNU build,
   TLS, video, running, pkg-config; the CMake page's MinGW section now points to it.
   Tested in UCRT64 (GCC 16.2, CMake 4.5.1, OpenSSL 4.1, SDL2 2.32.10, OpenH264 2.7.0):
   CMake (video, DirectShow, WebRTC AEC on by default; AEC3 left out), and the GNU build
   with `--enable-video`; pjsua ran with TLS, DirectShow, SDL and H.264 with both;
   `make install` and a program linked with pkg-config. Not tested: MINGW64, IOCP and
   WASAPI with MinGW, Opus and libvpx from MSYS2.
   Corrected while testing: DirectShow and video do build with MinGW-w64 (since 2.11,
   :pr:`2589`; the pages said video needed Visual Studio); UCRT64 is what the CI uses;
   only WebRTC AEC3 is unavailable with MinGW, not AEC; the CI builds CMake for Win32 too
   (build and install, no tests, :pr:`5424`), so "32-bit not validated" was wrong
   (`windows/index`, `build_instructions`, `build_cmake`, `cmake/index`, `build-systems`,
   `guidelines-platform`). `windows/using` (C runtime link, the libraries linked by
   pragma, MinGW) and `windows/issues` (Release already writes the .PDB with Visual
   Studio 2022; the just-in-time debugger) checked and fixed.
   Tested 2026-12-30: `windows/using` followed step by step in a Visual Studio project
   (x64; Release with `/MD`, Debug with `/MTd`): the C program of `get-started/c` and the
   PJSUA2 program of `get-started/cpp` build against `libpjproject` and run as their
   pages show (three runs each). The solution builds and runs pjsua for Win32. A
   mismatched C run-time library gives `LNK2038` only for C++ (PJSUA2); a C program gets
   unresolved `__imp_` symbols and `LNK4098` (`windows_crt` corrected).
   Tested 2026-12-30, C#: CMake with `PJ_BUILD_SWIG_CSHARP` (SWIG 4.5.1 from winget, x64
   Release) builds `lib\pjsua2.dll` and the classes as `csharp` says; the page's project
   (with `net9.0` and `pjsua2.dll`) runs the program three times. The Visual Studio
   project `swig_csharp_pjsua2` builds only after the changes the page now lists
   (`Debug-Dynamic`), and its DLL runs the same program; `SimplePjsua2CS` does not build
   (see the code findings). The program's first two lines, `CALLING` and `INCOMING`,
   came in either order (3 of 10 runs; two threads), so the four language pages now say
   so. `pjsua2.dll` found OpenSSL's DLLs without `PATH`: the Win64 OpenSSL installer
   copies them to the system directory (`build_instructions` says so).
   Tested 2026-12-31, Java (OpenJDK 21.0.13, SWIG 4.5.1, x64): CMake with
   `PJ_BUILD_SWIG_JAVA` fails with `C1128` until configured with
   `-DCMAKE_CXX_FLAGS_INIT=/bigobj`; then `pjsua2.dll` and the jars are where `java-kotlin`
   says, `test` prints `Library loaded` and `Hello world`, and the page's program runs
   three times, with `;` in the class path. The Visual Studio project `swig_java_pjsua2`
   builds in `Debug-Dynamic` with the JDK's include directories, without `/bigobj`, and
   runs `test` and the same program; `Release-Dynamic` does not link. Kotlin not tested
   (no Kotlin compiler on this machine).
   Tested 2026-12-31, Python (MSYS2 UCRT64, GCC 16, SWIG 4.5.1, Python 3.14): the GNU
   build (`./configure CFLAGS=-fPIC`, `make`, `make` and `make install` in the module's
   directory) and its virtualenv route as `python` shows; CMake built the module for the
   python.org Python 3.13 also installed (FindPython3 looks in the registry first), which
   cannot load it (*DLL load failed*), and for MSYS2's with
   `-DPython3_EXECUTABLE=$(which python3)` on a fresh configure. `import pjsua2` and the
   page's program (three runs each) worked with both builds. The page's
   `pacman -S swig python python-setuptools` resolves to the MSYS packages; the page now
   gives the `mingw-w64-ucrt-x86_64-` ones.
   Checked 2026-12-31, the Windows parts of other pages: `ssl-tls` (Schannel: only
   `cert_lookup`, the self-signed fallback, ciphers and curves ignored, CMake needs MSVC,
   the `MY` stores) and `logging-and-diagnostics` (colour by default on Windows, the
   `printf` writer) match the source. `pjmedia-audiodev`: `pjsystest` (CMake, MSVC) lists
   the WMME devices with "Wave mapper" first, and with `PJMEDIA_WITH_AUDIODEV_WASAPI` the
   WASAPI ones after them, "Wave mapper" first, driver "WASAPI". `qos`: `PJ_QOS_DUMMY`
   fails to link outside the Visual Studio solution (page fixed). `pjsystest`: the
   Windows section now covers the three builds; results are written only on Exit, the
   log is `PJSYSTEST.TXT`, and a CMake build directory has no WAV files. Not tested: TLS
   1.3 with Schannel, the certificate-store ACL, QoS markings on the wire, the audio
   tests themselves (they play through the speakers).
   Found in the code: with the GNU build, `--enable-video` and SDL 2 on MinGW-w64, the
   C++ PJSUA2 programs (`pjsua2-test`, the PJSUA2 samples) fail to link (*undefined
   reference to 'SDL_main'*): `configure` takes `-Dmain=SDL_main` and `-lSDL2main` from
   `sdl2-config`, and a C++ `main` renamed so has a mangled name. `make` stops in
   `pjsip`, before `pjsip-apps`. Documented on the page; recorded in `PR.md`.
   Tested 2026-12-31, ARM64, FFmpeg and `vidgui`: with the Visual Studio component
   "MSVC v143 ARM64 build tools", the solution builds pjsua for ARM64 (Debug and
   Release, an ARM64 binary; not run, no ARM64 machine), and so does CMake with
   `-A ARM64` (no SSL: the OpenSSL installed is x64). FFmpeg 9.1 and libx264 built from
   source as `build_instructions` says, in the MSYS2 UCRT64 shell: FFmpeg's `configure`
   finds libx264 only with `PKG_CONFIG_PATH=/usr/local/lib/pkgconfig`; `make install`
   gives MSVC import libraries in `/usr/local/bin`; the solution (x64 Release, with
   video, libyuv and FFmpeg) builds pjsua, which needs `C:\msys64\ucrt64\bin` on `PATH`
   too (`0xC0000135` without), and a video call to itself ran H.264 through FFmpeg.
   MinGW-w64 CMake with MSYS2's `ffmpeg` package (9.1): builds with
   `-DPJMEDIA_WITH_VIDEODEV_FFMPEG=OFF`, and a video call ran H.264; VP8 came from the
   package's libvpx. `vidgui` with Qt 6.12 (MSYS2, qmake) does not build. Pages fixed:
   `build_instructions` (ARM64 component, FFmpeg steps, `vidgui`), `build_cmake`
   (ARM64), `mingw` (FFmpeg). Not tested: FFmpeg with CMake and MSVC, a binary FFmpeg
   distribution, `vidgui` with Visual Studio.
   Found in the code: `ffmpeg_dev.c:460` assigns `codecpar` (`AVCodecParameters *`) to
   an `AVCodecContext *` and reads `pix_fmt` through it; GCC 14 and later stop on it,
   and CMake builds this device whenever it finds `avdevice`. `vidgui.pro`'s `win32`
   block links `libpjproject-i386-Win32-vc8-*.lib`, has no SDL include path, and with
   MinGW qmake's `UNICODE` reaches `#error "Implement Unicode string functions"`.
   Recorded in `PR.md`.
   Tested 2026-12-31, Mbed TLS, OpenCORE AMR and the sync tools on Windows. Mbed TLS
   4.2.0 (release archive, checksum checked) builds with CMake and MSVC as `mbed-tls`
   says; PJSIP's CMake build finds it with the page's options, and a TLS call of pjsua
   to itself worked. Its threading layer has only pthreads or `MBEDTLS_THREADING_ALT`,
   so with MSVC it is built without, and PJSIP warns "PSA is not thread-safe". MSYS2's
   `mbedtls` (3.6.7) has `MBEDTLS_THREADING_PTHREAD` and the CMake files: CMake and
   `./configure --with-mbedtls=/ucrt64` work, TLS calls worked. The version is logged
   for each TLS socket (`ssl_create()`), not the first only (page fixed). OpenCORE:
   opencore-amr 0.1.6 and vo-amrwbenc 0.1.3 build with MinGW-w64 (UCRT64) as the page
   says; the solution (x64) links their `.a` only after `_chkstk_ms.o` from `libgcc.a`
   is appended to `libvo-amrwbenc.a` (the page had the 32-bit names); AMR-NB and AMR-WB
   calls worked. The GNU build with `--with-opencore-amr` prints the page's lines and
   links the DLLs (`bin` on `PATH`). `ffmpeg`: the Visual Studio step now points to
   `ffmpeg_windows`, and a note covers the capture device with GCC 14 and later.
   `sync-list` (58 s) and `sync-behind --report` (10 s) work on Windows and change
   nothing; `sync-apply` not run.
   Removed: libx264 and FFmpeg "October 2011", qt-project.org, Qt 4.6. Fixed: VP8/VP9 is
   :issue:`2253` (release 2.10), not a PR; `debug.c` is `debug.cpp`; OpenH264's
   Windows build was missing (Cisco's binary has no headers or import library; the page
   now builds it with Meson and NASM).
   Tested on Windows 10, Visual Studio 2022 17.14, x64, in a worktree of the submodule at
   the pin: the solution (pjsua Debug and Release, `samples`, `sample_debug`, with
   `msbuild`), TLS with Schannel and with OpenSSL 4.1.1 from the Win64 OpenSSL
   installer (Release with `lib\VC\x64\MD`, Debug with `MTd`), video with SDL 2.32.10,
   OpenH264 2.7.0 (built as the page says), libyuv and DirectShow, through the per-user
   property sheet (tested with `/p:UserRootDir`, so the maintainer's own was not
   changed); CMake with Schannel, OpenH264 and SDL 2 (`CMAKE_PREFIX_PATH`, `SDL2_DIR`).
   pjsua started with TLS and video each time. Not run: Win32 and ARM64, libvpx, FFmpeg
   and libx264, Qt and `vidgui`.
4. Done 2026-12-22: the known broken references, all 43 (`tools/known_broken_refs.txt`
   is empty; `check` now fails on any unresolved reference). 23 had the wrong role or
   were PJSUA2 typedefs, which the reference declared without `pj::`. `conf.py`
   (`qualify_pjsua2_names()`) now declares all 47 PJSUA2 typedefs and typedef'd structs
   in `pj`, so every PJSUA2 symbol takes `pj::`; 8 are not in the reference and are now plain code
   (system functions, pjsystest macros, `VideoMedia`'s protected `registerMediaPort()`,
   the writing guide's example); 10 named API that does not exist (no
   `pjsua_conf_adjust_conn_level()`, no `PJSUA_REG_USE_ALL_PROXY`, the internal
   `pjsua_media_acc_is_using_upnp()`, and macros removed long ago:
   `PJ_ENABLE_EXTRA_CHECK` since 2.13, :pr:`3008`, `PJ_HASH_USE_OWN_TOLOWER` since 2.10,
   `PJMEDIA_HAS_LIBRESAMPLE`/`_SPEEX_RESAMPLE`, now `PJMEDIA_RESAMPLE_IMP`,
   `PJMEDIA_SOUND_IMPLEMENTATION`); the text was corrected. One header fix:
   `pj_timer_heap_dump()` shown with `|| defined(DOXYGEN)` (in the submodule's `PR.md`).
   `PJ_QOS_IMPLEMENTATION` stays plain code: it is defined only on Windows Mobile and
   Darwin, so Doxygen never sees it, and `@def` does not help.
5. **Opened 2027-01-01: pjsip/pjproject#5683.** The pjproject pull request (delete the submodule's `PR.md` first; bring the branch
   up to date with `master` by merging, not rebasing, so earlier pins stay reachable;
   123 commits behind on 2026-12-22). It comes **last, after phase 4**, as
   the first test of the semi-automatic update mechanism: its merge into pjproject
   `master` is the change the mechanism must pick up (maintainer, 2026-12-23).
6. **Done 2026-12-23** (ten batches, each committed). Review the Guides pages (`guides/`,
   67 pages) one by one against the source at the pin (maintainer, 2026-12-23). They were moved and renamed from "Specific Guides";
   only errors found along the way were fixed. Propose the batches first. When done,
   update item 6 of the root `PR.md` (Summary and Changes) and its To do list, which
   say they have not been reviewed yet. Known already: `guides/sip/dns-srv-failover`
   still says failover is limited to TCP and TLS, which pjsip/pjproject#5293 changed
   (see "Goals").
   Agreed 2026-12-23: each page is reviewed for structure, correctness and language,
   in nine batches: 1. SIP, 2. Network 1 (NAT introduction, getting around NAT, ICE
   without SIP, trickle ICE, manual ICE candidates, TURN over TCP/TLS), 3. Network 2
   (IP address change, IPv6 and NAT64, QoS, UPnP), 4. Security, 5. Audio, 6. Video,
   7. Media, Internals, Third-party, 8. Performance, 9. Porting; then Troubleshooting
   and the CLI manual. **Keep the original wording** wherever it is correct and clear:
   many pages were written by an LLM with the feature and explain it well, and a
   rewrite for compactness loses detail (maintainer, 2026-12-23). Change only what is
   wrong (facts, defaults, versions, API names), code that does not compile, missing
   or wrong symbol roles, a title that is not descriptive, a missing statement of the
   API layer, and sentences that are actually unclear or ungrammatical. Ask before
   restructuring a page. Say "as of 2.18" for what is still missing or broken, not "in
   2.18". Give the pull request (or issue) with every release named for a feature or
   change, e.g. "since 2.18 (:pr:`5278`)" (maintainer, 2026-12-23). Where a page is about accounts or calls, say PJSUA-LIB (or PJSUA2), not
   PJSIP. Build the preview after each page; `check` before staging; commit only when
   the maintainer says so. Keep the complete programs of `threads-init-shutdown` and
   `video-best-practices`. Benchmark pages keep their data, with when and on what it
   was measured if known; only the text around it is fixed. The Mbed TLS page was
   converted from a `mbedtls-guide.md` that no longer exists; the page is now the
   master copy (maintainer, 2026-12-23).
   Progress: batch 1 (SIP) reviewed 2026-12-23, staged. `dns-srv-failover` was
   rewritten and committed (send-error failover since 0.8.0, timeout and 503 failover
   of 2.18, server affinity released in 2.18, the external resolver destroys PJSIP's
   DNS resolver). The other eight keep their wording, with these corrections:
   `server-affinity` (the retry codes, what else clears the pin, no default port,
   #4964 is an issue); `dtmf` (title; the send duration is 160 ms, the stream duration
   applies only to a zero duration, PJSUA2 has `dialDtmf()`, RFC 4733 digits have no
   duration in `onDtmfDigit()`, the fmtp is 0-16, stale line references removed);
   `customizing-sip-messages` (the API layers, PJSUA-LIB where the account layer is
   meant, snippets that compile, the 1024-byte SDP limit of PJSUA2, `:source:` for
   files); `blf-dialog-event` (the update functions do nothing while subscribed, "as
   of 2.18", the dialog-info builder crashes, blocks split to compile);
   `sip-over-tcp` (smart quotes in code, declarations, #831 is an issue, versions);
   `redirection` (pjsua's `--accept-redirect` values and commands); `uri-escaping`
   (the snippet); `reducing-sip-message-size` (`pjsip_use_compact_form` no longer
   exists; the text stream offered since 2.16, measured; codecs and video). Header
   comment fixed (maintainer, 2026-12-23), on the pjproject branch: `PJSUA_HAS_DLG_EVENT_PKG`
   said the dialog event package came in 2.16; it came in 2.15 (#3754).
   Batch 2 (Network 1) reviewed 2026-12-23, staged: `getting-around-nat` (RTP ports
   are allocated per account as calls are made, not by `max-calls`; `port_range`;
   the API layer); `nat-traversal-introduction` (typos; UPnP since 2.13, #3195);
   `ice-without-sip` (garbled sentence, Symbian, the 2009 notes now "as of 2.18",
   mapped address changes reported since 2.5 with `PJ_ICE_STRANS_OP_ADDR_CHANGE`);
   `trickle-ice` (the 18x retransmission schedule, `:source:` for files, 2.11);
   `manual-ice-host-candidates` (the host limit is PJNATH's 64, all candidates of a
   component are limited to `PJ_ICE_ST_MAX_CAND`, 8; manual hosts rank above the
   auto-detected one and are added once per local address); `turn-over-tcp-tls`
   (PJSUA2 has `turnTlsConfig` and the server certificate is verified with
   `verify_server` since 2.18, #5278; #1017 is an issue, 2.9). The datasheet gets
   TURN TLS certificate verification.
   Batch 3 (Network 2) reviewed 2026-12-23, staged: `ip-address-change` (TCP can be
   disabled with `PJ_HAS_TCP`; `PJSUA_IP_CHANGE_OP_SHUTDOWN_TP`; releases; unconfirmed
   outgoing calls hung up with 410; snippets that compile); `ipv6-nat64` (eight trac
   tickets cited as pull requests, now issues with their releases; snippets that
   compile); `qos` (RFC 2474, not 2472; macOS and iOS use `sock_qos_darwin.c` since
   2.6; Windows uses the BSD backend by default, not the dummy one; the real enum
   names; the video and voice DSCP values are 0x20 and 0x2E); `upnp` (releases,
   `:source:` for files).
   Batch 4 (Security) reviewed 2026-12-23, staged: `asynchronous-authentication`
   (the `call_id` field, snippets that compile); `digest-authentication` (the server
   challenge needs a qop: NULL gives none, it is not filled in); `mbed-tls` (the
   releases: backend 2.16, #4295; Mbed TLS 4.x 2.18, #5304; SDES keys from its random
   generator 2.18, #5260; the version log line); `srtp` (DTLS-SRTP came in 2.7, #2018,
   not #2096; what #4639 changed; releases); `ssl-tls` (a snippet variable; checked,
   otherwise unchanged).
   Batch 5 (Audio) reviewed 2026-12-23, staged: `conference-bridge` (2.18 made the
   parallel backend the default with threads, #5297, `PJMEDIA_CONF_THREADS` 4, or 1 on
   iOS and Android, and the workers run at the highest priority, #5271; asynchronous
   since 2.15, not 2.15.1; #4706 is a later report, slot reuse while a removal is
   queued); `jitter-buffer` (duplicate frames are always ignored, `discarded` is
   output only; the discard example's arithmetic; `MAX_BURST`); `audio-media-flow`
   (the software clock of 2.15, #4149); `custom-audio-stream-port` (the teardown is in
   `pjsua_aud_stop_stream()`, stale line numbers); `audio-frame-manipulation` (the
   preview hooks since 2.4, snippet variables); `audio-device-changes`, `switchboard`
   (titles); `echo-cancellation` (releases). Committed 2026-12-23. Then, staged: the
   snippets of `conference-bridge` and `custom-audio-stream-port` rewritten to compile
   (placeholders replaced by real arguments, the application's helpers declared, the
   variables declared or explained; `pjsua_var`, internal to PJSUA-LIB, replaced by
   `pjsua_get_pjmedia_endpt()` and an application pool; stale `pjsua_aud.c` line
   numbers); the teardown block of `custom-audio-stream-port` stays, marked as a
   condensed excerpt of library code. Every block of the two pages and of
   `audio-frame-manipulation` compiles without warnings. Committed 2026-12-23.
   Batch 6 (Video) reviewed 2026-12-23, staged: `video-components` (OpenGL is iOS and
   Android only; Metal, 2.15, #3841, is the default on macOS and iOS; no FFmpeg capture
   on macOS, and `configure` does not enable it; `--with-external-yuv`; Visual Studio
   needs `PJMEDIA_HAS_LIBYUV`; the AVI device decodes compressed video itself; the
   FFmpeg codecs calls can use; what each event means and who publishes it; the null
   device, 2.18, #4994; releases); `video-codec-parameters` (the fmtp snippets replaced
   the codec's default entries instead of adding duplicates; `xxxx1f` made a real
   value; the H.263 frame rate is 30 / (1.001 × MPI); `SEND_THREAD` is also PJSUA2's
   default; rate control budget, `b=AS`, 2.18, #5121; how H.264 and VP8/VP9 follow the
   peer); `video-keyframes` (SIP INFO carries `picture_fast_update`, not FIR or PLI;
   incoming FIR is not handled; `CallOpParam prm(true)`, without which the call has no
   media; the 1000 ms minimum; releases); `video-conference` (title "Video Conference
   Bridge"; the capture is connected to the encoder only with `autoTransmitOutgoing`,
   false by default; ports per call; per-port frame intervals; tile sizes; format
   changes detected by the bridge since 2.12, #2911; queued operations 2.13, #3183, the
   callback 2.16, #4446; `getEncodingVideoMedia(-1)`; no transfer of ownership);
   `audio-video-sync` (2.16, #4325; reset on update; slow-down added to speed-up);
   `video-orientation` (2.4.5, #1861; heading levels; no RTP header extensions; `keep`);
   `video-best-practices` (the threads of the media callbacks, section names, a missing
   `return`); `video-samples` (pjsua has no keyframe command). Snippet variables
   explained. A/V sync, capture orientation and the AVI writer added to the features
   datasheet. `:issue:` for trac ticket 1861 on two Get Started pages. Committed 2026-12-23.
   Batch 7 (Media, Internals, Third-party) reviewed 2026-12-23, staged:
   `ai-connectivity` (CONNECTED means the WebSocket is up; received audio is not
   discarded on barge-in; two limitations hold for the C API too; the aidemo path;
   snippets use `pjsua_conf_add_port` and declare their callback); `real-time-text`
   (sendText() does not fragment: at most 64 bytes buffered, else `PJ_ETOOMANY`; `ts` is
   0; `medIdx`, 2.18, #5124; lost blocks as U+FFFD; BOM removed; text may repeat after
   a stream is replaced; `textCount` defaults to 1; red only with a redundancy level;
   section name; `:source:`); `media-transport-adapter` (title; `attach2`, needed since
   2.18, #5135; `send_rtcp`; the SDP ops PJSUA-LIB calls; SDP functions are not
   PJSUA-LIB only); `third-party-media-stack` (`make lib` builds only the libraries;
   shell block); `group-lock` (a trac link; `PJ_TIMER_DEBUG` is 1 by default);
   `threads-init-shutdown` (title; the program made to compile, with
   `pj_thread_register()` and `pjsua_init()` arguments; the pool is optional);
   `ffmpeg` (Android `jniLibs` path, no home directories; configure skips FFmpeg when
   cross-compiling); `opencore-amr` (AMR-WB/16000/1 and default priorities in the
   excerpt, which could not be run here; `--with-opencore-amrwbenc`, 2.1, #1608; the
   BB10 script and `configure-bb10` are gone, 2.14, #3337). WebSocket client added to
   the features datasheet. Committed 2026-12-23. The Intel IPP page stays as it is
   (maintainer, 2026-12-23), though the source still builds IPP. Three header comments
   fixed in pjproject `5ca8c8ed9` (`pjsua_call_send_text_param_default` said "send
   DTMF", `PJMEDIA_HAS_LIBAVCODEC` said "libavformat", `PJMEDIA_HAS_FFMPEG_CODEC_H263P`
   said "Default: 1"), and the pin moved to it.
   Batch 8 (Performance) reviewed 2026-12-23, staged; the measurements are kept, only
   the text is corrected: `performance-optimization` (a note on its age, 1.x on trac,
   checked against 2.18; the conference bridge's worker threads under Threads; log levels 0 to 6; the thread count
   setting; stack checks on by default only with Visual Studio; `PJSIP_SAFE_MODULE` is 0
   since 2.17, #4740; `pj_assert()` with `NDEBUG` since 2.15, #4098; transaction and
   dialog counts size hash tables; `FD_SETSIZE` with select(); GUID generators since
   2.12); `footprint-optimization` (a note pointing to the Zephyr preset as a current example; stack checks; CRC32 users; `PJSUA_MAX_CALLS` is in
   `pjsua.h`; which 2007 pool settings no longer apply); `ice-heap-usage` (ICE transports
   per call since 2.0, #1185; `PJ_ICE_COMP_BITS` 0 needs RTCP off since 2.11, #2588;
   pool names; RTCP feedback); `media-performance-mips` (a note pointing to the Zephyr CPU measurements; the threaded conf tests of
   2.16, #4549; 32 kHz; row names); `tone-generator-performance` (DTMF digit 1, not A;
   `--` options; the settings are library defaults; a note pointing to the Zephyr
   tone generator measurements). The `PJ_ICE_MAX_TURN` comment said "Default: 2", the
   value is 3: fixed in pjproject `2bd603350` (maintainer, 2026-12-23), and the pin moved to it.
   Committed 2026-12-23. Batch 9 (Porting) reviewed 2026-12-23, staged; written in this
   PR, so only verified errors are fixed: `porting-audio-video-codecs` (G.722
   passthrough, 2.16, #4390; WMME takes G.711 too; the software clock of PJSUA-LIB, 2.16,
   #4255; the pjsua-lib footprint link); `porting-pjlib` (settings with no default; where
   the sanity checks are; PJSUA-LIB needs threads; `pj_rand()` users; IPv6 not derived on
   Zephyr; the float uses that remain; `PJ_HAS_INT64` 0 details; `inet_aton`; the thread
   functions assert; `pj_run_app()` and `pj_set_cloexec_flag()` in the OS core;
   `pj_getdefaultipinterface()`; `malloc()` users; `pj_get_os_error()`; the IOCP
   unregistration test runs everywhere; the SRTP key time; the threaded pjsip-test and
   the CI conditions; smaller details). Comment and code mismatches and a WMME bug
   recorded in PR.md.
   Committed 2026-12-23. Batch 10 (Troubleshooting and the pjsua CLI manual) reviewed
   2026-12-23, staged: pjsua's output (`dq`, `cl`, `cc`, the device log) replaced with
   output from real runs on Linux (pjsua calling a second pjsua on 127.0.0.1, with
   `--null-audio`, and once with the ALSA device); `rtp-transmit-address` (`peer=` is
   where RTP comes from, since 1.0-rc3, #631; where RTP is sent); the port numbers in the
   `cl`/`cc` steps (pjsua's ring and ringback tones take ports); `incoming-rtp-quality`
   (discard counter, percentages, TX totals counted locally); `codec-negotiation` (iLBC
   modes normalized to 30, #919; `lock_codec`; the mode shows as ptime);
   `logging-and-diagnostics` (the custom writer gets only the console's lines; the
   Endpoint deletes the LogWriter; a log inside the writer is not dropped; levels; decor
   flags; `PJMEDIA_STREAM_TRACE_JB` cannot be set from config_site.h; colours on Windows;
   build and version examples); `ice-negotiation-failure` (PJSUA-LIB keeps the call; the
   ICE log sender; the samples are from 2008; `X-nat`); `blocked-networks`
   (`--turn-tcp`); the video pages (`dq`, not `cd`; stream stat contents; when the A/V
   synchronizer exists and what it does; keyframe requests, no FIR; `REINIT_MEDIA`;
   capture device change; Android camera errors; iOS background modes; the null and
   Colorbar devices); audio latency and jitter with the software clock of 2.16, #4255;
   `--clock-rate`; pjsystest (menu name, removed Windows Mobile project, file locations);
   the CLI manual (wrong shortcuts and the `video acc` table; telnet port 0; Tab and
   history in telnet only; eight missing commands with their releases; 2.2, #1643).
   Comment, help text and code mismatches recorded in PR.md.

The CMake pages stay as they are on `master`, including the full options list in
`options.rst` (maintainer, 2026-12-16); they moved to `get-started/build-systems/cmake/`
on 2026-12-18.

Found 2026-12-18, not fixed: pjproject still links to the retired trac wiki, in
`tests/automated/README.txt` and in the `url` of `pjsip-apps/src/python/setup.py` and
`setup-vc.py`. The docs' trac links now point to Internet Archive copies, marked
obsolete.

## Windows setup (tested 2026-12-02)

The README was followed on Windows 10 from a fresh clone; `check` passes.

- Python 3.13+ is recommended (builds are faster); 3.12 is still accepted.
- Doxygen is pinned to 1.9.8, as on RTD (Ubuntu 24.04), and `setup` installs it
  in `.venv/doxygen` (official build, SHA-256 checked). Other versions resolve
  different API references: with 1.18, `check` failed on 44 more unresolved ones.
  **After pulling, run `python tools/docs.py setup` again.**
- `check_site.py` now normalizes paths; it reported false broken links when the
  path went past 260 characters in a deep directory.
- On Windows, Sphinx builds on one core (parallel builds are POSIX only): full
  build and `check` take about 10 minutes.
- On macOS, `setup` (with Doxygen 1.9.8 from the `.dmg`), `build --full --clean` and
  `check` were tested on 2026-12-29, on an Intel Mac with Python 3.15.

**macOS, tested** 2026-12-29 at the pin `c80f88bb7`, on an Intel Mac with macOS 26.7 and
Xcode 26.6 (the last one for Intel Macs; Xcode 27 needs Apple Silicon): the GNU build and
CMake as `posix/build_instructions` shows, the XCFramework page (`SLICES=macos`, tier 1 of
its tests, sandboxed Objective-C, Swift and PJSUA2 applications), and `cmake -G Xcode`
(Debug). Some GNU and CMake variants (arm64, universal, kqueue, Apple TLS) were run on
pjproject `787258235`, later than the pin. The language pages: the Python (GNU make and
CMake), Java (both), Kotlin (GNU make) and C# (CMake) bindings, with SWIG 4.5, Python
3.15, JDK 21, Kotlin 2.5 and .NET 10; each first program, and the C and C++ ones, run
three times; the bindings' registration examples, against a local registrar. FFmpeg 9.1,
built from source, with the GNU build and CMake: pjsua lists its codecs. Not tested: an
Apple Silicon Mac, `pjsystest`, opening a core dump, a video call, and calls with a
microphone or camera other than the first programs'.

**iOS, tested** 2026-12-30 at the pin `c80f88bb7`, on the same Mac, with the iOS 26.5 SDK and
simulator: the GNU build for a device, the simulator (x86_64), with video and VideoToolbox,
and with OpenSSL 3.5.10 and Apple's TLS; CMake the same, and for both simulator
architectures, iOS 16 and `-G Xcode`. The three samples build for a device (unsigned) and run
in the simulator; ipjsua registers with a local registrar and makes calls over TLS to pjsua on
the Mac with both TLS backends (null sound device). The XCFramework for iOS, with all of
`verify-xcframework.sh`, and release 2.18 through the Swift Package Manager. Not tested: an
iPhone, signing, push notifications and CallKit, video calls, the microphone and camera,
OpenH264, CocoaPods, and adding the framework in Xcode by hand.

Retested 2026-12-25 at the pin `253d9c30d`, from a fresh clone: the README's TL;DR
steps (clone, `setup`, `build`), `sync-status`, `sync-list` (labels and advisories
through `gh`), `sync-apply --dry-run` and `check` (all five checks ok, 14 minutes)
work on Windows. Not run: a real `sync-apply`, and the `claude` command itself.

- `docs.py` runs every command in Python's UTF-8 mode (`PYTHONUTF8=1`). Without it,
  Python on Windows reads `git` and `gh` output in the ANSI code page: an em dash in
  a pull request title came out garbled, and a closing quote (U+201D) in a title or
  an advisory made `sync-list` fail with `UnicodeDecodeError`.
- The README lists `gh` (signed in) as a prerequisite for syncing, and says to check
  out the submodule's `docs-overhaul` branch before `sync-apply`.
- **Fixed 2026-12-27:** a copy built before a pull that moves the pin failed until its
  generated files were cleared. `check` stopped with "api/generated/pjnath/group/
  group__nat__intro still exists, so it cannot be redirected": `conf.py` checks the
  redirects against the stale `docs/source/api/generated` before it regenerates the
  API pages. Then `build` failed in Breathe with "Cannot find file:
  .../pjnath/docs/xml/group__nat__intro.xml", from the stale `docs/build/doctrees`.
  `setup` now moves the submodule to the pin and clears both, unless the
  submodule has modified files or unpushed commits. After moving the submodule by hand,
  delete `docs/source/api/generated` and run `build --full --clean`.
- The conflict that `sync-apply --dry-run` reported in
  `pjlib-util/include/pjlib-util/dns_server.h` was resolved in step 2 of the sync
  (2026-12-27; see "Phase 4").

## Linux setup (tested 2026-12-16)

Ubuntu 26.04 x86_64, Python 3.14, from a fresh clone: `setup` checked out the
submodule and installed Doxygen 1.9.8 (the official Linux build); `check` passes
in 3.5 minutes on 16 cores. pjproject at the pin built in a worktree
(`README.md`, "Testing the example programs"), and the PJSUA-LIB Getting Started
program built with `tools/examples.mk` and ran. Android: NDK r30 (the zip from
dl.google.com, no Android Studio) builds PJSIP at the pin on Linux with
`configure-android` and with CMake (arm64-v8a, no SSL, Oboe or SWIG).

## Linux and Android tests (2026-12-31)

The instructions run as the pages give them, for the Linux and Android rows of the test
table in `PR.md`, on Ubuntu 24.04 x64 (GCC 13, CMake 3.28), each build in a worktree of the
submodule at the pin, by three agents in parallel (report only), the findings checked in
the source before the pages were changed.

- Linux, GNU build and CMake: OpenSSL, GnuTLS and Mbed TLS (3.6 and 4.2 from source; the
  distribution's 2.28 is rejected by CMake and fails to build with `configure`), TLS calls
  between two pjsua on 127.0.0.1; video with SDL 2, OpenH264, libvpx, FFmpeg 6.1 and V4L2,
  video calls from the colorbar device (no camera); ALSA, Opus, AMR; the first programs
  in C, C++, Python, Java, Kotlin (compiler from JetBrains) and C# (CMake); `make install`
  and pkg-config, `cmake --install`, `find_package`, `add_subdirectory`.
- Android, arm64: NDK r28c, OpenSSL 3.4.8, Oboe 1.9.3, both builds with the SWIG binding;
  the Java and Kotlin samples, the AAR (`build-aar.sh`) and Gradle driving CMake built
  with the SDK command-line tools and the projects' Gradle wrapper; the pjsua CLI sample
  only after upgrading its Gradle project. Nothing was run on a device.
- Pages fixed: the pjsua TLS client examples (`--no-udp --no-tcp`), the registration
  result on `get-started/c` (408 over UDP, not 503), the CMake "not found" output (now
  `Checking if ... is available - no`, not `[!]`), `cmake-build` instead of `build` on
  the language pages and the Mbed TLS page, the Kotlin commands with CMake, four CMake
  options added, the OpenCORE AMR run-time library path, the Android NDK version (the
  pages named an RC), the JAVA_HOME step (not needed), the Java sample's Gradle tip
  (outdated), the Java copy path and the `jniLibs` contents of the Android guides, and
  the Gradle heap for the Gradle-driven CMake build.
- Code findings, in `PR.md`: the FFmpeg capture device probing `/dev/video0` with CMake,
  `configure`'s `-Iyes` and missing Mbed TLS version check, the null video device's
  format capability, pjsua's default account with `--use-tls`, and the Android samples'
  Gradle projects.

## Placeholders to write

New pages created during the reorganization are placeholders: they carry the
comment `.. PLACEHOLDER: to be written` (or `partly written`) and a "To be written"
note with an outline. `python tools/docs.py check` lists them, as does
`grep -rn "PLACEHOLDER:" docs/source`. Write them, checked against the source,
before the branch is merged.

Also for the content phase:

- Done 2026-12-23: the Audience, Search engines, Writing and Example programs sections of
  `CLAUDE.md` moved into the writing guide ("Audience", "Titles and URLs", "Writing",
  "Example programs"), which `CLAUDE.md` now points to; the guide's outdated list of
  labels replaced by the command that lists them, and its stale link removed; no page on
  working on the docs, the guide points to `README.md`.
- Done 2026-12-23: duplicate titles: `overview/license_pjsip` retitled "PJSIP License
  Overview"; `api/samples`, which only included `samples/index`, removed and redirected
  to it. The target sections' "Build with CMake" and "Build Instructions" pages were
  retitled ("Building PJSIP for iOS with CMake").
- Done 2026-12-18: `get-started/android/build_gnu` and `ios/build_gnu` were retitled;
  they do not repeat `build-systems/gnu` (see "Next", item 3).
- Done 2026-12-23: `get-started/android/sip-client-overview`, which said little beyond
  the section's index page, removed and redirected to `get-started/android/index`.
- Done 2026-12-23: `CLAUDE.md` says `build --full --clean` after header comment changes.
- Done 2026-12-25 (maintainer, 2026-12-25): PJSIP is a security-conscious project. New
  page `overview/security`, in the Overview menu after Features: the advisories (118
  published since 2021, at https://github.com/pjsip/pjproject/security/advisories), how
  to be notified, reporting a vulnerability (`SECURITY.md`), how the code is tested
  (OSS-Fuzz and CIFuzz, CodeQL, Coverity Scan, ASan and TSan in the Linux CI), and the
  security features. Linked from `overview/intro` (a short paragraph),
  `overview/features_security` and `guides/security/index`.

## Kept for the end

- **CI for pull requests:** written 2026-12-27, `.github/workflows/check.yml`: one job
  on `ubuntu-24.04` with Python 3.13 that runs `setup` and `check`, on pull requests
  to `master` that are not drafts, on pushes to `master` (the badge in `README.md`)
  and to `docs-overhaul` (to test it during the overhaul: remove that branch from the
  workflow when the overhaul merges), and by hand. Linux only; read-only permissions,
  no secrets; pip downloads and Doxygen cached; the warnings log uploaded when it
  fails. Its steps were run in a fresh clone on Linux (`setup` 29 s, `check` 79 s on 16
  cores). Still to do: read its first run on GitHub (time on a 4-core runner, the
  cache), and see it fail on a deliberately broken link on a throwaway branch. Done
  2027-01-01: the citations check runs as its own job, "Release citations", beside
  "Build and site checks" (workflow "Docs checks"), and a ruleset on `master` requires
  both (maintainer, 2027-01-01): `master` takes pull requests only, and the README's
  release steps merge through one.
- **Freshness check** (maintainer, 2026-12-27): `check` only verifies that what the pin
  contains is triaged, not that the pin is at the tip of pjproject `master`. A second
  workflow, `.github/workflows/sync-behind.yml`, runs `python tools/docs.py sync-behind`
  every Sunday at 06:00 UTC, never on pull requests: the run's summary lists the changes
  to triage; while there are any, one open issue labeled `pjproject-sync` (opened by
  `github-actions[bot]`, no assignee) lists them, and it is closed when the docs are up
  to date; the run fails past 60 changes or 30 days. In the issue, change ids, titles
  and advisory ids are written as code, so that GitHub adds no cross-reference to
  pjproject's pull requests. The command was tested on Linux in three states (0, 5
  and 124 changes). Still to do: its first run on GitHub. A scheduled workflow runs
  only from the default branch, so until the overhaul merges it runs only through its
  temporary `push` trigger on `docs-overhaul` (remove at the merge), where the docs are
  up to date and no issue is opened: opening, updating and closing the issue are
  untested until then. GitHub disables schedules after 60 days without repository
  activity.
- **Before merging:** build the branch on Read the Docs (the maintainer activates
  it as a version). The setup was tested on macOS on 2026-12-29. Windows: the TL;DR flow
  and the sync tools were tested on 2026-12-25 ("Windows setup"), except a real
  `sync-apply`.
- **Windows, minor** (maintainer, 2026-12-31): run the `pjsystest` audio tests
  themselves (they play through the speakers, so someone must be at the machine) and
  check the results file against `pjsystest`; and a TLS 1.3 connection with Schannel
  (for example pjsua calling itself over TLS), which `ssl-tls` describes but was not
  run.

## Ideas, not agreed

- An `llms.txt` and plain-text versions of the pages, for LLMs.
- In the content phase, a one-line description of each page on the section pages.
