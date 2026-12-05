PJSIP API Groups
================

This page lists the API of PJSIP's SIP stack by topic, for its three libraries: PJSIP (the
core), PJSIP-UA and PJSIP-SIMPLE. Each link leads to the reference of one group of
functions, types and macros, generated from the PJSIP headers; the groups of the core
library are under :doc:`Core SIP Library </api/generated/pjsip/group/group__PJSIP__CORE>`.
For how PJSIP is organized and what it implements, see :doc:`features`. The higher-level
APIs built on it are in the :doc:`PJSUA-LIB </api/pjsua-lib/index>` and :doc:`PJSUA2
</api/pjsua2/index>` references.

.. contents:: Table of Contents
    :depth: 2


Base types, configuration and errors
------------------------------------

- :doc:`Base Types </api/generated/pjsip/group/group__PJSIP__BASE>`

  - :doc:`PJSIP Configurations/Settings </api/generated/pjsip/group/group__PJSIP__CONFIG>`:
    the compile-time settings, and the run-time settings in :cpp:any:`pjsip_cfg()`
  - :doc:`PJSIP Specific Error Code </api/generated/pjsip/group/group__PJSIP__CORE__ERRNO>`
  - :doc:`Basic Data Types </api/generated/pjsip/group/group__PJSIP__TYPES>`


The endpoint and modules
------------------------

- :doc:`At the Very Core </api/generated/pjsip/group/group__PJSIP__CORE__CORE>`

  - :doc:`Endpoint </api/generated/pjsip/group/group__PJSIP__ENDPT>`: the application's
    one SIP endpoint, which owns the transports, the modules, the timer heap and the I/O
    queue, and runs the event loop
  - :doc:`Modules </api/generated/pjsip/group/group__PJSIP__MOD>`: how the transaction
    layer, the dialog layer and the application receive messages and events
  - :doc:`Event </api/generated/pjsip/group/group__PJSIP__EVENT>`: the events passed to
    modules
  - :doc:`Message Creation and Stateless Operations
    </api/generated/pjsip/group/group__PJSIP__ENDPT__STATELESS>`: creating requests and
    responses, and sending them without a transaction
  - :doc:`Target URI Management </api/generated/pjsip/group/group__PJSIP__ENDPT__TARGET__URI>`:
    the target set, for following redirections

- :doc:`Core Proxy Layer </api/generated/pjsip/group/group__PJSIP__PROXY__CORE>`:
  forwarding requests and responses, for proxies


Messages
--------

- :doc:`Messaging Elements </api/generated/pjsip/group/group__PJSIP__MSG>`

  - :doc:`Message Structure </api/generated/pjsip/group/group__PJSIP__MSG__MSG>`
  - :doc:`Request and Status Line </api/generated/pjsip/group/group__PJSIP__MSG__LINE>`
  - :doc:`Methods </api/generated/pjsip/group/group__PJSIP__MSG__METHOD>`
  - :doc:`Header Fields </api/generated/pjsip/group/group__PJSIP__MSG__HDR>`
  - :doc:`Message Body </api/generated/pjsip/group/group__PJSIP__MSG__BODY>`
  - :doc:`Multipart Message Bodies </api/generated/pjsip/group/group__PJSIP__MULTIPART>`
  - :doc:`Media/MIME Type </api/generated/pjsip/group/group__PJSIP__MSG__MEDIA>`
  - :doc:`Parser </api/generated/pjsip/group/group__PJSIP__PARSER>`: parsing messages,
    URIs and headers, and registering the parsers of new headers
  - :doc:`URI </api/generated/pjsip/group/group__PJSIP__URI>`

    - :doc:`Generic URI </api/generated/pjsip/group/group__PJSIP__URI__GENERIC>`
    - :doc:`SIP URI Scheme and Name Address </api/generated/pjsip/group/group__PJSIP__SIP__URI>`
    - :doc:`tel URI Scheme </api/generated/pjsip/group/group__PJSIP__TEL__URI>`
    - :doc:`Other URI Schemes </api/generated/pjsip/group/group__PJSIP__OTHER__URI>`
    - :doc:`URI Parameter Container </api/generated/pjsip/group/group__PJSIP__URI__PARAM>`


Transports
----------

- :doc:`Transport </api/generated/pjsip/group/group__PJSIP__TRANSPORT>`: the transport
  manager, transport factories and selectors, and the transmit and receive data

  - :doc:`UDP Transport </api/generated/pjsip/group/group__PJSIP__TRANSPORT__UDP>`
  - :doc:`TCP Transport </api/generated/pjsip/group/group__PJSIP__TRANSPORT__TCP>`
  - :doc:`TLS Transport </api/generated/pjsip/group/group__PJSIP__TRANSPORT__TLS>`
  - :doc:`Loop Transport </api/generated/pjsip/group/group__PJSIP__TRANSPORT__LOOP>`: for
    testing
  - :doc:`SIP SRV Server Resolution
    </api/generated/pjsip/group/group__PJSIP__RESOLVE>`: locating SIP servers with DNS
    SRV and A or AAAA lookups (RFC 3263, without NAPTR)


