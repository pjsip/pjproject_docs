# Docs overhaul and semi-automatic update infrastructure

> Working draft of this pull request's description. Delete before submitting.

**Preview:** https://docs.pjsip.org/en/docs-overhaul/, the `docs-overhaul` version on Read
the Docs, built from this branch.

## Summary

This pull request is an overhaul of https://docs.pjsip.org (#82, which has the plan). It
reworks the whole site: 337 files changed, about 28,800 lines added and 8,200 removed.
pjproject's Doxygen comments, from which the API reference is generated, are fixed in a
separate pjproject pull request, pjsip/pjproject#5683.

Objectives:

- **Better organized:** pages grouped by what the reader is doing, with every moved page
  redirected.
- **More complete:** the PJSUA-LIB and PJSIP APIs had no guide, and much of the API was
  missing from the reference. Important new pages:
  - **Security:** advisories, how to report a vulnerability, how the code is tested, and
    the security features
  - **Porting:** porting PJLIB to a new platform, and adding audio devices, video devices
    and codecs
  - **Getting started by language:** a first program in C, C++, Python, Java and Kotlin,
    C#, and Swift
  - **Zephyr RTOS:** building and running PJSIP on it
- **Content verification:** the content of each page verified and tested on every platform
  it claims to support.
- **Friendlier to search engines and LLMs:** descriptive, unique titles and URLs,
  self-contained pages that give the PJSIP release (and pull request) that introduced
  each feature, and symbols that link to the API reference.
- **Semi-automatic updates:** the docs used to fall behind the code. Now an LLM agent
  keeps them up to date, when the maintainer asks: it goes through the changes merged
  into pjproject since the last update, proposes the doc changes for each, and makes
  them once the maintainer agrees. A weekly job reports the pjproject changes that the
  docs do not cover yet.

**Please review with care:** the "Alternative license" section of the license page
(`overview/license_pjsip`), which the home page links to, is expanded from the standard
reply to license inquiries: what the PJSIP Enhanced License covers (per company,
royalty-free, any number of products, all modules, perpetual), the twelve months of
maintenance and the optional renewal, licensing before distribution, the free support
during evaluation, third-party components, and how to ask for a quote. It gives no
price.


## Reorganization

Restructuring of the docs, with a redirect for every moved or removed page (122
published URLs now redirect):

