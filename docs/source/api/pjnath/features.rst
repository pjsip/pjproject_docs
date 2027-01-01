PJNATH Key Concepts and Features
================================

PJNATH (PJSIP NAT Helper) is PJSIP's library for NAT traversal, built on PJLIB and
PJLIB-UTIL. This page explains how it is organized and what it implements. For everything
PJNATH provides, see :doc:`api-groups`; for how to use it in an application, see
:doc:`using`; for the concepts of NAT traversal, see
:doc:`/guides/network/nat-traversal-introduction`.

.. contents:: Table of Contents
    :depth: 2


Sessions and transports
-----------------------

STUN, TURN and ICE are each implemented in two layers:

- **The session** keeps the state of the protocol and owns no socket: the :doc:`STUN
  session </api/generated/pjnath/group/group__PJNATH__STUN__SESSION>`, the :doc:`TURN
  session </api/generated/pjnath/group/group__PJNATH__TURN__SESSION>` and the :doc:`ICE
  session </api/generated/pjnath/group/group__PJNATH__ICE__SESSION>`. The application
  gives it the packets it receives, and it calls back with the packets to send. It can
  therefore run over any transport: UDP, TCP or TLS, PJLIB sockets or others.
- **The transport** is a session with its sockets, ready to use: the :doc:`STUN transport
  </api/generated/pjnath/group/group__PJNATH__STUN__SOCK>`, the :doc:`TURN transport
  </api/generated/pjnath/group/group__PJNATH__TURN__SOCK>` and the :doc:`ICE stream
  transport </api/generated/pjnath/group/group__PJNATH__ICE__STREAM__TRANSPORT>`.

Most applications use the transports. The sessions are for an application that has its
own sockets, or a transport that PJNATH does not provide.


STUN
----

:doc:`STUN </api/generated/pjnath/group/group__PJNATH__STUN>` (:rfc:`5389`): message
encoding and decoding with authentication and fingerprint, client transactions with
retransmission, and the STUN transport, which finds the public address of a socket and
keeps its NAT binding alive. STUN is also the base of TURN and ICE.


TURN
----

The :doc:`TURN client </api/generated/pjnath/group/group__PJNATH__TURN>` (:rfc:`5766`)
allocates a relayed address on a TURN server, for when no direct path between two
endpoints works. It connects to the server over UDP, TCP or TLS
(:doc:`/guides/network/turn-over-tcp-tls`), relays to the peer over UDP or, as
:rfc:`6062` describes, over TCP, and can allocate an IPv6 relayed address
(:rfc:`6156`).


ICE
---

:doc:`ICE </api/generated/pjnath/group/group__PJNATH__ICE>` (:rfc:`5245`) gathers
candidate addresses (host, server reflexive from STUN, relayed from TURN), exchanges them
with the peer through the application's signaling, checks which pairs work, and picks
the best. It supports regular and aggressive nomination, and trickle ICE, in half and
full mode (since 2.11, :pr:`2588`; see :doc:`/guides/network/trickle-ice`). ICE candidates are UDP
only. ICE does not need SIP: see :doc:`/guides/network/ice-without-sip`.


NAT type detection and UPnP
---------------------------

:doc:`NAT type detection </api/generated/pjnath/group/group__PJNATH__NAT__DETECT>`
classifies the NAT in front of the endpoint, as :rfc:`3489` describes. ICE has replaced
this way of NAT traversal, but the result helps in troubleshooting.

The :doc:`UPnP client </api/generated/pjnath/group/group__PJNATH__UPNP>` (since 2.13, :pr:`3184`)
asks an Internet gateway device for its public address and adds port mappings for the
endpoint's UDP sockets. It needs libupnp; see :doc:`/guides/network/upnp`.


Where PJSUA-LIB uses PJNATH
---------------------------

- **Media:** the ICE stream transport, with its STUN and TURN candidates, is behind
  PJMEDIA's ICE media transport, which PJSUA-LIB uses when ICE is enabled. TURN is used
  through ICE.
- **STUN servers:** PJSUA-LIB tests the configured STUN servers with the STUN transport,
  and uses the first one that answers.
- **NAT type and UPnP:** :cpp:any:`pjsua_detect_nat_type()` runs NAT type detection, and
  when UPnP is enabled, the UPnP client maps the ports of the SIP and media sockets.
