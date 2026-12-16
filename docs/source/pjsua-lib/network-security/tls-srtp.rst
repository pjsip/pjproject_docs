TLS and SRTP in PJSUA-LIB
=========================

A PJSUA-LIB application secures its SIP signaling with TLS and its media with SRTP. This
page explains both, in C. It is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`,
applies to the current PJSIP release, and gives the release that added a recent feature.
Its snippets go into an application built as in :doc:`/pjsua-lib/getting-started`; each
says where in :ref:`the life cycle <pjsua_lib_life_cycle>` it belongs. PJSIP needs a TLS library for both, OpenSSL, GnuTLS, Mbed TLS or the platform's own; see
:doc:`/guides/security/ssl-tls` for the choice and the build, and
:doc:`/guides/security/srtp` for SRTP in all API layers.

.. contents:: Table of Contents
    :depth: 2


SIP over TLS
------------

Create a TLS transport with :cpp:any:`pjsua_transport_create()`, the type
``PJSIP_TRANSPORT_TLS``, and the TLS settings in the ``tls_setting`` of the
:cpp:any:`pjsua_transport_config`, a :cpp:any:`pjsip_tls_setting`, after
:cpp:any:`pjsua_init()` and before :cpp:any:`pjsua_start()`, as for the other
transports:

.. code-block:: c

   pjsua_transport_config tp_cfg;
   pjsua_transport_id tp_id;
   pj_status_t status;

   pjsua_transport_config_default(&tp_cfg);
   tp_cfg.port = 5061;
   tp_cfg.tls_setting.ca_list_file = pj_str("ca.pem");
   tp_cfg.tls_setting.verify_server = PJ_TRUE;
   tp_cfg.tls_setting.proto = PJ_SSL_SOCK_PROTO_TLS1_2 |
                              PJ_SSL_SOCK_PROTO_TLS1_3;
   status = pjsua_transport_create(PJSIP_TRANSPORT_TLS, &tp_cfg, &tp_id);

The transport listens on the port, 0 for any free one, and makes the outgoing TLS
connections. A request goes over TLS when its destination says so: a ``sips:`` URI, or
``;transport=tls`` in the URI or in the first proxy. For an account, put it in the
registrar and proxy addresses of its :cpp:any:`pjsua_acc_config`, ``acc_cfg``, before
:cpp:any:`pjsua_acc_add()`:

.. code-block:: c

   acc_cfg.reg_uri = pj_str("sip:sip.example.com;transport=tls");
   acc_cfg.proxy_cnt = 1;
   acc_cfg.proxy[0] = pj_str("sip:sip.example.com;transport=tls");

The settings of :cpp:any:`pjsip_tls_setting`:

- ``ca_list_file`` or ``ca_list_path``: the CA certificates that the transport trusts,
  to verify the other side's certificate. Some platforms, such as Android, give the TLS
  library no CA certificates of their own.
- ``cert_file``, ``privkey_file`` and ``password``: the transport's own certificate and
  key, which it presents to clients that connect to it, and to servers that ask for a
  client certificate. ``ca_buf``, ``cert_buf`` and ``privkey_buf`` give them in memory
  instead. On Windows with Schannel, ``cert_lookup`` takes the certificate from the
  system's store.
- ``verify_server``, false by default: whether to drop the connection when the server's
  certificate fails verification. When false, the connection goes on, and the
  application can check the result itself (see below).
- ``verify_client``, false by default, does the same for the certificates of clients that
  connect to the transport, and ``require_client_cert``, false by default, refuses
  clients that send none.
- ``proto``: the TLS versions, a bitmask of ``pj_ssl_sock_proto`` values. The default,
  :c:macro:`PJSIP_SSL_DEFAULT_PROTO`, is TLS 1.0, 1.1 and 1.2: **TLS 1.3 is not enabled
  by default**. Set ``proto`` to allow it, as above; without it, two PJSIP ends use
  TLS 1.2.
- ``ciphers`` and ``ciphers_num``: the cipher suites, in order; none, the default, uses
  the TLS library's list. :cpp:any:`pj_ssl_cipher_get_availables()` lists them.
- ``timeout``: the time allowed for the TLS handshake; zero, the default, waits without
  limit.

Verification checks that a trusted CA signed the server's certificate, and that the
certificate names the server: the host of the destination URI must match a DNS or IP
entry, or a ``sip:`` or ``sips:`` URI, in the certificate's subjectAltName, or its Common
Name when it has no subjectAltName. Wildcard certificates do not match (:rfc:`5922`).

For a test on one machine, a self-signed certificate can serve as the transport's
certificate (``cert_file`` and ``privkey_file``) and as its trusted CA
(``ca_list_file``). Create it, with its key, with OpenSSL:

.. code-block:: shell

   openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem \
       -days 365 -subj "/CN=127.0.0.1" -addext "subjectAltName=IP:127.0.0.1"

:cpp:any:`pjsua_callback::on_transport_state` reports each TLS connection. For a secure
transport, ``ext_info`` in its ``info`` argument is a :cpp:any:`pjsip_tls_state_info`,
whose ``ssl_sock_info``, a :cpp:any:`pj_ssl_sock_info`, gives the ``cipher``,
``verify_status``, 0 (``PJ_SSL_CERT_ESUCCESS``) when verification passed, and the
certificates in ``local_cert_info`` and ``remote_cert_info``.
:cpp:any:`pj_ssl_cert_get_verify_status_strings()` turns a failed ``verify_status`` into
reasons. Its ``proto`` holds the versions that the transport allows, not the one that the
connection uses. Set the callback in the :cpp:any:`pjsua_config` given to
:cpp:any:`pjsua_init()`:

.. code-block:: c

   static void on_transport_state(pjsip_transport *tp,
                                  pjsip_transport_state state,
                                  const pjsip_transport_state_info *info)
   {
       const pjsip_tls_state_info *tls_info;
       const pj_ssl_sock_info *ssl;
       char addr[PJ_INET6_ADDRSTRLEN + 10];

       if (!PJSIP_TRANSPORT_IS_SECURE(tp) ||
           state != PJSIP_TP_STATE_CONNECTED || !info->ext_info)
       {
           return;
       }

       tls_info = (const pjsip_tls_state_info *)info->ext_info;
       ssl = tls_info->ssl_sock_info;
       PJ_LOG(3, ("app", "TLS to %s: %s, certificate %s",
                  pj_sockaddr_print(&ssl->remote_addr, addr, sizeof(addr), 3),
                  pj_ssl_cipher_name(ssl->cipher),
                  ssl->verify_status == PJ_SSL_CERT_ESUCCESS ?
                      "verified" : "not verified"));
   }

A connection between two PJSIP ends on one machine is reported at both ends: by the
client, with the server's port, and by the server, with the client's port. With TLS 1.3
allowed, both report a TLS 1.3 cipher suite such as ``TLS_AES_256_GCM_SHA384``.


SRTP
----

SRTP (:rfc:`3711`) encrypts the RTP and RTCP of the calls. Three fields of the account's
:cpp:any:`pjsua_acc_config` control it, and :cpp:any:`pjsua_acc_config_default()` takes
their values from the :cpp:any:`pjsua_config` given to :cpp:any:`pjsua_init()`, so that
they can be set there for every account:

- ``use_srtp``: ``PJMEDIA_SRTP_DISABLED``, the default
  (:c:macro:`PJSUA_DEFAULT_USE_SRTP`); ``PJMEDIA_SRTP_OPTIONAL``, which offers SRTP and
  also accepts calls without it; or ``PJMEDIA_SRTP_MANDATORY``, which accepts only calls
  with SRTP.
- ``srtp_secure_signaling``: the signaling that SRTP needs, 1 by default
  (:c:macro:`PJSUA_DEFAULT_SRTP_SECURE_SIGNALING`): 0, any; 1, TLS to the next hop; 2,
  end-to-end TLS, a ``sips:`` URI.
- ``srtp_opt``, a :cpp:any:`pjsua_srtp_opt`: the keying methods in ``keying``, and the
  crypto suites in ``crypto``.

To require SRTP in the calls of one account, set its ``use_srtp`` in its
:cpp:any:`pjsua_acc_config`, ``acc_cfg``, before :cpp:any:`pjsua_acc_add()`:

.. code-block:: c

   acc_cfg.use_srtp = PJMEDIA_SRTP_MANDATORY;

With the default ``srtp_secure_signaling`` of 1, enabling SRTP, even as optional, makes
calls that do not go over TLS fail: :cpp:any:`pjsua_call_make_call()` returns
``PJSIP_ESESSIONINSECURE``, and an incoming call is rejected with 406 (Not Acceptable).
The library decides from the destination URI or the first proxy, as above. Set it to 0
to use SRTP without TLS.

The keys come from one of two keying methods:

- SDES (:rfc:`4568`): the keys are in the SDP, so they are safe only when the signaling
  is. This is why ``srtp_secure_signaling`` defaults to 1.
- DTLS-SRTP (:rfc:`5764`): a DTLS handshake on the media path makes the keys, and the SDP
  carries only the certificate's fingerprint. It needs PJSIP built with OpenSSL and
  :c:macro:`PJMEDIA_SRTP_HAS_DTLS` set to 1, 0 by default; it is in PJSIP since 2.7.

``srtp_opt.keying`` lists the methods in order, with their number in ``keying_count``:
``PJMEDIA_SRTP_KEYING_SDES`` and ``PJMEDIA_SRTP_KEYING_DTLS_SRTP``; a count of 0, the
default, means both, SDES first. An offer uses the first method; an answer uses the
method of the offer. ``srtp_opt.crypto`` and ``crypto_count`` limit the crypto suites,
all of them by default; :cpp:any:`pjmedia_srtp_enum_crypto()` lists them.

The call report, :cpp:any:`pjsua_call_dump()`, shows whether SRTP is active, and its
crypto suite, for each stream:

.. code-block:: text

   SRTP status: Active Crypto-suite: AES_256_CM_HMAC_SHA1_80

Next, :doc:`network-changes` explains keeping registrations and calls working when the
network changes.
