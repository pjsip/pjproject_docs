NAT Traversal
-------------

-  :ref:`ice`:

   -  :rfc:`5245`
   -  host, srflx, and relayed candidates
   -  aggressive and regular nomination
   -  ICE option tag (:rfc:`5768`)
   -  IPv4, IPv6, NAT64 support
   -  :any:`Trickle ICE </guides/network/trickle-ice>`, since 2.11 (:pr:`2588`), with support for the following standards:

      * Trickle ICE (:rfc:`8838`)
      * Trickle ICE on SIP: (:rfc:`8840`)
      * SIP INFO Package (:rfc:`6086`)
      * SDP for ICE (:rfc:`8839`)
      * SDP media ID (:rfc:`5888`)

-  :ref:`TURN <turn>`:

   -  :rfc:`5766`
   -  DNS SRV resolution
   -  UDP, TCP, :doc:`TLS </guides/security/ssl-tls>` client connection, with the TLS
      server certificate verified (:rfc:`9525`) since 2.18 (:pr:`5278`)
   -  TCP allocations, `accept <https://github.com/pjsip/pjproject/issues/2197>`__ and 
      `connect <https://github.com/pjsip/pjproject/pull/2754>`__ mode 
      (:rfc:`6062`)
   - IPv4/IPv6 allocations (:rfc:`6156`)

-  :ref:`uPnP <upnp>`
   
   - Universal Plug and Play support for SIP UDP and media UDP transports, since 2.13
     (:pr:`3184`)

-  :ref:`STUN <stun>`:

   -  :rfc:`5389`
   -  Some :rfc:`3489`
      compatibility
   -  DNS SRV resolution
   -  short/long term authentication
   -  fingerprinting

-  :ref:`NAT type detection <nat_detect>`:

   -  legacy :rfc:`3489`

-  Other:

   -  :ref:`qos`

