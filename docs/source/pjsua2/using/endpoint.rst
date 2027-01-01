PJSUA2 Endpoint and Transports
==============================

The endpoint, :cpp:any:`pj::Endpoint`, is the PJSUA2 library itself: an application
creates one endpoint, configures and starts the library through it, and creates the SIP
transports on it before it creates accounts and makes calls. This page explains the
endpoint's life cycle, its settings, its transports, its callbacks and its utilities, in
C++; the other languages use the same classes (see :ref:`each language's page
<by_language>`). It applies to the current PJSIP release; a feature added recently says
which release added it.

.. contents:: Table of Contents
    :depth: 2


The endpoint's life cycle
-------------------------

An application goes through these steps, in this order:

#. **Create the endpoint object.** There is only one per process: creating a second one
   throws :cpp:any:`pj::Error` with ``PJ_EEXISTS``.
   :cpp:any:`pj::Endpoint::instance()` returns it from anywhere in the application.
#. **Create the library** with :cpp:any:`pj::Endpoint::libCreate()`.
#. **Initialize it** with :cpp:any:`pj::Endpoint::libInit()`, which applies the settings
   in :cpp:any:`pj::EpConfig` (see `Configuring the library`_). The worker thread starts
   here, so callbacks may run from now on.
#. **Create the transports** with :cpp:any:`pj::Endpoint::transportCreate()` (see
   `Transports`_).
#. **Start the library** with :cpp:any:`pj::Endpoint::libStart()`, which starts its call,
   media and presence parts.
#. **Use it:** create accounts (:doc:`account`), make and receive calls
   (:doc:`/pjsua2/using/calls`), and so on.
#. **Destroy it** with :cpp:any:`pj::Endpoint::libDestroy()` (see `Shutting down`_), then
   delete the endpoint object.

:cpp:any:`pj::Endpoint::libGetState()` returns the current step as a ``pjsua_state``:
``PJSUA_STATE_CREATED``, ``PJSUA_STATE_INIT``, ``PJSUA_STATE_STARTING``,
``PJSUA_STATE_RUNNING`` or ``PJSUA_STATE_CLOSING``.

In code:

.. code-block:: c++

   Endpoint ep;

   try {
       ep.libCreate();

       EpConfig ep_cfg;
       ep_cfg.uaConfig.userAgent = "My PJSUA2 application";
       ep.libInit(ep_cfg);

       TransportConfig tp_cfg;
       tp_cfg.port = 5060;
       ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

       ep.libStart();

       /* ... create accounts, make and receive calls ... */

       ep.libDestroy();
   } catch (Error &err) {
       std::cout << "Error: " << err.info() << std::endl;
   }

:doc:`/get-started/cpp` has a complete program.

Every method that can fail throws :cpp:any:`pj::Error`; see
:doc:`/pjsua2/concepts/programming-guidelines`.


Configuring the library
-----------------------

:cpp:any:`pj::Endpoint::libInit()` takes an :cpp:any:`pj::EpConfig`, which has three
parts. Its constructor sets the defaults, so an application sets only what it changes:

- ``uaConfig``, a :cpp:any:`pj::UaConfig`: the SIP user agent. The settings used most:

  - ``maxCalls``: the maximum number of calls at once, 4 by default. It cannot exceed
    ``PJSUA_MAX_CALLS``, set when PJSIP is built, also 4 by default.
  - ``threadCnt``: the number of worker threads that poll the library, 1 by default; 0
    for an application that polls it itself, with
    :cpp:any:`pj::Endpoint::libHandleEvents()`. ``mainThreadOnly`` moves the callbacks to
    the main thread; see :doc:`/pjsua2/concepts/programming-guidelines`.
  - ``userAgent``: the User-Agent header; empty by default, which sends none.
  - ``nameserver``: DNS servers, which enable DNS SRV resolution of SIP servers and
    failover between them; empty by default, which resolves only A and AAAA records,
    with the system's resolver. See :doc:`/guides/sip/dns-srv-failover`.
  - ``serverFailover``: send a request that gets no answer or a 503 again to the next
    server, and remember the servers that failed; disabled by default. Since 2.18; see
    :doc:`/guides/sip/dns-srv-failover`.
  - ``outboundProxies``: proxies for every request of every account; an account also
    has its own (see :doc:`account`).
  - ``stunServer``: STUN servers; see :doc:`/pjsua2/using/nat-traversal`.

- ``logConfig``, a :cpp:any:`pj::LogConfig`: logging. ``consoleLevel`` (4 by default)
  is the detail of the log on the console, ``level`` (5 by default) the detail of the log
  file and of the application's log writer, ``filename`` the log file, and ``writer`` a
  :cpp:any:`pj::LogWriter` that receives the log. See :doc:`/pjsua2/using/logging`.
