Introduction to PJSUA-LIB
=========================

PJSUA-LIB is PJSIP's high-level C API for building SIP user agents: softphones, mobile
VoIP apps, intercoms, automated call handlers, test tools and other applications that
make and receive SIP calls. It is the main API of PJSIP: the reference application,
:doc:`pjsua </samples/pjsua>`, is built on it, and so is :doc:`PJSUA2 </pjsua2/intro>`,
the object-oriented API, whose SIP and media features all come from PJSUA-LIB.

With PJSUA-LIB an application registers SIP accounts, makes and answers calls with audio,
video and real-time text, controls them (hold, transfer, DTMF), connects their media to
sound devices, files and each other, and exchanges presence and instant messages. The
library handles the SIP signaling, the media streams and codecs, NAT traversal with
STUN, TURN and ICE, and security with TLS and SRTP. :doc:`features` lists what PJSUA-LIB
can do.


PJSUA-LIB and the other PJSIP APIs
----------------------------------

PJSUA-LIB integrates the lower-level libraries into one API: PJSIP, the SIP stack,
PJMEDIA, the media stack, and PJNATH, for NAT traversal, with PJLIB-UTIL and PJLIB
beneath them. The whole API is in one header, ``<pjsua-lib/pjsua.h>``. An application
uses it from:

- **C and C++.** The header declares the API with C linkage, so C++ code calls it
  directly.
- **Swift and Objective-C on iOS,** through the PJSIP XCFramework, since 2.18; see
  :doc:`/get-started/ios/framework`.
- **Other languages** through their C interface, for example Rust; see
  :doc:`/api/pjsua-lib/samples`.

:doc:`PJSUA2 </pjsua2/intro>` is a C++ layer over PJSUA-LIB, with bindings for Python,
Java, Kotlin and C#. Choose PJSUA-LIB for an application in C or Swift, or one that
uses the lower layers directly, such as adding its own SIP module or media port. Choose
PJSUA2 for an application in one of the binding languages, or in C++ if you prefer
classes and exceptions. For the smallest footprint, or an application that is not a SIP
user agent, the lower layers alone may fit better: see the :doc:`PJSIP Guide
</pjsip-guide/index>`. :doc:`/get-started/guidelines-api` compares them.


How this guide is organized
---------------------------

The guide goes from a first program to each part of the API:

- :doc:`features`: what PJSUA-LIB can do, with links to where each feature is explained.
- Getting started, in :any:`developing_toc`: :doc:`a first program in C
  </get-started/c>`, how to register with a SIP server, and how to build an application.
- :doc:`Concepts <concepts/index>`: the objects and their IDs, the callbacks, and the
  rules about threads, memory and errors that every application follows.
- The parts of the API, in the order an application uses them:
  :doc:`initialization and transports <initialization>`, :doc:`accounts <accounts>`,
  :doc:`calls <calls/index>`, :doc:`media <media/index>`, :doc:`presence and messaging
  <presence-messaging>`, :doc:`network and security <network-security/index>`, and
  :doc:`logging <logging>`.

The examples are in C. The reference of every function and structure is in the
:doc:`PJSUA-LIB API reference </api/pjsua-lib/index>`, and ready-to-run applications
are in :doc:`/api/pjsua-lib/samples`. This guide follows PJSIP's current source; a
feature added in a recent release says which release added it.
