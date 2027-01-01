===================================================
PJSIP: Open Source SIP, Media and NAT Traversal SDK
===================================================

PJSIP is a free and open source multimedia communication library written in C. It
implements SIP, SDP, RTP, STUN, TURN and ICE, and combines SIP signaling with a media
framework and NAT traversal in a high-level API. It runs on desktops, embedded systems
and mobile devices. PJSIP is dual-licensed, under the GPL or a proprietary license
(see :doc:`/overview/license`). Its source is at https://github.com/pjsip/pjproject, and its
releases at https://github.com/pjsip/pjproject/releases.


Why PJSIP
=========

.. rst-class:: why-pjsip

- :doc:`SIP, media and NAT traversal, integrated in one SDK </overview/intro>`
- :ref:`Closed-source licensing is available, with commercial support directly from PJSIP's
  developers <alt_license>`
- **One API on every platform, in your language, with your build system:**
  :doc:`Android </get-started/android/index>`, :doc:`iOS </get-started/ios/index>`,
  :doc:`Linux, macOS and Unix </get-started/posix/index>`,
  :doc:`Windows </get-started/windows/index>` and :doc:`Zephyr RTOS </get-started/zephyr/index>`;
  :doc:`C </get-started/c>`, :doc:`C++ </get-started/cpp>`, :doc:`Python </get-started/python>`,
  :doc:`Java </get-started/java-kotlin>`, :doc:`Kotlin </get-started/java-kotlin>`,
  :doc:`C# </get-started/csharp>`, :doc:`Swift </get-started/swift-objc>` and
  :doc:`Objective-C </get-started/swift-objc>`;
  :doc:`GNU make </get-started/build-systems/gnu>`,
  :doc:`CMake </get-started/build-systems/cmake/index>` and
  :doc:`Visual Studio </get-started/build-systems/visual-studio>`. See
  :doc:`/get-started/guidelines-api`.
- **Small, portable and modular, for embedded devices, no FPU required:** 456/299 KB of
  ROM/RAM for the whole image (RTOS included), a registered UA in a SIP call over TLS and
  SRTP. See
  :doc:`/get-started/zephyr/memory-footprint` and
  :doc:`/guides/performance/footprint-optimization`.

  .. The figures above are the "SIP over TLS, single thread" row (Flash, and RAM for
     one call) of get-started/zephyr/memory-footprint.rst. Update them when that page
     changes (see the sync-pjproject skill).

- :doc:`High performance </get-started/zephyr/cpu-usage>`
- **Audio, video and real-time text streams, with a wide choice of codecs.** See
  :doc:`/overview/features_media`, :doc:`/overview/features_codec`,
  :doc:`/overview/features_video` and :doc:`/guides/media/real-time-text`.
- **Calls that connect through NAT and network changes.** See
  :doc:`/overview/features_nat` and :doc:`/guides/network/index`.
- :doc:`Secure, with security advisories for every fixed vulnerability </overview/security>`
- **Ready for mobile apps.** See :doc:`/get-started/android/index`,
  :doc:`/get-started/ios/index` and :doc:`/get-started/ios/push-notifications`.
- **Extensive documentation, kept up to date with the source.** You are reading it.
- **Interoperable and mature, developed since 2005 and tested at SIPit since 2007.** See
  :doc:`/overview/intro` and :doc:`/overview/features_sip`.
- :doc:`Open source, under the GPL </overview/license>`


About PJSIP
===========

PJSIP is a set of libraries: PJSIP for SIP signaling, PJMEDIA for media, PJNATH for NAT
traversal, and PJLIB and PJLIB-UTIL beneath them, with two high-level APIs on top,
PJSUA-LIB in C and PJSUA2 in C++. These pages describe the project as a whole.

- :doc:`/overview/intro`: what PJSIP is, and how its libraries fit together.
- :doc:`/overview/features`: the datasheet, with the platforms, SIP features, NAT
  traversal, media, video and security features PJSIP supports.
- :doc:`/overview/license`: the GPL and proprietary licenses, and the licenses of the
  third-party libraries PJSIP can use.


Security
========

PJSIP is used in applications that face untrusted networks. The project publishes a
security advisory for every vulnerability it fixes, tests its code continuously, and
provides TLS, SRTP and authentication.

- :doc:`/overview/security`: the security advisories, how to report a vulnerability, how
  the code is tested, and the security features.
- The security guides: :doc:`SSL/TLS </guides/security/ssl-tls>`,
  :doc:`/guides/security/mbed-tls`, :doc:`SRTP </guides/security/srtp>` and
  :doc:`digest authentication </guides/security/digest-authentication>`.


Building PJSIP
==============

