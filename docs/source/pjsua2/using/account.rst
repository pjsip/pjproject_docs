PJSUA2 Accounts and Registration
================================

An account, :cpp:any:`pj::Account`, is a SIP identity of a PJSUA2 application: the SIP
URI that it puts in the From header of its requests, with the registrar, credentials and
proxies that go with it. This page explains how to create accounts, register them with a
SIP server, receive their events, and modify and delete them, in C++; the other
languages use the same classes (see :doc:`/pjsua2/getting-started/index`). It applies
to the current PJSIP release; a feature added recently says which release added it.

.. contents:: Table of Contents
    :depth: 2


What an account is
------------------

Every call, buddy and message of an application belongs to an account, so an
application creates at least one, after :cpp:any:`pj::Endpoint::libStart()` (see
:doc:`endpoint`). An account has:

- an ID URI (``idUri``), its address of record, such as ``sip:alice@example.com``;
- optionally, a registrar, with which it registers so that calls to its URI reach the
  application;
- credentials, for the servers that challenge its requests;
- proxies, through which its requests go;
- its own call, presence, MWI, NAT, media and video settings, which override the
  endpoint's;
- a presence status, for the buddies that subscribe to it.

An application may have up to ``PJSUA_MAX_ACC`` accounts, 8 by default, a limit set
when PJSIP is built.


Subclassing the Account class
-----------------------------

An application subclasses :cpp:any:`pj::Account` to receive the account's events, and
overrides the callbacks it needs:

.. code-block:: c++

   class MyAccount : public Account
   {
   public:
       ~MyAccount()
       {
           /* Delete the account before the derived object is gone, so that
            * no callback runs on a half-deleted object
            */
           shutdown();
       }

       void onRegState(OnRegStateParam &prm) override
       {
           AccountInfo ai = getInfo();
           std::cout << (ai.regIsActive ? "Registered: " : "Unregistered: ")
                     << prm.code << " " << prm.reason << std::endl;
       }

       void onIncomingCall(OnIncomingCallParam &iprm) override
       {
           MyCall *call = new MyCall(*this, iprm.callId);
           CallOpParam prm;

           prm.statusCode = PJSIP_SC_OK;
           call->answer(prm);
       }
   };

``MyCall`` is the call class of :doc:`/pjsua2/getting-started/cpp`. The destructor calls
:cpp:any:`pj::Account::shutdown()` first, as the :cpp:any:`pj::Account` documentation
asks of a subclass: the base class's destructor would also call it, but only after the
subclass's part of the object was gone, while a callback might still run on it.

The callbacks, which run in the library's worker thread:

- :cpp:any:`pj::Account::onIncomingCall()`: an incoming call. The application creates a
  :cpp:any:`pj::Call` object for it, with the call ID it is given, and answers it, now or
  later (see :doc:`/pjsua2/using/call`). Without a call object, the library rejects the
  call with 500 Internal Server Error.
- :cpp:any:`pj::Account::onRegStarted()` and :cpp:any:`pj::Account::onRegState()`: a
  registration or unregistration has started, and its result (see `Registering with a SIP
  server`_).
- :cpp:any:`pj::Account::onIncomingSubscribe()`: a request to subscribe to the account's
  presence, which is accepted unless the callback sets another response code (see
  :doc:`/pjsua2/using/presence`).
- :cpp:any:`pj::Account::onInstantMessage()`, :cpp:any:`pj::Account::onInstantMessageStatus()`
  and :cpp:any:`pj::Account::onTypingIndication()`: an instant message outside a call,
  the result of one that the account sent, and a typing indication (see
  :doc:`/pjsua2/using/presence`).
- :cpp:any:`pj::Account::onMwiInfo()`: message waiting information (see `Message waiting
  indication`_).
- :cpp:any:`pj::Account::onSendRequest()`: the response to a request sent with
  :cpp:any:`pj::Account::sendRequest()` (see `Sending other requests`_).
- :cpp:any:`pj::Account::onAuthChallenge()`: a server has challenged a request (see
  `Credentials`_).


.. _pjsua2_creating_userless_account:

Creating an account
-------------------

To create an account, fill an :cpp:any:`pj::AccountConfig` and call
:cpp:any:`pj::Account::create()`. Only the ID URI is required. It may also be in
name-addr form, with a display name, as any URI given to PJSUA2 may:

.. code-block:: c++

   AccountConfig acc_cfg;
   acc_cfg.idUri = "\"Alice\" <sip:alice@example.com>";

   MyAccount *acc = new MyAccount;
   acc->create(acc_cfg);

An account with no registrar, like this one, only gives the From header of the requests
that it sends. Others reach it by the address of the application, and to say so, its ID
URI may be that address: ``sip:192.168.1.19:5060``, with no user part, as in
:doc:`/pjsua2/getting-started/cpp`. PJSUA-LIB calls such an account a local or userless
account (``pjsua_acc_add_local()``); in PJSUA2 it is an ordinary account whose ID URI
has no user part.

