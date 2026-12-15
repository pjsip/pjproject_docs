PJSUA-LIB Accounts and Registration
===================================

An account is a SIP identity of a PJSUA-LIB application: the SIP URI that it puts in the
From header of its requests, with the registrar, credentials and proxies that go with it.
This page explains how to add accounts, register them with a SIP server, receive their
events, and modify and delete them. It is part of the :doc:`PJSUA-LIB Guide
</pjsua-lib/intro>`, applies to the current PJSIP release, and gives the release that
added a recent feature.

.. contents:: Table of Contents
    :depth: 2


What an account is
------------------

Every call, buddy subscription and message of an application uses an account, so an
application adds at least one, usually after :cpp:any:`pjsua_start()` (see
:doc:`initialization`). An account has:

- an ID URI (:cpp:any:`pjsua_acc_config::id`), its address of record, such as
  ``sip:alice@example.com``;
- optionally, a registrar, with which it registers so that calls to its URI reach the
  application;
- credentials, for the servers that challenge its requests;
- proxies, through which its requests go;
- its own call, presence, MWI, NAT, media and video settings, which override the
  library's;
- a presence status, for the buddies that subscribe to it.

An account is identified by a :cpp:any:`pjsua_acc_id`. An application may have up to
:c:macro:`PJSUA_MAX_ACC` accounts, 8 by default, a limit set when PJSIP is built.


The account callbacks
---------------------

The events of the accounts come through callbacks in :cpp:any:`pjsua_callback`, set
before :cpp:any:`pjsua_init()`, each with the ID of the account. They run in the
library's worker thread:

- :cpp:any:`pjsua_callback::on_incoming_call`: an incoming call, which the application
  answers with :cpp:any:`pjsua_call_answer()`, now or later (see
  :doc:`calls/making-and-receiving-calls`). Without this callback, the library rejects
  incoming calls with 480 Temporarily Unavailable.
- :cpp:any:`pjsua_callback::on_reg_started2` and
  :cpp:any:`pjsua_callback::on_reg_state2`: a registration or unregistration has
  started, and its result (see `Registering with a SIP server`_).
- :cpp:any:`pjsua_callback::on_incoming_subscribe`: a request to subscribe to the
  account's presence, which is accepted unless the callback sets another response code
  (see :doc:`presence-messaging`).
- :cpp:any:`pjsua_callback::on_pager2`, :cpp:any:`pjsua_callback::on_pager_status2` and
  :cpp:any:`pjsua_callback::on_typing2`: an instant message, the result of one that the
  application sent, and a typing indication (see :doc:`presence-messaging`).
- :cpp:any:`pjsua_callback::on_mwi_info`: message waiting information (see `Message
  waiting indication`_).
- :cpp:any:`pjsua_callback::on_acc_send_request`: the response to a request sent with
  :cpp:any:`pjsua_acc_send_request()` (see `Sending other requests`_).
- :cpp:any:`pjsua_callback::on_auth_challenge`: a server has challenged a request (see
  `Credentials`_).

To keep the application's own data with an account, set
:cpp:any:`pjsua_acc_config::user_data`, or call :cpp:any:`pjsua_acc_set_user_data()`,
and read it in a callback with :cpp:any:`pjsua_acc_get_user_data()`.


Adding an account
-----------------

To add an account, fill a :cpp:any:`pjsua_acc_config` with
:cpp:any:`pjsua_acc_config_default()`, set its ID URI, and call
:cpp:any:`pjsua_acc_add()`. Only the ID URI is required. It may also be in name-addr
form, with a display name:

.. code-block:: c

   pjsua_acc_config acc_cfg;
   pjsua_acc_id acc_id;

   pjsua_acc_config_default(&acc_cfg);
   acc_cfg.id = pj_str("\"Alice\" <sip:alice@example.com>");
   status = pjsua_acc_add(&acc_cfg, PJ_TRUE, &acc_id);

:cpp:any:`pjsua_acc_add()` copies the settings, so ``acc_cfg`` and its strings need not
outlive the call. Its second argument, ``is_default``, makes the account the default
account (see `Incoming requests and the default account`_).

