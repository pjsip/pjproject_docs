Using PJSIP in an Application
=============================

PJSIP is PJSIP's SIP stack, built on PJLIB and PJLIB-UTIL. This page explains how to
build with it, shows a complete program, and gives the rules for using it. It applies to
applications written directly against PJSIP, such as embedded user agents, proxies and
test tools; for those, the :doc:`PJSIP Guide </pjsip-guide/index>` goes further. An
application on PJSUA-LIB or PJSUA2 gets the endpoint, the transports and the modules
created by them, and uses PJSIP directly mainly to add its own module or to build custom
messages (see :doc:`/guides/sip/customizing-sip-messages`).

PJSIP is built with the rest of PJSIP; follow the steps for your target platform in the
Get Started section, starting from :doc:`/get-started/guidelines-platform`. With the GNU
build, the libraries are ``libpjsip-ua-<target>.a``, ``libpjsip-simple-<target>.a`` and
``libpjsip-<target>.a`` in ``pjsip/lib``, linked in this order, before PJMEDIA (which
PJSIP-UA needs for SDP), PJNATH, PJLIB-UTIL, the third-party libraries and PJLIB.
pkg-config (``libpjproject``) gives the flags for all of PJSIP.


A minimal PJSIP program
-----------------------

This program creates a SIP endpoint with a UDP transport on 127.0.0.1 and a module that
answers OPTIONS requests. Then it sends an OPTIONS request to its own transport in a
client transaction, and runs the event loop until the transaction completes. It needs no
network beyond the loopback interface, and only the PJSIP core library.