:cpp:any:`pj::Account::create()` takes a second parameter, ``make_default``, which makes
the account the default account (see `Incoming requests and the default account`_).
:cpp:any:`pj::Account::getInfo()` returns the account's state as an
:cpp:any:`pj::AccountInfo`: its ID, URI, whether it is the default account, and its
registration and presence status. :cpp:any:`pj::Account::getId()` returns its ID in
PJSUA-LIB, and the static :cpp:any:`pj::Account::lookup()` finds the account object of an
ID.


Registering with a SIP server
-----------------------------

To register, give the account a registrar and the credentials for it:

.. code-block:: c++

   AccountConfig acc_cfg;
   acc_cfg.idUri = "sip:alice@example.com";
   acc_cfg.regConfig.registrarUri = "sip:example.com";
   acc_cfg.sipConfig.authCreds.push_back(
       AuthCredInfo("digest", "*", "alice", 0, "secret"));

   MyAccount *acc = new MyAccount;
   acc->create(acc_cfg);

The account registers as soon as it is created, unless ``regConfig.registerOnAdd`` is
false, and reports the result in :cpp:any:`pj::Account::onRegState()`: the status code
and reason phrase of the response in ``prm.code`` and ``prm.reason``, or an error in
``prm.status``. :cpp:any:`pj::AccountInfo` has the registration's state:
``regIsActive``, ``regStatus``, ``regStatusText`` and ``regExpiresSec``. To register over
TCP or TLS, add the ``transport`` parameter to the registrar's URI
(``sip:example.com;transport=tcp``), with a transport of that type created (see
:doc:`endpoint`).

The library then keeps the registration, as set in ``regConfig``, an
:cpp:any:`pj::AccountRegConfig`:

- **Expiry and refresh:** the account asks for ``timeoutSec`` seconds (300 by default),
  and refreshes the registration ``delayBeforeRefreshSec`` seconds (5 by default) before
  it expires.
- **Retry after failure:** after a failure that may be temporary (a 408, 480, 500, 502,
  503, 504 or 6xx response, or a transport failure), the account registers again. The
  first retry comes after ``firstRetryIntervalSec`` seconds (0 by default) and the next
  ones every ``retryIntervalSec`` seconds (300 by default; 0 disables the retries), each
  changed by a random amount of up to ``randomRetryIntervalSec`` seconds (10 by default),
  so that by default the first retry comes within 10 seconds. Other failures, such as
  403 Forbidden, are not retried. ``dropCallsOnFail`` also hangs up the account's calls
  when a retry fails too.
- **Manual control:** :cpp:any:`pj::Account::setRegistration()` registers again
  (``true``) or unregisters (``false``). After an unregistration, the account does not
  register again by itself until the application does so or modifies the account.
- **Unregistration:** deleting the account unregisters it, on a best-effort basis: the
  result is not reported. :cpp:any:`pj::Endpoint::libDestroy()` unregisters every
  account and waits for the responses, up to ``unregWaitMsec`` milliseconds (4000 by
  default).

``regConfig.headers`` adds headers to the REGISTER requests, and ``contactParams`` and
``contactUriParams`` add parameters to their Contact header.


Credentials
-----------

``sipConfig.authCreds`` holds the credentials, :cpp:any:`pj::AuthCredInfo` objects,
that the account uses to answer the challenges (401 and 407 responses) of registrars and
proxies:

- ``scheme``: ``"digest"``.
- ``realm``: the realm of the server, or ``"*"`` for any realm.
- ``username``: the user name.
- ``dataType``: what ``data`` is: 0 (``PJSIP_CRED_DATA_PLAIN_PASSWD``) for the
  password, 1 (``PJSIP_CRED_DATA_DIGEST``) for a digest of it.
- ``data``: the password, or its digest.

PJSIP answers challenges with MD5, SHA-256 or SHA-512/256, as the server asks, and
supports Digest AKA; see :doc:`/guides/security/digest-authentication`. Since 2.17
(:pr:`4816`), an application may also answer a challenge itself, for example after
fetching the credentials from elsewhere, by overriding
:cpp:any:`pj::Account::onAuthChallenge()`; see
:doc:`/guides/security/asynchronous-authentication`.


Proxies and transports
----------------------

- **Proxies:** ``sipConfig.proxies`` lists the account's proxies, which become Route
  headers of its requests, for example ``sip:proxy.example.com;lr``. The endpoint's
  ``uaConfig.outboundProxies`` come before them, for every account (see
  :doc:`endpoint`). ``regConfig.proxyUse`` chooses which of them the REGISTER requests
  use, both by default.