Authentication
--------------

- :doc:`SIP Authorization Module </api/generated/pjsip/group/group__PJSIP__AUTH>`

  - :doc:`Authentication API </api/generated/pjsip/group/group__PJSIP__AUTH__API>`: the
    client authentication session, which answers 401 and 407 challenges, and server
    authentication
  - :doc:`Asynchronous Client Authentication
    </api/generated/pjsip/group/group__PJSIP__AUTH__ASYNC>`: answering 401 and 407
    challenges later, from any thread, instead of from the callback
  - :doc:`Digest AKAv1 and AKAv2 Authentication
    </api/generated/pjsip/group/group__PJSIP__AUTH__AKA__API>`


Transactions
------------

- :doc:`Transaction Layer </api/generated/pjsip/group/group__PJSIP__TRANSACT>`

  - :doc:`Transaction </api/generated/pjsip/group/group__PJSIP__TRANSACT__TRANSACTION>`:
    client and server transactions, with their retransmissions and timeouts
  - :doc:`Stateful Operations </api/generated/pjsip/group/group__PJSIP__TRANSACT__UTIL>`:
    sending a request or a response in a transaction, with a callback for the result


Dialogs
-------

- :doc:`Base User Agent Layer/Common Dialog Layer </api/generated/pjsip/group/group__PJSIP__UA>`

  - :doc:`Base Dialog </api/generated/pjsip/group/group__PJSIP__DIALOG>`: the dialog,
    shared by its usages such as the INVITE session and event subscriptions
  - :doc:`SIP User Agent Module </api/generated/pjsip/group/group__PJSUA__UA>`: the module
    that dispatches messages to dialogs


User agent library (PJSIP-UA)
-----------------------------

- :doc:`User Agent Library </api/generated/pjsip/group/group__PJSIP__HIGH__UA>`

  - :doc:`INVITE Session </api/generated/pjsip/group/group__PJSIP__INV>`: calls, with the
    SDP offer and answer
  - :doc:`100rel/PRACK - Reliability of Provisional Responses
    </api/generated/pjsip/group/group__PJSIP__100REL>` (RFC 3262)
  - :doc:`SIP Session Timers </api/generated/pjsip/group/group__PJSIP__TIMER>` (RFC 4028)
  - :doc:`SIP Replaces </api/generated/pjsip/group/group__PJSIP__REPLACES>` (RFC 3891)
  - :doc:`SIP REFER for Call Transfer </api/generated/pjsip/group/group__PJSUA__XFER>`
    (RFC 3515)
  - :doc:`Client Registration </api/generated/pjsip/group/group__PJSUA__REGC>`: REGISTER
  - :doc:`SIP Session Recording Protocol
    </api/generated/pjsip/group/group__PJSIP__SIPREC>` (SIPREC, RFC 7866)


Event and presence (PJSIP-SIMPLE)
---------------------------------

- :doc:`Event and Presence Framework </api/generated/pjsip/group/group__PJSIP__SIMPLE>`

  - :doc:`SIP Event Notification </api/generated/pjsip/group/group__PJSIP__EVENT__NOT>`:
    SUBSCRIBE and NOTIFY (RFC 3265), the base of presence, MWI, dialog event and call
    transfer

    - :doc:`Additional Header Fields </api/generated/pjsip/group/group__PJSIP__EVENT__HDRS>`

  - :doc:`SIP Extension for Presence </api/generated/pjsip/group/group__PJSIP__SIMPLE__PRES>`
    (RFC 3856)
  - :doc:`PIDF </api/generated/pjsip/group/group__PJSIP__SIMPLE__PIDF>` (Presence
    Information Data Format, RFC 3863)
  - :doc:`XPIDF </api/generated/pjsip/group/group__PJSIP__SIMPLE__XPIDF>`
  - :doc:`RPID </api/generated/pjsip/group/group__PJSIP__SIMPLE__RPID>` (Rich Presence
    Extensions to PIDF, RFC 4480)
  - :doc:`SIP Event State Publication
    </api/generated/pjsip/group/group__PJSIP__SIMPLE__PUBLISH>` (PUBLISH, RFC 3903)

    - :doc:`SIP Event State Publication Client
      </api/generated/pjsip/group/group__PJSIP__SIMPLE__PUBLISH__CLIENT>`

  - :doc:`SIP Message Summary and Message Waiting Indication
    </api/generated/pjsip/group/group__mwi>` (MWI, RFC 3842)
  - :doc:`SIP Extension for Dialog Event
    </api/generated/pjsip/group/group__PJSIP__SIMPLE__DLG__EVENT>` (RFC 4235)
  - :doc:`Dialog-Info Data Format
    </api/generated/pjsip/group/group__PJSIP__SIMPLE__DIALOG__INFO>` (RFC 4235)
  - :doc:`Message Composition Indication
    </api/generated/pjsip/group/group__PJSIP__ISCOMPOSING>` (RFC 3994)
  - :doc:`PJSIP-SIMPLE Error Codes </api/generated/pjsip/group/group__PJSIP__SIMPLE__ERRNO>`
