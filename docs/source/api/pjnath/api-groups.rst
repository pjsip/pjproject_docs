PJNATH API Groups
=================

This page lists the API of PJNATH, PJSIP's library for NAT traversal, by topic. Each link
leads to the reference of one group of functions, types and macros, generated from the
PJNATH headers. For how PJNATH is organized and what it implements, see :doc:`features`.

.. contents:: Table of Contents
    :depth: 2


Basic types, configuration and initialization
---------------------------------------------

- :doc:`Basic Initialization </api/generated/pjnath/group/group__PJNATH>`
- :doc:`Compile-time Configurations </api/generated/pjnath/group/group__PJNATH__CONFIG>`
- :doc:`Error Codes </api/generated/pjnath/group/group__PJNATH__ERROR>`


.. _ice:

ICE and trickle ICE
-------------------

Interactive Connectivity Establishment (:rfc:`5245`), with trickle ICE in half and full
mode (since 2.11, :pr:`2588`, :doc:`/guides/network/trickle-ice`).

- :doc:`Introduction to ICE </api/generated/pjnath/group/group__PJNATH__ICE>`
- :doc:`ICE Stream Transport </api/generated/pjnath/group/group__PJNATH__ICE__STREAM__TRANSPORT>`:
  ICE with its sockets, ready to use
- :doc:`ICE Session </api/generated/pjnath/group/group__PJNATH__ICE__SESSION>`:
  transport-independent ICE; trickle ICE is configured in its
  :cpp:any:`pj_ice_sess_options`


.. _stun:

STUN
----

Session Traversal Utilities for NAT (:rfc:`5389`).

- :doc:`Introduction to STUN </api/generated/pjnath/group/group__PJNATH__STUN>`
- :doc:`STUN Transport </api/generated/pjnath/group/group__PJNATH__STUN__SOCK>`:
  a UDP socket that finds and keeps its public address
- :doc:`STUN Session </api/generated/pjnath/group/group__PJNATH__STUN__SESSION>`:
  transport-independent STUN
- Base STUN objects:

  - :doc:`STUN Message Representation and Parsing </api/generated/pjnath/group/group__PJNATH__STUN__MSG>`
  - :doc:`STUN Client Transaction </api/generated/pjnath/group/group__PJNATH__STUN__TRANSACTION>`
  - :doc:`STUN Authentication </api/generated/pjnath/group/group__PJNATH__STUN__AUTH>`
  - :doc:`STUN Config </api/generated/pjnath/group/group__PJNATH__STUN__CONFIG>`


.. _turn:

TURN
----

Traversal Using Relays around NAT (:rfc:`5766`), over UDP, TCP and TLS, with TCP
relaying (:rfc:`6062`) and IPv6 (:rfc:`6156`).

- :doc:`Introduction to TURN </api/generated/pjnath/group/group__PJNATH__TURN>`
- :doc:`TURN Client Transport </api/generated/pjnath/group/group__PJNATH__TURN__SOCK>`:
  the TURN client with its UDP, TCP or TLS connection to the server, ready to use
- :doc:`TURN Client Session </api/generated/pjnath/group/group__PJNATH__TURN__SESSION>`:
  the transport-independent TURN client


.. _upnp:

UPnP
----

Universal Plug and Play port mapping for the SIP and media UDP sockets (since 2.13, :pr:`3184`).

- :doc:`UPnP NAT traversal guide </guides/network/upnp>`: building with libupnp, use from
  PJSUA-LIB, PJSUA2 and the pjsua application, interaction with STUN, TURN and ICE, and
  limitations
- :doc:`UPnP Client </api/generated/pjnath/group/group__PJNATH__UPNP>`


.. _nat_detect:

NAT type detection
------------------

- :doc:`NAT Classification/Detection Tool </api/generated/pjnath/group/group__PJNATH__NAT__DETECT>` (:rfc:`3489`)
