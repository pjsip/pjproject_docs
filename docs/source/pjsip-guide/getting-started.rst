Getting Started with the PJSIP Libraries: embedded_ua.c
=======================================================

This page walks through :source:`pjsip-apps/src/samples/embedded_ua.c`, a complete user
agent written on PJSIP and PJMEDIA without PJSUA-LIB, which also runs on Zephyr RTOS. It
shows how to build and run the sample on a desktop, and how it puts the libraries
together: the endpoint, the modules, dialogs and INVITE sessions, SDP, the media stream,
registration and shutdown. It is part of the :doc:`PJSIP Guide </pjsip-guide/index>`.

The sample was added in PJSIP 2.18 (:pr:`5284`). This page describes it as it is in
pjproject ``master`` as of December 1, 2026, after the Zephyr port (:pr:`5406`), which first ships in the release
after 2.18. In 2.18 its build settings are named ``EMBUA_`` rather than
``CONFIG_EMBUA_``, the server address, user name and password are constants in the source,
and the self-call test and the jitter buffer, memory and log level settings do not exist.


What the sample does
--------------------

embedded_ua is one ANSI C file, with no console input, that needs no sound device,
filesystem or console. Its settings are compile-time macros, and it is controlled by SIP
MESSAGE requests. It:

- registers with a SIP server, with digest authentication, and refreshes and retries the
  registration,
- answers incoming calls automatically, with 180 then 200, and places calls when told to,
  up to four at a time,
- loops the audio back, so the far end hears itself: each frame the stream decodes is
  encoded and sent back,
- negotiates G.711 (PCMU and PCMA) or G.722, with RFC 4733 telephone events, and
  supports PRACK (RFC 3262), re-INVITE and UPDATE (RFC 3311) offers, and hold,
- optionally runs SIP over TLS and the media over SDES-SRTP (RFC 4568), required on every
  call when enabled.

It uses PJLIB, PJLIB-UTIL, PJSIP and PJSIP-UA, and PJMEDIA with its codecs. It does not use
PJNATH or PJSUA-LIB. The comment at the top of the file lists every feature, and its
limitations: it does not verify the TLS server's certificate, and the MESSAGE commands
are not authenticated.


Building and running it on a desktop
------------------------------------

The GNU build of pjproject builds embedded_ua with the other samples, into
``pjsip-apps/bin/samples/<target>/embedded_ua``; the CMake and Visual Studio builds
include it too. For the GNU build, see :doc:`/get-started/posix/index`.

Settings
~~~~~~~~

The settings are macros that the file defines when the build does not. Each default
follows what the libraries were built with:

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Macro
     - Meaning and default
   * - ``CONFIG_EMBUA_SIP_TRANSPORT``
     - ``SIP_UDP`` (port 55060) or ``SIP_TLS`` (port 55061, over TCP). Default:
       ``SIP_TLS`` when PJSIP has TLS (``PJSIP_HAS_TLS_TRANSPORT``) and TCP, else
       ``SIP_UDP``.
   * - ``CONFIG_EMBUA_USE_SRTP``
     - 1 for mandatory SDES-SRTP, 0 for plain RTP. Default: 1 when PJMEDIA has SRTP
       with SDES.
   * - ``CONFIG_EMBUA_AUDIO_CODEC``
     - ``CODEC_G711`` or ``CODEC_G722``. Default: G.711 if built, else G.722.
   * - ``CONFIG_EMBUA_USE_MEDIA_THREAD``
     - 1 to run the media from its own thread, 0 to run everything from one thread.
       Default: 1 when PJLIB has threads.
   * - ``CONFIG_EMBUA_USE_REGISTRATION``
     - 1 to register, 0 to be reached at the sample's own address. Default: 1.
   * - ``CONFIG_EMBUA_SIP_SERVER_IP``, ``CONFIG_EMBUA_USERNAME``,
       ``CONFIG_EMBUA_PASSWORD``
     - The SIP server and the account, as quoted strings. Default: ``"192.168.0.7"``,
       ``"bob"`` and ``"secret"``.
   * - ``CONFIG_EMBUA_JB_SIZE``
     - The jitter buffer's size in milliseconds. Default: -1, PJMEDIA's default.
   * - ``CONFIG_EMBUA_CALL_MIN_MEM``
     - The free heap a new call needs, in bytes; with less, the call is refused, an
       incoming one with 486.
       Checked only where the sample can read the free heap (Zephyr with
       ``CONFIG_SYS_HEAP_RUNTIME_STATS``). Default: 65536.
   * - ``CONFIG_EMBUA_LOG_LEVEL``
     - The log level. Default: 5, which logs every SIP message in full.
   * - ``EMBUA_SELF_CALLS``
     - Places this many calls to itself at start-up and hangs them up five seconds
       later, a test that needs no SIP server. UDP only, at most 2. Default: 0.