An account with no registrar, like this one, only gives the From header of the requests
that it sends. Others reach it by the address of the application. A local account says
so: :cpp:any:`pjsua_acc_add_local()` adds an account for a transport, whose ID URI is the
transport's address, such as ``<sip:192.168.1.19:5060>``, with a ``transport``
parameter for TCP and TLS, and which sends its requests through that transport. Its
priority is one lower than the default, so an account with the same settings is
preferred for incoming requests. :doc:`getting-started` uses one.

:cpp:any:`pjsua_acc_get_info()` returns the account's state as a
:cpp:any:`pjsua_acc_info`: its ID, URI, whether it is the default account, and its
registration and presence status. :cpp:any:`pjsua_acc_enum_info()` returns all the
accounts, :cpp:any:`pjsua_acc_get_count()` their number, and
:cpp:any:`pjsua_acc_is_valid()` whether an ID is an account.


Registering with a SIP server
-----------------------------

To register, give the account a registrar and the credentials for it:

.. code-block:: c

   pjsua_acc_config_default(&acc_cfg);
   acc_cfg.id = pj_str("sip:alice@example.com");
   acc_cfg.reg_uri = pj_str("sip:example.com");
   acc_cfg.cred_count = 1;
   acc_cfg.cred_info[0].realm = pj_str("*");
   acc_cfg.cred_info[0].scheme = pj_str("digest");
   acc_cfg.cred_info[0].username = pj_str("alice");
   acc_cfg.cred_info[0].data_type = PJSIP_CRED_DATA_PLAIN_PASSWD;
   acc_cfg.cred_info[0].data = pj_str("secret");
   status = pjsua_acc_add(&acc_cfg, PJ_TRUE, &acc_id);

The account registers as soon as it is added, unless
:cpp:any:`pjsua_acc_config::register_on_acc_add` is ``PJ_FALSE``, and reports the result
in :cpp:any:`pjsua_callback::on_reg_state2`: the response's status code and reason phrase
in ``info->cbparam->code`` and ``info->cbparam->reason``, or an error in
``info->cbparam->status``, and in ``info->renew`` whether it was a registration or an
unregistration. :doc:`getting-started` shows such a callback. :cpp:any:`pjsua_acc_info`
has the registration's state: ``has_registration``, ``status``, ``status_text`` and
``expires``. To register over TCP or TLS, add the ``transport`` parameter to the
registrar's URI (``sip:example.com;transport=tcp``), with a transport of that type
created (see :doc:`initialization`).

The library then keeps the registration, as set in these fields of
:cpp:any:`pjsua_acc_config`:

- **Expiry and refresh:** the account asks for
  :cpp:any:`pjsua_acc_config::reg_timeout` seconds (300 by default), and refreshes the
  registration :cpp:any:`pjsua_acc_config::reg_delay_before_refresh` seconds (5 by
  default) before it expires.
- **Retry after failure:** after a failure that may be temporary (a 408, 480, 500, 502,
  503, 504 or 6xx response, or a transport failure), the account registers again. The
  first retry comes after :cpp:any:`pjsua_acc_config::reg_first_retry_interval` seconds
  (0 by default) and the next ones every
  :cpp:any:`pjsua_acc_config::reg_retry_interval` seconds (300 by default; 0 disables the
  retries), each changed by a random amount of up to
  :cpp:any:`pjsua_acc_config::reg_retry_random_interval` seconds (10 by default), so that
  by default the first retry comes within 10 seconds. Other failures, such as 403
  Forbidden, are not retried. :cpp:any:`pjsua_acc_config::drop_calls_on_reg_fail` also
  hangs up the account's calls when a retry fails too.
- **Manual control:** :cpp:any:`pjsua_acc_set_registration()` registers again
  (``PJ_TRUE``) or unregisters (``PJ_FALSE``). After an unregistration, the account does
  not register again by itself until the application does so or modifies the account.
