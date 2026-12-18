TLS and SRTP in PJSUA2
======================

A PJSUA2 application secures its SIP signaling with TLS and its media with SRTP. This page
explains both, in C++; the other languages use the same classes (see :ref:`each language's
page <by_language>`). It applies to the current PJSIP release; a feature added recently
says which release added it. PJSIP needs a TLS library for both, OpenSSL, GnuTLS, Mbed TLS
or the platform's own; see :doc:`/guides/security/ssl-tls` for the choice and the build,
and :doc:`/guides/security/srtp` for SRTP in all API layers.

.. contents:: Table of Contents
    :depth: 2


SIP over TLS
------------

Create a TLS transport with :cpp:any:`pj::Endpoint::transportCreate()`, the type
``PJSIP_TRANSPORT_TLS``, and the TLS settings in the ``tlsConfig`` of the
:cpp:any:`pj::TransportConfig`; here ``ep`` is the endpoint:

.. code-block:: c++

   TransportConfig tp_cfg;
   tp_cfg.port = 5061;
   tp_cfg.tlsConfig.CaListFile = "ca.pem";
   tp_cfg.tlsConfig.verifyServer = true;
   tp_cfg.tlsConfig.proto = PJ_SSL_SOCK_PROTO_TLS1_2 | PJ_SSL_SOCK_PROTO_TLS1_3;
   ep.transportCreate(PJSIP_TRANSPORT_TLS, tp_cfg);

The transport listens on the port, 0 for any free one, and makes the outgoing TLS
connections. A request goes over TLS when its destination says so: a ``sips:`` URI, or
``;transport=tls`` in the URI or in the first proxy. For an account, put it in the
registrar and proxy addresses of its :cpp:any:`pj::AccountConfig`, ``acc_cfg``:

.. code-block:: c++

   acc_cfg.regConfig.registrarUri = "sip:sip.example.com;transport=tls";
   acc_cfg.sipConfig.proxies.push_back("sip:sip.example.com;transport=tls");

The settings of :cpp:any:`pj::TlsConfig`:

- ``CaListFile`` or ``CaListPath``: the CA certificates that the transport trusts, to
  verify the other side's certificate. Some platforms, such as Android, give the TLS
  library no CA certificates of their own.
- ``certFile``, ``privKeyFile`` and ``password``: the transport's own certificate and
  key, which it presents to clients that connect to it, and to servers that ask for a
  client certificate. ``CaBuf``, ``certBuf`` and ``privKeyBuf`` give them in memory
  instead, and are ignored when a file or path is set. On Windows with Schannel,
  ``certLookupType`` and ``certLookupKeyword`` take the certificate from the system's
  store.
- ``verifyServer``, false by default: whether to drop the connection when the server's
  certificate fails verification. When false, the connection goes on, and the
  application can check the result itself (see below).
- ``verifyClient``, false by default, does the same for the certificates of clients
  that connect to the transport, and ``requireClientCert``, false by default, refuses
  clients that send none.
- ``proto``: the TLS versions, a bitmask of ``pj_ssl_sock_proto`` values. The default,
  ``PJSIP_SSL_DEFAULT_PROTO``, is TLS 1.0, 1.1 and 1.2: **TLS 1.3 is not enabled by
  default**. Set ``proto`` to allow it, as above.
- ``ciphers``: the cipher suites, in order; empty, the default, uses the TLS library's
  list. :cpp:any:`pj::Endpoint::utilSslGetAvailableCiphers()` lists them.
- ``msecTimeout``: the time allowed for the TLS handshake, in milliseconds; 0, the
  default, waits without limit.

Verification checks that a trusted CA signed the server's certificate, and that the
certificate names the server: the host of the destination URI must match a DNS or IP
entry, or a ``sip:`` or ``sips:`` URI, in the certificate's subjectAltName, or its
Common Name when it has no subjectAltName. Wildcard certificates do not match
(:rfc:`5922`).

:cpp:any:`pj::Endpoint::onTransportState()` reports each TLS connection, with a
:cpp:any:`pj::TlsInfo` in ``tlsInfo``: ``cipherName``, ``verifyStatus``, 0
(``PJ_SSL_CERT_ESUCCESS``) when verification passed, with the reasons in ``verifyMsgs``
otherwise, and the certificates in ``localCertInfo`` and ``remoteCertInfo``. Its
``protocol`` holds the versions that the transport allows, not the one that the
connection uses.


SRTP
----

SRTP (:rfc:`3711`) encrypts the RTP and RTCP of the calls. The account's
:cpp:any:`pj::AccountMediaConfig` (``AccountConfig::mediaConfig``) controls it:

- ``srtpUse``: ``PJMEDIA_SRTP_DISABLED``, the default; ``PJMEDIA_SRTP_OPTIONAL``, which
  offers SRTP and also accepts calls without it; or ``PJMEDIA_SRTP_MANDATORY``, which
  accepts only calls with SRTP.
- ``srtpSecureSignaling``: the signaling that SRTP needs, 1 by default: 0, any; 1, TLS
  to the next hop; 2, end-to-end TLS, a ``sips:`` URI.
- ``srtpOpt``: the keying methods in ``keyings``, and the crypto suites in ``cryptos``.

With the default ``srtpSecureSignaling`` of 1, enabling SRTP, even as optional, makes
calls that do not go over TLS fail: :cpp:any:`pj::Call::makeCall()` throws
``PJSIP_ESESSIONINSECURE``, and an incoming call is rejected with 406 (Not Acceptable). The library
decides from the destination URI or the first proxy, as above. Set it to 0 to use SRTP
without TLS.

