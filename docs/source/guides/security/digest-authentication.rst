.. _guide_digest_auth:

SIP Digest Authentication
============================

.. contents:: Table of Contents
    :depth: 2


Overview
--------

PJSIP implements HTTP digest authentication for SIP per :rfc:`3261`,
:rfc:`7616`, and :rfc:`8760`, with the following digest algorithms:

+-------------------+----------------------+-------------------------+
| Algorithm enum    | IANA name            | Reference               |
+===================+======================+=========================+
| ``MD5``           | ``MD5``              | :rfc:`3261`,            |
|                   |                      | :rfc:`7616`             |
+-------------------+----------------------+-------------------------+
| ``SHA256``        | ``SHA-256``          | :rfc:`7616`             |
+-------------------+----------------------+-------------------------+
| ``SHA512_256``    | ``SHA-512-256``      | :rfc:`7616`,            |
|                   |                      | :rfc:`8760`             |
+-------------------+----------------------+-------------------------+
| ``AKAV1_MD5``     | ``AKAv1-MD5``        | :rfc:`3310`             |
+-------------------+----------------------+-------------------------+
| ``AKAV2_MD5``     | ``AKAv2-MD5``        | :rfc:`4169`,            |
|                   |                      | 3GPP TS 33.203          |
+-------------------+----------------------+-------------------------+

The full enum is :cpp:any:`pjsip_auth_algorithm_type` in
``pjsip/sip_auth.h``. The IANA name is the value that appears in the
``algorithm`` parameter of SIP ``WWW-Authenticate`` /
``Proxy-Authenticate`` / ``Authorization`` / ``Proxy-Authorization``
headers.

MD5 has been the historical default and remains widely supported,
but it is cryptographically weak and many modern SIP servers now
mandate SHA-256 (or stronger) for compliance reasons. PJSIP's client
has supported SHA-256 since 2.12 (:pr:`2753`); full SHA-256 and
SHA-512/256 support landed in PJSIP 2.15 (:pr:`4118`).

This page covers how to select the digest algorithm on both the
client (UA) and server (UAS / proxy) side, build prerequisites, and
backward-compat / migration notes. For asynchronous handling of
incoming 401/407 challenges (e.g. when credentials must be fetched
from an external service before responding), see
:any:`/guides/security/asynchronous-authentication`.


Build prerequisites
-------------------

Algorithm availability depends on what the build links against:

- **MD5** is always available. With OpenSSL it goes through
  ``EVP_get_digestbyname("MD5")``; in strict-FIPS OpenSSL builds where
  MD5 is unavailable, PJSIP detects this at runtime and transparently
  falls back to its internal MD5 implementation.
- **SHA-256** and **SHA-512/256** require **OpenSSL** as the SSL
  socket implementation, i.e. the library must be built with
  ``PJ_HAS_SSL_SOCK = 1`` and ``PJ_SSL_SOCK_IMP = PJ_SSL_SOCK_IMP_OPENSSL``.
  In pjproject ``master`` after 2.18 (:pr:`5607`), a Visual Studio build with
  the Windows SChannel backend (``PJ_SSL_SOCK_IMP_SCHANNEL``) also supports
  SHA-256, which it computes with Windows CNG. Otherwise only MD5 works.
- **AKA-MD5** (v1 and v2) is gated separately by the compile-time
  flag :c:macro:`PJSIP_HAS_DIGEST_AKA_AUTH`, which defaults to ``0``.
  Set it to ``1`` in :any:`config_site.h` when building for IMS / VoLTE
  deployments. AKA additionally needs the application to compute the
  AKA response in a callback (see below) and is independent of the
  OpenSSL requirement above.

To check at runtime whether a given algorithm is supported in the
current build, use:

.. code-block:: c

   if (pjsip_auth_is_algorithm_supported(PJSIP_AUTH_ALGORITHM_SHA256)) {
       /* SHA-256 is available */
   }

There is no separate *PJSIP_HAS_DIGEST_SHA256_AUTH* flag — SHA-256
support follows the SSL backend automatically.


Selecting the digest algorithm (client side)
---------------------------------------------

When acting as a UA, the application advertises its credentials via
:cpp:any:`pjsip_cred_info`. Two fields together determine which
algorithm is used in the ``Authorization`` header:

