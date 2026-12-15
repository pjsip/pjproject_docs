PJSUA-LIB Initialization, Transports and Shutdown
=================================================

An application starts PJSUA-LIB in a fixed order, creates its SIP transports, and shuts
the library down at the end. This page explains the life cycle, the library-wide
settings, the transports, the library-wide callbacks and utilities, and the shutdown.
It is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, applies to the current
PJSIP release, and gives the release that added a recent feature.

.. contents:: Table of Contents
    :depth: 2


The life cycle
--------------

PJSUA-LIB is one instance per process, with no handle to pass around. An application
goes through these steps, in this order:

#. **Create the library** with :cpp:any:`pjsua_create()`. It initializes PJLIB and
   PJLIB-UTIL and creates the SIP endpoint. Fill the settings structures after this
   call.
#. **Initialize it** with :cpp:any:`pjsua_init()`, which applies the settings in
   :cpp:any:`pjsua_config`, :cpp:any:`pjsua_logging_config` and
   :cpp:any:`pjsua_media_config` (see `Configuring the library`_). NULL for any of them
   gives its defaults. The worker thread starts here, so callbacks may run from now on.
#. **Create the transports** with :cpp:any:`pjsua_transport_create()` (see
   `Transports`_).
#. **Start the library** with :cpp:any:`pjsua_start()`, which starts its call, media and
   presence parts.
#. **Use it:** add accounts (:doc:`accounts`), make and receive calls
   (:doc:`calls/index`), and so on.
#. **Destroy it** with :cpp:any:`pjsua_destroy()` (see `Shutting down`_).

:cpp:any:`pjsua_get_state()` returns the current step: ``PJSUA_STATE_NULL``,
``PJSUA_STATE_CREATED``, ``PJSUA_STATE_INIT``, ``PJSUA_STATE_STARTING``,
``PJSUA_STATE_RUNNING`` or ``PJSUA_STATE_CLOSING``.

This program goes through the steps. It creates a UDP and a TCP transport, lists them,
and waits for a timer:

.. code-block:: c

   #include <pjsua-lib/pjsua.h>
   #include <stdio.h>

   #define THIS_FILE   "init_demo.c"

   #define CHECK(expr) \
       do { \
           status = (expr); \
           if (status != PJ_SUCCESS) { \
               pjsua_perror(THIS_FILE, #expr, status); \
               goto on_return; \
           } \
       } while (0)

   static volatile pj_bool_t timer_done = PJ_FALSE;

   /* The timer scheduled with pjsua_schedule_timer2() has elapsed */
   static void on_timer(void *user_data)
   {
       printf("Timer elapsed: %s\n", (const char*)user_data);
       timer_done = PJ_TRUE;
   }

   int main(void)
   {
       pjsua_config cfg;
       pjsua_logging_config log_cfg;
       pjsua_transport_config tp_cfg;
       pjsua_transport_id ids[PJSIP_MAX_TRANSPORTS];
       unsigned i, count = PJ_ARRAY_SIZE(ids);
       pj_status_t status;

       if (pjsua_create() != PJ_SUCCESS)
           return 1;
       printf("PJSIP %s\n", pj_get_version());

       pjsua_config_default(&cfg);
       cfg.user_agent = pj_str("My PJSUA-LIB application");
       pjsua_logging_config_default(&log_cfg);
       log_cfg.console_level = 3;
       CHECK( pjsua_init(&cfg, &log_cfg, NULL) );

       /* SIP over UDP and over TCP, each on a port chosen by the system */
       pjsua_transport_config_default(&tp_cfg);
       CHECK( pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, NULL) );
       CHECK( pjsua_transport_create(PJSIP_TRANSPORT_TCP, &tp_cfg, NULL) );

       CHECK( pjsua_start() );

       CHECK( pjsua_enum_transports(ids, &count) );
       for (i = 0; i < count; ++i) {
           pjsua_transport_info ti;

           CHECK( pjsua_transport_get_info(ids[i], &ti) );
           printf("Transport %d: %.*s %.*s:%d\n", ti.id,
                  (int)ti.type_name.slen, ti.type_name.ptr,
                  (int)ti.local_name.host.slen, ti.local_name.host.ptr,
                  ti.local_name.port);
       }

       /* Wait for a timer, which elapses in the worker thread */
       CHECK( pjsua_schedule_timer2(&on_timer, "after 500 ms", 500) );
       while (!timer_done)
           pj_thread_sleep(10);

   on_return:
       pjsua_destroy();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

It is built like the program in :doc:`getting-started`. Its output, where each transport
shows the address and port that it puts in SIP messages:

.. code-block:: text

   10:14:49.301         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   10:14:49.301         sip_endpoint.c  .Creating endpoint instance...
   10:14:49.302                  pjlib  .select() I/O Queue created (0x5d3ae92ab1c8)
   10:14:49.302         sip_endpoint.c  .Module "mod-msg-print" registered
   10:14:49.302        sip_transport.c  .Transport manager created.
   10:14:49.302           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   PJSIP 2.18-dev
   10:14:49.492           pjsua_core.c  .pjsua version 2.18-dev for Linux-7.0.0.44/x86_64/glibc-2.39 initialized
   Transport 0: UDP 192.168.1.19:47654
   Transport 1: TCP 192.168.1.19:36967
   Timer elapsed: after 500 ms
   10:14:51.011                timer.c  .Dumping timer heap:
   10:14:51.011                timer.c  .  Cur size: 0 entries, max: 3070

The ``CHECK()`` macro prints a failed call's error with :cpp:any:`pjsua_perror()` and
goes to the cleanup; see :doc:`concepts/programming-guidelines` for error handling.

To run PJSUA-LIB again in the same process, call :cpp:any:`pjsua_create()` again after
:cpp:any:`pjsua_destroy()`. :cpp:any:`pjsua_create()` calls :cpp:any:`pj_init()` and
:cpp:any:`pjsua_destroy()` calls :cpp:any:`pj_shutdown()`; both are counted, so an
application that calls :cpp:any:`pj_init()` itself first, in its main thread, keeps PJLIB
initialized from one run to the next, and can run PJSUA-LIB in another thread; see
:doc:`concepts/programming-guidelines`.


Configuring the library
-----------------------

:cpp:any:`pjsua_init()` takes three settings structures. Fill each with its
``_default()`` function, then change what you need. The library copies them, so they
need not outlive the call.

- :cpp:any:`pjsua_config`, filled by :cpp:any:`pjsua_config_default()`: the SIP user
  agent. The settings used most:

  - :cpp:any:`pjsua_config::cb`: the callbacks, a :cpp:any:`pjsua_callback` (see
    :doc:`concepts/overview`).
  - :cpp:any:`pjsua_config::max_calls`: the maximum number of calls at once,
    :c:macro:`PJSUA_MAX_CALLS` by default, which is 4 unless PJSIP is built with
    another value; it cannot exceed it.
  - :cpp:any:`pjsua_config::thread_cnt`: the number of worker threads that poll the
    library, 1 by default; 0 for an application that polls it itself with
    :cpp:any:`pjsua_handle_events()` (see :doc:`concepts/programming-guidelines`).
  - :cpp:any:`pjsua_config::user_agent`: the User-Agent header; empty by default, which
    sends none.
  - :cpp:any:`pjsua_config::nameserver`: up to 4 DNS servers, which enable DNS SRV
    resolution of SIP servers and failover between them; none by default, which resolves
    only A and AAAA records, with the system's resolver. See
    :doc:`/guides/sip/dns-srv-failover`.
  - :cpp:any:`pjsua_config::outbound_proxy`: up to 4 proxies for every request of every
    account; an account also has its own (see :doc:`accounts`).
  - :cpp:any:`pjsua_config::stun_srv`: STUN servers; see
    :doc:`network-security/nat-traversal`.

- :cpp:any:`pjsua_logging_config`, filled by :cpp:any:`pjsua_logging_config_default()`:
  logging. :cpp:any:`pjsua_logging_config::console_level` (4 by default) is the detail
  of the log on the console, :cpp:any:`pjsua_logging_config::level` (5 by default) the
  detail of the log file and of the application's log callback,
  :cpp:any:`pjsua_logging_config::log_filename` the log file, and
  :cpp:any:`pjsua_logging_config::cb` a function that receives the log. See
  :doc:`logging`.
- :cpp:any:`pjsua_media_config`, filled by :cpp:any:`pjsua_media_config_default()`:
  media settings of the whole library, such as the conference bridge's clock rate
  (:cpp:any:`pjsua_media_config::clock_rate`, 16000 Hz by default), echo cancellation
  (:cpp:any:`pjsua_media_config::ec_options` and
  :cpp:any:`pjsua_media_config::ec_tail_len`, 200 ms by default) and the jitter buffer.
  See :doc:`media/index`.

For example:

.. code-block:: c

   pjsua_config cfg;
   pjsua_logging_config log_cfg;
   pjsua_media_config med_cfg;

   pjsua_config_default(&cfg);
   cfg.max_calls = 2;
   cfg.user_agent = pj_str("My PJSUA-LIB application");
   cfg.nameserver_count = 1;
   cfg.nameserver[0] = pj_str("192.168.1.1");

   pjsua_logging_config_default(&log_cfg);
   log_cfg.log_filename = pj_str("pjsua.log");

   pjsua_media_config_default(&med_cfg);
   med_cfg.ec_tail_len = 0;            /* disable echo cancellation */

   status = pjsua_init(&cfg, &log_cfg, &med_cfg);

Many settings also exist per account, in :cpp:any:`pjsua_acc_config` (see
:doc:`accounts`), where they override these. :cpp:any:`pjsua_acc_config_default()` takes
some of its defaults, such as the SRTP and session timer settings, from the
:cpp:any:`pjsua_config` given to :cpp:any:`pjsua_init()`, so fill an account's settings
after :cpp:any:`pjsua_init()`.


Transports
----------

A transport is a socket that sends and receives SIP messages. The application creates at
least one, between :cpp:any:`pjsua_init()` and :cpp:any:`pjsua_start()`, with
:cpp:any:`pjsua_transport_create()`, which takes the transport type and a
:cpp:any:`pjsua_transport_config` and returns the transport's ID:

.. code-block:: c

   pjsua_transport_config tp_cfg;
   pjsua_transport_id udp_id, tcp_id;

   pjsua_transport_config_default(&tp_cfg);
   tp_cfg.port = 5060;
   status = pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, &udp_id);
   if (status == PJ_SUCCESS)
       status = pjsua_transport_create(PJSIP_TRANSPORT_TCP, &tp_cfg, &tcp_id);

