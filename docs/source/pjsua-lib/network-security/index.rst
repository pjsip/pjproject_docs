PJSUA-LIB Network and Security
==============================

Making PJSUA-LIB calls work across NATs and firewalls, securing their signaling and
media, and keeping them up when the network changes. These pages are part of the
:doc:`PJSUA-LIB Guide </pjsua-lib/intro>`:

- :doc:`nat-traversal`: SIP behind a NAT, STUN, ICE and TURN, UPnP, and NAT64.
- :doc:`tls-srtp`: SIP over TLS, certificates and their verification, and SRTP with
  SDES or DTLS-SRTP.
- :doc:`network-changes`: telling the library that the IP address changed, and what it
  does with the registrations and calls.

.. toctree::
   :maxdepth: 1

   NAT traversal <nat-traversal>
   TLS and SRTP <tls-srtp>
   Network changes <network-changes>
