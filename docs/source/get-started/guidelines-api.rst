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
   * - :doc:`PJSIP, PJMEDIA and PJNATH </pjsip-guide/index>`
     - C
     - Applications that are not SIP user agents, that need only one of the libraries,
       or that must be as small as possible.


By programming language
-----------------------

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
     - :doc:`/pjsua-lib/getting-started`
   * - C++
     - PJSUA2 (C++11 or later), or PJSUA-LIB
     - Linux, macOS and other Unix systems, Windows, Android, and iOS (from
       Objective-C++)
     - :doc:`/pjsua2/getting-started/cpp`
   * - Python
     - PJSUA2, through its binding
     - Linux, macOS, and Windows (with MinGW)
     - :doc:`/pjsua2/getting-started/python`
   * - Java and Kotlin
     - PJSUA2, through its binding
     - Android, and a desktop JVM on Linux, macOS and Windows
     - :doc:`/pjsua2/getting-started/java-kotlin`
   * - C#
     - PJSUA2, through its binding
     - .NET on Linux, macOS and Windows, and .NET MAUI on Android and iOS
     - :doc:`/pjsua2/getting-started/csharp`
   * - Swift and Objective-C
     - PJSUA-LIB
     - iOS, with the PJSIP XCFramework, since 2.18
     - :doc:`/get-started/ios/framework`

Python, Java, Kotlin and C# use PJSUA2 through bindings that SWIG generates, which are
built for the language after PJSIP itself (:doc:`/get-started/pjsua2-bindings/index`).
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
:doc:`/get-started/pjsua2-bindings/index`. A C++ application can still call PJSUA-LIB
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
</api/samples>` of each library.
