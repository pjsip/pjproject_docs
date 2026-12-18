Introduction to PJSUA2
======================

PJSUA2 is PJSIP's object-oriented API for building SIP user agents: softphones, mobile
VoIP apps, intercoms, automated call handlers, test tools and other applications that
make and receive SIP calls. It is a C++ library, which needs C++11 or later, and through
SWIG bindings it is also available in Python, Java, Kotlin and C#, so the same API serves
desktop applications, Android and iOS apps, and scripts.

With PJSUA2 an application registers SIP accounts, makes and answers calls with audio,
video and real-time text, controls them (hold, transfer, DTMF), connects their media to
sound devices, files and each other, and exchanges presence and instant messages. The
library handles the SIP signaling, the media streams and codecs, NAT traversal with
STUN, TURN and ICE, and security with TLS and SRTP. :doc:`features` lists what PJSUA2
can do.


PJSUA2 and the other PJSIP APIs
-------------------------------

PJSUA2 is built on :doc:`PJSUA-LIB </api/pjsua-lib/index>`, PJSIP's high-level C API,
which is built on the lower-level libraries: PJSIP, the SIP stack, PJMEDIA, the media
stack, and PJNATH, for NAT traversal. PJSUA2 has the same features as PJSUA-LIB, with
classes, exceptions and callbacks instead of IDs, status codes and function pointers.
Choose PJSUA2 for an application in C++ or in one of the binding languages; choose
PJSUA-LIB for an application in C. :doc:`/get-started/guidelines-api` compares them.


How this guide is organized
---------------------------

The guide goes from a first program to each part of the API:

- :doc:`features`: what PJSUA2 can do, with links to where each feature is explained.
- Getting started, in :any:`developing_toc`: the same first program in
  :doc:`C++ </get-started/cpp>`, :doc:`Python </get-started/python>`,
  :doc:`Java and Kotlin </get-started/java-kotlin>` and :doc:`C# </get-started/csharp>`,
  how to build it, and what is specific to each language.
- :doc:`Concepts <concepts/index>`: the main classes, and the rules about threads,
  object lifetime and errors that every application follows.
- The parts of the API, in the order an application uses them:
  :doc:`the endpoint and transports <using/endpoint>`, :doc:`accounts
  <using/account>`, :doc:`calls <using/calls>`, :doc:`media <using/media>`,
  :doc:`presence and messaging <using/presence>`, :doc:`network and security
  <using/network-security>`, and :doc:`logging <using/logging>`.

The examples are in C++; the getting started page of each language shows how the same
code looks in it. The reference of every class is in the :doc:`PJSUA2 API reference
</api/pjsua2/index>`, and ready-to-run applications are in :doc:`/api/pjsua2/samples`.
This guide follows PJSIP's current source; a feature added in a recent release says
which release added it.