- ``medConfig``, a :cpp:any:`pj::MediaConfig`: media settings of the whole library,
  such as the conference bridge's clock rate (``clockRate``, 16000 Hz by default), echo
  cancellation (``ecOptions`` and ``ecTailLen``, 200 ms by default) and the jitter buffer.
  See :doc:`/pjsua2/using/media` and :doc:`/pjsua2/using/audio-devices`.

For example, with ``ep`` the endpoint:

.. code-block:: c++

   EpConfig ep_cfg;
   ep_cfg.uaConfig.maxCalls = 2;
   ep_cfg.uaConfig.userAgent = "My PJSUA2 application";
   ep_cfg.uaConfig.nameserver.push_back("8.8.8.8");
   ep_cfg.logConfig.filename = "pjsua2.log";
   ep_cfg.medConfig.ecTailLen = 0;          // disable echo cancellation
   ep.libInit(ep_cfg);

Many settings also exist per account, in :cpp:any:`pj::AccountConfig` (see
:doc:`account`). An :cpp:any:`pj::EpConfig` can be saved to and loaded from a JSON file;
see :doc:`/pjsua2/concepts/programming-guidelines`.


.. _pjsua2_create_transport:

Transports
----------

A transport is a socket that sends and receives SIP messages. The application creates at
least one, between :cpp:any:`pj::Endpoint::libInit()` and
:cpp:any:`pj::Endpoint::libStart()`, with :cpp:any:`pj::Endpoint::transportCreate()`,
which takes the transport type and a :cpp:any:`pj::TransportConfig` and returns the
transport's ID; here ``ep`` is the endpoint:

.. code-block:: c++

   TransportConfig tp_cfg;
   tp_cfg.port = 5060;
   TransportId udp_id = ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);
   TransportId tcp_id = ep.transportCreate(PJSIP_TRANSPORT_TCP, tp_cfg);

The types are ``PJSIP_TRANSPORT_UDP``, ``PJSIP_TRANSPORT_TCP`` and
``PJSIP_TRANSPORT_TLS`` for IPv4, and ``PJSIP_TRANSPORT_UDP6``, ``PJSIP_TRANSPORT_TCP6``
and ``PJSIP_TRANSPORT_TLS6`` for IPv6. A TCP or TLS transport is a listener: it accepts
connections and creates a connection for each server it sends to.

The settings in :cpp:any:`pj::TransportConfig`:

- ``port``: the local port. The default, 0, lets the system choose a free port; set 5060
  (5061 for TLS) when other parties must reach the application on the standard port. If the port is in use, :cpp:any:`pj::Endpoint::transportCreate()`
  throws:

  .. code-block:: text

     Error: pjsua_transport_create(type, &tcfg, &tid) error: Address already in use (status=120098) [../src/pjsua2/endpoint.cpp:2757]

  ``portRange`` tries the ports from ``port`` to ``port`` plus ``portRange`` until one is
  free, and ``randomizePort`` tries them in random order.
- ``boundAddress``: the local address to bind to; all of them by default.
- ``publicAddress``: the address to put in SIP messages instead of the local one, for
  example the public address of a server behind NAT. By default, it is the local
  address, or the address found with STUN.
- ``tlsConfig``: the certificates and other settings of a TLS transport; see
  :doc:`/pjsua2/using/tls-srtp`.
- ``qosType`` and ``qosParams``: QoS marking of the packets; see
  :doc:`/guides/network/qos`.

An account sends each request through a transport of the type that the destination URI
asks for: the type in its ``transport`` parameter (``sip:example.com;transport=tcp``), TLS
for a ``sips:`` URI, and otherwise UDP. A request of 1300 bytes or more
(``PJSIP_UDP_SIZE_THRESHOLD``) that would go over UDP is tried over TCP first, then over
UDP. To send all of an account's requests through one
transport, set ``sipConfig.transportId`` in its :cpp:any:`pj::AccountConfig` (see
:doc:`account`).

Other methods manage the transports:

- :cpp:any:`pj::Endpoint::transportEnum()` returns the IDs of the transports, and
  :cpp:any:`pj::Endpoint::transportGetInfo()` a :cpp:any:`pj::TransportInfo`: the type,
  the local address (``localAddress``) and the address in SIP messages (``localName``).
- :cpp:any:`pj::Endpoint::transportClose()` closes a transport once its transactions
  have ended.

:cpp:any:`pj::Endpoint::onTransportState()` reports the state of each connection of the
TCP and TLS transports: connected, disconnected (with the error in ``lastError``) and,
for TLS, the certificate check in ``tlsInfo``.


