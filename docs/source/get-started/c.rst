Getting Started with PJSUA-LIB in C
===================================

PJSUA-LIB is PJSIP's high-level C API. This page shows a first PJSUA-LIB program, how to
register with a SIP server, how to build an application, and what to know about the C
API. The :doc:`PJSUA-LIB Guide </pjsua-lib/intro>` then covers the API in detail. To
build PJSIP, which includes PJSUA-LIB, see :doc:`/get-started/building` for your
platform. An application that uses only the lower layers, PJSIP, PJMEDIA and PJNATH,
starts with :doc:`/pjsip-guide/getting-started` instead.

.. contents:: Table of Contents
    :depth: 2


A first program
---------------

This program creates the library, a UDP transport on port 50060 and an account for it,
calls its own address, ``sip:127.0.0.1:50060``, answers the call, talks for one second
and hangs up. It uses the default sound device and needs no SIP server. Port 50060 is
used instead of SIP's standard port, 5060, which another SIP application on the machine
may be using. The call is audio only: by default a call also offers a video stream, when
video is enabled in the build, and a real-time text stream.

.. code-block:: c

   #include <pjsua-lib/pjsua.h>
   #include <stdio.h>

   #define THIS_FILE   "pjsua_demo.c"

   /* Log the error and clean up if a call to the library fails */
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
       pjsua_call_answer(call_id, PJSIP_SC_OK, NULL, NULL);
   }

   static void on_call_state(pjsua_call_id call_id, pjsip_event *e)
   {
       pjsua_call_info ci;
       pj_bool_t outgoing;

       PJ_UNUSED_ARG(e);
       pjsua_call_get_info(call_id, &ci);
       outgoing = (ci.role == PJSIP_ROLE_UAC);
       printf("Call %d (%s): %.*s\n", call_id,
              outgoing ? "outgoing" : "incoming",
              (int)ci.state_text.slen, ci.state_text.ptr);
       if (outgoing)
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
       pjsua_acc_id acc_id;
       pjsua_call_setting call_opt;
       pj_str_t uri = pj_str("sip:127.0.0.1:50060");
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

       /* A UDP transport on port 50060 */
       pjsua_transport_config_default(&tp_cfg);
       tp_cfg.port = 50060;
       CHECK( pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, &tp_id) );

       CHECK( pjsua_start() );

       /* A local account for the transport, with no registration */
       CHECK( pjsua_acc_add_local(tp_id, PJ_TRUE, &acc_id) );

       /* Call our own address, audio only, talk for a second, hang up */
       pjsua_call_setting_default(&call_opt);
       call_opt.vid_cnt = 0;
       call_opt.txt_cnt = 0;
       CHECK( pjsua_call_make_call(acc_id, &uri, &call_opt, NULL, NULL, NULL) );

       if (wait_for(PJSIP_INV_STATE_CONFIRMED)) {
           pj_thread_sleep(1000);
           pjsua_call_hangup_all();
           wait_for(PJSIP_INV_STATE_DISCONNECTED);
       }

   on_return:
       pjsua_destroy();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

The output, with the library's console log at level 2:

.. code-block:: text

   08:57:46.750         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   08:57:46.751         sip_endpoint.c  .Creating endpoint instance...
   08:57:46.751                  pjlib  .select() I/O Queue created (0x62ceddd4b1c8)
   08:57:46.751         sip_endpoint.c  .Module "mod-msg-print" registered
   08:57:46.751        sip_transport.c  .Transport manager created.
   08:57:46.751           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0 (outgoing): CALLING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   Call 0 (outgoing): DISCONNECTED
   Call 1 (incoming): DISCONNECTED

The library's lines at the top are logged by :cpp:any:`pjsua_create()`, before
:cpp:any:`pjsua_init()` applies the log level; the rest are the program's own. At the
default log level, 4, PJSUA-LIB also logs every SIP message and a report of each call
when the call ends: the codec of each stream, and the packets, loss, jitter and
round-trip time in each direction. These help in troubleshooting; see :doc:`/pjsua-lib/logging` and
:doc:`/pjsua-lib/calls/call-quality`.

