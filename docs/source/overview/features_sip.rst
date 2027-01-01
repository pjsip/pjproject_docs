SIP Capabilities
-----------------

.. contents:: Table of Contents
    :depth: 2

List of supported SIP features and link to the relevant PJSIP documentation and/or the standard document.


Base specs
~~~~~~~~~~~~~~~~~

- Core methods: :rfc:`3261`:
  INVITE, CANCEL, BYE, REGISTER, OPTIONS, INFO
- Digest authentication (:rfc:`2617`), with SHA-256 and SHA-512/256 (:rfc:`7616`,
  :rfc:`8760`; SHA-256 since 2.12, :pr:`2753`, full support since 2.15, :pr:`4118`;
  SHA-256 also with the Windows SChannel backend in pjproject ``master`` after 2.18,
  :pr:`5607`); see
  :doc:`/guides/security/digest-authentication`
- Answering authentication challenges asynchronously, since 2.17 (:pr:`4816`); see
  :doc:`/guides/security/asynchronous-authentication`
- Encoding and parsing of Bearer authentication (OAuth 2.0)
  (:rfc:`8898`)

Transports
~~~~~~~~~~~~~~
-  UDP, :any:`TCP </guides/sip/sip-over-tcp>`, 
   :any:`TLS (server or mutual) </guides/security/ssl-tls>`
-  TCP sockets created and bound by the application instead of PJSIP, with the
   :cpp:any:`pjsip_tcp_transport_cfg::sock_create` callback (PJSIP layer), in
   pjproject ``master`` after 2.18 (:pr:`5588`)
-  DNS SRV resolution (:rfc:`3263`)
-  :doc:`Server failover </guides/sip/dns-srv-failover>`: a request that gets no answer
   or a 503 goes to the next server, and the servers that failed are remembered
   (:rfc:`3263` section 4.3), since 2.18 (:pr:`5293`)
-  :any:`IPv6 </guides/network/ipv6-nat64>`
-  :any:`QoS </guides/network/qos>` (DSCP, WMM)
-  :doc:`Server affinity </guides/sip/server-affinity>`: an account's requests stay on
   one server of a DNS SRV set, since 2.18 (:pr:`4966` for TCP and TLS, :pr:`4977` for
   UDP)
-  :doc:`IP address change handling </guides/network/ip-address-change>`, for devices
   that move between networks

Routing/NAT
~~~~~~~~~~~~~~~
- rport (:rfc:`3581`)
- Service-Route header (:rfc:`3608`)
- SIP outbound for TCP/TLS (:rfc:`5626`)
- Path header (with SIP outbound) (:rfc:`3327`)
- ICE option tag (:rfc:`5768`)
- :any:`Trickle ICE </guides/network/trickle-ice>` on SIP: (:rfc:`8840`)


Call
~~~~~~~~~~~~~~~~
-  Offer/answer (:rfc:`3264`)
-  hold, unhold: with ``a=sendonly`` as :rfc:`3264` says, or with ``c=0.0.0.0`` for old
   peers (:rfc:`2543`)
-  media direction of each stream set by the application (sendonly, recvonly, inactive),
   since 2.12 (:pr:`2705`)
-  Call-ID chosen by the application, since 2.15 (:pr:`4052`)
-  SDP managed by the application, for a signalling-plane back-to-back user agent, since
   2.18 (:pr:`5255`)
-  late SDP negotiation: re-INVITE without SDP reported to the application, and the ACK
   with the SDP answer sent by it, since 2.18 (:pr:`5265`)
-  keeping a call when a request inside it fails with 408 or 481 (:rfc:`5057`), since
   2.18 (:pr:`5000`)
-  :any:`redirection </guides/sip/redirection>`
-  transfer/REFER (attended and unattended):

   -  Base (:rfc:`3515`)
   -  replaces (:rfc:`3891`)
   -  Referred-by (:rfc:`3892`)

-  sipfrag support (:rfc:`3420`)
-  norefersub (:rfc:`4488`)
-  UPDATE (:rfc:`3311`)
-  100rel/PRACK (:rfc:`3262`)
-  tel: URI (:rfc:`3966`)
-  Session Timers (:rfc:`4028`)
-  :doc:`DTMF </guides/sip/dtmf>` with SIP INFO (``application/dtmf-relay``), besides
   RTP telephone events
-  Session recording server, SIPREC (:rfc:`7866`, metadata :rfc:`7865`): receiving
   recording sessions, since 2.16 (:pr:`4132`), when built with
   :c:macro:`PJSIP_HAS_SIPREC`
-  Reason header (:rfc:`3326`,
   :ref:`partially supported <guide_adding_custom_header>`)
-  P-Header (:rfc:`3325`,
   :ref:`partially supported <guide_adding_custom_header>`)

SDP
~~~~~~~~~~~~~
- :rfc:`2327` (obsoleted by
  :rfc:`4566`)
- RTCP attribute (:rfc:`3605`)
- :any:`IPv6 support </guides/network/ipv6-nat64>` (:rfc:`3266`)
- SDP media ID (:rfc:`5888`)
- SDP for ICE (:rfc:`8839`)

   
Presence and IM
~~~~~~~~~~~~~~~~~~~~~
-  Event framework (SUBSCRIBE, NOTIFY) (:rfc:`3265`)
-  Event publication (PUBLISH) (:rfc:`3903`)
-  MESSAGE (:rfc:`3428`)
-  typing indication (:rfc:`3994`)
-  pidf+xml (:rfc:`3856`, 
   :rfc:`3863`)
-  xpidf+xml 
-  RPID (subset) (:rfc:`4480`)
-  Dialog event package (:rfc:`4235`), for :doc:`busy lamp field
   </guides/sip/blf-dialog-event>`, since 2.15 (:pr:`3754`)


Other extensions
~~~~~~~~~~~~~~~~~~~~~~~~
-  INFO (:rfc:`2976`)
-  AKA, AKA-v2 authentication (:rfc:`3310`, 
   :rfc:`4169`)
-  ICE option tag (:rfc:`5768`)
-  `Message summary/message waiting indication <https://github.com/pjsip/pjproject/issues/982>`__ 
   (MWI, :rfc:`3842`)
-  Multipart (:rfc:`2046`, 
   :rfc:`5621`)


Compliance, best current practices
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
-  Issues with Non-INVITE transaction (:rfc:`4320`)
-  Issues with INVITE transaction (:rfc:`4321`)
-  Multiple dialog usages (:rfc:`5057`)
-  SIP torture messages (:rfc:`4475`, tested when
   applicable)
-  SIP torture for IPv6 (:rfc:`5118`)
-  Message Body Handling (:rfc:`5621`. 
   Partial compliance: multipart is supported, but *Content-Disposition* header is not
   handled)
-  The use of SIPS (:rfc:`5630`. 
   Partial compliance: SIPS is supported, but still make use of *transport=tls*
   parameter)