PJSIP is built from source for the platform it will run on. It has three build systems,
the GNU build (``./configure`` and ``make``), CMake and the Visual Studio solution, and each
platform section below gives the steps for the build systems that apply to it.

- :doc:`/get-started/building`: the steps from the source to PJSIP built for your
  platform. Start here.
- :doc:`Android </get-started/android/index>`: PJSIP and the PJSUA2 Java binding, with Java,
  Kotlin and command-line sample apps.
- :doc:`iOS </get-started/ios/index>`: PJSIP for iPhone, iPad and the simulator, the prebuilt
  ``PJSIP.xcframework``, and push notifications.
- :doc:`Linux, macOS and Unix </get-started/posix/index>`: PJSIP for the system itself, and
  for embedded Linux by cross-compiling.
- :doc:`Windows </get-started/windows/index>`: PJSIP for Win32, x64 and ARM64 desktop
  applications.
- :doc:`Zephyr RTOS </get-started/zephyr/index>`: from a clean machine to a SIP call on
  Zephyr, emulated and on a board.
- :doc:`/get-started/build-systems/index`: the reference for each build system, and which
  one builds which platform.


Developing with PJSIP
=====================

An application uses one of three levels of API: PJSUA2, object-oriented, in C++ and
through bindings in Python, Java, Kotlin and C#; PJSUA-LIB, in C, the main API of PJSIP;
or the PJSIP, PJMEDIA and PJNATH libraries directly. Most applications are SIP user
agents and use PJSUA2 or PJSUA-LIB.

- :doc:`/get-started/guidelines-api`: which API each language uses, and how the APIs
  compare.
- A first program in each language: :doc:`C </get-started/c>`, :doc:`C++ </get-started/cpp>`,
  :doc:`Python </get-started/python>`, :doc:`Java and Kotlin </get-started/java-kotlin>`,
  :doc:`C# </get-started/csharp>`, and :doc:`Swift and Objective-C </get-started/swift-objc>`.
- :doc:`/get-started/guidelines-development`: practices for developing and deploying a
  PJSIP application.


Programming Guides
==================

Each API has a guide: its concepts, then how to use it for each part of an application,
from initialization to accounts, calls, media, presence, network and security, and
logging.

- :doc:`PJSUA2 Guide </pjsua2/intro>`: the object-oriented API, in C++, Python, Java,
  Kotlin and C#.