- :cpp:any:`pjsip_cred_info::data_type` — ``PJSIP_CRED_DATA_PLAIN_PASSWD``
  (plaintext password; the framework computes the H(A1) hash when
  responding to a challenge) or ``PJSIP_CRED_DATA_DIGEST`` (the
  ``data`` field already contains the pre-hashed H(A1) for the
  selected algorithm).
- :cpp:any:`pjsip_cred_info::algorithm_type` — the
  :cpp:any:`pjsip_auth_algorithm_type` to use. If left at
  :cpp:any:`PJSIP_AUTH_ALGORITHM_NOT_SET` (the default after
  ``pj_bzero()`` / ``PJ_POOL_ZALLOC_T()``), the framework treats the
  credential as MD5 — this preserves backward compatibility for
  existing apps.

When the credential's algorithm matches what the server's challenge
asked for, the framework uses that credential to compute the
response. If the server's challenge is for a different algorithm,
the framework looks for another credential on the account with a
matching ``algorithm_type``.

PJSUA-LIB
^^^^^^^^^

Each :cpp:any:`pjsua_acc_config::cred_info` array entry is a
:cpp:any:`pjsip_cred_info`. Set ``algorithm_type`` per credential.
The most common pattern: the application advertises both an MD5 and
a SHA-256 credential for the same realm/username, and the framework
picks whichever the server challenges with.

.. code-block:: c

   pjsua_acc_config cfg;

   pjsua_acc_config_default(&cfg);
   /* ...id, reg URI, etc... */

   /* Credential #0: SHA-256 */
   cfg.cred_info[0].realm    = pj_str("*");        /* match any realm */
   cfg.cred_info[0].scheme   = pj_str("digest");
   cfg.cred_info[0].username = pj_str("alice");
   cfg.cred_info[0].data_type = PJSIP_CRED_DATA_PLAIN_PASSWD;
   cfg.cred_info[0].data     = pj_str("s3cret");
   cfg.cred_info[0].algorithm_type = PJSIP_AUTH_ALGORITHM_SHA256;

   /* Credential #1: MD5 fallback for older servers */
   cfg.cred_info[1].realm    = pj_str("*");
   cfg.cred_info[1].scheme   = pj_str("digest");
   cfg.cred_info[1].username = pj_str("alice");
   cfg.cred_info[1].data_type = PJSIP_CRED_DATA_PLAIN_PASSWD;
   cfg.cred_info[1].data     = pj_str("s3cret");
   cfg.cred_info[1].algorithm_type = PJSIP_AUTH_ALGORITHM_MD5;

   cfg.cred_count = 2;

PJSUA2
^^^^^^

The PJSUA2 wrapper :cpp:any:`pj::AuthCredInfo` exposes the same field
in camelCase as :cpp:any:`pj::AuthCredInfo::algoType`:

.. code-block:: c++

   AccountConfig cfg;
   /* ...idUri, regConfig.registrarUri, etc... */

   AuthCredInfo sha;
   sha.scheme   = "digest";
   sha.realm    = "*";
   sha.username = "alice";
   sha.dataType = PJSIP_CRED_DATA_PLAIN_PASSWD;
   sha.data     = "s3cret";
   sha.algoType = PJSIP_AUTH_ALGORITHM_SHA256;
   cfg.sipConfig.authCreds.push_back(sha);

   AuthCredInfo md5;
   md5.scheme   = "digest";
   md5.realm    = "*";
   md5.username = "alice";
   md5.dataType = PJSIP_CRED_DATA_PLAIN_PASSWD;
   md5.data     = "s3cret";
   md5.algoType = PJSIP_AUTH_ALGORITHM_MD5;
   cfg.sipConfig.authCreds.push_back(md5);

Pre-hashed credentials
^^^^^^^^^^^^^^^^^^^^^^

If you don't want the plaintext password in your binary, set
``data_type`` to :cpp:any:`PJSIP_CRED_DATA_DIGEST` and put the H(A1)
hash directly in ``data``. The hash must be computed with the
algorithm declared in ``algorithm_type``:

