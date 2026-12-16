Making and Receiving Calls with PJSUA-LIB
=========================================

A call is one SIP INVITE session of a PJSUA-LIB application, with its audio, video and
text streams, identified by a :cpp:any:`pjsua_call_id`. This page explains how to make
and answer calls, follow their states, hang them up, and connect their audio, in C. It
is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, and applies to the current
PJSIP release; a feature added recently says which release added it.

.. contents:: Table of Contents
    :depth: 2


The call callbacks
------------------

Every call belongs to an account (see :doc:`/pjsua-lib/accounts`). The application
receives the events of all its calls in the callbacks of :cpp:any:`pjsua_callback`,
set in :cpp:any:`pjsua_config::cb` before :cpp:any:`pjsua_init()`, each with the ID
of the call. Nearly every application sets these three:

- :cpp:any:`pjsua_callback::on_incoming_call`: a new incoming call. Without it,
  PJSUA-LIB rejects every incoming call with 480 Temporarily Unavailable.
- :cpp:any:`pjsua_callback::on_call_state`: the call's state has changed.
- :cpp:any:`pjsua_callback::on_call_media_state`: the call's media has changed.

The other callbacks are covered where they are used:

- DTMF, transfer, redirection, and the offers and answers of re-INVITE and UPDATE:
  :doc:`call-control`.
- The streams of a call, :cpp:any:`pjsua_callback::on_stream_precreate`,
  :cpp:any:`pjsua_callback::on_stream_created2` and
  :cpp:any:`pjsua_callback::on_stream_destroyed`: :doc:`/pjsua-lib/media/audio-media`.
- Video events, :cpp:any:`pjsua_callback::on_call_media_event`:
  :doc:`/pjsua-lib/media/video-media`.
- Real-time text, :cpp:any:`pjsua_callback::on_call_rx_text`:
  :doc:`/guides/media/real-time-text`.
- Instant messages and typing indications inside a call: :doc:`/pjsua-lib/presence-messaging`.
- The media transport of a call, :cpp:any:`pjsua_callback::on_create_media_transport`:
  :doc:`/guides/media/media-transport-adapter`.

The callbacks run in the library's threads, the worker thread by default (see
:doc:`/pjsua-lib/concepts/programming-guidelines`).


Making a call
-------------

:cpp:any:`pjsua_call_make_call()` makes a call from an account to a destination URI:

.. code-block:: c

   /* Make an audio-only call from an account, with an extra header */
   pj_status_t call_with_header(pjsua_acc_id acc_id, pjsua_call_id *p_call_id)
   {
       pj_str_t uri = pj_str("sip:bob@example.com");
       pjsua_call_setting call_opt;
       pjsua_msg_data msg_data;
       pjsip_generic_string_hdr hdr;
       pj_str_t hname = pj_str("X-Ticket");
       pj_str_t hvalue = pj_str("4512");

       pjsua_call_setting_default(&call_opt);
       call_opt.vid_cnt = 0;
       call_opt.txt_cnt = 0;

       pjsua_msg_data_init(&msg_data);
       pjsip_generic_string_hdr_init2(&hdr, &hname, &hvalue);
       pj_list_push_back(&msg_data.hdr_list, &hdr);

       return pjsua_call_make_call(acc_id, &uri, &call_opt, NULL, &msg_data,
                                   p_call_id);
   }

The destination may be a SIP or SIPS URI, or a name-addr such as
``"Bob <sip:bob@example.com;transport=tcp>"``. The account's settings decide the rest:
the From URI, the proxies, the credentials and the transport (see
:doc:`/pjsua-lib/accounts`).

The call setting, a :cpp:any:`pjsua_call_setting`, says which media the call offers.
:cpp:any:`pjsua_call_setting_default()` fills it with the default, which a NULL setting
also gives:

- :cpp:any:`pjsua_call_setting::aud_cnt`: 1 audio stream.
- :cpp:any:`pjsua_call_setting::vid_cnt`: 1 video stream when PJSIP is built with video,
  otherwise 0 (see :doc:`/pjsua-lib/media/video-media`).
