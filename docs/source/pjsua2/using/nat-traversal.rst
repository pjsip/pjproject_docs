NAT Traversal in PJSUA2: STUN, TURN, ICE and UPnP
=================================================

A PJSUA2 application behind a NAT or a firewall needs help to receive SIP requests and,
above all, media: the addresses it sees are private, and the NAT drops packets it does not
expect. This page explains the settings that deal with this, in C++; the other languages
use the same classes (see :ref:`each language's page <by_language>`). It applies to the
current PJSIP release; a feature added recently says which release added it. For the
background, see :doc:`/guides/network/nat-traversal-introduction` and
:doc:`/guides/network/getting-around-nat`.

.. contents:: Table of Contents
    :depth: 2


The settings
------------

The NAT settings are in two places:

- the endpoint's :cpp:any:`pj::UaConfig` (``EpConfig::uaConfig``), set once in
  :cpp:any:`pj::Endpoint::libInit()`: the STUN servers and UPnP;
- each account's :cpp:any:`pj::AccountNatConfig` (``AccountConfig::natConfig``):
  whether the account uses STUN and UPnP, ICE, TURN, and the SIP signaling settings.

Most applications that register with a SIP server need only the defaults for SIP, and
ICE, with a STUN server and often a TURN server, for media.


SIP signaling behind a NAT
--------------------------

The defaults handle SIP behind a NAT when the account registers:

- Every request carries the ``rport`` parameter in Via (:rfc:`3581`), so the server
  sends the responses back to the address and port that the request came from.
- ``contactRewriteUse``, 1 by default, makes the account learn its public address from
  the Via of the REGISTER response, and register again with it in the Contact, so that
  requests from the server reach it. ``contactRewriteMethod`` decides how.
- ``viaRewriteUse``, 1 by default, puts the same address in the Via of later requests.
- ``udpKaIntervalSec``, 15 seconds by default, sends ``udpKaData`` (CR-LF by default) to
  the registrar over UDP to keep the NAT's mapping open; 0 disables it.
- ``sipOutboundUse``, 1 by default, uses SIP outbound (:rfc:`5626`) with TCP and TLS:
  the server sends requests over the connection the registration opened. It does
  nothing with UDP.

``sdpNatRewriteUse``, 0 by default, puts the address learned from the registration in
the SDP too, but only when neither STUN nor ICE is used. TCP and TLS connections often
work better through NATs than UDP; see :doc:`/guides/sip/sip-over-tcp`.


STUN
----

A STUN server (:rfc:`5389`) tells a client its public address. Set the servers in
``UaConfig::stunServer``: a list of domain names, host names or IP addresses, each with
an optional port (3478 by default), in the ``ep_cfg`` given to
:cpp:any:`pj::Endpoint::libInit()`. The library resolves them and uses the first one
that answers:

.. code-block:: c++

   ep_cfg.uaConfig.stunServer.push_back("stun.example.com");

With ``stunIgnoreFailure``, true by default, the library starts even when no server
answers; set it to false to have :cpp:any:`pj::Endpoint::libInit()` fail instead.
``stunTryIpv6``, false by default, also tries the IPv6 addresses of the servers.
:cpp:any:`pj::Endpoint::natUpdateStunServers()` changes the list later, and
:cpp:any:`pj::Endpoint::natCheckStunServers()` tests a list and reports the result in
:cpp:any:`pj::Endpoint::onNatCheckStunServersComplete()`.

With a STUN server, the UDP SIP transport and the media transports advertise the public
address. An account controls this with ``sipStunUse`` and ``mediaStunUse``:
``PJSUA_STUN_USE_DEFAULT`` follows the endpoint, ``PJSUA_STUN_USE_DISABLED`` turns
STUN off for the account, and, for media, ``PJSUA_STUN_RETRY_ON_FAILURE`` tries the
other servers when the chosen one stops answering.

:cpp:any:`pj::Endpoint::natDetectType()` finds the type of the NAT with the STUN server
(:rfc:`3489`), and reports it in :cpp:any:`pj::Endpoint::onNatDetectionComplete()`; it
helps in troubleshooting. ``UaConfig::natTypeInSdp``, 1 by default, puts the NAT type in
the SDP.

STUN alone is not enough for a NAT that maps each destination to a different port
(symmetric NAT). ICE with TURN handles that.


ICE and TURN
------------