- :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`: the high-level C API.
- :doc:`PJSIP Guide </pjsip-guide/index>`: programming with the PJSIP, PJMEDIA and PJNATH
  libraries without PJSUA-LIB, for embedded targets and for applications that are not
  SIP user agents.


Guides by Topic
===============

These pages go into one topic in depth, whichever API the application uses.

- :doc:`SIP </guides/sip/index>`: transports, messages, DTMF, events and server selection.
- :doc:`Network and NAT </guides/network/index>`: NAT traversal with STUN, TURN, ICE and
  UPnP, and network changes.
- :doc:`Security </guides/security/index>`: TLS, media encryption and authentication.
- :doc:`Audio </guides/audio/index>`: the audio pipeline, the conference bridge and audio
  processing.
- :doc:`Video </guides/video/index>`: video calls, conferencing and codec tuning.
- :doc:`Media </guides/media/index>`: other media streams, and integrating your own media.
- :doc:`Third-party libraries </guides/third-party/index>`: building PJSIP with optional
  external libraries.
- :doc:`Performance and footprint </guides/performance/index>`: making PJSIP faster and
  smaller, with measurements.
- :doc:`Porting </guides/porting/index>`: porting PJSIP to a new operating system, RTOS or
  CPU.
- :doc:`Programming and internals </guides/internals/index>`: how PJSIP works inside, for
  advanced use.


Troubleshooting
===============

Start with the logs: they are what an investigation needs, and what an issue report
should include. Then find the symptom you see; its page lists the likely causes and the
checks to run.

- :doc:`/troubleshooting/logging-and-diagnostics`: how to collect the logs.
- :doc:`Audio problems </troubleshooting/audio/index>`, such as no audio, audio breaking up,
  noise and latency.
- :doc:`Video problems </troubleshooting/video/index>`, such as no video, choppy or frozen
  video, and lip-sync drift.
- :doc:`Network problems </troubleshooting/network/index>`: ICE negotiation failures, and
  networks that block, filter or mangle VoIP traffic.


API Reference and Samples
=========================

The API reference is generated from the comments in PJSIP's header files. Each library
has its own reference, from the high-level APIs down to the base library.

- :doc:`PJSUA2 </api/pjsua2/index>`: the object-oriented API, in C++, with bindings.
- :doc:`PJSUA-LIB </api/pjsua-lib/index>`: the high-level C API.
- :doc:`PJSIP </api/pjsip/index>`: the SIP stack.
- :doc:`PJMEDIA </api/pjmedia/index>`: the media stack.
- :doc:`PJNATH </api/pjnath/index>`: NAT traversal.
- :doc:`PJLIB-UTIL </api/pjlib-util/index>`: the utility library, with an asynchronous DNS
  resolver, HTTP and WebSocket clients, JSON and XML parsers, and more.
- :doc:`PJLIB </api/pjlib/index>`: the base library, with the operating system
  abstraction, memory management, network I/O and data structures.
- :doc:`/samples/index`: the pjsua reference application, and the sample programs of each
  library.
- The :ref:`general index <genindex>` of the API's names.


Contributing
============

PJSIP is developed on GitHub, at https://github.com/pjsip/pjproject, and these docs at
https://github.com/pjsip/pjproject_docs.

- :doc:`/contributing/coding-style`: the coding style for patches to PJSIP.
- :doc:`/contributing/writing-guide`: how the docs are written and built.


.. toctree::
   :maxdepth: 1
   :hidden:
   :name: overview_toc
   :caption: Overview
   
   overview/intro
   overview/features
   Security <overview/security>
   overview/license
   
.. toctree::
   :maxdepth: 1
   :hidden:
   :name: building_toc
   :caption: Building PJSIP

   Get Started <get-started/building>
   Android <get-started/android/index>
   iOS <get-started/ios/index>
   Linux, macOS and Unix <get-started/posix/index>
   Windows <get-started/windows/index>
   Zephyr RTOS <get-started/zephyr/index>
   Build systems <get-started/build-systems/index>

.. toctree::
   :maxdepth: 1
   :hidden:
   :name: developing_toc
   :caption: Developing with PJSIP

   Get Started <get-started/guidelines-api>
   C <get-started/c>
   C++ <get-started/cpp>
   Python <get-started/python>
   Java and Kotlin <get-started/java-kotlin>
   C# <get-started/csharp>
   Swift and Objective-C <get-started/swift-objc>
   Development guidelines <get-started/guidelines-development>

.. toctree::
   :maxdepth: 1
   :hidden:
   :name: pjsua_lib_guide_toc
   :caption: PJSUA-LIB Guide

   Introduction <pjsua-lib/intro>
   Features <pjsua-lib/features>
   Concepts <pjsua-lib/concepts/index>
   Initialization and transports <pjsua-lib/initialization>
   Accounts and registration <pjsua-lib/accounts>
   Calls <pjsua-lib/calls/index>
   Media <pjsua-lib/media/index>
   Presence and messaging <pjsua-lib/presence-messaging>
   Network and security <pjsua-lib/network-security/index>
   Logging <pjsua-lib/logging>

.. toctree::
   :maxdepth: 1
   :hidden:
   :name: pjsua2_toc
   :caption: PJSUA2 Guide

   Introduction <pjsua2/intro>
   Features <pjsua2/features>
   Concepts <pjsua2/concepts/index>
   Endpoint and transports <pjsua2/using/endpoint>
   Accounts and registration <pjsua2/using/account>
   Calls <pjsua2/using/calls>
   Media <pjsua2/using/media>
   Presence and messaging <pjsua2/using/presence>
   Network and security <pjsua2/using/network-security>
   Logging <pjsua2/using/logging>

.. toctree::
   :maxdepth: 1
   :hidden:
   :name: pjsip_guide_toc
   :caption: PJSIP Guide

   Introduction <pjsip-guide/index>
   Getting started <pjsip-guide/getting-started>
   
.. toctree::
   :maxdepth: 1
   :hidden:
   :name: guides_toc
   :caption: Guides

   guides/sip/index
   guides/network/index
   guides/security/index
   guides/audio/index
   guides/video/index
   guides/media/index
   guides/third-party/index
   guides/performance/index
   Porting <guides/porting/index>
   guides/internals/index

.. toctree::
   :maxdepth: 1
   :hidden:
   :name: troubleshooting_toc
   :caption: Troubleshooting

   Logging and diagnostics <troubleshooting/logging-and-diagnostics>
   Audio problems <troubleshooting/audio/index>
   Video problems <troubleshooting/video/index>
   Network problems <troubleshooting/network/index>

.. toctree::
   :maxdepth: 1
   :hidden:
   :name: api_ref_samples_toc
   :caption: API Reference and Samples
   
   api/pjsua2/index
   api/pjsua-lib/index
   api/pjsip/index
   api/pjmedia/index
   api/pjnath/index
   api/pjlib-util/index
   api/pjlib/index
   samples/index

.. toctree::
   :maxdepth: 1
   :hidden:
   :name: contributing_toc
   :caption: Contributing

   Coding style <contributing/coding-style>
   Writing the docs <contributing/writing-guide>