- :cpp:any:`pjsua_call_setting::txt_cnt`: 1 real-time text stream, since 2.16
  (:pr:`4344`).

Set a count to 0 to leave that media out, as above for an audio-only call. The other
arguments:

- ``user_data``: a pointer that the application attaches to the call, read with
  :cpp:any:`pjsua_call_get_user_data()`.
- ``msg_data``, a :cpp:any:`pjsua_msg_data`: headers and a body to add to the INVITE,
  such as the header above.
- :cpp:any:`pjsua_call_setting::custom_call_id`: a Call-ID chosen by the application
  instead of a random one, since 2.15 (:pr:`4052`). The application must keep it unique.

:cpp:any:`pjsua_call_make_call()` returns once the INVITE is sent, with the call's ID;
the progress of the call is then reported in
:cpp:any:`pjsua_callback::on_call_state`. It returns an error if the call cannot be
made: for example if the URI is invalid, or ``PJ_ETOOMANY`` if the application already
has the maximum number of calls, :cpp:any:`pjsua_config::max_calls`, 4 by default (see
:doc:`/pjsua-lib/initialization`).


Receiving a call
----------------

An incoming call is reported in :cpp:any:`pjsua_callback::on_incoming_call`, with the
account that it is for (see :doc:`/pjsua-lib/accounts` for how the account is chosen),
the new call's ID, and the INVITE request. The application answers the call with
:cpp:any:`pjsua_call_answer2()`, there or later:

.. code-block:: c

   static void on_incoming_call(pjsua_acc_id acc_id, pjsua_call_id call_id,
                                pjsip_rx_data *rdata)
   {
       pjsua_call_info ci;

       PJ_UNUSED_ARG(acc_id);
       pjsua_call_get_info(call_id, &ci);
       printf("Call from %.*s, sent from %s:%d\n",
              (int)ci.remote_info.slen, ci.remote_info.ptr,
              rdata->pkt_info.src_name, rdata->pkt_info.src_port);

       pjsua_call_answer2(call_id, NULL, PJSIP_SC_RINGING, NULL, NULL);
   }

``rdata`` holds the INVITE: its parsed message in ``rdata->msg_info.msg``, and the
address it came from in ``rdata->pkt_info``. It is valid only during the callback.
:cpp:any:`pjsua_call_get_info()` gives the caller's URI,
:cpp:any:`pjsua_call_info::remote_info`, and the other details of the call.

PJSUA-LIB has already answered the INVITE with 100 Trying. The status code given to
:cpp:any:`pjsua_call_answer2()` decides what follows:

- **180 Ringing** (``PJSIP_SC_RINGING``): the call rings, and the application answers it
  later, when the user accepts it, with another :cpp:any:`pjsua_call_answer2()`.
- **183 Session Progress** (``PJSIP_SC_PROGRESS``): the answer carries SDP, so the media
  starts before the call is answered: early media, such as a ringback tone or an
  announcement.
- **200 OK**: the call is answered.
- **A 3xx to 6xx code**: the call is rejected, for example with 486 Busy Here or 603
  Decline.

A call setting is applied only once: the first one given with a 1xx or 2xx answer. A
later one that differs is ignored, with a warning in the log. So ring with a NULL
setting, as above, and give the setting with the 200 OK; a setting given with the 180
would apply to the 200 as well. A 183 or 200 without a setting uses the default one.
:cpp:any:`pjsua_call_answer()` is :cpp:any:`pjsua_call_answer2()` with a NULL setting.

If the application already has the maximum number of calls, PJSUA-LIB rejects a new one
with 486 Busy Here, without calling :cpp:any:`pjsua_callback::on_incoming_call`.


Call states
-----------

:cpp:any:`pjsua_callback::on_call_state` reports each change of the call's state,
:cpp:any:`pjsua_call_info::state`:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - State
     - Meaning
   * - ``PJSIP_INV_STATE_CALLING``
     - Outgoing call: the INVITE has been sent.
   * - ``PJSIP_INV_STATE_INCOMING``
     - Incoming call: the INVITE has been received and not answered yet.
   * - ``PJSIP_INV_STATE_EARLY``
     - A provisional response with a tag, such as 180 Ringing or 183 Session Progress,
       has been sent or received.
   * - ``PJSIP_INV_STATE_CONNECTING``
     - The 200 OK has been sent or received, and the ACK has not been received or sent
       yet.
   * - ``PJSIP_INV_STATE_CONFIRMED``
     - The call is established.
   * - ``PJSIP_INV_STATE_DISCONNECTED``
     - The call has ended, or was never established.