- For MD5: ``H(A1) = MD5(username:realm:password)``, hex string.
- For SHA-256: ``H(A1) = SHA256(username:realm:password)``, hex
  string.
- For SHA-512/256: ``H(A1) = SHA-512/256(username:realm:password)``,
  hex string.

In this mode, ``algorithm_type`` MUST match the algorithm used to
compute the hash; the framework will not re-hash a digest credential.


Issuing challenges (server side)
---------------------------------

When acting as a UAS or proxy that authenticates incoming requests,
use :cpp:any:`pjsip_auth_srv_challenge2()` (here ``auth_srv`` is the
:cpp:any:`pjsip_auth_srv` and ``tdata`` the response) to attach a
``WWW-Authenticate`` (or ``Proxy-Authenticate``) header to a 401/407
response with a specific algorithm:

.. code-block:: c

   /* RFC 3261 section 22.4 requires servers to send qop. nonce and
    * opaque can be NULL to use random values (see "Verifying responses"
    * below about checking the nonce).
    */
   pj_str_t qop = pj_str("auth");

   pjsip_auth_srv_challenge2(&auth_srv,
                             &qop, NULL, NULL,
                             PJ_FALSE,                  /* not stale */
                             tdata,
                             PJSIP_AUTH_ALGORITHM_SHA256);

In pjproject ``master`` after 2.18 (:pr:`5500`), a NULL ``qop`` sends ``qop="auth"``,
and an empty string sends none; in 2.18, NULL sends none, so the example gives the qop
to work with both. The random nonce and opaque come from the system's secure random
generator, :cpp:any:`pj_csrand_bytes()`, in pjproject ``master`` after 2.18
(:pr:`5491`), and from :cpp:any:`pj_rand()` in 2.18 (see
:doc:`/guides/porting/porting-pjlib` for a platform without a secure generator).

The legacy :cpp:any:`pjsip_auth_srv_challenge()` exists for backward
compatibility but always issues an MD5 challenge — new server-side
code should call ``_challenge2()``.

To advertise multiple algorithms in one response (so a client can
pick the strongest it supports), call :cpp:any:`pjsip_auth_srv_challenge2()`
multiple times on the same ``tdata`` with different
``algorithm_type`` values. Per :rfc:`7616` the strongest algorithm
should appear first.


Verifying responses (server side)
---------------------------------

:cpp:any:`pjsip_auth_srv_verify()` checks the ``Authorization`` (or
``Proxy-Authorization``) header of a request against the credential
returned by the lookup callback. The server framework keeps no state
about the challenges it has issued, so it does not check that:

- the nonce is one the server has issued and is still valid,
- the nonce count (``nc``) has not been used before with that nonce
  and cnonce, which is how a replayed request is detected (:rfc:`7616`
  section 3.4),
- the algorithm, opaque and qop are the ones sent in the challenge,
- the digest URI (``uri``) is the Request-URI. In SIP the two URIs may
  differ because of forwarding, so a server may instead check that the
  digest URI names a user it accepts requests for (:rfc:`3261` section
  22.4).

If the server needs these checks, the application should do them:

- The nonce, algorithm, opaque, qop and URI can be checked before
  calling :cpp:any:`pjsip_auth_srv_verify()`, or in the
  :cpp:any:`pjsip_auth_lookup_cred2` callback (set with
  :cpp:any:`pjsip_auth_srv_init2()`), which receives the header being
  verified in ``param->auth_hdr``. An error returned by the callback is
  returned by :cpp:any:`pjsip_auth_srv_verify()` with status code 403,
  so it is simpler to check for an expired nonce before the call, to
  answer it with a new challenge that has ``stale`` set (:rfc:`7616`
  section 3.3). To be able to check the nonce, the application should
  generate it and pass it to :cpp:any:`pjsip_auth_srv_challenge2()`.
- The nonce count should be checked once
  :cpp:any:`pjsip_auth_srv_verify()` has returned ``PJ_SUCCESS``:
  record it for the user, nonce and cnonce (a nonce may be used by
  several clients or sessions, each counting from 1 with its own
  cnonce) and reject the request if it was already recorded, as one
  atomic step (for example under a lock), so that two copies of a
  request handled at the same time cannot both be accepted. The records
  can be dropped once the nonce expires. A request without qop has no
  nonce count or cnonce. If the challenge had qop, such a request can be
  rejected, as the client must then send qop (:rfc:`3261` section 22.4);
  otherwise its nonce should be accepted only once, which requires a new
  nonce for each challenge.


