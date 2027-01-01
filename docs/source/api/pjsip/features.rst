PJSIP Key Concepts and Features
===============================

PJSIP is PJSIP's SIP stack: SIP messages and their parser, the transports, the
transaction and dialog layers, and on top of them calls, registration, call transfer,
presence and other SIP extensions. It is built on :doc:`PJLIB </api/pjlib/index>` and
:doc:`PJLIB-UTIL </api/pjlib-util/index>`, and uses :doc:`PJMEDIA </api/pjmedia/index>`
only for SDP, in the INVITE session. PJSUA-LIB and PJSUA2 are built on it. This page
explains the ideas behind it. For everything PJSIP provides, see :doc:`api-groups`; for
how to use it in an application, see :doc:`using`. The design is explained in depth in
the :doc:`/guides/internals/pjsip-developer-guide`.

.. contents:: Table of Contents
    :depth: 2


Three libraries
---------------

PJSIP is built as three libraries, with the headers of each in its own directory under
:sourcedir:`pjsip/include`:

- **PJSIP** (``<pjsip.h>``), the core: the endpoint, modules, messages and the parser,
  transports, the resolver, authentication, transactions and dialogs.
- **PJSIP-UA** (``<pjsip_ua.h>``): the INVITE session, which implements calls, and the
  extensions used in calls (reliable provisional responses, session timers, Replaces,
  REFER), client registration, and SIPREC.
- **PJSIP-SIMPLE** (``<pjsip_simple.h>``): the SIP event framework (SUBSCRIBE and NOTIFY)
  and what is built on it: presence, message waiting indication and dialog event, with
  PUBLISH and the presence document formats.

PJSUA-LIB, in the same ``pjsip`` directory, is a separate library on top of these three.


The endpoint
------------

An application creates one :doc:`SIP endpoint
</api/generated/pjsip/group/group__PJSIP__ENDPT>` (:cpp:any:`pjsip_endpoint`) with
:cpp:any:`pjsip_endpt_create()`. It owns the pool factory for SIP objects, the transport
manager, the resolver, the timer heap and the I/O queue, and the list of modules. The
application runs its event loop by calling :cpp:any:`pjsip_endpt_handle_events()`, which
polls the transports and the timers and delivers what happens to the modules. The
endpoint's functions are thread safe, and several threads may call
:cpp:any:`pjsip_endpt_handle_events()` at the same time.


Modules
-------

Everything that processes SIP messages is a :doc:`module
</api/generated/pjsip/group/group__PJSIP__MOD>` (:cpp:any:`pjsip_module`) registered to
the endpoint: the transaction layer, the dialog layer, the INVITE session, the event
framework, and the application's own modules. A module has callbacks for incoming
requests and responses, outgoing requests and responses, and transaction state changes,
and a priority (:cpp:any:`pjsip_module_priority`). An incoming message is offered to the
modules from the lowest priority value up until one of them takes it; an outgoing message
passes through all of them in the reverse order. The transaction layer has priority 16,
the dialog layer 32, dialog usages such as the INVITE session 48, and the application 64.
An incoming message that no module takes is dropped, so a user agent normally has a
module that answers the requests nothing else handles.


Messages and the parser
-----------------------

A SIP message is a :cpp:any:`pjsip_msg`: a request or status line, a list of
:doc:`headers </api/generated/pjsip/group/group__PJSIP__MSG__HDR>`, and an optional
:doc:`body </api/generated/pjsip/group/group__PJSIP__MSG__BODY>`, which may be
:doc:`multipart </api/generated/pjsip/group/group__PJSIP__MULTIPART>`. Headers are typed
structures, and headers that PJSIP does not know are kept as generic string headers.
:doc:`URIs </api/generated/pjsip/group/group__PJSIP__URI>` are objects with a common
interface; PJSIP implements ``sip:``, ``sips:`` and ``tel:``, and keeps other schemes as
generic URIs. The :doc:`parser </api/generated/pjsip/group/group__PJSIP__PARSER>` turns
text into these structures, and an application can register parsers for its own headers
and URI schemes with :cpp:any:`pjsip_register_hdr_parser()` and
:cpp:any:`pjsip_register_uri_parser()`.