An incoming call is already INCOMING when :cpp:any:`pjsua_callback::on_incoming_call`
is called: PJSUA-LIB sends the 100 Trying before it reports the call, so
:cpp:any:`pjsua_callback::on_call_state` is not called for that state. (In PJSUA2, the
incoming call is created earlier, and its INCOMING state is reported.)

:cpp:any:`pjsua_call_info` also holds the last status code of the call,
:cpp:any:`pjsua_call_info::last_status`, and its reason phrase, ``last_status_text``; in
the DISCONNECTED state they say why the call ended, such as 486 Busy Here, or 408
Request Timeout when the INVITE got no response. Other fields: ``role``
(``PJSIP_ROLE_UAC`` for the caller), ``local_info`` and ``remote_info``,
``local_contact`` and ``remote_contact``, ``call_id`` (the Call-ID),
``connect_duration`` and ``total_duration``, and the media, ``media``. Its strings are
kept in the structure itself, so a copy of the structure stays valid after the call
ends.

This program calls its own address twice. The first call rings for a second before the
other end answers it; the caller hangs up a second later. The second call is rejected
as busy. The incoming call callback answers 180 Ringing, and ``main()`` answers 200 OK
a second later:

.. code-block:: c

   #include <pjsua-lib/pjsua.h>
   #include <stdio.h>

   #define THIS_FILE   "call_demo.c"

   /* Log the error and clean up if a call to the library fails */
   #define CHECK(expr) \
       do { \
           status = (expr); \
           if (status != PJ_SUCCESS) { \
               pjsua_perror(THIS_FILE, #expr, status); \
               goto on_return; \
           } \
       } while (0)

   /* Set in the callbacks, read by main() */
   static volatile pjsip_inv_state out_state = PJSIP_INV_STATE_NULL;
   static volatile pjsua_call_id ringing_call = PJSUA_INVALID_ID;
   static volatile pj_bool_t busy = PJ_FALSE;

   /* Ring, and let main() answer; or reject the call as busy */
   static void on_incoming_call(pjsua_acc_id acc_id, pjsua_call_id call_id,
                                pjsip_rx_data *rdata)
   {
       pjsua_call_info ci;

       PJ_UNUSED_ARG(acc_id);
       PJ_UNUSED_ARG(rdata);
       pjsua_call_get_info(call_id, &ci);
       printf("Incoming call from %.*s\n",
              (int)ci.remote_info.slen, ci.remote_info.ptr);

       if (busy) {
           pjsua_call_answer2(call_id, NULL, PJSIP_SC_BUSY_HERE, NULL, NULL);
       } else {
           pjsua_call_answer2(call_id, NULL, PJSIP_SC_RINGING, NULL, NULL);
           ringing_call = call_id;
       }
   }

   static void on_call_state(pjsua_call_id call_id, pjsip_event *e)
   {
       pjsua_call_info ci;
       pj_bool_t outgoing;

       PJ_UNUSED_ARG(e);
       pjsua_call_get_info(call_id, &ci);
       outgoing = (ci.role == PJSIP_ROLE_UAC);

       printf("Call %d (%s): %.*s", call_id,
              outgoing ? "outgoing" : "incoming",
              (int)ci.state_text.slen, ci.state_text.ptr);
       if (ci.last_status != 0)
           printf(", last status %d %.*s", ci.last_status,
                  (int)ci.last_status_text.slen, ci.last_status_text.ptr);
       printf("\n");

       if (outgoing)
           out_state = ci.state;
   }

   /* Connect the call's audio to the sound device when media is active */
   static void on_call_media_state(pjsua_call_id call_id)
   {
       pjsua_call_info ci;
       unsigned i;

       pjsua_call_get_info(call_id, &ci);
       for (i = 0; i < ci.media_cnt; ++i) {
           if (ci.media[i].type == PJMEDIA_TYPE_AUDIO &&
               ci.media[i].status == PJSUA_CALL_MEDIA_ACTIVE)
           {
               pjsua_conf_port_id slot = ci.media[i].stream.aud.conf_slot;

               pjsua_conf_connect(slot, 0);
               pjsua_conf_connect(0, slot);
           }
       }
   }

   /* Wait up to 5 seconds for the outgoing call to reach a state */
   static pj_bool_t wait_for_state(pjsip_inv_state state)
   {
       int i;

       for (i = 0; i < 500 && out_state != state; ++i)
           pj_thread_sleep(10);
       return out_state == state;
   }

   /* Wait up to 5 seconds for every call to end */
   static void wait_for_no_call(void)
   {
       int i;

       for (i = 0; i < 500 && pjsua_call_get_count() > 0; ++i)
           pj_thread_sleep(10);
   }

   int main(void)
   {
       pjsua_config cfg;
       pjsua_logging_config log_cfg;
       pjsua_transport_config tp_cfg;
       pjsua_transport_id tp_id;
       pjsua_acc_id acc_id;
       pjsua_call_setting call_opt;
       pjsua_call_id call_id;
       pj_str_t uri = pj_str("sip:127.0.0.1:50060");
       int i;
       pj_status_t status;

       if (pjsua_create() != PJ_SUCCESS)
           return 1;

       pjsua_config_default(&cfg);
       cfg.cb.on_incoming_call = &on_incoming_call;
       cfg.cb.on_call_state = &on_call_state;
       cfg.cb.on_call_media_state = &on_call_media_state;
       pjsua_logging_config_default(&log_cfg);
       /* Short output for the sample; the default, 4, aids troubleshooting */
       log_cfg.console_level = 2;
       CHECK( pjsua_init(&cfg, &log_cfg, NULL) );

       pjsua_transport_config_default(&tp_cfg);
       tp_cfg.port = 50060;
       CHECK( pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, &tp_id) );

       CHECK( pjsua_start() );
       CHECK( pjsua_acc_add_local(tp_id, PJ_TRUE, &acc_id) );

       /* Audio-only calls */
       pjsua_call_setting_default(&call_opt);
       call_opt.vid_cnt = 0;
       call_opt.txt_cnt = 0;

       /* The first call rings for a second, is answered, and the caller
        * hangs up a second later
        */
       CHECK( pjsua_call_make_call(acc_id, &uri, &call_opt, NULL, NULL,
                                   &call_id) );
       for (i = 0; i < 500 && ringing_call == PJSUA_INVALID_ID; ++i)
           pj_thread_sleep(10);
       if (ringing_call != PJSUA_INVALID_ID) {
           pj_thread_sleep(1000);
           pjsua_call_answer2(ringing_call, &call_opt, PJSIP_SC_OK, NULL, NULL);
       }
       if (wait_for_state(PJSIP_INV_STATE_CONFIRMED)) {
           pj_thread_sleep(1000);
           pjsua_call_hangup(call_id, 0, NULL, NULL);
       }
       wait_for_no_call();

       /* The second call is rejected as busy */
       busy = PJ_TRUE;
       CHECK( pjsua_call_make_call(acc_id, &uri, &call_opt, NULL, NULL, NULL) );
       wait_for_no_call();

   on_return:
       pjsua_destroy();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

It is built like the program in :doc:`/pjsua-lib/getting-started`, and uses port 50060
for the same reason. Its output:

.. code-block:: text

   11:44:21.086         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   11:44:21.087         sip_endpoint.c  .Creating endpoint instance...
   11:44:21.087                  pjlib  .select() I/O Queue created (0x613d8cc421c8)
   11:44:21.087         sip_endpoint.c  .Module "mod-msg-print" registered
   11:44:21.087        sip_transport.c  .Transport manager created.
   11:44:21.087           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0 (outgoing): CALLING
   Incoming call from <sip:192.168.1.19>
   Call 1 (incoming): EARLY, last status 180 Ringing
   Call 0 (outgoing): EARLY, last status 180 Ringing
   Call 1 (incoming): CONNECTING, last status 200 OK
   Call 0 (outgoing): CONNECTING, last status 200 OK
   Call 0 (outgoing): CONFIRMED, last status 200 OK
   Call 1 (incoming): CONFIRMED, last status 200 OK
   Call 0 (outgoing): DISCONNECTED, last status 200 OK
   Call 1 (incoming): DISCONNECTED, last status 200 Normal call clearing
   Call 2 (outgoing): CALLING
   Incoming call from <sip:192.168.1.19>
   Call 3 (incoming): DISCONNECTED, last status 486 Busy Here
   Call 2 (outgoing): DISCONNECTED, last status 486 Busy Here

The library's lines at the top are logged by :cpp:any:`pjsua_create()`, before the log
level is applied. In the rest:

- Calls 0 and 1 are the two ends of the first call, and calls 2 and 3 of the second.
- The incoming call's first reported state is EARLY, once the 180 Ringing is sent; it
  was INCOMING in :cpp:any:`pjsua_callback::on_incoming_call`, as explained above.
- The caller hangs up with a BYE: its last status is the 200 OK answering the BYE, while
  the other end received the BYE, "Normal call clearing".
- The rejected call goes straight to DISCONNECTED, with 486 Busy Here on both ends.
- The caller's URI is the local account's, which has the transport's address, here a
  LAN address, and no port: PJSIP leaves the port out of the URIs in the From and To
  headers, as RFC 3261 says.


Hanging up
----------

:cpp:any:`pjsua_call_hangup()` ends a call in the way that fits its state:

- an outgoing call not answered yet is cancelled (CANCEL);
- an incoming call not answered yet is rejected, with the status code given, or 603
  Decline when it is 0;
- an established call is ended with a BYE.

:cpp:any:`pjsua_call_hangup_all()` hangs up every call, and :cpp:any:`pjsua_destroy()`
hangs up the calls that are left.

However it ends, the call is reported DISCONNECTED in
:cpp:any:`pjsua_callback::on_call_state`. The call ID is no longer valid once that
callback returns: the functions given it fail, or act on another call, since the ID may
be given to a new call. So forget the ID in that callback, as the program above does by
waiting for :cpp:any:`pjsua_call_get_count()` to reach 0.
:cpp:any:`pjsua_call_is_active()` tells whether an ID is in use, and
:cpp:any:`pjsua_enum_calls()` lists the calls.


The call's media
----------------

:cpp:any:`pjsua_callback::on_call_media_state` reports each change of the call's media:
when the media starts, when the call is put on hold or resumed, and when a re-INVITE or
UPDATE changes the media. :cpp:any:`pjsua_call_info::media` lists the call's
``media_cnt`` streams, each a :cpp:any:`pjsua_call_media_info` with its type,
direction and status:

- ``PJSUA_CALL_MEDIA_NONE``: the stream is not used.
- ``PJSUA_CALL_MEDIA_ACTIVE``: the stream is running.
- ``PJSUA_CALL_MEDIA_LOCAL_HOLD``: this side has put the call on hold.
- ``PJSUA_CALL_MEDIA_REMOTE_HOLD``: the other side has put the call on hold.
- ``PJSUA_CALL_MEDIA_ERROR``: the stream failed, for example when ICE negotiation
  failed.

The audio of a call goes nowhere until the application connects it. An active audio
stream has a port in the conference bridge,
:cpp:any:`pjsua_call_media_info::stream`\ ``.aud.conf_slot``, which the application
connects with :cpp:any:`pjsua_conf_connect()` to the sound device (slot 0), a file
player or recorder, or other calls, as the program above does with the sound device.
:cpp:any:`pjsua_call_info::media_status` and :cpp:any:`pjsua_call_info::conf_slot`, and
:cpp:any:`pjsua_call_get_conf_port()`, give the same for the first audio stream, which
is enough for calls with one. Media can be active before the call is established, with
early media (183 Session Progress), and an established call can have no active media.

When the media stops, for example on hold, its connections are removed with it, so the
application does not disconnect them. When it is active again,
:cpp:any:`pjsua_callback::on_call_media_state` is called again, and the application
connects it again. See :doc:`/pjsua-lib/media/audio-media` for connecting audio, and
:doc:`/pjsua-lib/media/video-media` for video calls.


Setting the media direction
---------------------------

Each stream is negotiated as ``sendrecv`` by default. To offer or answer another
direction, set ``PJSUA_CALL_SET_MEDIA_DIR`` in :cpp:any:`pjsua_call_setting::flag` and
give the direction of each stream in :cpp:any:`pjsua_call_setting::media_dir`, since 2.12
(:pr:`2705`). It works wherever a call setting is given: in
:cpp:any:`pjsua_call_make_call()`, :cpp:any:`pjsua_call_answer2()`,
:cpp:any:`pjsua_call_reinvite2()` and :cpp:any:`pjsua_call_update2()`, and in the
``opt`` argument of :cpp:any:`pjsua_callback::on_call_rx_offer` and
:cpp:any:`pjsua_callback::on_call_rx_reinvite`. For example, a receive-only call:

.. code-block:: c

   pj_str_t uri = pj_str("sip:bob@example.com");
   pjsua_call_setting call_opt;
   pjsua_call_id call_id;

   pjsua_call_setting_default(&call_opt);
   call_opt.flag |= PJSUA_CALL_SET_MEDIA_DIR;
   call_opt.media_dir[0] = PJMEDIA_DIR_DECODING;   /* audio: recvonly */
   pjsua_call_make_call(acc_id, &uri, &call_opt, NULL, NULL, &call_id);

- The direction applies to the later offers and answers of the call, and can only be
  narrowed: a stream set to ``PJMEDIA_DIR_ENCODING`` (sendonly) can become inactive, but
  not ``sendrecv`` again.
- Each entry of ``media_dir`` is for the stream at the same index in
  :cpp:any:`pjsua_call_info::prov_media`. In an offer that adds streams, such as the
  first one, the new audio streams come first, then the video ones: for two audio
  streams and one video stream, ``media_dir[0]`` and ``media_dir[1]`` are for the audio
  and ``media_dir[2]`` for the video.
- An inactive stream (``PJMEDIA_DIR_NONE``, ``a=inactive``) stays negotiated, and RTCP
  still flows. A stream left out with a count of 0 is disabled instead: its m-line has
  port 0, and it has no RTP or RTCP.
- To put a call on hold, use :cpp:any:`pjsua_call_set_hold2()` (see
  :doc:`call-control`) rather than ``media_dir``.


The account's call settings
---------------------------

:cpp:any:`pjsua_acc_config` holds the settings of the account's calls:

- :cpp:any:`pjsua_acc_config::call_hold_type`: how the call is put on hold, with
  ``a=sendonly`` as RFC 3264 says (``PJSUA_CALL_HOLD_TYPE_RFC3264``, the default), or
  with ``c=0.0.0.0`` for old peers (``PJSUA_CALL_HOLD_TYPE_RFC2543``).
- :cpp:any:`pjsua_acc_config::require_100rel`: reliable provisional responses (100rel
  and PRACK, RFC 3262); not used by default.
- :cpp:any:`pjsua_acc_config::use_timer` and :cpp:any:`pjsua_acc_config::timer_setting`:
  session timers (RFC 4028), which refresh the call to detect a peer that has gone;
  optional by default, with an interval of 1800 seconds and a minimum of 90.
- :cpp:any:`pjsua_acc_config::use_siprec`: accepting SIPREC recording sessions
  (RFC 7866), since 2.16 (:pr:`4132`); inactive by default.
- :cpp:any:`pjsua_acc_config::media_app_managed`: the application builds and handles the
  SDP of the account's calls itself, for example in a back-to-back user agent, since 2.18
  (:pr:`5255`).

:cpp:any:`pjsua_acc_config_default()` takes ``require_100rel``, ``use_timer``,
``timer_setting`` and ``use_siprec`` from the same fields of :cpp:any:`pjsua_config`,
which set them for every account.

Next, :doc:`call-control` explains how to hold, transfer and send DTMF in a call.
