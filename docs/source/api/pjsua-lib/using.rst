Using PJSUA-LIB in an Application
=================================

PJSUA-LIB is PJSIP's high-level C API for SIP user agents. This page explains how to
build with it, shows a complete program, and gives the rules for using it. It applies to
C and C++ applications on PJSUA-LIB; applications on PJSUA2 use the same library through
its C++ API (see :doc:`/pjsua2/intro`). The :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`
explains each task in more detail.

PJSUA-LIB is built with the rest of PJSIP; follow the steps for your target platform in
the Get Started section, starting from :doc:`/get-started/guidelines-platform`. It needs
all of PJSIP's libraries: with the GNU build, ``libpjsua-<target>.a`` in ``pjsip/lib``,
then PJSIP-UA, PJSIP-SIMPLE and PJSIP, PJMEDIA's libraries, PJNATH, PJLIB-UTIL, the
third-party libraries and PJLIB, in this order. pkg-config (``libpjproject``) gives the
flags; with the GNU build, an application's Makefile can also include ``build.mak`` from
the top of the source tree and use its ``PJ_CFLAGS``, ``PJ_LDFLAGS`` and ``PJ_LDLIBS``.


A minimal PJSUA-LIB program
---------------------------

This program creates a UDP transport on 127.0.0.1 and an account for it, calls its own
address, answers the call, talks for one second and hangs up. It uses the null sound
device, so it needs no sound card, no SIP server and no network beyond the loopback
interface. The call is audio only: by default a call also offers a video stream, when
video is enabled in the build, and a real-time text stream.

.. code-block:: c

   #include <pjsua-lib/pjsua.h>

   #define THIS_FILE   "pjsua_demo.c"

   /* Log the error and clean up if a call fails */
   #define CHECK(expr) \
       do { \
           status = (expr); \
           if (status != PJ_SUCCESS) { \
               pjsua_perror(THIS_FILE, #expr, status); \
               goto on_return; \
           } \
       } while (0)

   /* State of the outgoing call, set by on_call_state() */
   static volatile pjsip_inv_state out_state = PJSIP_INV_STATE_NULL;

   /* Answer every incoming call */
   static void on_incoming_call(pjsua_acc_id acc_id, pjsua_call_id call_id,
                                pjsip_rx_data *rdata)
   {
       PJ_UNUSED_ARG(acc_id);
       PJ_UNUSED_ARG(rdata);
       pjsua_call_answer(call_id, 200, NULL, NULL);
   }

   static void on_call_state(pjsua_call_id call_id, pjsip_event *e)
   {
       pjsua_call_info ci;

       PJ_UNUSED_ARG(e);
       pjsua_call_get_info(call_id, &ci);
       PJ_LOG(3, (THIS_FILE, "Call %d (%s): %.*s", call_id,
                  ci.role == PJSIP_ROLE_UAC ? "outgoing" : "incoming",
                  (int)ci.state_text.slen, ci.state_text.ptr));
       if (ci.role == PJSIP_ROLE_UAC)
           out_state = ci.state;
   }

   /* Connect the call's audio to the sound device when media is active */
   static void on_call_media_state(pjsua_call_id call_id)
   {
       pjsua_call_info ci;

       pjsua_call_get_info(call_id, &ci);
       if (ci.media_status == PJSUA_CALL_MEDIA_ACTIVE) {
           pjsua_conf_connect(ci.conf_slot, 0);
           pjsua_conf_connect(0, ci.conf_slot);
       }
   }

   /* Wait until the outgoing call reaches the state, for up to 5 seconds */
   static pj_bool_t wait_for(pjsip_inv_state state)
   {
       int i;

       for (i = 0; i < 500 && out_state < state; ++i)
           pj_thread_sleep(10);
       return out_state >= state;
   }

   int main(void)
   {
       pjsua_config cfg;
       pjsua_logging_config log_cfg;
       pjsua_transport_config tp_cfg;
       pjsua_transport_id tp_id;
       pjsua_transport_info tp_info;
       pjsua_acc_id acc_id;
       pjsua_call_setting call_opt;
       pjsua_call_id call_id;
       char uri_buf[64];
       pj_str_t uri;
       pj_status_t status;

       if (pjsua_create() != PJ_SUCCESS)
           return 1;

       pjsua_config_default(&cfg);
       cfg.cb.on_incoming_call = &on_incoming_call;
       cfg.cb.on_call_state = &on_call_state;
       cfg.cb.on_call_media_state = &on_call_media_state;
       pjsua_logging_config_default(&log_cfg);
       log_cfg.console_level = 3;
       CHECK( pjsua_init(&cfg, &log_cfg, NULL) );

       /* A UDP transport on 127.0.0.1, on a port chosen by the system */
       pjsua_transport_config_default(&tp_cfg);
       tp_cfg.port = 0;
       tp_cfg.bound_addr = pj_str("127.0.0.1");
       CHECK( pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, &tp_id) );

       /* An account for the transport, with no registration */
       CHECK( pjsua_acc_add_local(tp_id, PJ_TRUE, &acc_id) );

       /* No sound device is used: the null device provides the clock */
       CHECK( pjsua_set_null_snd_dev() );
       CHECK( pjsua_start() );

       /* Call our own address, talk for a second, then hang up */
       CHECK( pjsua_transport_get_info(tp_id, &tp_info) );
       pj_ansi_snprintf(uri_buf, sizeof(uri_buf), "sip:%.*s:%d",
                        (int)tp_info.local_name.host.slen,
                        tp_info.local_name.host.ptr, tp_info.local_name.port);
       uri = pj_str(uri_buf);
       pjsua_call_setting_default(&call_opt);
       call_opt.vid_cnt = 0;       /* audio only: no video or text stream */
       call_opt.txt_cnt = 0;
       CHECK( pjsua_call_make_call(acc_id, &uri, &call_opt, NULL, NULL,
                                   &call_id) );

       if (wait_for(PJSIP_INV_STATE_CONFIRMED)) {
           pj_thread_sleep(1000);
           pjsua_call_hangup(call_id, 0, NULL, NULL);
           wait_for(PJSIP_INV_STATE_DISCONNECTED);
       }

   on_return:
       pjsua_destroy();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

The application's log lines (PJSUA-LIB also logs the statistics of each call when it
ends):

.. code-block:: text

   07:30:56.035           pjsua_demo.c  .......Call 0 (outgoing): CALLING
   07:30:56.037           pjsua_demo.c  .........Call 1 (incoming): CONNECTING
   07:30:56.037           pjsua_demo.c  .....Call 0 (outgoing): CONNECTING
   07:30:56.037           pjsua_demo.c  .....Call 0 (outgoing): CONFIRMED
   07:30:56.037           pjsua_demo.c  ...Call 1 (incoming): CONFIRMED
   07:30:57.046           pjsua_demo.c  .Call 0 (outgoing): DISCONNECTED
   07:30:57.047           pjsua_demo.c  ......Call 1 (incoming): DISCONNECTED

Calls 0 and 1 are the two ends of the same call: the outgoing call, and the incoming
call that ``on_incoming_call()`` answers. ``main()`` waits for the call to be
confirmed while the callbacks run, most of them in PJSUA-LIB's worker thread. Used here:
:cpp:any:`pjsua_create()`, :cpp:any:`pjsua_init()`, :cpp:any:`pjsua_transport_create()`,
:cpp:any:`pjsua_acc_add_local()`, :cpp:any:`pjsua_set_null_snd_dev()`,
:cpp:any:`pjsua_start()`, :cpp:any:`pjsua_call_make_call()`,
:cpp:any:`pjsua_call_answer()`, :cpp:any:`pjsua_conf_connect()`,
:cpp:any:`pjsua_call_hangup()` and :cpp:any:`pjsua_destroy()`. For a user agent that
registers to a server, see ``simple_pjsua.c`` in :doc:`samples`.


Guidelines for using PJSUA-LIB
------------------------------

- **Follow the lifecycle:** :cpp:any:`pjsua_create()`, :cpp:any:`pjsua_init()`, the
  transports and accounts, :cpp:any:`pjsua_start()`, and :cpp:any:`pjsua_destroy()` at
  the end. Fill each settings structure with its ``_default()`` function before changing
  it.
- **Create at least one transport before the accounts,** and one account, local or
  registered, before making or receiving calls.
- **Keep callbacks short.** They run in PJSUA-LIB's threads, often with the library's
  locks held; do not block or wait in them. Hand long work to a thread of your own.
- **Register your own threads.** A thread that the application creates must call
  :cpp:any:`pj_thread_register()` before it calls PJSUA-LIB.
- **Connect the media yourself.** The conference bridge connects nothing by default;
  connect a call's port to the sound device (slot 0) and back with
  :cpp:any:`pjsua_conf_connect()` when its media is active, in
  :cpp:any:`pjsua_callback::on_call_media_state`.
- **Do not keep IDs of objects that are gone.** A call ID is free again after the call
  is disconnected, and may be given to the next call.
- **Check the return values** of the API, and print errors with
  :cpp:any:`pjsua_perror()`.
- **Use the lower layers through PJSUA-LIB:** :cpp:any:`pjsua_get_pjsip_endpt()` to add
  a SIP module, and :cpp:any:`pjsua_conf_add_port()` to add a custom media port, rather
  than creating another endpoint.