ICE (:rfc:`8445`) finds a path for the media that works: each side lists its candidate
addresses in the SDP, its local addresses (host candidates), the public address learned
from STUN (server reflexive) and an address on a TURN server (relayed), and both sides
check the pairs and use the best one that works. Both sides must support ICE; with a
side that does not, the call uses the addresses in the SDP, as without ICE.

Enable ICE in the account's :cpp:any:`pj::AccountConfig`, ``acc_cfg``:

.. code-block:: c++

   acc_cfg.natConfig.iceEnabled = true;

   /* A TURN server, for when no direct path works */
   acc_cfg.natConfig.turnEnabled = true;
   acc_cfg.natConfig.turnServer = "turn.example.com:3478";
   acc_cfg.natConfig.turnConnType = PJ_TURN_TP_UDP;
   acc_cfg.natConfig.turnUserName = "alice";
   acc_cfg.natConfig.turnPassword = "secret";

A TURN server (:rfc:`8656`) relays the media when no direct path works, at the cost of
its bandwidth. ``turnConnType`` is ``PJ_TURN_TP_UDP``, the default, ``PJ_TURN_TP_TCP``
or ``PJ_TURN_TP_TLS``, for networks that block UDP; see
:doc:`/guides/network/turn-over-tcp-tls`. With TLS, ``turnTlsConfig`` holds the TLS
settings, in PJSUA2 since 2.18 (:pr:`5278`); to verify the server's certificate, set its
``verifyServer`` and the CA certificates, changing the fields in place, since its
defaults differ from a new :cpp:any:`pj::TlsConfig`.

The other ICE settings of :cpp:any:`pj::AccountNatConfig`:

- ``iceMaxHostCands``: the most host candidates, -1 (no limit) by default;
  ``iceManualHost`` adds host candidates by hand, such as the host's address for an
  application in a container, since 2.16 (:pr:`4618`); see
  :doc:`/guides/network/manual-ice-host-candidates`.
- ``iceAggressiveNomination``: true by default.
- ``iceNoRtcp``: false by default; true leaves out the candidates for RTCP.
- ``iceAlwaysUpdate``: true by default; after ICE, the controlling side, normally the
  caller, sends a re-INVITE or UPDATE with the chosen addresses. False sends it only
  when the chosen address differs from the one in the SDP.
- ``iceTrickle``: trickle ICE (:rfc:`8838`), which sends the candidates as they are
  found instead of waiting for all of them, since 2.11 (:pr:`2588`):
  ``PJ_ICE_SESS_TRICKLE_DISABLED``, the default, ``PJ_ICE_SESS_TRICKLE_HALF`` or
  ``PJ_ICE_SESS_TRICKLE_FULL``. See :doc:`/guides/network/trickle-ice`.

When ICE fails, the call's audio status becomes ``PJSUA_CALL_MEDIA_ERROR`` in
:cpp:any:`pj::Call::onCallMediaState()`. The call report,
:cpp:any:`pj::Call::dump()`, shows the ICE state and the address pairs in use, as the
program below does.


UPnP
----

A router with UPnP opens ports on request. With :pr:`3184`, since 2.13, PJSIP can ask
the router for the public address and port mappings for SIP and media: set
``UaConfig::enableUpnp``, false by default, and ``upnpIfName`` for the interface to use,
the first suitable one if empty. An account can turn it off with ``sipUpnpUse`` and
``mediaUpnpUse`` set to ``PJSUA_UPNP_USE_DISABLED``. With a STUN server set, the library
uses STUN instead. UPnP needs libupnp, which the build uses when it finds it; see
:doc:`/guides/network/upnp`.


IPv6 and NAT64
--------------

On an IPv6-only network with NAT64, as on some mobile networks, set ``nat64Opt`` to
``PJSUA_NAT64_ENABLED``, with the account using IPv6 (``ipv6Use`` in
:cpp:any:`pj::AccountSipConfig` and :cpp:any:`pj::AccountMediaConfig`). See :doc:`/guides/network/ipv6-nat64`.


A program
---------