The types are ``PJSIP_TRANSPORT_UDP``, ``PJSIP_TRANSPORT_TCP`` and
``PJSIP_TRANSPORT_TLS`` for IPv4, and ``PJSIP_TRANSPORT_UDP6``, ``PJSIP_TRANSPORT_TCP6``
and ``PJSIP_TRANSPORT_TLS6`` for IPv6. A TCP or TLS transport is a listener: it accepts
connections and creates a connection for each server it sends to.

The settings in :cpp:any:`pjsua_transport_config`:

- :cpp:any:`pjsua_transport_config::port`: the local port. The default, 0, lets the
  system choose a free port, as in the program above; set 5060 (5061 for TLS) when other
  parties must reach the application on the standard port. If the port is in use,
  :cpp:any:`pjsua_transport_create()` fails with the operating system's error, which the
  library also logs:

  .. code-block:: text

     10:15:06.373           pjsua_core.c  bind() error: Address already in use [status=120098]

  :cpp:any:`pjsua_transport_config::port_range` tries the ports from ``port`` to
  ``port`` plus ``port_range`` until one is free, and
  :cpp:any:`pjsua_transport_config::randomize_port` tries them in random order.
- :cpp:any:`pjsua_transport_config::bound_addr`: the local address to bind to; all of
  them by default.
- :cpp:any:`pjsua_transport_config::public_addr`: the address to put in SIP messages
  instead of the local one, for example the public address of a server behind NAT. By
  default, it is the local address, or the address found with STUN.
- :cpp:any:`pjsua_transport_config::tls_setting`: the certificates and other settings of
  a TLS transport; see :doc:`network-security/tls-srtp`.
- :cpp:any:`pjsua_transport_config::qos_type` and
  :cpp:any:`pjsua_transport_config::qos_params`: QoS marking of the packets; see
  :doc:`/guides/network/qos`.

An account sends each request through a transport of the type that the destination URI
asks for: the type in its ``transport`` parameter (``sip:example.com;transport=tcp``), TLS
for a ``sips:`` URI, and otherwise UDP. A request of 1300 bytes or more
(:c:macro:`PJSIP_UDP_SIZE_THRESHOLD`) that would go over UDP is tried over TCP first,
then over UDP. To send all of an account's requests through one transport, set
:cpp:any:`pjsua_acc_config::transport_id` (see :doc:`accounts`).

Other functions manage the transports:

- :cpp:any:`pjsua_enum_transports()` returns the IDs of the transports, and
  :cpp:any:`pjsua_transport_get_info()` a :cpp:any:`pjsua_transport_info`: the type, the
  local address (``local_addr``) and the address in SIP messages (``local_name``).