How it works:

- :cpp:any:`pjsua_create()` creates the library, :cpp:any:`pjsua_init()` applies the
  settings in :cpp:any:`pjsua_config`, :cpp:any:`pjsua_logging_config` and the media
  settings (NULL for the defaults), the transports are created, and
  :cpp:any:`pjsua_start()` starts it. Each settings structure is filled with its
  ``_default()`` function first. See :doc:`/pjsua-lib/initialization`.
- :cpp:any:`pjsua_acc_add_local()` adds an account for the transport, whose address it
  takes as its SIP URI, with no registration.
- The program learns about events through the callbacks in :cpp:any:`pjsua_config::cb`,
  set before :cpp:any:`pjsua_init()`: an incoming call in
  :cpp:any:`pjsua_callback::on_incoming_call`, state changes in
  :cpp:any:`pjsua_callback::on_call_state`, and the start of the media in
  :cpp:any:`pjsua_callback::on_call_media_state`. Calls 0 and 1 are the two ends of the
  same call.
- The audio of a call goes nowhere until the application connects it, here to the
  sound device, which is slot 0 of the conference bridge: the call's slot to the
  speaker, and the microphone to the call. Both ends of this call use the same device,
  so for a second the microphone is heard in the speaker. See :doc:`/pjsua-lib/media/audio-media`.
  On a machine with no sound device, call :cpp:any:`pjsua_set_null_snd_dev()` after
  :cpp:any:`pjsua_init()`.
- The callbacks run in the library's worker thread, while ``main()`` waits.
- :cpp:any:`pjsua_destroy()` ends what is left of the calls, whose BYE transactions may
  still be running, and the accounts, and shuts the library down.

Each function returns a status, ``PJ_SUCCESS`` or an error code. The ``CHECK()`` macro
prints an error with :cpp:any:`pjsua_perror()` and goes to the cleanup. For example,
with an invalid URI, :cpp:any:`pjsua_call_make_call()` fails with
``PJSIP_EINVALIDREQURI``, and the program prints the error and returns 1.


Registering with a SIP server
-----------------------------

To register with a SIP server, add an account with its SIP URI, the registrar and the
credentials, with :cpp:any:`pjsua_acc_add()`, instead of the local account of the first
program, and set :cpp:any:`pjsua_callback::on_reg_state2` to learn the result:

.. code-block:: c

   static void on_reg_state2(pjsua_acc_id acc_id, pjsua_reg_info *info)
   {
       struct pjsip_regc_cbparam *rp = info->cbparam;

       PJ_UNUSED_ARG(acc_id);
       printf("%s: %d %.*s\n", info->renew ? "Registration" : "Unregistration",
              rp->code, (int)rp->reason.slen, rp->reason.ptr);
   }

   /* In main(), before pjsua_init() */
   cfg.cb.on_reg_state2 = &on_reg_state2;

   /* After pjsua_start(), instead of pjsua_acc_add_local() */
   pjsua_acc_config acc_cfg;

   pjsua_acc_config_default(&acc_cfg);
   acc_cfg.id = pj_str("sip:alice@example.com");
   acc_cfg.reg_uri = pj_str("sip:example.com");
   acc_cfg.cred_count = 1;
   acc_cfg.cred_info[0].realm = pj_str("*");
   acc_cfg.cred_info[0].scheme = pj_str("digest");
   acc_cfg.cred_info[0].username = pj_str("alice");
   acc_cfg.cred_info[0].data_type = PJSIP_CRED_DATA_PLAIN_PASSWD;
   acc_cfg.cred_info[0].data = pj_str("secret");
   CHECK( pjsua_acc_add(&acc_cfg, PJ_TRUE, &acc_id) );

