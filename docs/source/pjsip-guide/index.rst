Programming with the PJSIP, PJMEDIA and PJNATH Libraries
========================================================

The PJSIP Guide is for programming with the libraries under PJSUA-LIB directly: PJSIP,
PJMEDIA and PJNATH. It suits embedded targets, such as Zephyr RTOS, and applications that
need what PJSUA-LIB does not offer. Most applications are better served by the
:doc:`PJSUA-LIB Guide </pjsua-lib/intro>`. This guide applies to every PJSIP release;
where something is newer, it says which release.


Who this guide is for
---------------------

PJSUA-LIB builds a SIP user agent out of the lower layers: it creates the SIP endpoint
and the transports, registers the modules, manages accounts, calls and their media, and
runs the threads. With the lower layers, the application does all of that itself, and
chooses what to include. Choose them:

- for an application that is not a SIP user agent, such as a proxy, a registrar, a test
  tool, or a media server that needs only PJMEDIA,
- for an application that needs only one of the libraries, such as PJNATH for NAT
  traversal in a protocol other than SIP,
- when the footprint must be as small as possible, on an embedded target for example. On
  Zephyr RTOS, on the AN521 board, the image of the embedded_ua sample over UDP with
  threads takes 356 KB of flash, Zephyr included, against 621 KB for simple_pjsua, the
  PJSUA-LIB sample, in its nearest build (:doc:`/get-started/zephyr/simple-pjsua`).
  Most of the difference is PJSUA-LIB's own features and PJNATH, which embedded_ua does
  not use.

:doc:`/get-started/guidelines-api` compares the three levels of API.


The libraries
-------------

From the bottom up, each with its API reference:

- :doc:`PJLIB </api/pjlib/index>`: the portability layer and the base framework: memory
  pools, threads and locks, sockets and the ioqueue, timers, logging and errors.
- :doc:`PJLIB-UTIL </api/pjlib-util/index>`: utilities on PJLIB: the asynchronous DNS
  resolver, HTTP and WebSocket clients, JSON and XML parsers, and hashing and encoding
  functions.
- :doc:`PJNATH </api/pjnath/index>`: NAT traversal: STUN, TURN and ICE.
- :doc:`PJMEDIA </api/pjmedia/index>`: the media stack: media ports, the conference
  bridge, streams and RTP, SDP, media transports, codecs, and audio and video devices.
- :doc:`PJSIP </api/pjsip/index>`: the SIP stack, in three libraries: the core (the
  endpoint, transports, transactions and dialogs), PJSIP-UA (the INVITE session for calls,
  client registration, REFER) and PJSIP-SIMPLE (event subscriptions, presence and message
  waiting).

Each library has a page on its key concepts and one on using it, with a small program
that was built and run. For a SIP user agent, read PJSIP's and PJMEDIA's first:
:doc:`/api/pjsip/features` and :doc:`/api/pjsip/using`, :doc:`/api/pjmedia/features` and
:doc:`/api/pjmedia/using`.


Where to start
--------------

:doc:`getting-started` walks through embedded_ua, a complete user agent on PJSIP and
PJMEDIA without PJSUA-LIB, which runs on a desktop and on Zephyr RTOS. It shows the steps
every such application takes: initializing the libraries, registering the modules,
answering and making calls, negotiating SDP, running the media stream, registering, and
shutting down.

Then, for the details:

- the samples of each library: :doc:`/api/pjsip/samples`, :doc:`/api/pjmedia/samples` and
  :doc:`/api/pjnath/samples`; :doc:`/samples/index` lists them all,
- threads, initialization and shutdown: :doc:`/guides/internals/threads-init-shutdown`,
  and the group lock, which PJSIP's objects use to share a lock and a reference count:
  :doc:`/guides/internals/group-lock`,
- the design of the SIP stack, in depth: :doc:`/guides/internals/pjsip-developer-guide`.
  It dates from 2006, so where it differs from the API reference, the reference is right.