- **Unregistration:** deleting the account unregisters it, on a best-effort basis: the
  result is not reported. :cpp:any:`pjsua_destroy()` unregisters every account and waits
  for the responses, up to :cpp:any:`pjsua_acc_config::unreg_timeout` milliseconds (4000
  by default).

:cpp:any:`pjsua_acc_config::reg_hdr_list` adds headers to the REGISTER requests, and
:cpp:any:`pjsua_acc_config::reg_contact_params` and
:cpp:any:`pjsua_acc_config::reg_contact_uri_params` add parameters to their Contact
header.


Credentials
-----------

:cpp:any:`pjsua_acc_config::cred_info` holds up to
:cpp:any:`pjsua_acc_config::cred_count` credentials, ``pjsip_cred_info`` structures,
that the account uses to answer the challenges (401 and 407 responses) of registrars and
proxies:

- ``scheme``: ``"digest"``.
- ``realm``: the realm of the server, or ``"*"`` for any realm.
- ``username``: the user name.
- ``data_type``: what ``data`` is: ``PJSIP_CRED_DATA_PLAIN_PASSWD`` for the password,
  ``PJSIP_CRED_DATA_DIGEST`` for a digest of it.
- ``data``: the password, or its digest.

PJSIP answers challenges with MD5, SHA-256 or SHA-512/256, as the server asks, and
supports Digest AKA; see :doc:`/guides/security/digest-authentication`. Since 2.17
(:pr:`4816`), an application may also answer a challenge itself, for example after
fetching the credentials from elsewhere, in
:cpp:any:`pjsua_callback::on_auth_challenge`; see
:doc:`/guides/security/asynchronous-authentication`.


Proxies and transports
----------------------

- **Proxies:** :cpp:any:`pjsua_acc_config::proxy` lists up to
  :cpp:any:`pjsua_acc_config::proxy_cnt` proxies, which become Route headers of the
  account's requests, for example ``sip:proxy.example.com;lr``. The library's
  :cpp:any:`pjsua_config::outbound_proxy` come before them, for every account (see
  :doc:`initialization`). :cpp:any:`pjsua_acc_config::reg_use_proxy` chooses which of
  them the REGISTER requests use, both by default.
- **Transport:** an account uses any transport of the type that each destination needs.
  :cpp:any:`pjsua_acc_config::transport_id`, or :cpp:any:`pjsua_acc_set_transport()`,
  binds it to one transport instead.
- **Server affinity:** since 2.18 (:pr:`4966` for TCP and TLS, :pr:`4977` for UDP),
  :cpp:any:`pjsua_acc_config::server_affinity` keeps an account's requests on the server
  that it registered with, when the server's name resolves to several addresses, such as
  a DNS SRV set, and :cpp:any:`pjsua_acc_set_affinity_addr()` sets that server for an
  account that does not register; see :doc:`/guides/sip/server-affinity`.
- **NAT:** the keep-alives, SIP outbound (RFC 5626) and the rewriting of the Contact
  header behind NAT are also account settings; see :doc:`network-security/nat-traversal`.


Incoming requests and the default account
-----------------------------------------

When a request that starts something arrives (an INVITE, MESSAGE, SUBSCRIBE or
unsolicited NOTIFY), the library gives it to the account that matches it best:
:cpp:any:`pjsua_acc_find_for_incoming()` compares the transport type, then the host of
its To header with the account's domain, then the user part of its To header and of its
request URI with the account's user. When several accounts match equally, the one with
the higher :cpp:any:`pjsua_acc_config::priority` wins.

When no account matches, the request goes to the default account. The first account
added is the default, until another is added with ``is_default`` or made the default with
:cpp:any:`pjsua_acc_set_default()`; :cpp:any:`pjsua_acc_get_default()` returns it. An
application may also choose the account itself in
:cpp:any:`pjsua_callback::on_acc_find_for_incoming`.


Message waiting indication
--------------------------