So by default, on a desktop built with OpenSSL, the sample registers over TLS to
192.168.0.7. Set at least the server and the account. On Zephyr the same settings are
Kconfig options (:doc:`/get-started/zephyr/configuration`).

To build with other settings, give them in ``CFLAGS``. Remove the sample's object file and
program first: the build does not track the flags, so it would keep the old object.
From the top of the pjproject tree:

.. code-block:: shell

   rm -f pjsip-apps/build/output/sample-*/embedded_ua.o pjsip-apps/bin/samples/*/embedded_ua
   make -C pjsip-apps/build samples CFLAGS="-DCONFIG_EMBUA_SIP_SERVER_IP='\"192.168.0.7\"' \
        -DCONFIG_EMBUA_USERNAME='\"alice\"' -DCONFIG_EMBUA_PASSWORD='\"secret\"'"

Running it without a SIP server
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The self-call test needs no server and no peer. Build it over UDP, without registration,
at log level 3:

.. code-block:: shell

   rm -f pjsip-apps/build/output/sample-*/embedded_ua.o pjsip-apps/bin/samples/*/embedded_ua
   make -C pjsip-apps/build samples CFLAGS="-DCONFIG_EMBUA_SIP_TRANSPORT=SIP_UDP \
        -DCONFIG_EMBUA_USE_REGISTRATION=0 -DEMBUA_SELF_CALLS=2 -DCONFIG_EMBUA_LOG_LEVEL=3"
   cd pjsip-apps/bin/samples/*/ && ./embedded_ua

The output:

.. code-block:: text

   14:05:14.744         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   14:05:14.782          embedded_ua.c !Media thread started, polling every 20 ms when idle
   14:05:14.792          embedded_ua.c !.....Call state changed to CALLING
   14:05:14.792          embedded_ua.c  Calling sip:bob@192.168.1.48:55060
   14:05:14.793          embedded_ua.c  .....Call state changed to CALLING
   14:05:14.793          embedded_ua.c  Calling sip:bob@192.168.1.48:55060
   14:05:14.793          embedded_ua.c  ......Call state changed to INCOMING
   14:05:14.793          embedded_ua.c  ......Call state changed to EARLY
   14:05:14.793          embedded_ua.c  ..Call 2 media started (160 samples/20 ms)
   14:05:14.793          embedded_ua.c  ......Call state changed to CONNECTING
   14:05:14.794          embedded_ua.c  ......Call state changed to INCOMING
   14:05:14.794          embedded_ua.c  ......Call state changed to EARLY
   14:05:14.794          embedded_ua.c  ..Call 3 media started (160 samples/20 ms)
   14:05:14.794          embedded_ua.c  ......Call state changed to CONNECTING
   14:05:14.794          embedded_ua.c  ....Call state changed to EARLY
   14:05:14.794          embedded_ua.c  ....Call state changed to CONNECTING
   14:05:14.794          embedded_ua.c  ....Call 0 media started (160 samples/20 ms)
   14:05:14.794          embedded_ua.c  ....Call state changed to CONFIRMED
   14:05:14.794          embedded_ua.c  ....Call state changed to EARLY
   14:05:14.794          embedded_ua.c  ....Call state changed to CONNECTING
   14:05:14.794          embedded_ua.c  ....Call 1 media started (160 samples/20 ms)
   14:05:14.794          embedded_ua.c  ....Call state changed to CONFIRMED
   14:05:14.794          embedded_ua.c  ..Call state changed to CONFIRMED
   14:05:14.794          embedded_ua.c  ..Call state changed to CONFIRMED
   14:05:19.800          embedded_ua.c  .....Call 2 DISCONNECTED [reason=200 (OK)]
   14:05:19.800          embedded_ua.c  .....Call 3 DISCONNECTED [reason=200 (OK)]
   14:05:19.800          embedded_ua.c  ....Call 0 DISCONNECTED [reason=603 (Decline)]
   14:05:19.800          embedded_ua.c  ....Call 1 DISCONNECTED [reason=603 (Decline)]
   14:05:19.800          embedded_ua.c  Self calls done: media ran on 4 of 4 legs

