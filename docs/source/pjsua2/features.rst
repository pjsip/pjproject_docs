PJSUA2 Features
===============

What an application can do with PJSUA2, PJSIP's object-oriented API for SIP user agents,
in C++ and through the bindings in Python, Java, Kotlin and C#. Each feature links to the
page of this guide, or the topic guide, that explains it. PJSUA2 has the same features as
:doc:`PJSUA-LIB </api/pjsua-lib/index>`, on which it is built; the
:doc:`/overview/features` pages list the features of PJSIP as a whole.

.. contents:: Table of Contents
    :depth: 2


Accounts and registration
-------------------------

- Several accounts at once, each with its own SIP identity, registrar, credentials,
  proxies and media settings, and accounts with no registration, for direct calls
  (:doc:`using/account`).
- Registration with automatic refresh, retry after failure, and unregistration.
- Digest authentication with MD5, SHA-256 or SHA-512/256 (SHA-256 since 2.12,
  :pr:`2753`; full SHA-256 and SHA-512/256 support since 2.15, :pr:`4118`), and Digest
  AKA; see :doc:`/guides/security/digest-authentication`. Answering authentication
  challenges asynchronously, for example to fetch credentials from elsewhere, since
  2.17 (:pr:`4816`); see :doc:`/guides/security/asynchronous-authentication`.
- SIP outbound (RFC 5626) and keep-alives for clients behind NAT; see
  :doc:`using/nat-traversal`.
- Server affinity, keeping an account's requests on one server when the server's name
  resolves to several addresses, such as a DNS SRV set, since 2.18 (:pr:`4966` for TCP
  and TLS, :pr:`4977` for UDP); see :doc:`/guides/sip/server-affinity`.
- Message waiting indication (MWI, RFC 3842) per account.


Calls
-----

- Several calls at once, outgoing and incoming, each with audio, video and real-time
  text streams (:doc:`using/call`).
- Hold and resume, re-INVITE and UPDATE, blind transfer with REFER and attended transfer
  with Replaces, following redirections, and DTMF with RFC 4733 or SIP INFO, sent and
  received, or sent as in-band tones with a tone generator (:doc:`using/call-control`;
  see also :doc:`/guides/sip/dtmf` and :doc:`/guides/sip/redirection`).
- Reliable provisional responses (100rel/PRACK) and session timers.
- Real-time text (RFC 4103), since 2.16 (:pr:`4344`); see
  :doc:`/guides/media/real-time-text`.
- Custom headers and bodies in requests and responses, and arbitrary requests such as
  INFO within a call; see :doc:`/guides/sip/customizing-sip-messages`.
- Stream information and statistics: codec, packet loss, jitter, round-trip time
  (:doc:`using/call-quality`).
- Receiving recording sessions as a SIPREC server (RFC 7866), since 2.16 (:pr:`4132`),
  when PJSIP is built with SIPREC.


Media
-----

- A conference bridge that connects the audio of calls, sound devices, files and the
  application's own media, and mixes several sources, for conferences and recording
  (:doc:`using/media_audio`; see :doc:`/guides/audio/conference-bridge`).
- WAV file players, playlists and recorders, and tone generators for DTMF and call
  progress tones.
- Custom media ports, to send the application's own audio into a call or process the
  audio it receives; see :doc:`/guides/audio/custom-audio-stream-port`.
- An AI media port that connects a call to a speech AI service, experimental, since 2.17
  (:pr:`4866`); see :doc:`/guides/media/ai-connectivity`.
- Audio device selection, a null device for applications with no sound card, extra
  sound devices, and echo cancellation (:doc:`using/audio-devices`; see
  :doc:`/guides/audio/echo-cancellation`).
- Video calls with camera preview, video windows and a video conference bridge
  (:doc:`using/media_video`; see the video guides from
  :doc:`/guides/video/video-components`).
- AVI file players and recorders for video, since 2.16 (:pr:`4459` and :pr:`4443`).
- Audio and video codecs, from G.711 and Opus to H.264 and VP8, with their priorities and
  parameters (:doc:`using/codecs`; see :doc:`/overview/features_codec`).


Presence and messaging
----------------------

- A buddy list per account, subscription to buddies' presence, and publication of the
  account's own presence status (:doc:`using/presence`).
- Instant messages with SIP MESSAGE, and typing indication.
- Busy lamp field: subscription to a buddy's dialog event (RFC 4235), since 2.15
  (:pr:`3754`); see :doc:`/guides/sip/blf-dialog-event`.


Network and security
--------------------

- UDP, TCP and TLS transports, over IPv4 and IPv6, including IPv6-only networks with
  NAT64; see :doc:`/guides/network/ipv6-nat64`.
- NAT traversal: STUN, TURN (over UDP, TCP or TLS), ICE and trickle ICE (since 2.11,
  :pr:`2588`), and UPnP (since 2.13, :pr:`3184`) (:doc:`using/nat-traversal`).
- SIP over TLS, and media encryption with SRTP, keyed with SDES or DTLS-SRTP
  (:doc:`using/tls-srtp`).
- Handling IP address changes, such as a phone moving between Wi-Fi and mobile data
  (:doc:`using/network-changes`; see :doc:`/guides/network/ip-address-change`).
- QoS marking of SIP and media packets; see :doc:`/guides/network/qos`.


Application support
-------------------

- One API in C++, Python, Java, Kotlin and C#, generated from the C++ headers with SWIG
  (:doc:`getting-started/index`).
- Saving and loading the configuration of the endpoint and accounts as JSON
  (:doc:`concepts/programming-guidelines`).
- Logging to the console, a file or the application (:doc:`using/logging`).
- Timers and a thread-safe API, with callbacks from the library's worker thread or, for
  languages that need it, from the application's main thread.
- Platforms: Windows, Linux, macOS, Android and iOS; see :doc:`/overview/features_os`.