This program calls its own address with ICE enabled, and prints the ICE part of the call
report. It uses the classes of :doc:`call`:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>
   #include <sstream>

   using namespace pj;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> media_count(0);

   class MyCall : public Call
   {
   public:
       MyCall(Account &acc, int call_id = PJSUA_INVALID_ID)
       : Call(acc, call_id)
       { }

       void onCallState(OnCallStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();

           std::cout << "Call " << ci.id << ": " << ci.stateText << std::endl;

           /* The call is no longer valid once this callback returns */
           if (ci.state == PJSIP_INV_STATE_DISCONNECTED)
               delete this;
       }

       void onCallMediaState(OnCallMediaStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();
           AudDevManager &mgr = Endpoint::instance().audDevManager();

           for (unsigned i = 0; i < ci.media.size(); ++i) {
               if (ci.media[i].type == PJMEDIA_TYPE_AUDIO &&
                   ci.media[i].status == PJSUA_CALL_MEDIA_ACTIVE)
               {
                   AudioMedia aud_med = getAudioMedia(i);
                   aud_med.startTransmit(mgr.getPlaybackDevMedia());
                   mgr.getCaptureDevMedia().startTransmit(aud_med);
               }
           }
           ++media_count;
       }
   };

   class MyAccount : public Account
   {
   public:
       ~MyAccount()
       {
           shutdown();
       }

       /* Answer every incoming call */
       void onIncomingCall(OnIncomingCallParam &iprm) override
       {
           MyCall *call = new MyCall(*this, iprm.callId);
           CallOpParam prm(true);

           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           prm.statusCode = PJSIP_SC_OK;
           call->answer(prm);
       }
   };

   /* Wait up to 5 seconds for a condition that the callbacks make true */
   template <class Cond>
   static bool wait_until(Cond cond)
   {
       for (int i = 0; i < 500 && !cond(); ++i)
           pj_thread_sleep(10);
       return cond();
   }

   int main()
   {
       Endpoint ep;

       try {
           ep.libCreate();

           EpConfig ep_cfg;
           /* Short output for the sample; the default, 4, aids troubleshooting */
           ep_cfg.logConfig.consoleLevel = 2;
           ep.libInit(ep_cfg);

           TransportConfig tp_cfg;
           tp_cfg.port = 50060;
           ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           ep.libStart();

           MyAccount acc;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:127.0.0.1:50060";
           acc_cfg.natConfig.iceEnabled = true;
           acc.create(acc_cfg);

           /* An audio-only call to our own address */
           MyCall *call = new MyCall(acc);
           CallOpParam prm(true);
           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           try {
               call->makeCall("sip:127.0.0.1:50060", prm);
           } catch (Error &) {
               delete call;
               throw;
           }

           /* Both ends get their media, then the re-INVITE after ICE */
           wait_until([] { return media_count >= 4; });

           /* The ICE lines of the call report: the chosen address pairs */
           std::istringstream dump(call->dump(true, ""));
           std::string line;
           while (std::getline(dump, line)) {
               if (line.find("ICE") != std::string::npos ||
                   line.find("--> R:") != std::string::npos)
               {
                   std::cout << line << std::endl;
               }
           }

           ep.hangupAllCalls();
           pj_thread_sleep(500);

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output, on a machine whose address is 192.168.1.19:

.. code-block:: text

   13:58:52.439         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   13:58:52.440         sip_endpoint.c  .Creating endpoint instance...
   13:58:52.440                  pjlib  .select() I/O Queue created (0x5945ee1e0218)
   13:58:52.440         sip_endpoint.c  .Module "mod-msg-print" registered
   13:58:52.440        sip_transport.c  .Transport manager created.
   13:58:52.440           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0: CALLING
   Call 1: CONNECTING
   Call 0: CONNECTING
   Call 0: CONFIRMED
   Call 1: CONFIRMED
        ICE role: Controlling, state: Negotiation Success, comp_cnt: 2
           [0]: L:192.168.1.19:4005 (h) --> R:192.168.1.19:4022 (h)
           [1]: L:192.168.1.19:4006 (h) --> R:192.168.1.19:4034 (h)
   Call 0: DISCONNECTED
   Call 1: DISCONNECTED

Both ends use host candidates (``h``), the machine's own address; across a NAT, the pair
would show server reflexive (``s``) or relayed (``r``) candidates. ``[0]`` is RTP and
``[1]`` RTCP, and the ports change from run to run. The caller is the controlling side,
which sends the re-INVITE after ICE: the program waits for the fourth call to
``onCallMediaState()``, two for the call and two for the re-INVITE.

Next, :doc:`tls-srtp` explains securing the signaling and the media.