Each call takes two of the four call slots: the outgoing legs are calls 0 and 1, sent from
a second UDP port, and the incoming legs are calls 2 and 3. The address in the call URI is
the machine's own. Five seconds later the outgoing legs hang up with a BYE, so their
reason is the code they gave, 603, and the incoming legs end with the BYE's 200. The
sample keeps running until it is told to quit.

Controlling it with MESSAGE
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Send the sample a SIP MESSAGE with one of these bodies:

- ``call <uri>`` places a call to ``<uri>``,
- ``mem`` logs the pools in use, with their sizes, and on Zephyr built with
  ``CONFIG_SYS_HEAP_RUNTIME_STATS`` the C heap,
- ``quit`` ends every call, unregisters, and exits once those requests complete, or
  after five seconds.

With :doc:`pjsua </samples/pjsua>`, for example: start it with
``pjsua --null-audio --local-port=5070``, type ``i``, the sample's URI, such as
``sip:bob@127.0.0.1:55060`` for a UDP build without registration, and the command. pjsua
also sends a typing indication in a MESSAGE, which the sample logs as ignored. A call to
the sample's own URI is answered by the sample, as in the self-call test.

On Zephyr, :doc:`/get-started/zephyr/native-sim` builds the sample for Zephyr's
native simulator, and calls it from the host.


How it is structured
--------------------

PJSUA-LIB creates and connects the libraries' objects for its application. Without it,
the application does that itself, and embedded_ua shows the whole of it:

#. ``init()`` initializes PJLIB and PJLIB-UTIL, creates the SIP endpoint and the
   transport, registers the modules, creates the media endpoint, starts the media thread
   when there is one, and sends the first REGISTER.
#. ``main()`` runs the event loop until the "quit" command: it polls the SIP endpoint,
   which receives messages and runs the timers, and between polls ends the calls whose
   media failed and sends the REGISTER retries that are due.
#. The callbacks do the work: the application module receives new requests, the INVITE
   session callbacks report the call's state and the negotiated SDP.
#. On "quit", ``app_quit()`` ends the calls and unregisters, ``main()`` polls until those
   transactions complete, and ``deinit()`` destroys everything in reverse order.

The snippets below are simplified from the sample: one call at a time, G.711 over UDP, and
no SRTP or media thread. The function each comes from is named; the file has the complete
code.

Initializing the libraries
~~~~~~~~~~~~~~~~~~~~~~~~~~

The order matters: PJLIB first, then a pool factory, which every other object allocates
from, then the SIP endpoint. The endpoint owns the ioqueue, which waits for network events,
and the timer heap. Then come the transport and the modules, each a layer of the SIP stack:
the transaction layer, the user agent layer, which manages dialogs, the INVITE session
module, PRACK, and the application's own module. ``call_on_state_changed()`` and
``call_on_media_update()`` are the INVITE session callbacks, and ``mod_app`` the
application module, shown in the sections below. From ``init()``:

.. code-block:: c

   #define TRY(expr)  do { pj_status_t s_ = (expr); \
                           if (s_ != PJ_SUCCESS) return s_; } while (0)

   static pj_caching_pool cp;
   static pjsip_endpoint *endpt;
   static pjmedia_endpt *med_endpt;
   static pjmedia_event_mgr *event_mgr;
   static pj_pool_t *app_pool;

   static pj_status_t init_stack(void)
   {
       pj_sockaddr addr;
       pjsip_inv_callback inv_cb;

       TRY(pj_init());
       pj_caching_pool_init(&cp, &pj_pool_factory_default_policy, 0);
       TRY(pjlib_util_init());
       app_pool = pj_pool_create(&cp.factory, "app", 1000, 1000, NULL);

       /* The SIP endpoint, which owns the ioqueue and the timer heap */
       TRY(pjsip_endpt_create(&cp.factory, NULL, &endpt));

       /* SIP over UDP, on port 55060 of every interface */
       pj_sockaddr_init(pj_AF_INET(), &addr, NULL, 55060);
       TRY(pjsip_udp_transport_start(endpt, &addr.ipv4, NULL, 1, NULL));

       /* The modules: transactions, dialogs, INVITE sessions with their
        * callbacks, PRACK, and the application's own
        */
       TRY(pjsip_tsx_layer_init_module(endpt));
       TRY(pjsip_ua_init_module(endpt, NULL));
       pj_bzero(&inv_cb, sizeof(inv_cb));
       inv_cb.on_state_changed = &call_on_state_changed;
       inv_cb.on_media_update = &call_on_media_update;
       TRY(pjsip_inv_usage_init(endpt, &inv_cb));
       TRY(pjsip_100rel_init_module(endpt));
       TRY(pjsip_endpt_register_module(endpt, &mod_app));

       /* The media endpoint, with no thread of its own: its sockets are
        * polled through the SIP endpoint's ioqueue
        */
       TRY(pjmedia_endpt_create(&cp.factory, pjsip_endpt_get_ioqueue(endpt),
                                0, &med_endpt));
       TRY(pjmedia_codec_g711_init(med_endpt));

       /* The event manager, which the streams' events go through */
       TRY(pjmedia_event_mgr_create(app_pool, PJMEDIA_EVENT_MGR_NO_THREAD,
                                    &event_mgr));
       return PJ_SUCCESS;
   }

:cpp:any:`pjsip_inv_usage_init()` requires ``on_state_changed``; the sample also sets
``on_new_session`` and ``on_rx_offer``, which answers a new offer in a re-INVITE or UPDATE.
:cpp:any:`pjsip_100rel_init_module()` is needed even when PRACK is not wanted, because
:cpp:any:`pjsip_inv_create_uac()` attaches a PRACK handler to every outgoing session. The streams
publish events, such as RTCP feedback, through the event manager; the
``PJMEDIA_EVENT_MGR_NO_THREAD`` flag delivers them from the publisher's thread, so the
manager needs no thread either.

With a media thread, the sample instead creates the media endpoint with its own ioqueue
(``NULL``) and no worker thread, and its media thread polls that ioqueue with
:cpp:any:`pj_ioqueue_poll()`. Incoming RTP and the media clock then never wait for SIP
processing. The sample also registers a module that logs every SIP message, at priority
``PJSIP_MOD_PRIORITY_TRANSPORT_LAYER - 1``, so that it sees each message before any other
module, and adds ``MESSAGE`` to the ``Allow`` header with
:cpp:any:`pjsip_endpt_add_capability()`.

The application module and the event loop
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A module is a structure of callbacks. The application's module receives, in
``on_rx_request``, the requests that no transaction or dialog took: new INVITEs, and
MESSAGE and other requests outside a dialog. Requests inside a dialog, such as a BYE or a
re-INVITE, go to the dialog and its INVITE session. A request that no module handles is
dropped. ``on_rx_request()`` is shown below, under "Answering a call":

.. code-block:: c

   static pj_bool_t on_rx_request(pjsip_rx_data *rdata);

   static pjsip_module mod_app =
   {
       NULL, NULL,                     /* prev, next: set by PJSIP      */
       { "mod-app", 7 },               /* name                          */
       -1,                             /* id: set when registered       */
       PJSIP_MOD_PRIORITY_APPLICATION, /* priority                      */
       NULL, NULL, NULL, NULL,         /* load, start, stop, unload     */
       &on_rx_request,                 /* on_rx_request                 */
       NULL,                           /* on_rx_response                */
       NULL, NULL,                     /* on_tx_request, on_tx_response */
       NULL,                           /* on_tsx_state                  */
   };

Everything then runs from the event loop. :cpp:any:`pjsip_endpt_handle_events()` waits
for network events and timers, up to the timeout, and calls the callbacks from the thread
that called it. Without a media thread, that thread also runs the media clock:
``media_poll()``, shown under "The media clock", sends the frames that are due and returns
how long the loop may wait before the next one. From ``main()``:

.. code-block:: c

   static pj_bool_t quit;

   static void run(void)
   {
       while (!quit) {
           pj_time_val timeout;

           /* Audio first: it says how long the loop may wait */
           timeout.sec = 0;
           timeout.msec = media_poll();
           pj_time_val_normalize(&timeout);

           /* Network events and timers, waiting up to timeout */
           pjsip_endpt_handle_events(endpt, &timeout);
       }
   }

With a media thread, the loop waits up to a second, and wakes earlier for a message or a
timer. So an idle sample uses little CPU.

The media transport and SDP
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Each call needs a media transport, the RTP and RTCP sockets, and a local SDP that
describes it, before the INVITE is sent or answered. ``rem_sdp`` is the caller's offer when
answering, and ``NULL`` when making the offer; ``pool`` is the call's pool. From
``create_call()``:

.. code-block:: c

   static pjmedia_transport *med_tp;

   static pj_status_t create_media(pj_pool_t *pool,
                                   const pjmedia_sdp_session *rem_sdp,
                                   pjmedia_sdp_session **p_sdp)
   {
       pjmedia_transport_info tpinfo;

       /* RTP on port 44000, RTCP on 44001 */
       TRY(pjmedia_transport_udp_create(med_endpt, NULL, 44000, 0, &med_tp));
       pjmedia_transport_info_init(&tpinfo);
       TRY(pjmedia_transport_get_info(med_tp, &tpinfo));

       /* One audio line with the transport's address and every codec of
        * med_endpt; then the transport adds its own attributes
        */
       TRY(pjmedia_endpt_create_sdp(med_endpt, pool, 1, &tpinfo.sock_info,
                                    p_sdp));
       TRY(pjmedia_transport_media_create(med_tp, pool, 0, rem_sdp, 0));
       TRY(pjmedia_transport_encode_sdp(med_tp, pool, *p_sdp, rem_sdp, 0));
       return PJ_SUCCESS;
   }

For SRTP, the sample wraps the UDP transport in an SRTP transport with
:cpp:any:`pjmedia_transport_srtp_create()`, with SDES keying and ``PJMEDIA_SRTP_MANDATORY``.
:cpp:any:`pjmedia_transport_encode_sdp()` then adds the ``a=crypto`` lines. With an offer that
has no SRTP, creating the call's media fails, and the sample rejects the call with 488. Each call slot has its own port pair: 44000 and 44001 for the first,
44002 and 44003 for the second, and so on.

Answering a call
~~~~~~~~~~~~~~~~

An incoming INVITE reaches ``on_rx_request()``. The sample creates the call's media and
SDP, checks with :cpp:any:`pjsip_inv_verify_request()` that it can take the INVITE (its
SDP, its required extensions), creates the dialog and the INVITE session in it, and
answers with 180, then 200. ``contact`` is the sample's Contact URI, which ``init()``
builds from the machine's address. From ``on_rx_request()``:

.. code-block:: c

   static pj_str_t contact = { "<sip:bob@192.168.0.2:55060>", 27 };

   static pj_bool_t on_rx_request(pjsip_rx_data *rdata)
   {
       pjsip_method_e method = rdata->msg_info.msg->line.req.method.id;
       const pjmedia_sdp_session *offer;
       pjmedia_sdp_session *local_sdp;
       unsigned options = PJSIP_INV_SUPPORT_100REL;
       pjsip_dialog *dlg;
       pjsip_inv_session *inv;
       pjsip_tx_data *tdata = NULL;
       pj_status_t status;

       if (method != PJSIP_INVITE_METHOD) {
           if (method != PJSIP_ACK_METHOD)
               pjsip_endpt_respond(endpt, NULL, rdata, PJSIP_SC_BAD_REQUEST,
                                   NULL, NULL, NULL, NULL);
           return PJ_TRUE;
       }

       /* The caller's offer, NULL if the INVITE has no SDP */
       offer = pjsip_rdata_get_sdp_info(rdata)->sdp;
       if (create_media(app_pool, offer, &local_sdp) != PJ_SUCCESS) {
           pjsip_endpt_respond(endpt, NULL, rdata, PJSIP_SC_NOT_ACCEPTABLE_HERE,
                               NULL, NULL, NULL, NULL);
           return PJ_TRUE;
       }

       /* Can we take this INVITE? If not, tdata is the rejection */
       if (pjsip_inv_verify_request(rdata, &options, local_sdp, NULL, endpt,
                                    &tdata) != PJ_SUCCESS)
       {
           if (tdata)
               pjsip_endpt_send_response2(endpt, rdata, tdata, NULL, NULL);
           else
               pjsip_endpt_respond_stateless(endpt, rdata,
                                             PJSIP_SC_INTERNAL_SERVER_ERROR,
                                             NULL, NULL, NULL);
           return PJ_TRUE;
       }

       /* The dialog, then the INVITE session in it */
       status = pjsip_dlg_create_uas_and_inc_lock(pjsip_ua_instance(), rdata,
                                                  &contact, &dlg);
       if (status == PJ_SUCCESS) {
           status = pjsip_inv_create_uas(dlg, rdata, local_sdp, options, &inv);
           pjsip_dlg_dec_lock(dlg);
       }
       if (status != PJ_SUCCESS) {
           pjsip_endpt_respond(endpt, NULL, rdata,
                               PJSIP_SC_INTERNAL_SERVER_ERROR,
                               NULL, NULL, NULL, NULL);
           return PJ_TRUE;
       }

       /* Ring, then answer */
       status = pjsip_inv_initial_answer(inv, rdata, PJSIP_SC_RINGING,
                                         NULL, NULL, &tdata);
       if (status == PJ_SUCCESS)
           status = pjsip_inv_send_msg(inv, tdata);
       if (status == PJ_SUCCESS)
           status = pjsip_inv_answer(inv, PJSIP_SC_OK, NULL, NULL, &tdata);
       if (status == PJ_SUCCESS)
           status = pjsip_inv_send_msg(inv, tdata);
       if (status != PJ_SUCCESS) {
           /* Else the caller retransmits the INVITE until it times out */
           if (inv->invite_tsx && inv->invite_tsx->status_code < 200)
               pjsip_dlg_respond(inv->dlg, rdata,
                                 PJSIP_SC_INTERNAL_SERVER_ERROR,
                                 NULL, NULL, NULL);
           pjsip_inv_terminate(inv, PJSIP_SC_INTERNAL_SERVER_ERROR, PJ_FALSE);
       }

       return PJ_TRUE;
   }

:cpp:any:`pjsip_dlg_create_uas_and_inc_lock()` returns the dialog locked, so that no other
thread can destroy it before the session holds it; :cpp:any:`pjsip_dlg_dec_lock()` releases
it, and destroys a dialog left with no session and no transaction. The sample keeps its call state in the
session's ``mod_data[mod_app.id]``, which every callback reads back.

The sample handles a MESSAGE in the same callback: it answers 200 with
:cpp:any:`pjsip_endpt_respond()`, which responds in a transaction, so that a
retransmitted MESSAGE is absorbed by the transaction rather than placing a second call.

Making a call
~~~~~~~~~~~~~

An outgoing call needs the media and SDP first, then a client dialog, the credentials for
a 401 or 407 challenge, and the INVITE session. ``init_cred()`` is used again for the
registration. From ``make_call()``:

.. code-block:: c

   static void init_cred(pjsip_cred_info *cred)
   {
       pj_bzero(cred, sizeof(*cred));
       cred->realm = pj_str("*");          /* any realm */
       cred->scheme = pj_str("digest");
       cred->username = pj_str("bob");
       cred->data_type = PJSIP_CRED_DATA_PLAIN_PASSWD;
       cred->data = pj_str("secret");
   }

   static pj_status_t make_call(const pj_str_t *dst_uri)
   {
       pj_str_t local_uri = pj_str("sip:bob@192.168.0.7");
       pjsip_cred_info cred;
       pjmedia_sdp_session *local_sdp;
       pjsip_dialog *dlg;
       pjsip_inv_session *inv;
       pjsip_tx_data *tdata;
       pj_status_t status;

       TRY(create_media(app_pool, NULL, &local_sdp));
       TRY(pjsip_dlg_create_uac(pjsip_ua_instance(), &local_uri, &contact,
                                dst_uri, NULL, &dlg));

       /* Answers a 401 or 407 challenge to the INVITE */
       init_cred(&cred);
       pjsip_auth_clt_set_credentials(&dlg->auth_sess, 1, &cred);

       status = pjsip_inv_create_uac(dlg, local_sdp, PJSIP_INV_SUPPORT_100REL,
                                     &inv);
       if (status != PJ_SUCCESS) {
           pjsip_dlg_terminate(dlg);
           return status;
       }

       /* From here the session owns the dialog */
       status = pjsip_inv_invite(inv, &tdata);
       if (status == PJ_SUCCESS)
           status = pjsip_inv_send_msg(inv, tdata);
       return status;
   }