.. code-block:: c

   #include <pjlib.h>
   #include <pjlib-util.h>
   #include <pjsip.h>

   #define THIS_FILE   "pjsip_demo.c"

   /* Log the error and clean up if a call fails */
   #define CHECK(expr) \
       do { \
           status = (expr); \
           if (status != PJ_SUCCESS) { \
               PJ_PERROR(1, (THIS_FILE, status, "%.80s", #expr)); \
               goto on_return; \
           } \
       } while (0)

   static pjsip_endpoint *endpt;
   static pj_bool_t done;

   /* Answer OPTIONS requests with 200 OK, without a transaction */
   static pj_bool_t on_rx_request(pjsip_rx_data *rdata)
   {
       if (rdata->msg_info.msg->line.req.method.id != PJSIP_OPTIONS_METHOD)
           return PJ_FALSE;

       pjsip_endpt_respond_stateless(endpt, rdata, 200, NULL, NULL, NULL);
       return PJ_TRUE;
   }

   static pjsip_module mod_options =
   {
       NULL, NULL,                         /* prev, next           */
       { "mod-options", 11 },              /* name                 */
       -1,                                 /* id                   */
       PJSIP_MOD_PRIORITY_APPLICATION,     /* priority             */
       NULL, NULL, NULL, NULL,             /* load, start, stop, unload */
       &on_rx_request,                     /* on_rx_request        */
       NULL, NULL, NULL, NULL              /* on_rx_response, on_tx_request,
                                              on_tx_response, on_tsx_state */
   };

   /* Called when the request's transaction gets its final response */
   static void on_complete(void *token, pjsip_event *e)
   {
       pjsip_transaction *tsx = e->body.tsx_state.tsx;

       PJ_UNUSED_ARG(token);
       PJ_LOG(3, (THIS_FILE, "OPTIONS answered: %d %.*s", tsx->status_code,
                  (int)tsx->status_text.slen, tsx->status_text.ptr));
       done = PJ_TRUE;
   }

   int main(void)
   {
       pj_caching_pool cp;
       pj_str_t loopback = pj_str("127.0.0.1");
       pj_sockaddr_in addr;
       pjsip_transport *tp;
       pjsip_tx_data *tdata;
       char uri_buf[64];
       pj_str_t uri;
       pj_status_t status;

       if (pj_init() != PJ_SUCCESS || pjlib_util_init() != PJ_SUCCESS)
           return 1;
       pj_caching_pool_init(&cp, NULL, 0);

       CHECK( pjsip_endpt_create(&cp.factory, "pjsip_demo", &endpt) );
       CHECK( pjsip_tsx_layer_init_module(endpt) );
       CHECK( pjsip_endpt_register_module(endpt, &mod_options) );

       /* A UDP transport on 127.0.0.1, on a port chosen by the system */
       CHECK( pj_sockaddr_in_init(&addr, &loopback, 0) );
       CHECK( pjsip_udp_transport_start(endpt, &addr, NULL, 1, &tp) );

       /* Send OPTIONS to our own transport, in a client transaction */
       pj_ansi_snprintf(uri_buf, sizeof(uri_buf), "sip:%.*s:%d",
                        (int)tp->local_name.host.slen, tp->local_name.host.ptr,
                        tp->local_name.port);
       uri = pj_str(uri_buf);
       CHECK( pjsip_endpt_create_request(endpt, &pjsip_options_method, &uri,
                                         &uri, &uri, NULL, NULL, -1, NULL,
                                         &tdata) );
       CHECK( pjsip_endpt_send_request(endpt, tdata, -1, NULL, &on_complete) );

       /* The event loop: poll the transports and timers until it is done */
       while (!done) {
           pj_time_val timeout = { 0, 10 };
           pjsip_endpt_handle_events(endpt, &timeout);
       }

   on_return:
       if (endpt)
           pjsip_endpt_destroy(endpt);
       pj_caching_pool_destroy(&cp);
       pj_shutdown();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

The log, from the transport's start to the answer:

.. code-block:: text

   06:54:16.056      udp0x64d625f66fc0  SIP UDP transport started, published address is 127.0.0.1:48294
   06:54:16.056             sip_util.c  Request msg OPTIONS/cseq=40244 (tdta0x64d625f87550) created.
   06:54:16.056      tsx0x64d625f88560  .Transaction created for Request msg OPTIONS/cseq=40244 (tdta0x64d625f87550)
   06:54:16.056      tsx0x64d625f88560  Sending Request msg OPTIONS/cseq=40244 (tdta0x64d625f87550) in state Null
   06:54:16.056          sip_resolve.c  .Target '127.0.0.1:48294' type=Unspecified resolved to '127.0.0.1:48294' type=UDP (UDP transport)
   06:54:16.056      udp0x64d625f66fc0  .Request msg OPTIONS/cseq=40244 (tdta0x64d625f87550) sent successfully
   06:54:16.056      tsx0x64d625f88560  .State changed from Null to Calling, event=TX_MSG
   06:54:16.056         sip_endpoint.c  Processing incoming message: Request msg OPTIONS/cseq=40244 (rdata0x64d625f85578)
   06:54:16.056             sip_util.c  .Response msg 200/OPTIONS/cseq=40244 (tdta0x64d625f8b0e0) created
   06:54:16.056      udp0x64d625f66fc0  .Response msg 200/OPTIONS/cseq=40244 (tdta0x64d625f8b0e0) sent successfully
   06:54:16.056     tdta0x64d625f8b0e0  .Destroying txdata Response msg 200/OPTIONS/cseq=40244 (tdta0x64d625f8b0e0)
   06:54:16.056         sip_endpoint.c  Processing incoming message: Response msg 200/OPTIONS/cseq=40244 (rdata0x64d625f85578)
   06:54:16.056      tsx0x64d625f88560  .Incoming Response msg 200/OPTIONS/cseq=40244 (rdata0x64d625f85578) in state Calling
   06:54:16.056      tsx0x64d625f88560  ..State changed from Calling to Completed, event=RX_MSG
   06:54:16.056           pjsip_demo.c  ...OPTIONS answered: 200 OK

The request leaves through the transaction layer, which creates a client transaction,
and arrives back as an incoming request. No transaction matches it, so the endpoint offers
it to the modules, and ``mod-options`` answers it. The response is matched to the client
transaction, which calls ``on_complete()``. Used here: :cpp:any:`pjsip_endpt_create()`,
:cpp:any:`pjsip_tsx_layer_init_module()`, :cpp:any:`pjsip_endpt_register_module()`,
:cpp:any:`pjsip_udp_transport_start()`, :cpp:any:`pjsip_endpt_create_request()`,
:cpp:any:`pjsip_endpt_send_request()`, :cpp:any:`pjsip_endpt_respond_stateless()` and
:cpp:any:`pjsip_endpt_handle_events()`. For user agents with calls and media, see
``simpleua.c`` and ``embedded_ua.c`` in :doc:`samples`.


Guidelines for using PJSIP
--------------------------

- **Create one endpoint per process,** after PJLIB and PJLIB-UTIL are initialized, then
  initialize the modules the application needs, lower layers first: the transaction
  layer (:cpp:any:`pjsip_tsx_layer_init_module()`), the dialog layer
  (:cpp:any:`pjsip_ua_init_module()`), the INVITE session
  (:cpp:any:`pjsip_inv_usage_init()`) and its extensions, and the event framework
  (:cpp:any:`pjsip_evsub_init_module()`) before presence, MWI and the other event
  packages.
- **Run the event loop.** Nothing happens unless a thread calls
  :cpp:any:`pjsip_endpt_handle_events()`; it may be the application's main loop, or
  worker threads of its own, more than one if needed.
- **Answer what no module handles.** The endpoint drops incoming messages that no module
  takes, so a user agent needs a module, at
  :cpp:any:`PJSIP_MOD_PRIORITY_APPLICATION`, that answers the other requests, for
  example with 501 Not Implemented.
- **Send requests in transactions.** Use :cpp:any:`pjsip_endpt_send_request()` outside a
  dialog and :cpp:any:`pjsip_dlg_send_request()` in one; send statelessly only as a proxy
  or for simple answers.
- **Know who releases a pjsip_tx_data.** :cpp:any:`pjsip_tx_data` is reference counted.
  :cpp:any:`pjsip_endpt_send_request()` takes over the caller's reference even when it
  fails; :cpp:any:`pjsip_tsx_send_msg()` takes it only when it succeeds. Check each send
  function's documentation, and call :cpp:any:`pjsip_tx_data_dec_ref()` for a message
  that is not sent.
- **Keep callbacks short.** Module and usage callbacks run in the thread that polls the
  endpoint, often with the dialog's lock held; do not block in them.
- **Use the group lock** of a dialog or transaction to keep it alive across threads; see
  :doc:`/guides/internals/group-lock`.
- **Destroy the endpoint last.** :cpp:any:`pjsip_endpt_destroy()` unregisters the modules
  and destroys the transports.
- **On PJSUA-LIB or PJSUA2,** get the endpoint with :cpp:any:`pjsua_get_pjsip_endpt()` to
  register a module, and leave the endpoint's creation and event loop to PJSUA-LIB.
