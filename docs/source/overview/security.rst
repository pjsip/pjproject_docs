.. _security_overview:

PJSIP Security: Advisories, Reporting a Vulnerability and Security Features
===========================================================================

PJSIP takes security seriously. It is the SIP and media stack of applications that
face untrusted networks, so the project publishes a security advisory for every
vulnerability it fixes, tests its code for vulnerabilities continuously, and provides
the security features a SIP application needs: TLS, SRTP and authentication. This
page says where to find the advisories, how to report a vulnerability, how the code
is tested, and which features protect your application.


Security advisories
-------------------

PJSIP publishes its security advisories on GitHub:
https://github.com/pjsip/pjproject/security/advisories. There are more than 100,
since 2021. Each advisory describes the vulnerability, its severity and the versions
it affects. Most also give the commit that fixes it, and a workaround for
applications that cannot update yet; recent ones also say when the fix is on the
maintenance branch of the latest release, such as ``2.18.x``. An advisory has a CVE
ID when one is assigned.

To be notified of new advisories, open https://github.com/pjsip/pjproject, choose
**Watch**, then **Custom**, and select **Security alerts**.

Security fixes go to ``master`` and to the maintenance branch of the latest release
(``2.18.x`` for 2.18), which is that release with the fixes backported; older releases
do not get them (:source:`SECURITY.md`). Keep your application on a current PJSIP
release, and read each new advisory: it says whether your version is affected, and
what to do if you cannot update at once.


Reporting a vulnerability
-------------------------

Report a vulnerability privately, by email to security@pjsip.org, not in a public
GitHub issue. Encrypt sensitive information with the PGP key in pjproject's
security policy, :source:`SECURITY.md`, which also says which versions get security
fixes. The fix is prepared privately, and its advisory is published when the fix is
merged.


How the code is tested
----------------------

pjproject's continuous integration, in :sourcedir:`.github/workflows`, runs these
checks on its code:

- **Fuzzing.** pjproject is part of Google's
  `OSS-Fuzz <https://github.com/google/oss-fuzz>`__, which fuzzes it continuously.
  The 30 fuzz targets in :sourcedir:`tests/fuzz` cover SIP messages, URIs, dialogs,
  transactions and INVITE sessions, SDP, RTP and RTCP, SRTP and SDES, STUN and ICE,
  DNS, HTTP, JSON and XML, authentication, and the audio and video codecs. Every pull
  request is also fuzzed before it is merged (CIFuzz).
- **Static analysis.** GitHub CodeQL analyzes every pull request and the ``master``
  branch, and once a week; Coverity Scan analyzes the code every day.
- **Sanitizers.** The Linux CI runs the test suites built with AddressSanitizer and
  ThreadSanitizer, and, in pjproject ``master`` after 2.18 (:pr:`5533`), with
  UndefinedBehaviorSanitizer in the jobs that use AddressSanitizer.


Security features
-----------------

- **TLS** for SIP (SIPS and the TLS transport), TURN and WebSocket, with a choice of
  backends: OpenSSL, GnuTLS, Mbed TLS, the Apple frameworks and Windows SChannel. See
  :doc:`/guides/security/ssl-tls`.
- **Media encryption** with SRTP (:rfc:`3711`), keyed with SDES (:rfc:`4568`) or
  DTLS-SRTP (:rfc:`5763`, :rfc:`5764`). See :doc:`/guides/security/srtp`.
- **Authentication:** digest authentication with MD5, SHA-256 and SHA-512-256
  (:rfc:`7616`, :rfc:`8760`), AKA and AKAv2 (:rfc:`3310`, :rfc:`4169`), and
  asynchronous authentication for a server. See
  :doc:`/guides/security/digest-authentication` and
  :doc:`/guides/security/asynchronous-authentication`.

The features datasheet lists them all in :doc:`/overview/features_security`, and the
:ref:`Security guides <security_guide_toc>` explain how to use them.