The session reports the call's progress to ``on_state_changed``: CALLING, EARLY when a
provisional response arrives, CONNECTING on the 200, CONFIRMED once the ACK is sent, and
DISCONNECTED at the end. On DISCONNECTED the sample releases the call: it destroys the
stream, closes the media transport and releases the call's pool. To end a call, it calls
:cpp:any:`pjsip_inv_end_session()`, which gives a CANCEL, a final response or a BYE
depending on the state, and sends the result with :cpp:any:`pjsip_inv_send_msg()`.

Starting the media stream
~~~~~~~~~~~~~~~~~~~~~~~~~

When the offer and the answer have been exchanged, the session calls
``on_media_update``. The sample then starts the media transport, builds the stream's
settings from the two SDPs, and creates and starts the stream. From
``call_on_media_update()``:

.. code-block:: c

   static pjmedia_stream *stream;
   static pjmedia_port *stream_port;

   static void call_on_media_update(pjsip_inv_session *inv, pj_status_t status)
   {
       const pjmedia_sdp_session *local_sdp, *remote_sdp;
       pjmedia_stream_info si;

       if (status != PJ_SUCCESS)
           return;

       pjmedia_sdp_neg_get_active_local(inv->neg, &local_sdp);
       pjmedia_sdp_neg_get_active_remote(inv->neg, &remote_sdp);

       /* Start the transport: SRTP takes the negotiated keys here */
       status = pjmedia_transport_media_start(med_tp, inv->pool_prov,
                                              local_sdp, remote_sdp, 0);

       /* The codec, the addresses and the payload types, from the SDP */
       if (status == PJ_SUCCESS)
           status = pjmedia_stream_info_from_sdp(&si, inv->pool_prov, med_endpt,
                                                 local_sdp, remote_sdp, 0);
       if (status == PJ_SUCCESS)
           status = pjmedia_stream_create(med_endpt, NULL, &si, med_tp, NULL,
                                          &stream);
       if (status == PJ_SUCCESS)
           status = pjmedia_stream_start(stream);
       if (status == PJ_SUCCESS)
           status = pjmedia_stream_get_port(stream, &stream_port);
   }

The callback runs again for each new offer and answer, after a re-INVITE or an UPDATE,
so the sample first destroys the previous stream; it keeps the media transport. When the
negotiation fails, the sample keeps the current media, and ends a call that has none yet.
It does not end the call inside the callback, which can run while the INVITE is still
being answered: it marks the call, and the event loop ends it. The sample also limits the
stream's frames per packet to what its buffer holds, 20 ms, when the far end asks for a
longer ``a=ptime``.

The media clock
~~~~~~~~~~~~~~~

The stream is a media port: :cpp:any:`pjmedia_port_get_frame()` takes one frame of decoded
audio out of its jitter buffer, and :cpp:any:`pjmedia_port_put_frame()` encodes a frame and
sends it. Something has to call them once per frame. In PJSUA-LIB the sound device does,
through the conference bridge; embedded_ua has no sound device, so its media clock does,
and passes each frame received straight back. From ``media_poll()``:

.. code-block:: c

   static void media_tick(void)
   {
       pj_int16_t buf[160];        /* 20 ms of audio at 8 kHz */
       pjmedia_frame frame;

       /* Decoded audio from the far end, out of the jitter buffer... */
       frame.buf = buf;
       frame.size = sizeof(buf);
       frame.type = PJMEDIA_FRAME_TYPE_AUDIO;
       if (pjmedia_port_get_frame(stream_port, &frame) != PJ_SUCCESS) {
           frame.type = PJMEDIA_FRAME_TYPE_NONE;
           frame.size = 0;
       }

       /* ...encoded and sent back to it */
       pjmedia_port_put_frame(stream_port, &frame);
   }