An account can subscribe to message waiting indication (MWI, :rfc:`3842`), the voice mail
status that a server sends, by setting :cpp:any:`pjsua_acc_config::mwi_enabled`. The
subscription lasts :cpp:any:`pjsua_acc_config::mwi_expires` seconds (3600 by default) and
is refreshed. :cpp:any:`pjsua_callback::on_mwi_info` reports each NOTIFY request, whose
body says whether messages are waiting, such as ``Messages-Waiting: yes`` and
``Voice-Message: 2/8``. Some servers send MWI without a subscription; the library gives
it to the matching account too, unless :cpp:any:`pjsua_config::enable_unsolicited_mwi`
is ``PJ_FALSE`` (it is ``PJ_TRUE`` by default).


Sending other requests
----------------------

Since 2.15 (:pr:`4155`), :cpp:any:`pjsua_acc_send_request()` sends a request outside any
call or subscription, such as OPTIONS, with the account's identity, credentials and
proxies, to a destination URI. :cpp:any:`pjsua_callback::on_acc_send_request` reports
the response, with the token that the application passed. A request within a call, such
as INFO, is sent with :cpp:any:`pjsua_call_send_request()` instead.

This program adds an account with no registrar, prints its information, and sends an
OPTIONS request to its own address, which the library answers:

.. code-block:: c

   #include <pjsua-lib/pjsua.h>
   #include <stdio.h>

   #define THIS_FILE   "acc_demo.c"

   #define CHECK(expr) \
       do { \
           status = (expr); \
           if (status != PJ_SUCCESS) { \
               pjsua_perror(THIS_FILE, #expr, status); \
               goto on_return; \
           } \
       } while (0)

   static volatile pj_bool_t answered = PJ_FALSE;

   /* The request sent with pjsua_acc_send_request() has been answered */
   static void on_acc_send_request(pjsua_acc_id acc_id, void *token,
                                   pjsip_event *e)
   {
       pjsip_transaction *tsx = e->body.tsx_state.tsx;

       PJ_UNUSED_ARG(acc_id);
       PJ_UNUSED_ARG(token);
       printf("%.*s answered: %d %.*s\n",
              (int)tsx->method.name.slen, tsx->method.name.ptr,
              tsx->status_code,
              (int)tsx->status_text.slen, tsx->status_text.ptr);
       answered = PJ_TRUE;
   }

   int main(void)
   {
       pjsua_config cfg;
       pjsua_logging_config log_cfg;
       pjsua_transport_config tp_cfg;
       pjsua_transport_id tp_id;
       pjsua_transport_info tp_info;
       pjsua_acc_config acc_cfg;
       pjsua_acc_id acc_id;
       pjsua_acc_info ai;
       char uri_buf[80];
       pj_str_t uri, method = pj_str("OPTIONS");
       int i;
       pj_status_t status;

       if (pjsua_create() != PJ_SUCCESS)
           return 1;

       pjsua_config_default(&cfg);
       cfg.cb.on_acc_send_request = &on_acc_send_request;
       pjsua_logging_config_default(&log_cfg);
       log_cfg.console_level = 3;
       CHECK( pjsua_init(&cfg, &log_cfg, NULL) );

       pjsua_transport_config_default(&tp_cfg);
       CHECK( pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, &tp_id) );

       CHECK( pjsua_start() );

       /* An account with no registration, whose URI is the transport's
        * address
        */
       CHECK( pjsua_transport_get_info(tp_id, &tp_info) );
       pj_ansi_snprintf(uri_buf, sizeof(uri_buf), "sip:%.*s:%d",
                        (int)tp_info.local_name.host.slen,
                        tp_info.local_name.host.ptr, tp_info.local_name.port);
       uri = pj_str(uri_buf);

       pjsua_acc_config_default(&acc_cfg);
       acc_cfg.id = uri;
       CHECK( pjsua_acc_add(&acc_cfg, PJ_TRUE, &acc_id) );

       CHECK( pjsua_acc_get_info(acc_id, &ai) );
       printf("Account %d: %.*s%s\n", ai.id, (int)ai.acc_uri.slen,
              ai.acc_uri.ptr, ai.is_default ? " (default)" : "");

       /* Send an OPTIONS request to our own address */
       CHECK( pjsua_acc_send_request(acc_id, &uri, &method, NULL, NULL, NULL) );

       for (i = 0; i < 500 && !answered; ++i)
           pj_thread_sleep(10);

   on_return:
       pjsua_destroy();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

Its output:

.. code-block:: text

   10:15:45.878         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   10:15:45.879         sip_endpoint.c  .Creating endpoint instance...
   10:15:45.879                  pjlib  .select() I/O Queue created (0x5720d90ff1c8)
   10:15:45.879         sip_endpoint.c  .Module "mod-msg-print" registered
   10:15:45.879        sip_transport.c  .Transport manager created.
   10:15:45.879           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   10:15:46.070           pjsua_core.c  .pjsua version 2.18-dev for Linux-7.0.0.44/x86_64/glibc-2.39 initialized
   Account 0: sip:192.168.1.19:36987 (default)
   OPTIONS answered: 200 OK
   10:15:47.101                timer.c  .Dumping timer heap:
   10:15:47.101                timer.c  .  Cur size: 0 entries, max: 3070

Since 2.16 (:pr:`4598`), an application may also answer an incoming MESSAGE request
later, with :cpp:any:`pjsua_acc_send_response()`, after setting
:cpp:any:`pjsua_acc_config::auto_repond_sip_message` to ``PJ_FALSE``; see
:doc:`presence-messaging`.


The other account settings
--------------------------

:cpp:any:`pjsua_acc_config` has the settings of every area in one structure, with the
defaults set by :cpp:any:`pjsua_acc_config_default()`:

- Registration, credentials, proxies and transport: explained above.
- Calls, such as reliable provisional responses (100rel) and session timers
  (:cpp:any:`pjsua_acc_config::use_timer`); see
  :doc:`calls/making-and-receiving-calls`.
- Presence, such as publication with PUBLISH
  (:cpp:any:`pjsua_acc_config::publish_enabled`); see :doc:`presence-messaging`.
- Message waiting indication, above.
- STUN, ICE, TURN, keep-alives and SIP outbound
  (:cpp:any:`pjsua_acc_config::ice_cfg`, :cpp:any:`pjsua_acc_config::turn_cfg`,
  :cpp:any:`pjsua_acc_config::ka_interval`, :cpp:any:`pjsua_acc_config::use_rfc5626`);
  see :doc:`network-security/nat-traversal`.
- The media transports (:cpp:any:`pjsua_acc_config::rtp_cfg`) and SRTP
  (:cpp:any:`pjsua_acc_config::use_srtp`); see :doc:`network-security/tls-srtp`.
- Video and real-time text (:cpp:any:`pjsua_acc_config::vid_out_auto_transmit`,
  :cpp:any:`pjsua_acc_config::txt_red_level`); see :doc:`media/video-media` and
  :doc:`/guides/media/real-time-text`.
- What to do when the IP address changes (:cpp:any:`pjsua_acc_config::ip_change_cfg`);
  see :doc:`network-security/network-changes`.


Modifying and deleting an account
---------------------------------

:cpp:any:`pjsua_acc_modify()` applies a new :cpp:any:`pjsua_acc_config` to an account;
:cpp:any:`pjsua_acc_get_config()` gives its current one to start from. If the change
needs it, for example new credentials, the account registers again, unless
:cpp:any:`pjsua_acc_config::disable_reg_on_modify` is set (since 2.15, :pr:`3910`).

:cpp:any:`pjsua_acc_del()` deletes an account: it unregisters, ends its MWI subscription
and the subscriptions to its presence, and frees it. Buddies that used the account are
disassociated from it, with a warning in the log. If it was the default account, account
0 becomes the default. Before deleting an account, end its calls: deleting it does not
hang them up, and they go on without it, with a warning in the log. Hang them up and wait
until they are disconnected, or, at shutdown, call :cpp:any:`pjsua_destroy()` instead.
Since 2.17 (:pr:`4830`), :cpp:any:`pjsua_acc_del2()` deletes the account only if no call
uses it, and otherwise returns ``PJ_EBUSY``, unless its parameter's ``force`` is set.

Next, :doc:`calls/index` explains how an account makes and receives calls.