- *Get Started* is split into two menu groups: **Building PJSIP**, by target platform
  (Android, iOS, Linux/macOS/Unix, Windows, Zephyr RTOS), with one reference page per
  build system (GNU, CMake, Visual Studio); and **Developing with PJSIP**, by language
  (C, C++, Python, Java and Kotlin, C#), each with a first program.
- The guides follow the API layers, PJSUA-LIB first as the flagship API: the PJSUA-LIB
  Guide, the PJSUA2 Guide and the PJSIP Guide. The PJSUA2 Guide covers programming
  only; building the library and the bindings moved to Get Started.
- *Guides* replaces *Specific Guides*, in topic sections: SIP, Network and NAT,
  Security, Audio, Video, Media, Third-party libraries, Performance and footprint,
  Porting, and Programming and internals.
- *Troubleshooting* is a section of its own: logging and diagnostics, then audio, video
  and network problems.
- The API reference has the same pages for each library: an index, features, using
  (with a complete example), API groups and samples. All samples are on one page, with
  pjsua and its CLI manual.
- Descriptive, unique page titles, hyphenated URLs and short menu titles; a
  *Contributing* section with the writing guide.

## New Content

- PJSUA-LIB Guide: concepts, initialization and transports, accounts, calls, media,
  presence and messaging, network and security, logging
- PJSIP Guide: an introduction, and Getting Started with `embedded_ua.c`
- PJSUA2 Guide: new pages for features, object lifetime, thread registration, the
  mapping to PJSUA-LIB, call control, call quality, audio devices, codecs, NAT
  traversal, network changes, TLS and SRTP, and logging
- A first program in C, C++, Python, Java and Kotlin, C#, and Swift, each built and run
- The build system pages (GNU, CMake, Visual Studio) and an index page for each target
- Zephyr RTOS: 13 pages, converted from pjproject's `README_Zephyr.md`
- API reference: features and a usage page with a complete example for each library;
  the API missing from the reference added by the pjproject pull request
- Security page (under Overview): advisories, reporting a vulnerability, how the code
  is tested, and the security features
- Porting guides (under Guides): Porting PJLIB, and Audio, video and codecs
- Troubleshooting pages for audio, video and network problems
- The writing guide's rules for pages and example programs (under Contributing)

## Content Verification

- Each page checked against the pjproject source at the pinned commit: the PJSUA-LIB,
  PJSUA2 and PJSIP Guides, Get Started, the API reference pages, every Guides and
  Troubleshooting page, and the pjsua CLI manual
- The features datasheet completed (15 features it missed), with the RFCs, and the
  release and pull request of each feature
- The content kept consistent between pages: pages that covered the same thing were
  merged, or the shared part moved to one page that the others link to
- The example programs built and run, the snippets compiled, and the output excerpts
  taken from real runs
- Every API reference on the pages resolves (85 did not at the start)
- Header comments found wrong fixed in the pjproject pull request; code problems listed
  in "Found in the code, not fixed"
- The instructions run as the pages give them, on each platform and build system:

| Platform | Build system | TLS | Video and audio | Languages | Other | Not tested (by this PR) |
|---|---|---|---|---|---|---|
| Linux (Ubuntu 24.04, x64) | GNU | OpenSSL 3.0, GnuTLS 3.8, Mbed TLS 3.6 and 4.2 (built from source); calls over TLS with each, also mutual TLS | SDL 2, OpenH264, libvpx, FFmpeg 6.1, V4L2 (built); video calls with H.264, VP8 and H.263+ from the colorbar device; ALSA, Opus, OpenCORE AMR-NB and AMR-WB (0.1.6, built from source) | C, C++, Python (also in a venv), Java, Kotlin | pjsua, `pjsystest`, the samples, `make install`, a program built with pkg-config | a camera, `pjsystest`'s audio tests, registration (no local registrar), Qt `vidgui`, GCC 14; C# (built with CMake only) |
| Linux (Ubuntu 24.04, x64) | CMake | OpenSSL 3.0, GnuTLS 3.8, Mbed TLS 3.6 (built from source); calls over TLS with each | SDL 2, OpenH264, libvpx, FFmpeg 6.1, V4L2; video calls with H.264, VP8 and H.263+ from the colorbar device; ALSA, Opus, AMR-NB | C, C++, Python, Java, Kotlin, C# | pjsua, the samples, `pjsystest`'s device test, `cmake --install`, `find_package`, `add_subdirectory`, pkg-config, shared libraries with epoll | a camera, `pjsystest`'s audio tests, registration (no local registrar), `ctest`, AMR-WB |
| macOS (Intel) | GNU | OpenSSL (Homebrew), Apple's Network framework | SDL 2, OpenH264, libvpx, VideoToolbox, AVFoundation, Metal, FFmpeg (built from source); Core Audio, Opus | C, C++, Python (also in a venv), Java, Kotlin | pjsua, `make install`, a program built with pkg-config; arm64 (built, not run) | C#, `pjsystest`, a video call, Secure Transport, GnuTLS, Mbed TLS, OpenCORE AMR |
| macOS (Intel) | CMake | OpenSSL (Homebrew), Apple's Network framework | SDL 2, OpenH264, libvpx, VideoToolbox, AVFoundation, Metal, FFmpeg (built from source); Core Audio, Opus | Python, Java, C# | pjsua, `cmake --install`, `find_package`, `add_subdirectory`, `-G Xcode` (Debug), kqueue; arm64 and universal (built, arm64 not run) | Kotlin, `pjsystest`, a video call, Secure Transport, GnuTLS, Mbed TLS, OpenCORE AMR |
| macOS (Intel) | XCFramework | Apple's Network framework | VideoToolbox, AVFoundation, Metal; Core Audio, Opus | Swift, Objective-C, PJSUA2 from Swift | tier 1 of `verify-xcframework.sh`, sandboxed applications | adding the framework in Xcode by hand, a video call |
| Windows 10 (x64) | Visual Studio solution | OpenSSL (Release `MD`, Debug `MTd`), Schannel | SDL 2, OpenH264, libyuv, DirectShow, FFmpeg with x264 (built from source); WMME; OpenCORE AMR-NB and AMR-WB (built with MinGW-w64) | C, C++ (a Visual Studio project, as `windows/using` says); C#, Java (the binding projects, `Debug-Dynamic`) | pjsua (also Win32; ARM64 built, not run), the samples, `sample_debug` | libvpx, Qt `vidgui` (does not build) |
| Windows 10 (x64) | CMake, MSVC | OpenSSL, Schannel, Mbed TLS 4.2 (without threading) | SDL 2, OpenH264, DirectShow; WMME, WASAPI | C#, Java | `pjsystest`, ARM64 (built, not run) | Win32, libvpx, FFmpeg |
| Windows 10 (x64) | CMake, MinGW-w64 (UCRT64) | OpenSSL, Mbed TLS 3.6 (MSYS2) | SDL 2, OpenH264, DirectShow, FFmpeg with x264 and libvpx (MSYS2 packages); WMME | Python | pjsua | MINGW64, IOCP, WASAPI, Qt `vidgui` (does not build) |
| Windows 10 (x64) | GNU, MinGW-w64 (UCRT64) | OpenSSL, Mbed TLS 3.6 (MSYS2) | SDL 2, OpenH264, DirectShow (`--enable-video`); WMME; OpenCORE AMR-NB and AMR-WB | Python (also in a venv) | pjsua, `make install`, a program built with pkg-config | MINGW64, the C++ programs with SDL 2 (they do not link) |
| Android (arm64), on Linux | GNU, CMake | OpenSSL 3.4.8 (static, built as `requirements` says) | Oboe 1.9.3, MediaCodec (video and AMR), OpenGL ES, the camera (built) | Java and Kotlin: the PJSUA2 binding, and the Java and Kotlin sample applications built with Gradle 8.11.1 | NDK r28c, API 23, 16 KB page alignment; the AAR (`build-aar.sh`, four ABIs); Gradle driving CMake; the pjsua CLI sample (built after upgrading its Gradle project) | running the applications (no device or emulator), other ABIs except in the AAR, OpenH264, Opus |
| iOS (simulator) | GNU, CMake, XCFramework | OpenSSL (built from source), Apple's Network framework; calls over TLS with both | VideoToolbox, AVFoundation, Metal (built); null audio in the calls | Swift (the Swift page's application, with the XCFramework and a source build) | the three sample applications; device builds (unsigned, not run); `-G Xcode`; all of `verify-xcframework.sh`; release 2.18 with the Swift Package Manager | an iPhone, signing, push notifications and CallKit, a video call, the microphone and camera, OpenH264, CocoaPods |
| Zephyr RTOS | | | | | converted from pjproject's `README_Zephyr.md`, not run | |

  Not tested on any build: Apple Silicon Macs, other Unix systems such as FreeBSD.

## Semi-automatic updates

The docs are maintained with an LLM agent (Claude Code only, for now), which follows
the repository's instructions and proposes each change before making it. The README's
first part, **Maintaining the docs with LLMs**, has the steps:

- **Sync:** `/sync-pjproject`, or "Sync the docs with pjproject up to 2026-12-31". The
  agent triages each change merged into pjproject since the last sync, proposes the doc
  work, then moves the pin and updates the pages.
- **Release:** "Update the docs for the 2.19 release". A sync up to the release tag;
  what the pages call unreleased becomes "since 2.19"; then the docs are tagged for
  Read the Docs.
- **Other changes:** asked for in plain words; the agent checks the page against the
  pjproject source, edits, builds the preview and runs the checks.
- **Weekly report:** a GitHub Actions job lists the pjproject changes not triaged yet
  in one issue, and fails when the docs are too far behind.

The README's second part is the reference for doing each step by hand.

## Tooling