The account registers when it is added, refreshes the registration, and unregisters
when it is deleted or the library is destroyed. :cpp:any:`pjsua_acc_add()` copies the
settings, so ``acc_cfg`` and its strings need not outlive the call. A registration that
fails is reported too. With no SIP server at the registrar's address, the callback
prints ``Registration: 408 Request Timeout`` over UDP, after about 32 seconds of
retransmissions; over TCP, a refused connection is reported at once with a 503. See :doc:`/pjsua-lib/accounts` for the account settings.

:source:`pjsip-apps/src/samples/simple_pjsua.c` is a complete program that registers,
answers incoming calls and calls the URL given on its command line, in about 300 lines.
It is built with PJSIP, in ``pjsip-apps/bin/samples/<target>/`` (with CMake, in
``<build-dir>/pjsip-apps/bin/samples/``). Its account settings
are macros at the top of the file, which can also be set from the build, for example
``-DCONFIG_SIMPLE_PJSUA_SIP_DOMAIN='"pbx.example.com"'``.


Building and linking
--------------------

An application includes ``<pjsua-lib/pjsua.h>`` and links with the PJSUA-LIB library,
which comes before the rest of PJSIP's libraries: PJSIP-UA, PJSIP-SIMPLE and PJSIP,
PJMEDIA's libraries, PJNATH, PJLIB-UTIL, the third-party libraries and PJLIB, in this
order.

- **GNU build** (Linux, macOS, MinGW): the library is ``libpjsua-<target>.a`` in
  ``pjsip/lib``. pkg-config (``libpjproject``) gives the flags; an application's Makefile
  can also include ``build.mak`` from the top of the source tree and use its
  ``PJ_CFLAGS``, ``PJ_LDFLAGS`` and ``PJ_LDLIBS``. The program above was built with this
  Makefile, where ``PJDIR`` is the top of the PJSIP source tree and the command line
  starts with a tab:

  .. code-block:: make

     include $(PJDIR)/build.mak

     pjsua_demo: pjsua_demo.c
     	$(PJ_CC) -o $@ $< $(PJ_CFLAGS) $(PJ_LDFLAGS) $(PJ_LDLIBS)

  See :doc:`/get-started/posix/using`.
- **CMake**: after ``cmake --install``, use ``find_package(Pj)`` and link the
  ``Pj::pjsua-lib`` target; see :doc:`/get-started/build-systems/cmake/using`.
- **Visual Studio**: add PJSIP's include directories and its library directory to the
  project; see :doc:`/get-started/windows/using`.
- **iOS**: the PJSIP XCFramework contains PJSUA-LIB; see
  :doc:`/get-started/ios/framework`.


What to know about the C API
----------------------------

- **Errors are status codes.** Most functions return a ``pj_status_t``: ``PJ_SUCCESS``
  (0) or an error code. :cpp:any:`pjsua_perror()` logs the error's description, and
  :cpp:any:`pj_strerror()` writes it to a buffer.
- **Strings are pj_str_t,** a pointer and a length, and are not always terminated by a
  NUL character: print them with ``"%.*s"``, as the program above does. :cpp:any:`pj_str()`
  makes one from a C string, without copying it.
- **Objects are IDs.** Accounts, calls, transports, buddies and conference bridge ports
  are small integers, not pointers. An ID is reused once its object is gone: a call ID is
  free again after the call is disconnected. See :doc:`/pjsua-lib/concepts/overview`.
- **Callbacks run in the library's threads,** the worker thread by default. Keep them
  short, and protect the application's own data that they share with other threads.
  Threads that the application creates must be registered with
  :cpp:any:`pj_thread_register()` before they call PJSUA-LIB. See
  :doc:`/pjsua-lib/concepts/programming-guidelines`.

Next, :doc:`/pjsua-lib/concepts/index` explains the objects and rules that this program relies on.