- **Transport:** an account uses any transport of the type that each destination needs.
  ``sipConfig.transportId``, or :cpp:any:`pj::Account::setTransport()`, binds it to one
  transport instead.
- **Server affinity:** since 2.18 (:pr:`4966` for TCP and TLS, :pr:`4977` for UDP),
  ``sipConfig.serverAffinity`` keeps an account's requests on the server that it
  registered with, when the server's name resolves to several addresses, such as a DNS
  SRV set, and :cpp:any:`pj::Account::setAffinityAddr()` sets that server for an account
  that does not register; see :doc:`/guides/sip/server-affinity`.
- **NAT:** the keep-alives, SIP outbound (RFC 5626) and the rewriting of the Contact
  header behind NAT are in ``natConfig``; see :doc:`/pjsua2/using/nat-traversal`.


Incoming requests and the default account
-----------------------------------------

When a request that starts something arrives (an INVITE, MESSAGE, SUBSCRIBE or
unsolicited NOTIFY), the library gives it to the account that matches it best: by the
transport type, then the host of its To header against the account's domain, then the
user part of its To header and of its request URI against the account's user. When
several accounts match equally, the one with the higher ``priority`` in its
:cpp:any:`pj::AccountConfig` wins.

When no account matches, the request goes to the default account. The first account
created is the default, until another is created with ``make_default`` or made the
default with :cpp:any:`pj::Account::setDefault()`. An application may also choose the
account itself in :cpp:any:`pj::Endpoint::onSelectAccount()` (see :doc:`endpoint`).


Message waiting indication
--------------------------

An account can subscribe to message waiting indication (MWI, :rfc:`3842`), the voice mail
status that a server sends, by setting ``mwiConfig.enabled``. The subscription lasts
``mwiConfig.expirationSec`` seconds (3600 by default) and is refreshed.
:cpp:any:`pj::Account::onMwiInfo()` reports each change of the subscription and each
NOTIFY request, whose body says whether messages are waiting:

.. code-block:: c++

   class MyAccount : public Account
   {
   public:
       void onMwiInfo(OnMwiInfoParam &prm) override
       {
           /* The NOTIFY request; its body is after the first empty line,
            * such as "Messages-Waiting: yes" and "Voice-Message: 2/8"
            */
           const std::string &msg = prm.rdata.wholeMsg;
           std::size_t pos = msg.find("\r\n\r\n");

           if (pos != std::string::npos)
               std::cout << "MWI:\n" << msg.substr(pos + 4) << std::endl;
       }
   };

   AccountConfig acc_cfg;
   acc_cfg.idUri = "sip:alice@example.com";
   acc_cfg.regConfig.registrarUri = "sip:example.com";
   acc_cfg.mwiConfig.enabled = true;

``prm.state`` is the state of the subscription. Some servers send MWI without a
subscription; the library gives it to the matching account too, with ``prm.state`` set
to ``PJSIP_EVSUB_STATE_NULL``, unless the endpoint's ``uaConfig.mwiUnsolicitedEnabled``
is false (it is true by default).


Sending other requests
----------------------

Since 2.15 (:pr:`4155`), :cpp:any:`pj::Account::sendRequest()` sends a request outside
any call or subscription, such as OPTIONS, with the account's identity, credentials and
proxies. ``txOption.targetUri`` is its destination, and ``txOption`` may also add headers
and a body. :cpp:any:`pj::Account::onSendRequest()` reports the response. A request within
a call, such as INFO, is sent with :cpp:any:`pj::Call::sendRequest()` instead.