- :cpp:any:`pjsua_transport_close()` stops new use of a transport and closes it once
  its transactions have ended. Its ``force`` argument must be ``PJ_FALSE``; to restart
  the transports after a network change, use :cpp:any:`pjsua_handle_ip_change()` (see
  :doc:`network-security/network-changes`).

:cpp:any:`pjsua_callback::on_transport_state` reports the state of each connection of the
TCP and TLS transports: connected or disconnected, and for TLS, the certificate check.


The library's callbacks
-----------------------

The callbacks in :cpp:any:`pjsua_callback` cover every part of the library: accounts,
calls, media, presence and messaging, each explained on its page. These report events
that belong to no account or call:

- :cpp:any:`pjsua_callback::on_transport_state`: a TCP or TLS connection connected or
  disconnected.
- :cpp:any:`pjsua_callback::on_acc_find_for_incoming`: an incoming request (INVITE,
  MESSAGE, SUBSCRIBE or unsolicited NOTIFY) is about to be given to an account, which the
  callback may change; see :doc:`accounts`.
- :cpp:any:`pjsua_callback::on_rejected_incoming_call`: the library rejected an incoming
  call by itself, for example because no call slot or account was free, or its SDP was
  invalid.
- :cpp:any:`pjsua_callback::on_nat_detect`: the NAT type detection started with
  :cpp:any:`pjsua_detect_nat_type()` has finished; see
  :doc:`network-security/nat-traversal`.
- :cpp:any:`pjsua_callback::on_ip_change_progress`: the progress of
  :cpp:any:`pjsua_handle_ip_change()`; see :doc:`network-security/network-changes`.
- :cpp:any:`pjsua_callback::on_media_event`: a media event that belongs to no call, such
  as a change in the audio devices. It runs in a media thread, so it must return quickly.

Set the callbacks in :cpp:any:`pjsua_config::cb` before :cpp:any:`pjsua_init()`.


Utilities
---------

- **Timers:** :cpp:any:`pjsua_schedule_timer2()` calls a function with its user data
  after a delay in milliseconds, in the worker thread, as in the program above. It cannot
  be cancelled; :cpp:any:`pjsua_schedule_timer()` takes a ``pj_timer_entry`` instead,
  which :cpp:any:`pjsua_cancel_timer()` cancels.
- **Hanging up every call:** :cpp:any:`pjsua_call_hangup_all()`.
- **Checking a URI:** :cpp:any:`pjsua_verify_sip_url()` and
  :cpp:any:`pjsua_verify_url()`, which also accepts tel: URIs, return ``PJ_SUCCESS`` for
  a valid URI.
- **Error messages:** :cpp:any:`pjsua_perror()` logs an error with its message, and
  :cpp:any:`pj_strerror()` writes the message of a ``pj_status_t`` to a buffer.
- **The library version:** :cpp:any:`pj_get_version()`.
- **Memory pools:** :cpp:any:`pjsua_pool_create()` creates a pool from the library's pool
  factory; see :doc:`concepts/programming-guidelines`.
- **The state of the library:** :cpp:any:`pjsua_dump()` logs the state of every part of
  the library, for troubleshooting.
- **The lower layers:** :cpp:any:`pjsua_get_pjsip_endpt()` and
  :cpp:any:`pjsua_get_pjmedia_endpt()` return the SIP and media endpoints, for example to
  add a SIP module; see :doc:`concepts/overview`.


Shutting down
-------------

:cpp:any:`pjsua_destroy()` shuts the library down. It hangs up the calls that remain,
ends the presence subscriptions and publications, unregisters the accounts and waits for
the unregistrations, up to the longest :cpp:any:`pjsua_acc_config::unreg_timeout` of the
accounts (4000 ms by default), then frees everything. :cpp:any:`pjsua_destroy2()` takes
flags that skip the network: ``PJSUA_DESTROY_NO_RX_MSG`` does not wait for responses,
``PJSUA_DESTROY_NO_TX_MSG`` sends nothing, and ``PJSUA_DESTROY_NO_NETWORK`` does both, for
a network that is known to be down.

Before :cpp:any:`pjsua_destroy()`, stop the application's own threads from calling
PJSUA-LIB, and release the pools it created with :cpp:any:`pjsua_pool_create()`: the
library releases the pools left over, with a log message at level 4 ("Pool is not
released by application, releasing now"), and a pointer into one of them is then
invalid.

Next, :doc:`accounts` explains the accounts, which an application adds once the library
is started.
