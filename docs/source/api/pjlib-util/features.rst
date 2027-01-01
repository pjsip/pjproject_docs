PJLIB-UTIL Key Concepts and Features
====================================

PJLIB-UTIL is a library of utilities built on PJLIB, the base library of PJSIP. PJNATH,
PJMEDIA and PJSIP use it, and applications can use it too. This page describes what it
provides and where PJSIP uses it. For everything PJLIB-UTIL provides, see
:doc:`api-groups`; for how to use it in an application, see :doc:`using`.

.. contents:: Table of Contents
    :depth: 2


Asynchronous DNS resolver
-------------------------

The :doc:`DNS resolver </api/generated/pjlib_util/group/group__PJ__DNS__RESOLVER>` sends
queries without blocking, through PJLIB's I/O queue and timer heap, to one or more name
servers, and caches the answers. Above it, the :doc:`SRV resolution helper
</api/generated/pjlib_util/group/group__PJ__DNS__SRV__RESOLVER>` resolves a service to
its SRV records and their addresses in one call.

PJSIP uses the resolver to find SIP servers by their SRV and A/AAAA records, as RFC 3263
describes; see :doc:`/guides/sip/dns-srv-failover`. The library also has a :doc:`simple
DNS server </api/generated/pjlib_util/group/group__PJ__DNS__SERVER>`, mostly for testing,
and functions to :doc:`parse and build DNS packets
</api/generated/pjlib_util/group/group__PJ__DNS__PARSING>`.


Fast text scanner
-----------------

The :doc:`scanner </api/generated/pjlib_util/group/group__PJ__SCAN>` reads text a token at
a time, using character sets to decide what a token may contain, and calls a function of
the caller on a syntax error. The tokens are :cpp:any:`pj_str_t` strings that point into
the input, so nothing is copied. PJSIP's message parser is built on it, and turns syntax
errors into PJLIB exceptions (``PJ_TRY``/``PJ_CATCH``).


HTTP and WebSocket clients
--------------------------

The :doc:`HTTP client </api/generated/pjlib_util/group/group__PJ__HTTP__CLIENT>` sends
requests and receives responses asynchronously, through the I/O queue; it does not support
chunked transfer encoding. See the ``httpdemo.c`` sample.

The :doc:`WebSocket client </api/generated/pjlib_util/group/group__PJ__WEBSOCK>` (RFC 6455,
``ws://`` and ``wss://``) is experimental, added in 2.17 (:pr:`4859`) for real-time AI services.
PJMEDIA's experimental AI media port uses it. In pjproject ``master`` after 2.18
(:commit:`ff5e4209a`), :cpp:any:`pj_websock_param::ssl_cert` gives the trusted CA list (and a client
certificate) for ``wss://``, and the server is verified when ``verify_peer`` is set in
``ssl_param``. It is a client only, resolves names with the
blocking :cpp:any:`pj_getaddrinfo()`, does not reconnect, and allows one pending send at a
time.


JSON and XML
------------

The :doc:`JSON parser and writer </api/generated/pjlib_util/group/group__PJ__JSON>`
(RFC 4627) reads a document into a tree of elements allocated from a pool, and writes a
tree back as text. PJSUA2 uses it to save and load its configuration as JSON, and
:doc:`using` has an example.

The :doc:`XML parser </api/generated/pjlib_util/group/group__PJ__TINY__XML>` is small, and
enough for the documents of SIP presence: PJSIP's SIMPLE library uses it for PIDF, XPIDF,
dialog info and "is composing" documents.

The :doc:`PCAP reader </api/generated/pjlib_util/group/group__PJ__PCAP>` reads packets from
capture files. The ``pcaputil.c`` sample uses it to turn captured RTP into a WAV or AVI
file.


Command line interface framework
--------------------------------

The :doc:`CLI framework </api/generated/pjlib_util/group/group__PJLIB__UTIL__CLI>` defines
commands, parses what the user types, and runs the commands. Its :doc:`front ends
</api/generated/pjlib_util/group/group__PJLIB__UTIL__CLI__IMP>` read the commands from the
console or from a telnet connection; the telnet front end also completes commands and
shows hints. The pjsua application's command line interface is built on it.


Hashing and encoding
--------------------

:doc:`MD5 </api/generated/pjlib_util/group/group__PJLIB__UTIL__MD5>`,
:doc:`SHA-1 </api/generated/pjlib_util/group/group__PJLIB__UTIL__SHA1>`, HMAC with either
(:doc:`HMAC-MD5 </api/generated/pjlib_util/group/group__PJLIB__UTIL__HMAC__MD5>`,
:doc:`HMAC-SHA1 </api/generated/pjlib_util/group/group__PJLIB__UTIL__HMAC__SHA1>`),
:doc:`CRC32 </api/generated/pjlib_util/group/group__PJLIB__UTIL__CRC32>` and
:doc:`Base64 </api/generated/pjlib_util/group/group__PJLIB__UTIL__BASE64>`. PJSIP uses MD5
for digest authentication, and PJNATH uses HMAC-SHA1 and CRC32 for the integrity and
fingerprint of STUN messages.


Simple STUN helper
------------------

The :doc:`simple STUN helper
</api/generated/pjlib_util/group/group__PJLIB__UTIL__STUN__CLIENT>` finds the public
address of UDP sockets by asking STUN servers (RFC 3489). PJSUA-LIB uses it to find the
public address of its SIP and media sockets when a STUN server is configured. For
everything else in STUN, TURN and ICE, use :doc:`PJNATH </api/pjnath/index>`.