Incoming messages arrive as :cpp:any:`pjsip_rx_data`, which holds the parsed message and
the shortcuts to its common headers; outgoing messages are :cpp:any:`pjsip_tx_data`,
reference counted, created by functions such as :cpp:any:`pjsip_endpt_create_request()`
and :cpp:any:`pjsip_endpt_create_response()`.


Transports and server resolution
--------------------------------

The :doc:`transport manager </api/generated/pjsip/group/group__PJSIP__TRANSPORT>` keeps the
transports and chooses one for each outgoing message. PJSIP has transports for
:doc:`UDP </api/generated/pjsip/group/group__PJSIP__TRANSPORT__UDP>`, :doc:`TCP
</api/generated/pjsip/group/group__PJSIP__TRANSPORT__TCP>` and :doc:`TLS
</api/generated/pjsip/group/group__PJSIP__TRANSPORT__TLS>`, over IPv4 and IPv6, and a
:doc:`loop transport </api/generated/pjsip/group/group__PJSIP__TRANSPORT__LOOP>` for
testing. TLS uses PJLIB's SSL socket, with OpenSSL, GnuTLS, Mbed TLS, Windows Schannel or
the Apple Network framework as the backend; see :doc:`/guides/security/ssl-tls`. A
:cpp:any:`pjsip_tpselector` binds a message, a transaction or a dialog to one transport.
An application can add its own transport types.

The :doc:`resolver </api/generated/pjsip/group/group__PJSIP__RESOLVE>` finds the server
for a destination as RFC 3263 describes, with DNS SRV and then A or AAAA lookups; NAPTR
is not used. With a DNS resolver from PJLIB-UTIL set
(:cpp:any:`pjsip_endpt_create_resolver()` and :cpp:any:`pjsip_resolver_set_resolver()`),
lookups are asynchronous and failover to the next server is possible (see
:doc:`/guides/sip/dns-srv-failover`); without one, PJSIP uses the system's synchronous
host lookup.


Transactions
------------

The :doc:`transaction layer </api/generated/pjsip/group/group__PJSIP__TRANSACT>`
(:cpp:any:`pjsip_tsx_layer_init_module()`) implements the client and server transactions
of RFC 3261, with their retransmissions and timeouts, set by the timers T1, T2, T4 and TD
(:c:macro:`PJSIP_T1_TIMEOUT` and the others, or :cpp:any:`pjsip_cfg()` at run time). It
matches incoming responses and retransmitted requests to their transactions. A message
can also be sent without a transaction, statelessly, as a proxy does; and
:cpp:any:`pjsip_endpt_send_request()` sends a request in a transaction and calls back
with the final response, without the application handling the transaction.


Dialogs
-------

The :doc:`dialog layer </api/generated/pjsip/group/group__PJSIP__UA>`
(:cpp:any:`pjsip_ua_init_module()`) keeps the :doc:`dialogs
</api/generated/pjsip/group/group__PJSIP__DIALOG>` (:cpp:any:`pjsip_dialog`) and
dispatches messages to them: the Call-ID, the tags, the route set, the CSeq numbers and
the remote target. A dialog is shared by its usages, the modules that work in it, such as
an INVITE session and the event subscriptions created by a REFER. Forked responses to a
request create forked dialogs. Dialogs and usages are protected by group locks; see
:doc:`/guides/internals/group-lock`.

For proxies, the :doc:`core proxy layer
</api/generated/pjsip/group/group__PJSIP__PROXY__CORE>` creates the forwarded requests and
responses; see ``stateless_proxy.c`` and ``stateful_proxy.c`` in :doc:`samples`.


Authentication
--------------

The :doc:`client authentication session
</api/generated/pjsip/group/group__PJSIP__AUTH__API>` (:cpp:any:`pjsip_auth_clt_sess`)
answers 401 and 407 challenges with the application's credentials: digest with MD5,
SHA-256 or SHA-512/256 (SHA-256 since 2.12, :pr:`2753`, and full SHA-256 and SHA-512/256
support since 2.15, :pr:`4118`; see :doc:`/guides/security/digest-authentication`), and :doc:`Digest AKAv1 and AKAv2
</api/generated/pjsip/group/group__PJSIP__AUTH__AKA__API>`
(:c:macro:`PJSIP_HAS_DIGEST_AKA_AUTH`, off by default). Since 2.17, an application can
also answer challenges :doc:`asynchronously
</api/generated/pjsip/group/group__PJSIP__AUTH__ASYNC>` (:pr:`4816`; see
:doc:`/guides/security/asynchronous-authentication`). For servers, there is server-side
digest authentication.


