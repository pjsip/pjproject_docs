.. _which_api_to_use:

Choosing a PJSIP API and Programming Language
=============================================

PJSIP offers three levels of API for an application, in several programming languages.
This page shows which API each language uses, on which target platforms, and where its
first program is, then compares the APIs; each API has its own guide. It applies to the
current PJSIP release.

.. raw:: html
    :file: ../overview/architecture.svg

.. list-table::
   :header-rows: 1
   :widths: 20 30 50
   :class: fixed-widths

   * - API
     - Languages
     - For
   * - :doc:`PJSUA-LIB </pjsua-lib/intro>`
     - C and C++; Swift and Objective-C on iOS; other languages through the C API
     - SIP user agents of every kind: the main API of PJSIP, and the one most
       applications use.
   * - :doc:`PJSUA2 </pjsua2/intro>`
     - C++, and Python, Java, Kotlin and C# through bindings
     - SIP user agents in C++ with classes and exceptions, or in one of the binding
       languages, such as Android apps in Java or Kotlin.
   * - :doc:`PJSIP </pjsip-guide/index>`
     - C
     - Applications that are not SIP user agents, such as proxies and servers, or that
       must be as small as possible: the SIP stack.
   * - :doc:`PJMEDIA </api/pjmedia/index>`
     - C
     - Media without SIP or with another signaling: RTP and RTCP, SDP, codecs, audio and
       video devices, and the conference bridge.
   * - :doc:`PJNATH </api/pjnath/index>`
     - C
     - NAT traversal on its own, without SIP: STUN, TURN and ICE.
   * - :doc:`PJLIB-UTIL </api/pjlib-util/index>`
     - C
     - Utilities: the DNS resolver, the text scanner, HTTP and WebSocket clients, and
       JSON and XML parsers.
   * - :doc:`PJLIB </api/pjlib/index>`
     - C
     - The portable base library: operating system abstraction, memory pools, network
       I/O and data structures.


.. _by_language:

By programming language
-----------------------

Each language has a Getting Started page, in this menu, with the same first program: it
creates the library, a UDP transport on port 50060 and an account, calls its own address,
``sip:127.0.0.1:50060``, answers the call, talks for a second and hangs up. It uses the
computer's sound device and needs no SIP server. Every version has been built and run,
and each page shows its output. The page also shows how to build an application in the
language, or the language's binding, how to register with a SIP server, and what is
specific to the language.

.. list-table::
   :header-rows: 1
   :widths: 18 22 40 20

   * - Language
     - API
     - Target platforms
     - First program
   * - C
     - PJSUA-LIB, or the lower layers
     - Every target: Linux, macOS and other Unix systems, Windows, Android, iOS, and
       Zephyr RTOS
     - :doc:`/get-started/c`
   * - C++
     - PJSUA2 (C++11 or later), or PJSUA-LIB
     - Linux, macOS and other Unix systems, Windows, Android, and iOS (from
       Objective-C++)
     - :doc:`/get-started/cpp`
   * - Python
     - PJSUA2, through its binding
     - Linux, macOS, and Windows (with MinGW)
     - :doc:`/get-started/python`
   * - Java and Kotlin
     - PJSUA2, through its binding
     - Android, and a desktop JVM on Linux, macOS and Windows
     - :doc:`/get-started/java-kotlin`
   * - C#
     - PJSUA2, through its binding
     - .NET on Linux, macOS and Windows, and .NET MAUI on Android and iOS
     - :doc:`/get-started/csharp`
   * - Swift and Objective-C
     - PJSUA-LIB
     - iOS, and macOS (experimental), with the PJSIP XCFramework, since 2.18
     - :doc:`/get-started/swift-objc`

Python, Java, Kotlin and C# use PJSUA2 through bindings that SWIG generates, which are
built for the language after PJSIP itself, as each language's page shows.
Other languages that can call C, such as Rust, use PJSUA-LIB.


PJSUA-LIB, the main API
-----------------------

:doc:`PJSUA-LIB </api/pjsua-lib/index>` combines the lower-level libraries into one
high-level C API for SIP user agents: accounts and registration, calls with audio, video
and real-time text, presence and instant messaging, NAT traversal, and security. It is
the main API of PJSIP: the reference application, :doc:`pjsua </samples/pjsua>`, is
built on it, and so is PJSUA2.

Choose PJSUA-LIB:

#. For an application in C, or in C++ that prefers a C API.
#. For an iOS app in Swift or Objective-C: the PJSIP XCFramework, since 2.18, gives
   Swift the C API (see :doc:`/get-started/ios/framework`).
#. For an application in another language that can call C, such as Rust.
#. For an application that also uses the lower layers: PJSUA-LIB gives access to them,
   for example to add a SIP module or a media port of its own.

Start with the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`.


PJSUA2, the object-oriented API
-------------------------------

:doc:`PJSUA2 </api/pjsua2/index>` is an object-oriented C++ API built on PJSUA-LIB,
with the same features. It replaces PJSUA-LIB's IDs, structures and callbacks with
classes, and its status codes with exceptions; it uses the C++ standard library instead
of PJLIB's pools and strings, and it can save and load its configuration as JSON. It
needs C++11 or later.

Through SWIG, the same API is available in Python, Java, Kotlin and C#; see
:ref:`by_language`. A C++ application can still call PJSUA-LIB
and the lower layers, for example to register a custom PJSIP module or media port; an
application in a binding language cannot, and is limited to what PJSUA2 provides.

Choose PJSUA2:

#. For an application in Python, Java, Kotlin or C#, such as an Android app.
#. For an application in C++ that prefers classes and exceptions to a C API.

Start with the :doc:`PJSUA2 Guide </pjsua2/intro>`.


PJSIP, PJMEDIA and PJNATH, the lower layers
-------------------------------------------

Under PJSUA-LIB are the C libraries it is built on: :doc:`PJSIP </api/pjsip/index>`, the
SIP stack, :doc:`PJMEDIA </api/pjmedia/index>`, the media stack, and :doc:`PJNATH
</api/pjnath/index>`, for NAT traversal, with :doc:`PJLIB-UTIL </api/pjlib-util/index>`
and :doc:`PJLIB </api/pjlib/index>` beneath them. They give the most control, and need
the most code.

Choose the lower layers:

#. For an application that is not a SIP user agent, or that needs only one of the
   libraries, such as PJNATH for NAT traversal.
#. When the footprint must be as small as possible, on an embedded target for example.

Start with the :doc:`PJSIP Guide </pjsip-guide/index>`, and the :doc:`samples
</samples/index>` of each library.
