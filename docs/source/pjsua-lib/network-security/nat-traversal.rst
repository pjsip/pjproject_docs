NAT Traversal in PJSUA-LIB: STUN, TURN and ICE
==============================================

A PJSUA-LIB application behind a NAT or a firewall needs help to receive SIP requests
and, above all, media: the addresses it sees are private, and the NAT drops packets it
does not expect. This page explains the settings that deal with this, in C. It is part
of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, applies to the current PJSIP release,
and gives the release that added a recent feature. Its snippets go into an application
built as in :doc:`/pjsua-lib/getting-started`; each says where in :ref:`the life cycle
<pjsua_lib_life_cycle>` it belongs. For the background, see
:doc:`/guides/network/nat-traversal-introduction` and
:doc:`/guides/network/getting-around-nat`.

.. contents:: Table of Contents
    :depth: 2


The settings
------------

The NAT settings are in three places:

- :cpp:any:`pjsua_config`, given to :cpp:any:`pjsua_init()`: the STUN servers and UPnP;
- :cpp:any:`pjsua_media_config`, also given to :cpp:any:`pjsua_init()`: ICE and TURN for
  the calls of every account;
- each account's :cpp:any:`pjsua_acc_config`, given to :cpp:any:`pjsua_acc_add()` after
  :cpp:any:`pjsua_start()`: whether the account uses STUN and UPnP, its own ICE and TURN
  settings if it needs them, and the SIP signaling settings.

Most applications that register with a SIP server need only the defaults for SIP, and
ICE, with a STUN server and often a TURN server, for media.


SIP signaling behind a NAT
--------------------------

The defaults of :cpp:any:`pjsua_acc_config` handle SIP behind a NAT when the account
registers:

- Every request carries the ``rport`` parameter in Via (:rfc:`3581`), so the server
  sends the responses back to the address and port that the request came from.
- ``allow_contact_rewrite``, 1 by default, makes the account learn its public address
  from the Via of the REGISTER response, and register again with it in the Contact, so
  that requests from the server reach it. ``contact_rewrite_method`` decides how.
- ``allow_via_rewrite``, true by default, puts the same address in the Via of later
  requests.
- ``ka_interval``, 15 seconds by default, sends ``ka_data`` (CR-LF by default) to the
  registrar over UDP to keep the NAT's mapping open; 0 disables it.
- ``use_rfc5626``, true by default, uses SIP outbound (:rfc:`5626`) with TCP and TLS: the
  server sends requests over the connection the registration opened. It does nothing
  with UDP.

``allow_sdp_nat_rewrite``, false by default, puts the address learned from the
registration in the SDP too, but only when neither STUN nor ICE is used. TCP and TLS
connections often work better through NATs than UDP; see :doc:`/guides/sip/sip-over-tcp`.


STUN
----

A STUN server (:rfc:`5389`) tells a client its public address. Set the servers in
:cpp:any:`pjsua_config::stun_srv`, with their number in ``stun_srv_cnt``: domain names,
host names or IP addresses, each with an optional port (3478 by default). The library
resolves them and uses the first one that answers. Here ``cfg`` is the
:cpp:any:`pjsua_config` given to :cpp:any:`pjsua_init()`:

.. code-block:: c

   cfg.stun_srv_cnt = 1;
   cfg.stun_srv[0] = pj_str("stun.example.com");

With ``stun_ignore_failure``, true by default, the library starts even when no server
answers, and calls go on as without STUN; set it to false to have
:cpp:any:`pjsua_init()` fail instead. ``stun_try_ipv6``, false by default, also tries the
IPv6 addresses of the servers. The servers are resolved in the background:
:cpp:any:`pjsua_callback::on_stun_resolution_complete` reports when it is done, so that
the application can add its accounts then and avoid a delay in the first call.
:cpp:any:`pjsua_update_stun_servers()` changes the list later, and
:cpp:any:`pjsua_resolve_stun_servers()` tests a list.

With a STUN server, the UDP SIP transport and the media transports advertise the public
address. An account controls this with :cpp:any:`pjsua_acc_config::sip_stun_use` and
:cpp:any:`pjsua_acc_config::media_stun_use`: ``PJSUA_STUN_USE_DEFAULT`` follows
:cpp:any:`pjsua_config`, ``PJSUA_STUN_USE_DISABLED`` turns STUN off for the account, and,
for media, ``PJSUA_STUN_RETRY_ON_FAILURE``, the default for media, tries the other
servers when the chosen one stops answering.

:cpp:any:`pjsua_detect_nat_type()` finds the type of the NAT with the STUN server
(:rfc:`3489`), and reports it in :cpp:any:`pjsua_callback::on_nat_detect`;
:cpp:any:`pjsua_get_nat_type()` returns the last result. It helps in troubleshooting.
:cpp:any:`pjsua_config::nat_type_in_sdp`, 1 by default, puts the NAT type in the SDP.

STUN alone is not enough for a NAT that maps each destination to a different port
(symmetric NAT). ICE with TURN handles that.


ICE and TURN
------------

ICE (:rfc:`8445`) finds a path for the media that works: each side lists its candidate
addresses in the SDP, its local addresses (host candidates), the public address learned
from STUN (server reflexive) and an address on a TURN server (relayed), and both sides
check the pairs and use the best one that works. Both sides must support ICE; with a side
that does not, the call uses the addresses in the SDP, as without ICE.