Helper APIs
-----------

- :cpp:any:`pjsip_auth_get_algorithm_by_type()` — returns the
  :cpp:any:`pjsip_auth_algorithm` describing an enum value (IANA
  name, OpenSSL name, digest length, hex length).
- :cpp:any:`pjsip_auth_get_algorithm_by_iana_name()` — same lookup
  by header value (e.g. ``"SHA-256"``).
- :cpp:any:`pjsip_auth_is_algorithm_supported()` —
  runtime check; returns ``PJ_FALSE`` for SHA-512-256 if the build
  has no OpenSSL, and for SHA-256 if it has neither OpenSSL nor, in
  pjproject ``master`` after 2.18 (:pr:`5607`), SChannel.

These are useful when the application needs to negotiate per-realm
algorithm preference dynamically, or when bridging credentials
between PJSIP and an external auth backend.


AKA authentication
------------------

Digest AKA (Authentication and Key Agreement, used in IMS / VoLTE)
is structurally similar to MD5 digest but the H(A1) hash is computed
by the application using the SIM key material rather than from a
plaintext password. To use it:

1. Build with :c:macro:`PJSIP_HAS_DIGEST_AKA_AUTH` set to ``1`` in
   :any:`config_site.h`.
2. Set ``algorithm_type`` on the credential to either
   :cpp:any:`PJSIP_AUTH_ALGORITHM_AKAV1_MD5` or
   :cpp:any:`PJSIP_AUTH_ALGORITHM_AKAV2_MD5`.
3. Set ``data_type`` to ``PJSIP_CRED_DATA_PLAIN_PASSWD | PJSIP_CRED_DATA_EXT_AKA``.
4. Provide the AKA inputs in the ``ext.aka`` sub-struct: ``k``
   (permanent subscriber key), ``op`` (operator variant), ``amf``
   (authentication management field), and ``cb`` — a callback that
   computes the AKA response from the challenge. In pjproject
   ``master`` after 2.18 (:pr:`5526`),
   :cpp:any:`pjsip_auth_create_aka_response` does not use ``amf``: it
   verifies the MAC of the challenge with the AMF that the challenge
   carries in AUTN, as 3GPP TS 33.102 specifies. Up to 2.18 it used
   ``amf`` from the credential.
5. The PJSUA2 equivalent fields are :cpp:any:`pj::AuthCredInfo::akaK`,
   :cpp:any:`pj::AuthCredInfo::akaOp`, and
   :cpp:any:`pj::AuthCredInfo::akaAmf`.

The full AKA programming model is its own topic and not covered
further here; see ``pjsip/sip_auth_aka.h`` and
``PJSIP_AUTH_AKA_API`` for the callback contract and helper
functions.


Backward compatibility and deprecations
----------------------------------------

- Code written before SHA-256 support landed continues to work
  unchanged. Credentials with ``algorithm_type == 0``
  (``NOT_SET``) are treated as MD5.
- :cpp:any:`pjsip_auth_create_digestSHA256()` is deprecated; new
  code should use :cpp:any:`pjsip_auth_create_digest2()` with
  ``algorithm_type = PJSIP_AUTH_ALGORITHM_SHA256``. The deprecated
  helper still works but the explicit form composes more cleanly
  with the rest of the algorithm-aware API.
- :cpp:any:`pjsip_auth_create_digest()` (MD5-only) is similarly
  deprecated in favour of :cpp:any:`pjsip_auth_create_digest2()`.
- The legacy server-side :cpp:any:`pjsip_auth_srv_challenge()` keeps
  working for MD5-only deployments; use :cpp:any:`pjsip_auth_srv_challenge2()`
  to issue challenges for any other algorithm.


See also
--------

- :any:`/guides/security/asynchronous-authentication` — asynchronous handling of
  401/407 challenges, plus ``pjsua_acc_config::use_shared_auth`` for
  reusing the auth session across modules (REGISTER / SUBSCRIBE /
  PUBLISH / etc.).