The keys come from one of two keying methods:

- SDES (:rfc:`4568`): the keys are in the SDP, so they are safe only when the signaling
  is. This is why ``srtpSecureSignaling`` defaults to 1.
- DTLS-SRTP (:rfc:`5764`): a DTLS handshake on the media path makes the keys, and the
  SDP carries only the certificate's fingerprint. It needs PJSIP built with OpenSSL and
  :c:macro:`PJMEDIA_SRTP_HAS_DTLS` set to 1, 0 by default; it is in PJSIP since 2.7.

``srtpOpt.keyings`` lists the methods in order, ``PJMEDIA_SRTP_KEYING_SDES`` and
``PJMEDIA_SRTP_KEYING_DTLS_SRTP``; empty, the default, means both, SDES first. An offer
uses the first method; an answer uses the method of the offer. ``srtpOpt.cryptos``
limits the crypto suites, all of them by default;
:cpp:any:`pj::Endpoint::srtpCryptoEnum()` lists their names.

The call report, :cpp:any:`pj::Call::dump()`, shows whether SRTP is active, and its
crypto suite.


A program
---------

This program creates a TLS transport with a self-signed certificate, which it also
trusts, and calls its own address over TLS with SRTP required. It uses the classes of
:doc:`call`, with an endpoint subclass that reports the TLS connections. Create the
certificate and its key in the program's directory first:

.. code-block:: shell

   openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem \
       -days 365 -subj "/CN=127.0.0.1" -addext "subjectAltName=IP:127.0.0.1"

The program:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>
   #include <sstream>

   using namespace pj;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> media_count(0);

   class MyEndpoint : public Endpoint
   {
   public:
       /* Each TLS connection: its cipher and the result of the verification */
       void onTransportState(const OnTransportStateParam &prm) override
       {
           if (prm.tlsInfo.isEmpty() || prm.state != PJSIP_TP_STATE_CONNECTED)
               return;

           const TlsInfo &tls = prm.tlsInfo;
           std::cout << "TLS to " << tls.remoteAddr << ": " << tls.cipherName
                     << ", certificate "
                     << (tls.verifyStatus == PJ_SSL_CERT_ESUCCESS ?
                         "verified" : "not verified") << std::endl;
       }
   };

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
       MyEndpoint ep;

       try {
           ep.libCreate();

           EpConfig ep_cfg;
           /* Short output for the sample; the default, 4, aids troubleshooting */
           ep_cfg.logConfig.consoleLevel = 2;
           ep.libInit(ep_cfg);

           /* A TLS transport, with the certificate it presents and the CA
            * certificate it trusts: here the same self-signed certificate
            */
           TransportConfig tp_cfg;
           tp_cfg.port = 50061;
           tp_cfg.tlsConfig.proto = PJ_SSL_SOCK_PROTO_TLS1_2 |
                                    PJ_SSL_SOCK_PROTO_TLS1_3;
           tp_cfg.tlsConfig.certFile = "cert.pem";
           tp_cfg.tlsConfig.privKeyFile = "key.pem";
           tp_cfg.tlsConfig.CaListFile = "cert.pem";
           tp_cfg.tlsConfig.verifyServer = true;
           ep.transportCreate(PJSIP_TRANSPORT_TLS, tp_cfg);

           ep.libStart();

           /* SRTP is required in the account's calls */
           MyAccount acc;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:127.0.0.1:50061";
           acc_cfg.mediaConfig.srtpUse = PJMEDIA_SRTP_MANDATORY;
           acc.create(acc_cfg);

           /* An audio-only call to our own address, over TLS */
           MyCall *call = new MyCall(acc);
           CallOpParam prm(true);
           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           try {
               call->makeCall("sip:127.0.0.1:50061;transport=tls", prm);
           } catch (Error &) {
               delete call;
               throw;
           }
           wait_until([] { return media_count == 2; });

           /* The SRTP line of the call report */
           std::istringstream dump(call->dump(true, ""));
           std::string line;
           while (std::getline(dump, line)) {
               if (line.find("SRTP") != std::string::npos)
                   std::cout << line << std::endl;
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

Its output:

.. code-block:: text

   14:03:10.388         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   14:03:10.388         sip_endpoint.c  .Creating endpoint instance...
   14:03:10.389                  pjlib  .select() I/O Queue created (0x5fc5b0ce5218)
   14:03:10.389         sip_endpoint.c  .Module "mod-msg-print" registered
   14:03:10.389        sip_transport.c  .Transport manager created.
   14:03:10.389           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0: CALLING
   TLS to 127.0.0.1:50061: TLS_AES_256_GCM_SHA384, certificate verified
   TLS to 127.0.0.1:59707: TLS_AES_256_GCM_SHA384, certificate verified
   Call 1: INCOMING
   Call 1: CONNECTING
   Call 0: CONNECTING
   Call 0: CONFIRMED
   Call 1: CONFIRMED
        SRTP status: Active Crypto-suite: AES_256_CM_HMAC_SHA1_80
   Call 0: DISCONNECTED
   Call 1: DISCONNECTED

The two TLS lines are the two ends of one connection: the caller's, to port 50061, and
the one the transport accepted, from the caller's port, which changes from run to run.
Both use TLS 1.3, which the cipher suite ``TLS_AES_256_GCM_SHA384`` shows, and both
certificates were verified. Without the ``proto`` setting, the connection would use
TLS 1.2. The SRTP line shows that the call's audio is encrypted, with the crypto suite
that SDES agreed.

Next, :doc:`network-changes` explains keeping registrations and calls working when the
network changes.