- **Docker is no longer supported.** The `Dockerfile` is removed.
  `python tools/docs.py setup` replaces it: it creates `.venv` inside the repository,
  with the package versions and the Doxygen version (1.9.8) that Read the Docs uses,
  and checks out the pjproject submodule at its pin. It works the same on Linux, macOS
  and Windows, and installs nothing outside the repository.
- **`tools/docs.py`** is the one entry point, in place of `make` and the scripts:
  - `setup`, `build [--full]`, `serve`: set up, build the site with or without the API
    reference, and serve the result locally.
  - `check`: a full build with all warnings on, and every check (warnings, API
    references, published URLs, internal links, converted pages, triage).
  - `move`: move or rename pages, with their references and redirects.
  - `extract`: write a page's code blocks to files, to build and run them.
  - `sync-status`, `sync-list`, `sync-apply`: the steps of a sync with pjproject.
  - `sync-behind`: how far the docs are behind pjproject `master`.
- **CI** (GitHub Actions, new):
  - "Docs checks / Build and site checks" runs `docs.py check` on every pull request
    to `master` that is not a draft, and on pushes to `master`.
  - "Docs checks / Release citations", a job of its own in the same workflow, checks
    that every cited pull request gives its release and every unreleased change cites
    its pull request (`docs.py citations`), so a pull request shows it as a separate
    check.
  - A ruleset on `master` requires both checks: changes reach `master` only through
    pull requests whose checks pass, and direct pushes are refused. The README's
    release steps now merge through a pull request, then tag `master`.
  - "Docs behind pjproject" runs every Sunday; it keeps one issue that lists the pjproject
    changes to triage, and fails past 60 changes or 30 days.
- **For LLM agents:** `CLAUDE.md`, the `sync-pjproject` skill, the writing guide, and
  `OVERHAUL.md` with the plan and status.

Details are in "8. Tooling" below.

## Changes

The main changes:

1. **Get Started is split in two.** Building PJSIP is organized by target platform
   (Android, iOS, Linux/macOS/Unix, Windows, Zephyr), with one reference page per build
   system (GNU, CMake, Visual Studio). Developing with PJSIP is organized by language
   (C, C++, Python, Java/Kotlin, C#), each with a first program. This follows the order
   people work in: build for the target, then write the application in their language.
2. **A new PJSUA-LIB Guide.** PJSUA-LIB is PJSIP's flagship API. Its chapters are
   concepts, initialization and transports, accounts, calls, media, presence and
   messaging, network and security, and logging.
3. **The PJSUA2 Guide is revamped.** It covers programming only; building moved to Get
   Started. There is a new features page, and new concept pages: object lifetime,
   thread registration, and the mapping to PJSUA-LIB. Calls, media, and network and
   security are split into focused pages: call control, call quality, audio devices,
   codecs, NAT traversal, network changes, TLS and SRTP, and logging. Every page is
   checked against the source; the programs were built and run, and the snippets
   compile.
4. **A new PJSIP Guide**, brief for now: an introduction, and a Getting Started page that
   walks through `embedded_ua.c`.
5. **The API reference.** Each library gets an overview, features, usage with a complete
   example, and API groups. The pjproject pull request's Doxygen fixes put the missing
   API into the reference, and bring Doxygen's warnings from 718 to 130; nearly all that
   remain are in PJLIB's test sources.
6. **"Guides" replaces "Specific Guides".** The pages are regrouped into topic sections
   with descriptive URLs. A Porting section is new, and Troubleshooting is now its own
   section. Every page was reviewed against the source, for structure, correctness and
   language.
7. **Checked against the source and against each other.** The PJSUA-LIB, PJSUA2 and
   PJSIP Guides, the Get Started pages, the API reference pages and the features
   datasheet were checked against pjproject at the pinned commit. The datasheet now
   lists the features it missed, such as SHA-256 digest authentication, SIPREC,
   real-time text and the AI media port, and cites the right RFCs. The pages written or
   reviewed give the release that introduced each feature they describe, checked in
   pjproject's history (the first tag that contains the change), and say "as of 2.18"
   for what is still missing. The example programs
   were built and run, and the Linux and Android builds were tested as the pages
   describe them. Where pages covered the same thing differently, they were made
   consistent, or the shared part moved to one page that the others link to. The iOS and
   Windows build pages are still to be run on those systems.
8. **Tooling.** `tools/docs.py` sets up, builds and checks the site the same way on
   Linux, macOS and Windows, with the Doxygen version Read the Docs uses. It moves pages
   with their redirects, and keeps pages converted from pjproject files in sync. A sync
   process, run by an agent skill, triages the changes merged into pjproject before the
   pin moves; `check` fails when the pin contains a change that is not triaged. GitHub
   Actions runs `check` on pull requests, and reports weekly how far the docs are behind
   pjproject. Docker is no longer supported.
9. **A new home page.** A descriptive title, a short introduction, "Why PJSIP" (PJSIP's
   main selling points, each linking to the page that covers it), and one section per
   menu, with an overview and its links. The site's name is now "PJSIP Documentation".


### 1. Get Started

- **Two menu groups.** Building PJSIP: Get Started (`get-started/building`), with Getting
  PJSIP and Target and build platforms under it, the targets (Android, iOS, Linux, macOS
  and Unix, Windows, Zephyr RTOS; page titles "PJSIP on ..."), and Build systems.
  Developing with PJSIP: "Choosing a PJSIP API and Programming Language" (a table by
  language), one page per language, and the development guidelines.
- **Target and build platforms** rewritten, and an index page for each target, which
  states its build platforms.
- **Build systems:** one reference page each for the GNU build, CMake and Visual Studio.
  The CMake pages move to `get-started/build-systems/cmake/` (redirected); the full
  options list stays.
- **Linux, macOS and Unix:** `posix/build_gnu` and `posix/build_cmake` merge into one
  build page (`posix/build_instructions`, redirected to its sections), with what is
  specific to these systems and the commands of each build system, linking to the
  references. The 2.13 `--help` copy, `make dep`, the `pkgconfig.py` output and the
  outdated host lists go.
- **Android and iOS** keep their GNU and CMake pages, retitled ("Building PJSIP for
  Android with the GNU Build (configure-android)", "Building PJSIP for iOS with CMake").
  What both builds share moves to the target's build overview page.
  - Android, tested with NDK r28c, OpenSSL 3.4.1 and Oboe 1.9.3: OpenSSL is built for
    API 23, the level both builds use (the page said 29); `--with-ssl` (the page had
    `-with-ssl`); no `make dep`; OpenSSL, built static, needs no copying (the old `cp`
    of its `.so` files failed); 16 KB pages need nothing with NDK r28, and flags only
    with r27.
  - iOS: the home-made XCFramework (`lipo`, armv7), Bitcode (deprecated in Xcode 14),
    the libyuv notes for 2.5.1 and 2.5.5 and `make dep` go. The rest is unchanged until
    it can be run on a Mac.
- **Zephyr RTOS:** a new target section, 13 pages converted from pjproject's
  `README_Zephyr.md` (pjsip/pjproject#5406). `sync/upstream-docs.toml` maps each README
  section to its page and records the pjproject commit the pages reflect;
  `tools/docs.py sync-status` lists the sections changed upstream since, and `check`
  fails on an unmapped one.
- **Language pages** (`get-started/c`, `cpp`, `python`, `java-kotlin`, `csharp`): each
  has a first program, a call to itself, built and run. The Python, Java and C# pages
  include how to build their binding (the binding pages merged into them). The Swift
  and Objective-C page has a first program, and a small iOS application.
- **Moved in:** iOS push notifications, and MinGW-w64 under Windows. The empty
  `guidelines-other` page is removed, and coding style moves to a new Contributing
  section.
- **Writing guide:** the rules for writing pages (audience, titles and URLs, writing,
  example programs) are in the writing guide, one place for people and AI agents;
  `CLAUDE.md` points to it.

### 2. PJSUA-LIB Guide

A new guide, placed first after Get Started: PJSUA-LIB is the flagship API, and the one
the other APIs build on.

- **Pages:** introduction, features (linking into the guide), concepts (overview, and
  programming guidelines: callbacks, error handling, threads, memory pools, strings and
  the lifetime of IDs), initialization and
  transports (the life cycle, labelled for other pages to link to), accounts, calls
  (making and receiving calls, call control, call quality), media (audio media, audio
  devices, codecs, video), presence and messaging, network and security (NAT traversal,
  network changes, TLS and SRTP), and logging.
- **Programs:** the first program, in `get-started/c`, is a complete C program, built
  and run. The other pages use snippets, which say where in the life cycle they go; each
  snippet compiles without warnings.
- **"Which API to use"** is rewritten, with PJSUA-LIB as the main API.
- `api/pjsua-lib/` is the API reference only: its concepts page moves into the guide,
  and its usage page splits into Getting Started and the programming guidelines.

### 3. PJSUA2 Guide

- **About programming only:** building the library and the bindings moves to Get
  Started. The old Building, General concept, Hello world and Samples pages go (their
  content moves into the new pages, or to the samples page).
- **New pages:** features; concepts (classes overview, and programming guidelines:
  threading, garbage collection, error handling, object lifetime, thread registration,
  and the mapping to PJSUA-LIB); calls (call control, call quality), media (audio
  devices, codecs), network and security (NAT traversal, network changes, TLS and SRTP),
  and logging.
- **Rewritten:** the introduction, endpoint, accounts, calls, audio and video media, and
  presence pages, checked against the source. C++11 is stated as a requirement.
- **Programs:** the same first program in C++, Python, Java and Kotlin, and C#, each
  built and run three times. Every variable a snippet uses is declared in it or
  explained before it.
- **Symbols:** every PJSUA2 symbol, typedefs included, links to the reference with its
  namespace (`pj::MediaPort`); `conf.py` declares the typedefs in `pj`, which Breathe and
  Doxygen dropped.

### 4. PJSIP Guide

- **New**, after the PJSUA2 Guide, for embedded targets such as Zephyr and advanced use.
- **Introduction**, and **Getting Started**, which walks through `embedded_ua.c` with
  snippets; the sample, which pjproject builds, is the complete program. Built and run on
  Linux.
- Points to the API reference and to the internals pages in Guides (threads and
  shutdown, group lock, the PJSIP developer's guide).

### 5. API reference

On the site, for each library from PJLIB to PJSUA2:

- **The same layout:** a short index page, then key concepts and features, using the
  library (a complete example), API groups (every group linked) and
  samples. `ref` and `pjmedia` pages are redirected to API groups.
- **The examples:** PJLIB (initialization, a memory pool and logging), PJLIB-UTIL (JSON), PJNATH (STUN
  encode and decode), PJMEDIA (a tone generator and G.711), PJSIP (an OPTIONS request to
  itself through the transaction layer), PJSUA-LIB (a call to itself with the null
  sound device). PJSUA2's reference has no usage page: the PJSUA2 Guide covers it.
- **What pjproject's Doxygen pages said** (`doxygen.h` and the like), where still
  accurate, moves to these pages.
- **Checked against the source:** the PJMEDIA codec, audio device and video device
  pages (what is built by default, the macros, `configure` and CMake options, and the
  backends that were missing: null devices, desktop WASAPI, VideoToolbox).
- **pjsua:** its page, an orphan placeholder, is now "pjsua, the PJSUA-LIB Reference
  Application", in the All Samples menu, with the CLI manual under it (moved from
  "Specific Guides" to `samples/pjsua-cli-manual`, redirected).
- **Samples:** every PJMEDIA sample, the TURN client and server, `embedded_ua.c`, the
  third-party media sample, the Rust binding and `ipjsystest` added.

In pjproject (pjsip/pjproject#TBD, on its `docs-overhaul` branch, which this branch's
submodule pins):

- **API that was missing from the reference:** API inside `#if` blocks that Doxygen saw
  as false, now shown with `|| defined(DOXYGEN)` (the atomic queue, the logging API,
  RTCP XR, stream keep-alive, the SRTP error codes, and others); API in no group, or
  below the end of its group; the CLI front ends; the members that the stream info
  structures declare through a macro.
- **Undocumented public API documented:** among others, about 130 PJMEDIA items, the
  dialog-info and PIDF APIs, and getopt.
- **Errors fixed:** wrong parameter names, unclosed groups, broken links, wrong text
  (the endpoint answers requests no module handles: it drops them), and deprecated
  PJSUA2 API documented as available.
- **Doxygen pages removed:** each library's main and samples pages, which the site never
  shows, with the images only they used.
- **Spelling:** 396 fixes, in comments only.
- **Doxygen warnings:** 718 before, 130 after (PJLIB's test sources); every other
  library has none.

### 6. Guides and Troubleshooting

- **Security in Overview:** a new page, `overview/security` ("PJSIP Security:
  Advisories, Reporting a Vulnerability and Security Features"): PJSIP takes security
  seriously; its published security advisories and how to follow them; how to report a
  vulnerability (`SECURITY.md`); how the code is tested (OSS-Fuzz with 30 fuzz targets,
  CodeQL, Coverity Scan, sanitizers); and the security features. The Overview
  introduction, the security datasheet and the Security guides link to it.
- **Guides** replaces "Specific Guides", which is removed: SIP, Network and NAT, Security, Audio,
  Video, Media, Third-party libraries, Performance and footprint, and Programming and
  internals, each with a section page and short menu titles. 56 pages moved, with
  descriptive, hyphenated file names (`guides/sip/dns-srv-failover`), all redirected;
  3 stubs removed (`sip_tcp_tls`, `webrtc`, `rtcp_fb`).
- **Porting**, a new section, written from the Zephyr port: Porting PJLIB (the platform
  layer, build systems, sizing, testing) and Porting beyond PJLIB (the sound device,
  video, codecs).
- **The NAT introduction** cites the current STUN, TURN and ICE RFCs.
- **Corrected** where they named API that does not exist or was removed: the conference
  bridge (connection levels), server affinity (the default proxy flags), UPnP,
  footprint and performance optimization (macros removed since 2.10 and 2.13), and the
  third-party licenses (the resampler setting).
- **Troubleshooting**, a section of its own: logging and diagnostics first, then audio
  and video problems (symptoms, then checks) and network problems (ICE negotiation
  failure, blocked networks). 38 pages moved, with descriptive titles.
- **Reviewed one by one** against the source: the SIP and network pages (NAT, ICE,
  trickle ICE, manual ICE candidates, TURN over TCP and TLS, IP address change, IPv6
  and NAT64, QoS, UPnP), security pages (asynchronous and digest authentication,
  Mbed TLS, SRTP, SSL/TLS), audio pages (the conference bridge now describes the
  default parallel backend of 2.18) and video pages (the renderer defaults, the
  keyframe requests PJSIP actually sends and handles, the video bridge's wiring
  and limits), and the media, internals and third-party pages (the transport ops an
  adapter needs since 2.18, the limits of real-time text, the AI port's events), and the
  performance pages (what changed since their measurements, and settings whose defaults
  or effect changed), the porting pages (corrections to what PJLIB needs from a
  platform, the passthrough codecs, the media clock), the Troubleshooting pages (pjsua's
  output from real runs, what `peer=` shows, PJSUA-LIB keeping a call when ICE fails,
  which log lines reach a custom writer) and the pjsua CLI manual (checked against
  pjsua's CLI for the first time).
  Their wording is kept
  where it is correct and clear. The DNS SRV failover page now covers the failover on
  timeouts and 503 of 2.18; the DTMF, server affinity, dialog event, redirection and
  message size pages had wrong defaults, options or API names, and some snippets did
  not compile.
- **Done:** every Guides and Troubleshooting page, and the pjsua CLI manual, reviewed one
  by one.

### 7. Checks

- **Every API reference resolves.** At the start, 85 references on the pages did not
  resolve; now none do, and `check` fails on any new one.
- **The features datasheet** lists 15 features it missed (SHA-256 and SHA-512/256
  digest, asynchronous authentication, server affinity, IP address change, SIP INFO
  DTMF, SIPREC, dialog event, TURN over IPv6, SRTP keying, RTCP feedback, RTP telephone
  events, real-time text, the AI media port, the AVI player and writer), and RTP and
  RTCP cite RFC 3550, not 3350. A page that covers a feature the datasheet does not
  list adds it, with its release and pull request.
- **Programs and snippets:** every complete program was extracted from its page, built
  against pjproject at the pin and run three times; the page shows exactly the code that
  ran, and output from a real run. Every snippet compiles without warnings.
  `tools/docs.py extract` and `tools/examples.mk` do the extracting and building.
- **Builds:** the Linux build pages, with make and CMake, and both Android builds were
  run as the pages describe them.
- **Consistency:** pages that covered the same thing were merged, or the shared part
  moved to one page: the Unix build pages, the binding pages into the language pages,
  and what the Android and iOS builds share.
- **Retired links:** links to the retired trac wiki point to their Internet Archive
  copies, marked obsolete.
- **Still to do:** running the iOS pages on a Mac and the Windows pages on Windows, the
  Guides review, and the iOS app section of the Swift and Objective-C page.

### 8. Tooling

- **Toolchain:** Read the Docs on Ubuntu 24.04 and Python 3.13, with exact pins in
  `requirements.txt` (Sphinx 9.1.1, Breathe 5.1.0, ...). This also fixes the `latest`
  build on Read the Docs.
- **API generation (`conf.py`):** uses the pinned submodule commit (`pjproject_tag` is
  removed: to release, pin the submodule to the pjproject tag, then tag this repository);
  no `./configure`, and no unused Doxygen HTML or LaTeX output; runs without a shell, so
  it works on Windows; local full builds with `-D pj_full_build=1`; generates into a
  temporary directory and rewrites only the files that changed, so builds stay
  incremental; declares the PJSUA2 typedefs in namespace `pj`.
- **`tools/docs.py`**, one command on any OS: `setup` (a `.venv` with the pinned
  packages and Doxygen 1.9.8 from Doxygen's official builds, nothing installed outside
  the repository), `build`, `serve`, `check` (a nitpicky full build: no new warnings, no
  broken API reference, every URL published on `master` still resolves, no broken
  internal link, converted pages mapped), `move` (moves pages, rewrites references, adds
  redirects for published pages), `sync-status`, `sync-list`, `sync-apply`,
  `sync-behind` and `extract`.
- **Sync with pjproject:** `sync/pjproject.toml` records the `master` commit up to which
  every change (pull request, or security fix merged from a fork) is triaged, and the
  doc work still open; `sync/pjproject-done.md` has one row per finished change, with
  its verdict. `sync-list --until DATE` lists the next changes, sorted into those to
  look at (public headers, build files, applications, enhancements, API breaks, with the
  pages that mention the names they change), those to judge by title, and tests or CI
  only, with the published security advisory of each security fix. `sync-apply` moves
  the pin and adds a row per change to triage. `check` fails when a triaged change is
  not recorded or has no verdict, or when the pin contains a change after `triaged`.
  The `sync-pjproject` skill (`.claude/skills/`) runs the procedure, with a release
  mode that goes on to tag the docs; the writing guide fixes the phrase for unreleased
  features ("in pjproject ``master`` after X.Y") so that a release finds them all.
- **CI:** `.github/workflows/check.yml` runs `docs.py check` on pull requests to
  `master` that are not drafts and on pushes to `master`, and keeps the warnings log of
  a failed run. `.github/workflows/sync-behind.yml` runs `docs.py sync-behind` every
  Sunday at 06:00 UTC: the run's summary lists the pjproject changes not triaged yet;
  one issue, labeled `pjproject-sync`, lists them while there are any and is closed
  when the docs are up to date; the run fails past 60 changes or 30 days.
- **Redirects:** `sphinx-reredirects`, with old URLs in `docs/source/redirects.txt`. The
  build fails on a redirect from a page that still exists or to one that does not. A
  change to `redirects.txt` no longer forces a full re-read of every page.
- **README** rewritten without Docker, in two parts: maintaining the docs with LLMs
  (set up, sync, release, other changes, CI), and the reference for doing it by hand
  (setup on Linux, macOS and Windows, checking changes, the submodule pin, syncing,
  moving pages, testing the example programs, and releasing).
- **For AI agents:** `CLAUDE.md` (layout, tools, the rules for writing, example programs,
  editing pjproject and Git, and the site's audiences), `AGENTS.md` pointing to it, and
  `OVERHAUL.md` with the plan and status of this work.
- **Removed:** `Dockerfile`, `trac2down.py`, the SEO keyword tool (`count-keywords.sh`,
  `android/KEYWORDS`), `recommonmark`, and leftovers in `docs/source`. Google Analytics
  through `sphinxcontrib-googleanalytics`, on Read the Docs only. Page titles end in
  "PJSIP documentation" instead of "PJSIP Project 2.18-dev documentation".

## Found in the code, not fixed

Found while writing and checking the pages. They are code, not documentation, so they
are reported here rather than fixed; the pages describe the actual behaviour.

- `pjsip_dlg_info_local_construct()` and `pjsip_dlg_info_remote_construct()`
  dereference a NULL name in `xml_init_node()`, so creating a dialog-info document
  crashes.
- `pjsip_auth_srv_verify()` documents `status_code` as filled "when not null", but
  always writes to it, so a NULL pointer crashes (found in the first sync step).
- The ipjsua Xcode project sets `VALID_ARCHS = arm64`, so Xcode on an Intel Mac offers no
  simulator for it; the two Swift sample projects do not set it. `ios/using` gives the
  workaround.
- `configure` checks for `enum AVPixelFormat` without FFmpeg's include directory
  (`AC_CHECK_TYPES` in `aconfigure.ac` does not add `$ac_ffmpeg_cflags`), so an FFmpeg
  outside the compiler's default directories, given with `--with-ffmpeg=DIR` or found by
  pkg-config, is built as an old one (`PJMEDIA_USE_OLD_FFMPEG`) and the build fails (the
  symptom of #4046 and #4595). The FFmpeg page gives the workaround, `CPPFLAGS`.
- `pjsua_conf_adjust_conn_level()` is missing: `pjmedia_conf_adjust_conn_level()` sets
  the level of one connection in the conference bridge, but neither PJSUA-LIB nor PJSUA2
  wraps it, as they wrap the per-port levels.
- `PJSUA2_MAX_SDP_BUF_LEN` is 1024: for a longer SDP, `onCallSdpCreated()` gets an empty
  `wholeSdp`.
- `PresNotifyParam` has no constructor, so its `state` and `withBody` members start
  uninitialized.
- Each account allocates RTP ports from 4000 by itself, so two accounts in one program
  collide unless the second sets its own port.
- When both ends send a re-INVITE at once (after an IP change, for example), both get
  491 and neither retries.
- `TlsInfo::protocol` (and `pj_ssl_sock_info::proto`) holds the enabled protocols, not
  the one negotiated, as their comments say.
- `on_call_tx_offer` (`Call::onCallTxOffer()`) is called only for a re-INVITE without
  SDP, not for an initial INVITE without SDP.
- `OnDtmfDigitParam::duration` is always `PJSUA_UNKNOWN_DTMF_DURATION`, since the
  callback is called at the start of the digit.
- `pjmedia_snd_port_set_ec()` (so `pjsua_set_ec()` and `setEcOptions()`) with a device's
  own echo canceller and a nonzero tail turns the canceller on, then returns
  `PJMEDIA_EAUD_INVCAP` if the device cannot set the tail length, as Core Audio cannot.
- `pjsip-apps/src/swig/csharp/Makefile` puts the archive before the flags
  (`$(AR) $(LIBPJSUA2) $(AR_FLAGS)`). That suits iOS, but GNU `ar` on desktop Linux
  fails; the C# page sends desktop builds to CMake.
- pjproject still links to the retired trac wiki, in `tests/automated/README.txt` and in
  the `url` of `pjsip-apps/src/python/setup.py` and `setup-vc.py`.
- pjproject's pull request template asks contributors to read a CONTRIBUTING document
  that does not exist.
- pjsua's `--help` says `--server-affinity` is "TCP/TLS only in this version"; UDP is
  supported since #4977.
- `pj_ice_strans` adds the manual ICE host candidates once per local interface address:
  `manual_host_added` is declared inside the loop over the addresses, so on a host with
  several addresses each manual candidate is offered several times.
- `AccountVideoConfig`'s constructor sets `rateControlMethod` to `SIMPLE_BLOCKING`, and
  its comment calls that the default, but PJSUA-LIB's default is `SEND_THREAD` since
  2.16 (#4332), which an `AccountConfig` gets.
- `PJMEDIA_EVENT_ORIENT_CHANGED` is defined but nothing publishes it.
- Since #5135 (2.18), the audio and text streams attach with a group lock, so a media
  transport that implements only `attach`, which `transport.h` keeps for backward
  compatibility, fails with `PJ_ENOTSUP`.
- The timestamp of received real-time text (`pjsua_txt_stream_data::ts`,
  `OnCallRxTextParam::ts`) is always 0.
- The configured real-time text redundancy level is not limited to
  `PJMEDIA_TXT_STREAM_MAX_RED_LEVELS`, as the comments of `txt_red_level` and
  `redundancyLevel` say; it goes into the SDP offer as is.
- `wmme_dev.c` writes both of its G.711 formats into `ext_fmt[0]`, so PCMA overwrites PCMU
  and `ext_fmt[1]` is left unset, though `ext_fmt_cnt` is 2.
- Comments that differ from the code, found while checking the porting pages:
  `os_zephyr.h` says IPv6 follows `CONFIG_NET_IPV6`, but `PJ_HAS_IPV6` is fixed at 0, and
  says `zephyr/Kconfig` selects `CONFIG_THREAD_LOCAL_STORAGE`, which it does only with
  threads and when the architecture and toolchain support it; `pj_thread_create()` says a
  stack size of 0 picks the OS default on every platform, but with
  `PJ_THREAD_ALLOCATE_STACK` it becomes `PJ_THREAD_DEFAULT_STACK_SIZE`; and
  `PJ_IOQUEUE_HAS_SAFE_UNREG` says it may be disabled without threads, while the Zephyr
  preset says it must stay on.
- `PJMEDIA_STREAM_TRACE_JB` is defined without `#ifndef` in `stream_common.h`, so
  `config_site.h` cannot turn the jitter buffer trace on.
- Comments and help texts that differ from the code, found while checking the
  Troubleshooting pages: `PJ_LOG`'s level 0 ("fatal error") cannot be used, and
  `PJ_LOG_MAX_LEVEL` says the least important level is 5, though 6 exists;
  `log_file_flags`/`fileFlags` say the default is `PJ_O_WRONLY`, but `PJ_O_CLOEXEC` is
  added; `pjsua_init()` does not say `ua_cfg` may be NULL, which it accepts;
  `PJMEDIA_SOUND_BUFFER_COUNT` names `dsound.c`, which no longer exists, and not its
  current users; `PJMEDIA_EVENT_KEYFRAME_FOUND` is published only by the FFmpeg codecs,
  and `PJMEDIA_EVENT_VID_DEV_ERROR` only for a failed format change; pjsua's help says
  `--log-file` defaults to stderr (the console log goes to stdout) and that `--rec-file`
  takes `.mp3` (not supported).
- pjsua's `call transfer_replaces` (`X`) takes its call choices from code compiled only
  with video, so it may fail in a build without video (not run).
- `PJSIP_MAX_TSX_COUNT` and `PJSIP_MAX_DIALOG_COUNT` are described as maximum counts,
  but they only size the hash tables (and the initial timer heap); no limit is enforced.
- `pj_grp_lock_replace()` moves only the destroy handlers, though its comment says it
  moves the contents of the old lock; `pj_grp_lock_chain_lock()` places a lock at
  position 0 before the group's own lock, though its comment says only negative
  positions are.
- `converter.h` says a higher priority number means a higher priority, but the converter
  manager tries the lowest number first, so libyuv (`NORMAL`) is tried before libswscale
  (`NORMAL+1`).
- The GNU build on MinGW-w64 with `--enable-video` and SDL 2 takes `-Dmain=SDL_main` and
  `-lSDL2main` from `sdl2-config`, so the C++ PJSUA2 programs (`pjsua2-test`, the PJSUA2
  samples) fail to link with *undefined reference to 'SDL_main'*: a C++ `main` renamed
  so gets a mangled name. `make` stops before building `pjsua`. CMake is not affected.
- The Visual Studio project `swig_csharp_pjsua2` does not build as shipped: no solution
  configuration builds it, it targets the v140 toolset and the Windows 8.1 SDK, the SWIG
  wrapper needs `/bigobj`, and `Release` ignores `msvcrt.lib` while compiling with `/MD`,
  so it does not link. The sample `SimplePjsua2CS` expects the generated classes in its
  own directory, and its list of them is out of date.
- The Java binding does not build with CMake and Visual Studio for x64: its wrapper needs
  `/bigobj` (`C1128`), which `pjsip-apps/src/swig/CMakeLists.txt` does not add. The
  Visual Studio project `swig_java_pjsua2` is in no solution configuration's build, and
  its `Release-Dynamic` does not link, for the same `msvcrt.lib` reason as the C# one.
- `make uninstall` in `pjsip-apps/src/swig/python` fails after `make install`: its
  `rm -f .../pjsua2*` also matches the `pjsua2-*.egg-info` directory, so `rm` fails and
  `make` stops before removing `_pjsua2*`.
- `PJ_QOS_IMPLEMENTATION` set to `PJ_QOS_DUMMY` links only with the Visual Studio
  solution: CMake and the GNU build do not compile `sock_qos_dummy.c`, so the QoS
  functions are undefined.
- The FFmpeg capture device (`ffmpeg_dev.c`) assigns an `AVCodecParameters *` to an
  `AVCodecContext *` and reads `pix_fmt` through it; GCC 14 and later stop on it (GCC 13
  warns), and CMake builds the device whenever it finds FFmpeg's `avdevice`. On Linux it
  then probes `/dev/video0` with every FFmpeg input format at each start, and FFmpeg
  prints errors about it outside PJSIP's log ("Could not open framebuffer device", "No
  such filter"), in pjsua, `pjsystest` and every program; the GNU build leaves the
  device off. `ffmpeg_vid_codecs.c` uses the deprecated `av_init_packet()`.
- `configure` takes `--with-gnutls` or `--with-ssl` without a directory as the prefix
  `yes`, adding `-Iyes/include` and `-Lyes/lib` to the build (harmless). It also accepts
  Mbed TLS 2.28 ("MbedTLS library found") without checking the version, and the build
  then fails in `ssl_sock_mbedtls.c`; CMake rejects it.
- The null video device (`null_dev.c`) advertises `PJMEDIA_VID_DEV_CAP_FORMAT` but rejects
  every capability with `PJMEDIA_EVID_INVCAP`, so a call with the null renderer logs a
  failed format change for every decoded frame of another size; video still flows.
- pjsua calls a URI given on its command line with its default account, the local
  account of UDP or TCP when they are enabled, so `--use-tls` alone fails with
  `PJSIP_ETPNOTSUITABLE` (the TLS page adds `--no-udp --no-tcp`). `opencore_amr.c:794`:
  `cmr` may be used uninitialized (GCC 13).
- Android samples:
  - the pjsua CLI project (`pjsip-apps/src/pjsua/android`): its `jni/Makefile` copies
    `PjCamera*.java` but not `PjAudioDevInfo.java`, which the Oboe backend looks up at run
    time. Its Gradle 5.4.1 project, which does not run on JDK 21, and its `gradlew`
    without the execute bit were fixed by pjproject #5459 (Gradle 8.11.1, AGP 8.9.0), which
    also builds the sample with CMake (both built here with JDK 21);
  - the PJSUA2 sample (`pjsip-apps/src/swig/java/android`) sets no `ndkVersion` and no
    Gradle heap, so AGP looks for NDK 27.0.12077973, packages the libraries unstripped,
    and the Gradle-driven CMake build runs out of memory in `packageDemoDebug` (it passes
    with `-Dorg.gradle.jvmargs=-Xmx4g`). It still uses `jcenter()` and Kotlin 1.6.21,
    which Gradle 9 drops.
- `vidgui.pro` does not build on Windows: it links the old library name
  `libpjproject-i386-Win32-vc8-*.lib`, gives no SDL include path, and with MinGW-w64,
  qmake's `UNICODE` reaches PJLIB's `#error "Implement Unicode string functions"`.
- `os_zephyr.h` does not set `PJ_HAS_POLL_H`, added with pjproject #5647, so on Zephyr
  the STUN mapped address query (`stun_simple_client.c`) keeps using `select()`.

## To do

- [ ] The pjproject pull request with the Doxygen fixes, pjsip/pjproject#5683 (opened
      2027-01-01), merged before this one; a sync step then moves the pin to
      pjproject's `master`.
- [x] Review the Guides pages one by one against the source.
- [x] On a Mac: the iOS to-do list in `OVERHAUL.md`, and the iOS app section of the Swift
      and Objective-C page.
- [x] On Windows: the Visual Studio build page.
- [x] On a Mac: the macOS and iOS rows of the test table in "Content Verification".
- [x] On Linux (and Android): fill in their rows of the test table in "Content
      Verification".
- [x] The sync process: triage of pjproject's merged pull requests and releases, its
      state in `sync/`, and an agent skill that runs it.
- [x] The first sync steps, from 2026-12-01, as the test of the sync process (three
      steps, up to 2026-12-23).
- [ ] Build the branch on Read the Docs; test the setup on Windows and macOS again,
      including the README's first part (maintainer). The sync tools on Windows:
      `sync-list`, `sync-behind` and `sync-status` work (2026-12-31); `sync-apply` not
      run.
- [x] CI: `check` on pull requests, and the weekly report of pjproject changes to
      triage.
- [x] CI: both checks required on `master`, by a ruleset (2027-01-01); `master` takes
      pull requests only.
- [ ] CI: see `check` fail on a broken link, and the weekly job open, update and close
      its issue (it runs on schedule only once this is on `master`).
- [x] Say that PJSIP is a security-conscious project: it publishes security advisories
      and supports security features.

## Testing

On Linux, Doxygen 1.9.8:

- **Speed:** full build in 120 s with `-j 4` on Python 3.13 (172 s on 3.12), versus
  over 810 s on Read the Docs' old toolchain.
- **Same output:** before the content changes, 507 of 509 pages were identical to the
  old build of the same pjproject commit. The other 2 differed only in which of two
  duplicate declarations gets the anchor, which varies with parallel builds.
- **`./configure` is not needed:** with and without it, the Doxygen group XML that
  Breathe renders is identical.
- **Reorganization:** every page of the old site still resolves (as a page or a
  redirect), and all internal links in the built HTML resolve.
- **`check` passes:** no new warnings in authored pages, and no unresolved API
  reference.
- **Zephyr conversion:** every sentence of `README_Zephyr.md` appears on its mapped
  page, except the "section N" references, which became links.
- **Example programs:** built against pjproject at the pin and run three times each
  (see 7).
- **Tools:** `setup`, `build`, `check` and a trial `move` in a fresh copy of the
  repository.
- **Windows 10** (Python 3.13, Doxygen 1.9.8 from `setup`): the README steps from a
  fresh clone; `setup`, `build --full` and `check` pass. Sphinx runs parallel jobs
  only on POSIX, so builds are serial: prose build 171 s, full build 573 s, `check`
  about 10 minutes. With Doxygen 1.18, 44 more API references are unresolved, hence
  the pinned Doxygen in `.venv`.
- **Ubuntu 26.04** (Python 3.14), from a fresh clone: `setup` and `check` pass, in 3.5
  minutes on 16 cores.
- **CI:** the first runs on GitHub pass: `check` in 2 minutes 51 seconds, and
  `sync-behind` in 40 seconds (no change to triage, so no issue opened).
- **Other checks:** Read the Docs' exact command passes; a missing Doxygen gives a clear
  error.