The endpoint's callbacks
------------------------

The endpoint reports events that belong to no account or call through virtual methods,
which an application overrides in a subclass, as ``MyEndpoint`` does above:

- :cpp:any:`pj::Endpoint::onTransportState()`: a TCP or TLS connection connected or
  disconnected.
- :cpp:any:`pj::Endpoint::onTimer()`: a timer scheduled with
  :cpp:any:`pj::Endpoint::utilTimerSchedule()` has elapsed.
- :cpp:any:`pj::Endpoint::onSelectAccount()`: an incoming request (INVITE, MESSAGE,
  SUBSCRIBE or unsolicited NOTIFY) is about to be given to an account, which the
  callback may change; see :doc:`account`.
- :cpp:any:`pj::Endpoint::onRejectedIncomingCall()`: the library rejected an incoming
  call by itself, for example because no call slot or account was free, or its SDP was
  invalid.
- :cpp:any:`pj::Endpoint::onNatDetectionComplete()`: the NAT type detection started with
  :cpp:any:`pj::Endpoint::natDetectType()` has finished; see
  :doc:`/pjsua2/using/nat-traversal`.
- :cpp:any:`pj::Endpoint::onIpChangeProgress()`: the progress of
  :cpp:any:`pj::Endpoint::handleIpChange()`; see :doc:`/pjsua2/using/network-changes`.
- :cpp:any:`pj::Endpoint::onMediaEvent()`: a media event that belongs to no call, such
  as a change in the audio devices. It runs in a media thread, so it must return quickly.
- :cpp:any:`pj::Endpoint::onCredAuth()`: computes a Digest AKA response, which the
  library otherwise computes itself; see :doc:`/guides/security/digest-authentication`.

The callbacks of accounts, calls and buddies are on their own classes: see
:doc:`account`, :doc:`/pjsua2/using/calls` and :doc:`/pjsua2/using/presence`.


Utilities
---------

- **Timers:** :cpp:any:`pj::Endpoint::utilTimerSchedule()` calls
  :cpp:any:`pj::Endpoint::onTimer()` after a delay in milliseconds, with the user data
  it was given, in the worker thread. It returns a token for
  :cpp:any:`pj::Endpoint::utilTimerCancel()`.
- **Hanging up every call:** :cpp:any:`pj::Endpoint::hangupAllCalls()`.
- **Checking a URI:** :cpp:any:`pj::Endpoint::utilVerifySipUri()` and
  :cpp:any:`pj::Endpoint::utilVerifyUri()`, which also accepts tel: URIs, return
  ``PJ_SUCCESS`` for a valid URI.
- **Error messages:** :cpp:any:`pj::Endpoint::utilStrError()` gives the message of a
  ``pj_status_t``.
- **The library version:** :cpp:any:`pj::Endpoint::libVersion()`.
- **Threads:** :cpp:any:`pj::Endpoint::libRegisterThread()` registers a thread that the
  application created, before it calls PJSUA2; see
  :doc:`/pjsua2/concepts/programming-guidelines`.

The endpoint also holds the media parts of the library: the audio and video device
managers (:cpp:any:`pj::Endpoint::audDevManager()` and
:cpp:any:`pj::Endpoint::vidDevManager()`), the codecs and the conference bridge; see
:doc:`/pjsua2/using/media`.


Shutting down
-------------

:cpp:any:`pj::Endpoint::libDestroy()` shuts the library down. It hangs up the calls that
remain, ends the presence subscriptions and publications, unregisters the accounts and
waits for the unregistrations, up to the longest ``regConfig.unregWaitMsec`` of the
accounts (4000 ms by default), then frees everything. Its optional flags skip the network:
``PJSUA_DESTROY_NO_RX_MSG`` does not wait for responses, ``PJSUA_DESTROY_NO_TX_MSG``
sends nothing, and ``PJSUA_DESTROY_NO_NETWORK`` does both, for a network that is known
to be down.

The order matters:

#. Delete the call objects, while the library still runs.
#. Call :cpp:any:`pj::Endpoint::libDestroy()`.
#. Delete the account objects, then the endpoint.

The endpoint's destructor calls :cpp:any:`pj::Endpoint::libDestroy()` if the application
has not, but in C++ an endpoint created before the accounts is deleted after them, so
call it explicitly, as the code above does. In Java, Kotlin, C# and Python,
call it explicitly too, rather than leave it to the garbage collector. See
:doc:`/pjsua2/concepts/programming-guidelines`.

Next, :doc:`account` explains the accounts, which an application creates once the
library is started.
