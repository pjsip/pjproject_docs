PJSIP Samples
-------------

The samples of PJSIP's SIP stack, used without PJSUA-LIB, in
:sourcedir:`pjsip-apps/src/samples`. Each runs from a terminal, and the source has more
information. For the samples that use PJSUA-LIB, see :doc:`/api/pjsua-lib/samples`.

.. list-table::
   :header-rows: 1

   * - Sample
     - Library(s)
     - Description
   * - :source:`sipstateless.c <pjsip-apps/src/samples/sipstateless.c>`
     - PJSIP (core)
     - The simplest program on the PJSIP core: a :doc:`module
       </api/generated/pjsip/group/group__PJSIP__MOD>` that answers every incoming
       request except ACK statelessly, with 501 Not Implemented or the status code given
       on the command line. It listens on UDP and TCP.
   * - :source:`stateless_proxy.c <pjsip-apps/src/samples/stateless_proxy.c>`,
       :source:`proxy.h <pjsip-apps/src/samples/proxy.h>`
     - PJSIP (core)
     - A stateless proxy, as RFC 3261 describes, with the :doc:`core proxy layer
       </api/generated/pjsip/group/group__PJSIP__PROXY__CORE>`.
   * - :source:`stateful_proxy.c <pjsip-apps/src/samples/stateful_proxy.c>`,
       :source:`proxy.h <pjsip-apps/src/samples/proxy.h>`
     - PJSIP (core)
     - A stateful proxy, as RFC 3261 describes, which forwards requests in
       :doc:`transactions </api/generated/pjsip/group/group__PJSIP__TRANSACT__TRANSACTION>`.
   * - :source:`invtester.c <pjsip-apps/src/samples/invtester.c>`
     - PJSIP, PJSIP-UA
     - Sends an INVITE or a re-INVITE without SDP, for testing.
   * - :source:`sipecho.c <pjsip-apps/src/samples/sipecho.c>`
     - PJSIP, PJSIP-UA
     - Answers incoming calls with their own SDP, so that the caller's media comes back
       to it, and accepts registrations; it can also make a call. Useful as an
       auto-answering test server. UDP, TCP or IPv6.
   * - :source:`pjsip-perf.c <pjsip-apps/src/samples/pjsip-perf.c>`
     - PJSIP, PJSIP-UA
     - Measures the SIP performance of PJSIP or of another SIP endpoint, as a client that
       sends requests and calls, a server that answers them, or both in one program. The
       server handles requests statelessly, statefully or with an :doc:`INVITE session
       </api/generated/pjsip/group/group__PJSIP__INV>`, depending on the user part of the
       request URI. Signaling only, with no RTP.
   * - :source:`simpleua.c <pjsip-apps/src/samples/simpleua.c>`,
       :source:`util.h <pjsip-apps/src/samples/util.h>`
     - PJSIP, PJSIP-UA, PJMEDIA (Codec, Audiodev, Videodev)
     - A SIP user agent with audio and video, on PJSIP and PJMEDIA: it makes or answers
       one call, negotiates the SDP, and streams the media with the sound device and the
       camera. It does not register.
   * - :source:`embedded_ua.c <pjsip-apps/src/samples/embedded_ua.c>`
     - PJSIP, PJSIP-UA, PJMEDIA
     - A complete user agent on PJSIP and PJMEDIA, with no console input, configured by
       compile-time macros and controlled by MESSAGE requests, so that it can run on
       constrained targets such as Zephyr RTOS: registration, digest authentication,
       several concurrent calls, PRACK, re-INVITE and UPDATE, hold, G.711 or G.722 with
       DTMF, and optionally TLS and SRTP. See the :doc:`PJSIP Guide
       </pjsip-guide/getting-started>`.
   * - :source:`siprtp.c <pjsip-apps/src/samples/siprtp.c>`
     - PJSIP, PJSIP-UA, PJMEDIA
     - Measures audio quality under load, with RTCP: it makes or answers many calls and
       reports the packet loss, jitter and round-trip time of each. Unlike a normal PJMEDIA
       application, it sends the encoded RTP packets itself, in its own thread, rather
       than through a :doc:`stream </api/generated/pjmedia/group/group__PJMED__STRM>`.