Enable ICE in the :cpp:any:`pjsua_media_config`, ``med_cfg``, given to
:cpp:any:`pjsua_init()`:

.. code-block:: c

   med_cfg.enable_ice = PJ_TRUE;

   /* A TURN server, for when no direct path works */
   med_cfg.enable_turn = PJ_TRUE;
   med_cfg.turn_server = pj_str("turn.example.com:3478");
   med_cfg.turn_conn_type = PJ_TURN_TP_UDP;
   med_cfg.turn_auth_cred.type = PJ_STUN_AUTH_CRED_STATIC;
   med_cfg.turn_auth_cred.data.static_cred.username = pj_str("alice");
   med_cfg.turn_auth_cred.data.static_cred.data_type =
       PJ_STUN_PASSWD_PLAIN;
   med_cfg.turn_auth_cred.data.static_cred.data = pj_str("secret");

A TURN server (:rfc:`8656`) relays the media when no direct path works, at the cost of
its bandwidth. ``turn_conn_type`` is ``PJ_TURN_TP_UDP``, the default, ``PJ_TURN_TP_TCP``
or ``PJ_TURN_TP_TLS``, for networks that block UDP; see
:doc:`/guides/network/turn-over-tcp-tls`. With TLS, ``turn_tls_setting`` holds the TLS
settings.

The other ICE settings of :cpp:any:`pjsua_media_config`:

- ``ice_max_host_cands``: the most host candidates, -1 (no limit) by default.
- ``ice_opt``, a :cpp:any:`pj_ice_sess_options`: ``aggressive``, aggressive
  nomination, true by default, and ``trickle``, trickle ICE (:rfc:`8838`), which sends the candidates as
  they are found instead of waiting for all of them, since 2.11 (:pr:`2588`):
  ``PJ_ICE_SESS_TRICKLE_DISABLED``, the default, ``PJ_ICE_SESS_TRICKLE_HALF`` or
  ``PJ_ICE_SESS_TRICKLE_FULL``. See :doc:`/guides/network/trickle-ice`.
- ``ice_no_rtcp``: false by default; true leaves out the candidates for RTCP.
- ``ice_always_update``: true by default; after ICE, the controlling side, normally the
  caller, sends a re-INVITE or UPDATE with the chosen addresses. False sends it only when
  the chosen address differs from the one in the SDP.

An account that needs other settings sets :cpp:any:`pjsua_acc_config::ice_cfg_use` to
``PJSUA_ICE_CONFIG_USE_CUSTOM`` and fills ``ice_cfg``, a :cpp:any:`pjsua_ice_config`, and
does the same for TURN with ``turn_cfg_use`` and ``turn_cfg``, a
:cpp:any:`pjsua_turn_config`. :cpp:any:`pjsua_acc_config_default()` fills both with the
defaults of :cpp:any:`pjsua_media_config`. Only the account's ICE settings can add host
candidates by hand, ``ice_manual_host``, such as the host's address for an application
in a container, since 2.16 (:pr:`4618`); see
:doc:`/guides/network/manual-ice-host-candidates`.

When ICE fails, the call's media status becomes ``PJSUA_CALL_MEDIA_ERROR`` in
:cpp:any:`pjsua_callback::on_call_media_state`. The call report,
:cpp:any:`pjsua_call_dump()`, shows the ICE state and the address pairs in use. For a call
between two ends on one machine, whose address is 192.168.1.48:

.. code-block:: text

   ICE role: Controlling, state: Negotiation Success, comp_cnt: 2
      [0]: L:192.168.1.48:4027 (h) --> R:192.168.1.48:4012 (h)
      [1]: L:192.168.1.48:4003 (h) --> R:192.168.1.48:4031 (h)

``[0]`` is RTP and ``[1]`` RTCP. Both ends use host candidates (``h``), the machine's own
address; across a NAT, the pair would show server reflexive (``s``) or relayed (``r``)
candidates. The caller is the controlling side, which sends the re-INVITE or UPDATE after
ICE, so :cpp:any:`pjsua_callback::on_call_media_state` is called twice at each end: once
for the call and once for that request.


UPnP
----

A router with UPnP opens ports on request. With :pr:`3184`, since 2.13, PJSIP can ask the
router for the public address and port mappings for SIP and media: set
:cpp:any:`pjsua_config::enable_upnp`, false by default, and ``upnp_if_name`` for the
interface to use, the first suitable one if empty. An account can turn it off with
``sip_upnp_use`` and ``media_upnp_use`` set to ``PJSUA_UPNP_USE_DISABLED``. With a STUN
server set, the library uses STUN instead. UPnP needs libupnp, which the build uses when
it finds it; see :doc:`/guides/network/upnp`.


IPv6 and NAT64
--------------

On an IPv6-only network with NAT64, as on some mobile networks, set
:cpp:any:`pjsua_acc_config::nat64_opt` to ``PJSUA_NAT64_ENABLED``, with the account using
IPv6 (``ipv6_sip_use`` and ``ipv6_media_use``). See :doc:`/guides/network/ipv6-nat64`.

Next, :doc:`tls-srtp` explains securing the signaling and the media.