This program creates an account with no registrar, prints its information, and sends an
OPTIONS request to its own address, which the library answers:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <iostream>

   using namespace pj;

   class MyAccount : public Account
   {
   public:
       volatile bool answered = false;

       ~MyAccount()
       {
           /* Delete the account before the derived object is gone, so that
            * no callback runs on a half-deleted object
            */
           shutdown();
       }

       /* The request sent with sendRequest() has been answered */
       void onSendRequest(OnSendRequestParam &prm) override
       {
           SipTransaction &tsx = prm.e.body.tsxState.tsx;
           std::cout << tsx.method << " answered: " << tsx.statusCode << " "
                     << tsx.statusText << std::endl;
           answered = true;
       }
   };

   int main()
   {
       Endpoint ep;

       try {
           ep.libCreate();

           EpConfig ep_cfg;
           ep_cfg.logConfig.consoleLevel = 3;
           ep.libInit(ep_cfg);

           TransportConfig tp_cfg;
           TransportId tp_id = ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           ep.libStart();

           /* An account with no registration, whose URI is the transport's
            * address
            */
           TransportInfo tp_info = ep.transportGetInfo(tp_id);
           MyAccount acc;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:" + tp_info.localName;
           acc.create(acc_cfg);

           AccountInfo ai = acc.getInfo();
           std::cout << "Account " << ai.id << ": " << ai.uri
                     << (ai.isDefault ? " (default)" : "") << std::endl;

           /* Send an OPTIONS request to our own address */
           SendRequestParam prm;
           prm.method = "OPTIONS";
           prm.txOption.targetUri = acc_cfg.idUri;
           acc.sendRequest(prm);

           for (int i = 0; i < 500 && !acc.answered; ++i)
               pj_thread_sleep(10);

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output:

.. code-block:: text

   19:31:36.769         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   19:31:36.769         sip_endpoint.c  .Creating endpoint instance...
   19:31:36.769                  pjlib  .select() I/O Queue created (0x5bb068814218)
   19:31:36.769         sip_endpoint.c  .Module "mod-msg-print" registered
   19:31:36.769        sip_transport.c  .Transport manager created.
   19:31:36.769           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   19:31:36.872           pjsua_core.c  .pjsua version 2.18-dev for Linux-7.0.0.44/x86_64/glibc-2.39 initialized
   Account 0: sip:192.168.1.19:51332 (default)
   OPTIONS answered: 200 OK
   19:31:37.899                timer.c  .Dumping timer heap:
   19:31:37.899                timer.c  .  Cur size: 0 entries, max: 3070

The account object is declared after the endpoint, so in C++ it is deleted first, but
only after :cpp:any:`pj::Endpoint::libDestroy()`, as :doc:`endpoint` explains.

Since 2.16 (:pr:`4598`), an application may also answer an incoming MESSAGE request
later, with :cpp:any:`pj::Account::sendResponse()`, after setting
``sipConfig.autoRespondSipMessage`` to false; see :doc:`/pjsua2/using/presence`.


The other account settings
--------------------------

:cpp:any:`pj::AccountConfig` has a part for each area, with the defaults set by its
constructor:

- ``regConfig`` (:cpp:any:`pj::AccountRegConfig`) and ``sipConfig``
  (:cpp:any:`pj::AccountSipConfig`): registration, credentials, proxies and transport,
  explained above.
- ``callConfig`` (:cpp:any:`pj::AccountCallConfig`): calls, such as reliable provisional
  responses (100rel) and session timers; see :doc:`/pjsua2/using/call`.
- ``presConfig`` (:cpp:any:`pj::AccountPresConfig`): presence, such as publication with
  PUBLISH; see :doc:`/pjsua2/using/presence`.
- ``mwiConfig`` (:cpp:any:`pj::AccountMwiConfig`): message waiting indication, above.
- ``natConfig`` (:cpp:any:`pj::AccountNatConfig`): STUN, ICE, TURN, keep-alives and SIP
  outbound; see :doc:`/pjsua2/using/nat-traversal`.
- ``mediaConfig`` (:cpp:any:`pj::AccountMediaConfig`): the media transports and SRTP;
  see :doc:`/pjsua2/using/tls-srtp`.
- ``videoConfig`` (:cpp:any:`pj::AccountVideoConfig`) and ``textConfig``
  (:cpp:any:`pj::AccountTextConfig`): video and real-time text; see
  :doc:`/pjsua2/using/media_video` and :doc:`/guides/media/real-time-text`.
- ``ipChangeConfig`` (:cpp:any:`AccountIpChangeConfig`): what to do when the IP
  address changes; see :doc:`/pjsua2/using/network-changes`.

An :cpp:any:`pj::AccountConfig` can be saved to and loaded from a JSON file; see
:doc:`/pjsua2/concepts/programming-guidelines`.


Modifying and deleting an account
---------------------------------

:cpp:any:`pj::Account::modify()` applies a new :cpp:any:`pj::AccountConfig` to an
account. If the change needs it, for example new credentials, the account registers
again, unless ``regConfig.disableRegOnModify`` is set.

Deleting the account object deletes the account: it unregisters, ends its MWI and
presence subscriptions, and frees it in PJSUA-LIB. Before that, the application must:

- **End the account's calls.** Deleting an account does not hang up its calls: they go
  on without it, and PJSUA-LIB logs a warning. Hang them up and wait until they are
  disconnected, or call :cpp:any:`pj::Endpoint::libDestroy()` first at shutdown. Since
  2.17 (:pr:`4830`), :cpp:any:`pj::Account::shutdown2()` deletes the account only if no
  call uses it, and otherwise throws :cpp:any:`pj::Error` with ``PJ_EBUSY``.
- **Delete the account's** :cpp:any:`pj::Buddy` **objects.** The account does not delete
  them.

In Java, Kotlin, C# and Python, delete the account object explicitly, rather than leave
it to the garbage collector; see :doc:`/pjsua2/concepts/programming-guidelines`.

Next, :doc:`/pjsua2/using/calls` explains how an account makes and receives calls.