Calls and the INVITE session (PJSIP-UA)
---------------------------------------

The :doc:`INVITE session </api/generated/pjsip/group/group__PJSIP__INV>`
(:cpp:any:`pjsip_inv_session`, :cpp:any:`pjsip_inv_usage_init()`) is a dialog usage that
implements a call: the INVITE transaction, re-INVITE and UPDATE, CANCEL and BYE, and the
SDP offer and answer, through PJMEDIA's SDP negotiator. It does not create media; the
application, or PJSUA-LIB, starts the media from the negotiated SDP. Extensions used in
calls, each a module:

- :doc:`100rel/PRACK </api/generated/pjsip/group/group__PJSIP__100REL>`: reliable
  provisional responses (RFC 3262).
- :doc:`Session timers </api/generated/pjsip/group/group__PJSIP__TIMER>` (RFC 4028).
- :doc:`Replaces </api/generated/pjsip/group/group__PJSIP__REPLACES>` (RFC 3891), for
  attended transfer and call pickup.
- :doc:`REFER </api/generated/pjsip/group/group__PJSUA__XFER>` (RFC 3515), for call
  transfer, with the transfer progress in an implicit subscription.
- :doc:`SIPREC </api/generated/pjsip/group/group__PJSIP__SIPREC>` (RFC 7866): accepting
  recording sessions from a session recording client (since 2.16, :pr:`4132`); off by default
  (:c:macro:`PJSIP_HAS_SIPREC`, since 2.17, :pr:`4749`).

:doc:`Client registration </api/generated/pjsip/group/group__PJSUA__REGC>`
(:cpp:any:`pjsip_regc`) sends REGISTER and refreshes it.


Events and presence (PJSIP-SIMPLE)
----------------------------------

The :doc:`event framework </api/generated/pjsip/group/group__PJSIP__EVENT__NOT>`
(:cpp:any:`pjsip_evsub`) implements SUBSCRIBE and NOTIFY (RFC 3265) as a dialog usage, for
both the subscriber and the notifier, and event packages register with it. On it:

- :doc:`Presence </api/generated/pjsip/group/group__PJSIP__SIMPLE__PRES>` (RFC 3856), with
  the :doc:`PIDF </api/generated/pjsip/group/group__PJSIP__SIMPLE__PIDF>`, :doc:`XPIDF
  </api/generated/pjsip/group/group__PJSIP__SIMPLE__XPIDF>` and :doc:`RPID
  </api/generated/pjsip/group/group__PJSIP__SIMPLE__RPID>` documents, and
  :doc:`PUBLISH </api/generated/pjsip/group/group__PJSIP__SIMPLE__PUBLISH>` (RFC 3903).
- :doc:`Message waiting indication </api/generated/pjsip/group/group__mwi>` (RFC 3842).
- :doc:`Dialog event </api/generated/pjsip/group/group__PJSIP__SIMPLE__DLG__EVENT>`
  (RFC 4235), for the subscriber side, as used for busy lamp fields (since 2.15, :pr:`3754`; see
  :doc:`/guides/sip/blf-dialog-event`).

:doc:`Message composition indication
</api/generated/pjsip/group/group__PJSIP__ISCOMPOSING>` (RFC 3994) creates and parses the
typing indication sent in MESSAGE requests.


Where PJSUA-LIB uses PJSIP
--------------------------

PJSUA-LIB, and PJSUA2 through it, is a client of these libraries:

- ``pjsua_core.c``: the endpoint, the transports, the DNS resolver, and the
  initialization of the transaction and dialog layers and of the modules of PJSIP-UA and
  PJSIP-SIMPLE.
- ``pjsua_acc.c``: client registration and the authentication sessions of accounts.
- ``pjsua_call.c``: the INVITE session, with 100rel, session timers, Replaces, REFER
  and SIPREC.
- ``pjsua_pres.c``: presence, PUBLISH, MWI and dialog event.
- ``pjsua_im.c``: MESSAGE requests, with message composition indication.

An application on PJSUA-LIB can still use PJSIP directly, for example to register its
own module with :cpp:any:`pjsua_get_pjsip_endpt()` and
:cpp:any:`pjsip_endpt_register_module()`.