``media_poll()`` keeps, for each call, the time its next frame is due, one ptime after the
last, from :cpp:any:`pj_get_timestamp()`. It sends every frame that is due, and returns the
time until the next one. When the loop falls behind, it sends one frame and comes back
2 ms later, so the stream catches up gradually without drifting. With a media thread, the
thread runs ``media_poll()`` and polls the media ioqueue, and a mutex guards the streams
against the SIP thread, which creates and destroys streams in the callbacks. A
device with a sound card would instead connect the stream to the sound device, with a
sound device port (:doc:`/api/pjmedia/features`).

Registering
~~~~~~~~~~~

The registration client sends the REGISTER, answers the server's challenge with the
credentials, and refreshes the registration before it expires. ``contact`` and
``init_cred()`` are the ones above. From ``init()`` and ``send_register()``:

.. code-block:: c

   static pjsip_regc *regc;

   static void on_reg(struct pjsip_regc_cbparam *param)
   {
       PJ_LOG(3, ("app", "REGISTER status: %d", param->code));
   }

   static pj_status_t start_registration(void)
   {
       pj_str_t registrar = pj_str("sip:192.168.0.7");
       pj_str_t aor = pj_str("sip:bob@192.168.0.7");
       pjsip_cred_info cred;
       pjsip_tx_data *tdata;

       TRY(pjsip_regc_create(endpt, NULL, &on_reg, &regc));
       TRY(pjsip_regc_init(regc, &registrar, &aor, &aor, 1, &contact, 300));
       init_cred(&cred);
       TRY(pjsip_regc_set_credentials(regc, 1, &cred));

       TRY(pjsip_regc_register(regc, PJ_TRUE, &tdata));
       return pjsip_regc_send(regc, tdata);
   }

After a success, :cpp:any:`pjsip_regc_register()` with ``autoreg`` ``PJ_TRUE`` refreshes
the registration by itself. After a failure it does nothing more, so the sample's callback
schedules a retry ten seconds later, which the event loop sends. Over TLS, the sample also
watches the transport's state, with :cpp:any:`pjsip_tpmgr_set_state_cb()`, chaining the
callback it replaces: when the connection that carries the registration drops, it
releases it with :cpp:any:`pjsip_regc_release_transport()` and registers again over a new
connection. That connection is also how the server reaches the sample: without a
certificate of its own, the sample's TLS transport cannot accept connections.

Shutting down
~~~~~~~~~~~~~

On "quit", ``app_quit()`` ends every call with :cpp:any:`pjsip_inv_end_session()`, sends
the un-REGISTER with :cpp:any:`pjsip_regc_unregister()`, and stops the event loop. Those
requests still need their responses, so ``main()`` polls again until every call is
DISCONNECTED and the un-REGISTER is answered, for at most five seconds. ``deinit()`` then
destroys everything in the reverse order of its creation: the media thread, each call's
stream, transport and pool, the registration client, the event manager, the codec, the
media endpoint, the SIP endpoint, the application pool, the pool factory, and finally
PJLIB with :cpp:any:`pj_shutdown()`.


Porting it to another target
----------------------------

The sample is written to port: the only platform-specific code is the log output on
Zephyr (:cpp:any:`pj_log_set_log_func()`) and ``heap_free()``, which reads the free heap
for the check before a new call. It can run in one thread, and without TCP, with SIP over UDP
alone. Its memory comes from pools, created from one pool factory. For the Zephyr build, with its memory footprint and configuration, see
:doc:`/get-started/zephyr/index`; to port PJSIP itself to a new platform, see
:doc:`/guides/porting/index`.


Where to go next
----------------

- The concepts behind each step: :doc:`/api/pjsip/features` (the endpoint, modules,
  transactions, dialogs and the INVITE session) and :doc:`/api/pjmedia/features` (media
  ports, streams, media transports and the clock).
- Smaller programs on each library, each built and run: :doc:`/api/pjsip/using` and
  :doc:`/api/pjmedia/using`.
- The other samples on the lower layers: :doc:`/api/pjsip/samples`, among them
  ``simpleua.c``, a user agent with a sound device and video.
