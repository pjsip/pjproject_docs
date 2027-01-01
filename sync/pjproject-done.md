# pjproject changes triaged for the docs

One row for every change merged into pjproject master whose triage is finished,
with one section per sync step. Changes whose doc work is still to be done are
open items in `pjproject.toml`; when the work is done, they move here, to the
section of the step that finished them. `python tools/docs.py check` fails when a
change up to `triaged` is in neither place, or in both.

- **Change**: `#NNNN` for a pull request; the commit hash (9 characters) for a
  security fix merged from a private fork.
- **Verdict**: `no doc change`; `updated` (pages in the last column);
  `new page`; `datasheet` (the features pages); `header comment` (fixed in
  pjproject); or several of them, separated by commas.
- **Pages**: page names, as in `toctree` entries.

Rows only grow: do not rewrite the verdicts of earlier steps.

## 2026-12-25: master up to 2026-12-10 (cd8cbc96c), 59 changes

| Change | Title | Verdict | Pages |
|---|---|---|---|
| 91d77e1b0 | Remote assertion failure in pjsip_auth_srv_verify() (security fix) (GHSA-qx3q-pmwf-vpm3) | no doc change |  |
| 2f04e2586 | Reachable assertion in the G.722 encoder with a long remote packet time (incomplete fix of GHSA-xvpm-w567-mh24) (security fix) (GHSA-9w8r-6vjq-cjwv) | no doc change |  |
| #5472 | pjmedia-test: apply the frame-duration cap in audio_stream_test | no doc change |  |
| #5474 | SSL socket: optional server name verification, same for all backends | updated | guides/security/ssl-tls, guides/network/turn-over-tcp-tls |
| #5476 | configure: make --enable-darwin-ssl and --enable-apple-ssl real selectors | updated | guides/security/ssl-tls, get-started/ios/build_instructions |
| #5466 | pjnath: ignore STUN attributes that follow MESSAGE-INTEGRITY | no doc change |  |
| #5470 | pjmedia: Write a valid WAV header to a pipe | no doc change |  |
| #5469 | pcaputil: Allow writing the WAV to stdout | no doc change |  |
| #5468 | pjlib-util: Read pcap from a pipe | no doc change |  |
| #5475 | pjmedia: report lost Darwin capture session as PJMEDIA_EVENT_VID_DEV_ERROR | updated | guides/video/video-components, troubleshooting/video/video-stops-after-backgrounding |
| #5477 | pjlib: declare missing status variable in Darwin SSL handshake | no doc change |  |
| eb20581cb | NULL pointer dereference in pjsua-lib on empty Refer-To or Service-Route header (security fix) (GHSA-hhwh-3j7c-xmfh) | no doc change |  |
| #5479 | pjsua-lib: Answer INFO for unsupported Info Package with 469 | no doc change |  |
| #5404 | OSS-Fuzz: Add new fuzzer/corpus/dict target sip inv | no doc change |  |
| #5481 | pjnath: fix ICE regular nomination pair selection and stale tdata | no doc change |  |
| #5478 | Reject REFER with more than one Refer-To header | no doc change |  |
| #5482 | pjnath: report STUN keep-alive failure after ICE init as KEEP_ALIVE | no doc change |  |
| #5480 | sip_timer: reject out-of-range Session-Expires/Min-SE, cap timer delay | no doc change |  |
| #5483 | pcaputil: Accept payload type from 35 and up | no doc change |  |
| #5473 | pjlib: make the OpenSSL and GnuTLS init guard atomic | no doc change |  |
| 4364d50de | Out-of-bounds read and write in pjlib Win32 pj_strerror() on Unicode builds (security fix) (GHSA-q4mr-hp65-jvc9) | no doc change |  |
| 60eb39f54 | Stack buffer overflow in pjlib Win32 file functions on Unicode builds (security fix) (GHSA-gx54-9xjj-qhrc) | no doc change |  |
| 0edeced52 | Uninitialized stack memory read when logging Schannel TLS errors (security fix) (GHSA-j8j8-gw7q-m87j) | no doc change |  |
| #5492 | pjsip-ua: lock the dialog in pjsip_inv_end_session() | no doc change |  |
| #5497 | sip_replaces: reject non-INVITE requests carrying Replaces with 400 | no doc change |  |
| #5493 | pjsua: fix assertions when stopping video transmission | no doc change |  |
| #5500 | sip_auth_server: send qop="auth" in a challenge when qop is NULL | updated | guides/security/digest-authentication |
| #5499 | sdp: clear the port count when deactivating a media line | no doc change |  |
| #5496 | sip_dialog: don't establish the dialog on a 1xx without To tag | no doc change |  |
| #5494 | pjsua_stress: add video operations on running calls | no doc change |  |
| #5484 | pjlib, pjmedia: truncate long Windows device names instead of emptying them | no doc change |  |
| #5501 | pjsua: send video keyframe requests from a timer to avoid a lock stall | no doc change |  |
| #5495 | iOS Swift sample: test that video resumes after background and lock | no doc change |  |
| #5498 | Android pjsua2 sample: test that video resumes after background and screen off | no doc change |  |
| 7aadb9a3c | Unhandled exception in the SDP parser on a malformed SDP body (security fix) (GHSA-qm95-8c8p-vxgf) | no doc change |  |
| 31d9a1529 | Remote assertion failure on an UPDATE or PRACK request in an early dialog (security fix) (GHSA-q6r9-84f7-g4fv) | no doc change |  |
| #5486 | Rotate the select I/O queue scan to prevent ready socket starvation | no doc change |  |
| #5487 | pjsua2: Bind call answers and SDP to the owning dialog | no doc change |  |
| 206ce6705 | Remote assertion failure on an UPDATE or PRACK request in an early dialog (security fix) (GHSA-q6r9-84f7-g4fv) | no doc change |  |
| #5510 | Metal renderer: fix frozen video and hang on stream stop | updated | troubleshooting/video/video-stops-after-backgrounding |
| 4fca00b10 | Off-by-one stack buffer write when dumping call or dialog information (security fix) (GHSA-j4j4-w5wf-89jx) | no doc change |  |
| #5513 | iOS OpenGL renderer: fix frozen video after a frame arrives in the background | updated | troubleshooting/video/video-stops-after-backgrounding |
| cc3001307 | SIPS requests can be sent over a non-secure transport depending on the route set (security fix) (GHSA-6665-64vx-c2h2) | no doc change |  |
| #5503 | pjmedia: add a communications category option to the WASAPI backend | updated | api/pjmedia/pjmedia-audiodev |
| #5512 | pjmedia-test: fail video device tests on errors and shorten their loops | no doc change |  |
| #5488 | pjsua2: Bind call hangups to the owning dialog | no doc change |  |
| #5514 | pjsua-lib: don't pass a negative URI length to on_rejected_incoming_call | no doc change |  |
| #5515 | pjlib-util: don't read past the end of the input in the XML parser | no doc change |  |
| #5485 | Keep SSRC change flag in pjmedia_rtp_session_update2() | no doc change |  |
| #5443 | pjsua: keep video media up when capture setup fails on stream recreate | updated | pjsua-lib/media/video-media, pjsua2/using/media_video |
| #5517 | Test the V4L2 and SDL video devices on Linux CI with a virtual camera | no doc change |  |
| #5519 | pjlib, pjmedia: use pj_unicode_to_ansi2() in remaining Windows callers | no doc change |  |
| #5518 | pjmedia: disable denormal floats while WebRTC AEC3 runs | no doc change |  |
| #5521 | sip_dialog: don't update the remote CSeq on an in-dialog ACK or CANCEL | no doc change |  |
| #5524 | test: build pjsip-test with PJ_HAS_TCP set to 0 | no doc change |  |
| #5527 | Fix the Apple SSL CI job hang and reissue the test certificate | no doc change |  |
| #5523 | Test the DirectShow and SDL video devices on Windows CI with a virtual camera | no doc change |  |
| 7a0e13721 | Remote assertion failure on an outgoing call to a target URI with embedded header fields (security fix) (GHSA-p9gm-7445-jcph) | no doc change |  |
| #5491 | pjsip: generate digest challenge nonce with pj_csrand_bytes() | updated | guides/porting/porting-pjlib, guides/security/digest-authentication |

## 2026-12-27: master up to 2026-12-18 (2e7dc1614), 60 changes

| Change | Title | Verdict | Pages |
|---|---|---|---|
| #5520 | Check the Metal renderer's output on macOS CI | no doc change |  |
| #5428 | pjmedia: VPX encoder error resilience and VP8 corruption detection | no doc change |  |
| #5516 | clamp out-of-range max-fs in pjmedia_vid_codec_vpx_parse_fmtp | no doc change |  |
| #5522 | pjmedia: Remove a conference port only while its slot still holds it | updated | guides/audio/conference-bridge |
| #5489 | pjsip, pjnath: compare authentication digests in constant time | no doc change |  |
| a801ba6fb | Use-after-free when matching trickle ICE candidates of an incoming call (security fix) (GHSA-rj45-93f5-gf43) | no doc change |  |
| 40dfeb29c | Use-after-free of the presence status on a NOTIFY with an X-PIDF body (security fix) (GHSA-7x79-2vx6-fmcg) | no doc change |  |
| #5533 | Run UBSan in the Default CI jobs, and fix what it finds | updated | overview/security |
| #5528 | ssl_sock_apple: report the trust evaluation error precisely | no doc change |  |
| #5542 | Fix flaky sleep_test: retry an out-of-tolerance sleep in ci-mode | no doc change |  |
| #5526 | Fix AKA MAC verification to use the AMF from AUTN instead of the credential | updated | guides/security/digest-authentication |
| #5532 | pjmedia: apply tone fades equally to both stereo channels | no doc change |  |
| #5541 | pjmedia: reject RTCP feedback messages with an empty FCI list | no doc change |  |
| #5531 | Fix pjsua --auto-play and --auto-play-hangup help text | no doc change |  |
| #5539 | pjsip: accept AKA challenges without OpenSSL; fix NULL dereference in auth trace | no doc change |  |
| #5538 | DTLS-SRTP: tear down the media on a fingerprint mismatch | no doc change |  |
| #5536 | pjsua-lib: decline unusable media lines of a re-offer instead of dropping media | no doc change |  |
| #5537 | pjsip: Don't process a UDP request truncated by the receive buffer | no doc change |  |
| c903b9b44 | Remote assertion failure on session refresh after a failed early SDP negotiation (security fix) (GHSA-fpqm-8fpf-p73h) | no doc change |  |
| #5548 | pjmedia: don't run out of dynamic PTs on duplicate rtpmaps | no doc change |  |
| #5550 | pjsip-ua: don't reuse the cached ACK while an earlier send is in flight | no doc change |  |
| #5490 | pjsip: keep the memory of a terminated transaction's request until its send ends, and don't send it | no doc change |  |
| #5530 | Fix steady 8 kHz tone from G.722 decoder after a source change | no doc change |  |
| #5529 | pjmedia: add PJMEDIA_DISABLE_DENORMALS for audio threads | no doc change |  |
| 26d5f7bf3 | SIP header injection via header fields in transfer, redirection and remote target URIs (security fix) (GHSA-7c5m-w2r6-wgww) | no doc change |  |
| #5545 | pjmedia: check the decoder fallback list in Android MediaCodec | no doc change |  |
| #5547 | Preserve partial G.711 frames across consecutive RTP packets | no doc change |  |
| #5552 | pjmedia: Fix to const warning as error on MSVC. | no doc change |  |
| #5549 | pjmedia: release the conference master port's group lock on destroy | no doc change |  |
| 7c03297ab | Unbounded REGISTER retry loop on repeated 423 responses in the registration client (security fix) (GHSA-8jmc-vhp9-v9c9) | no doc change |  |
| #5544 | pjmedia: size the video RX reassembly array from the jitter buffer | no doc change |  |
| a6c1c7341 | Held call keeps sending audio after a re-offer changes a media line type (security fix) (GHSA-g8g6-3xpj-g6qv) | no doc change |  |
| c2647656c | Reachable assertion when the AI media port sends on a closed WebSocket connection (security fix) (GHSA-r8j6-83pj-8rj9) | no doc change |  |
| 1a5f7ddde | Use-after-free when the AI media port is destroyed while receiving from the AI service (security fix) (GHSA-6p73-78rw-3vgj) | no doc change |  |
| #5556 | Don't hold the ioqueue key lock in the connect callback on the exception path | no doc change |  |
| #4999 | MAUI sample: add experimental Mac Catalyst and Windows support | updated | get-started/csharp, api/pjsua2/samples |
| #5564 | pjlib: copy the canonical name from the terminated copy on Android | no doc change |  |
| 3b48e315f | Part of a SIP message received over TCP or TLS can be processed as a new message (security fix) (GHSA-ww8p-jxp4-x759) | no doc change |  |
| 6008d856d | Remote assertion failure on session refresh in an early dialog without SDP (security fix) (GHSA-cpx5-rvgv-rjg9) | no doc change |  |
| #5565 | MAUI sample: show video in the call page on Windows, and fix Quit | updated | get-started/csharp |
| 09d56a50e | Remote crash on a session refresh in an early dialog (security fix) (GHSA-4qg8-cch8-j6p6) | no doc change |  |
| #5563 | Code style CI: prevent mixing tabs and spaces | no doc change |  |
| #5567 | Fix flaky inv_no_neg_test: wait for the early dialog before sending UPDATE or PRACK | no doc change |  |
| #5562 | pjnath: cap ICE nomination delay for direct pairs | no doc change |  |
| #5569 | pjmedia: don't assert on the port counts when removing a new conference port | no doc change |  |
| #5571 | pjsip-test: wait for a module to finish loading in init_ua_layer() | no doc change |  |
| #5570 | pjmedia: don't assert on a repeated dynamic PT in the local offer (GHSA-8vwv-m33j-pqx9) | no doc change |  |
| b6981e8a7 | Use-after-free in PJSIP reliable provisional response (100rel) retransmission (security fix) (GHSA-hvqg-h943-wqwj) | no doc change |  |
| #5573 | ci: let started master runs finish, and delete superseded cancelled ones | no doc change |  |
| #5575 | pjsua-lib: let the OS pick the RTP port on every retry when port is 0 | no doc change |  |
| #5551 | pjsip: don't ignore tel ext/isub and SIP header params in uri_cmp | no doc change |  |
| #5577 | Fix intermittent CI failures in pjsip-test and ice_test | no doc change |  |
| #5576 | pjmedia: build the FFmpeg video codec wrapper with FFmpeg 9 | no doc change |  |
| #5581 | pjsip-test: don't register test modules inside the critical section | no doc change |  |
| 7abc99cbf | Stale audio samples returned by the audio stream when the decoder outputs less than a frame (security fix) (GHSA-q66j-4rp4-fqc3) | no doc change |  |
| #5579 | pjnath: fix the UPnP build with a CMake-built libupnp 1.14.x | no doc change |  |
| 6def321f4 | Use-after-free in PJSUA call replacement during media setup (security fix) (GHSA-qpmp-5vc3-hj32) | no doc change |  |
| 0f57ac9f4 | Assertion failure on a 401/407/422 response received after the invite session has ended (security fix) (GHSA-m94x-x97f-qg5q) | no doc change |  |
| #5582 | pjsip-ua: don't negotiate SDP when ACKing a 2xx after the session is disconnected | no doc change |  |
| #5583 | pjsip: keep a listener valid while a transport selector refers to it | no doc change |  |

## 2026-12-27: master up to 2026-12-23 (cd9ddf455), 5 changes

| Change | Title | Verdict | Pages |
|---|---|---|---|
| #5578 | pjmedia: keep the RTCP loss_period products in 64 bit | no doc change |  |
| #5587 | pjsip-test: make the Replaces STUN wait test's call on a thread | no doc change |  |
| #5588 | pjsip: socket factory callback for the TCP transport | datasheet | overview/features_sip |
| #5585 | pjlib-util: copy the SSL parameters in pj_websock_create() | no doc change |  |
| #5566 | pjsip-simple: resend SUBSCRIBE after 423 Interval Too Brief | updated | pjsua-lib/presence-messaging, pjsua2/using/presence |

## 2027-01-01: master up to 2026-12-28 (f8f0a26c7), 63 changes

| Change | Title | Verdict | Pages |
|---|---|---|---|
| 4b9a90870 | Deadlock in PJSUA call replacement (INVITE with Replaces) (security fix) (GHSA-qp4h-883f-fg63) | no doc change |  |
| #5589 | Fix Coverity Scan defects reported 2026-12-19 | no doc change |  |
| #5592 | Fix asserts when a WebSocket is destroyed while connecting | no doc change |  |
| #5590 | Fix several small latent bugs in pjsip, pjmedia and pjlib-util | no doc change |  |
| #5593 | pjmedia: Keep receiving when a packet arrives before the UDP media start | updated | get-started/zephyr/test-suites |
| #5594 | pjsip: keep receiving when a packet arrives during a UDP transport restart | no doc change |  |
| #5602 | ioqueue (IOCP): do not queue a read when the key is closing | no doc change |  |
| #5601 | ioqueue (IOCP): reset the event before reusing it for connect | no doc change |  |
| #5607 | sip: Support SHA-256 Digest with Schannel | updated | guides/security/digest-authentication, guides/security/ssl-tls, overview/features_sip |
| #5603 | pjsip: count the first transport of each table entry | no doc change |  |
| #5608 | SSL socket: read TLS records of any valid size with Schannel | no doc change |  |
| #5611 | ioqueue (IOCP): close all events on destroy, and use the configured concurrency | no doc change |  |
| #5560 | pjsua: don't use uninitialized port info in pjsua_conf_connect2() | no doc change |  |
| #5558 | pjsua2: catch exceptions thrown by AudioMediaPort frame callbacks | no doc change |  |
| #5561 | pjsua: unregister on destroy once a pending REGISTER ends | updated | pjsua-lib/accounts, pjsua2/using/account |
| #5595 | pjsip: keep accepting when a connection arrives during the TCP listener start | no doc change |  |
| 8245c2ab8 | Assertion failure and memory leak when the response to an INFO request in a call cannot be sent (security fix) (GHSA-pcw6-36wx-m72g) | no doc change |  |
| #5605 | pjlib: random strings, GUIDs and STUN transaction IDs from pj_csrand_bytes() | updated | guides/porting/porting-pjlib, guides/performance/performance-optimization, get-started/zephyr/nucleo-h563zi |
| #5609 | pjmedia: Fix AMR-WB mode 3 frame length (37 -> 36 bytes) | no doc change |  |
| 274b8994d | Remote assertion failure when renegotiating a call that uses ICE and multiplexed RTP/RTCP (security fix) (GHSA-7m47-2rhg-mfxf) | no doc change |  |
| f37bcc46a | Use-after-free of the ICE session's end-of-candidates timer after an ICE restart with trickle ICE (security fix) (GHSA-47x2-vc9h-ww3f) | no doc change |  |
| #5619 | pjsip: don't offset a NULL pointer when comparing tel URIs | no doc change |  |
| #5618 | pjlib-util: fix out-of-bounds accesses in the CLI console input | no doc change |  |
| #5612 | pjmedia: don't rely on the terminator byte of SDP attribute value slices (GHSA-3rqc-vc53-rpv6) | no doc change |  |
| #5615 | pjsip: verify the TLS server identity with pj_ssl_cert_verify_name | no doc change |  |
| cfef917e8 | pjlib-util: fix WebSocket partial-frame buffer leak and frame size checks (GHSA-668x-73gm-fv47) | no doc change |  |
| 72122479f | pjlib-util: share the WebSocket connection failure code (GHSA-668x-73gm-fv47) | no doc change |  |
| efa0e19ea | websock_test: cover oversized frames and unsupported frame lengths (GHSA-668x-73gm-fv47) | no doc change |  |
| 46096def2 | websock_test: give the oversized frame tests their own error codes (GHSA-668x-73gm-fv47) | no doc change |  |
| ead563c65 | pjlib-util: drop the fragmented message when discarding an oversized frame (GHSA-668x-73gm-fv47) | no doc change |  |
| #5620 | pjsip-test: limit the Replaces check test's lock poll by time | no doc change |  |
| #5617 | DirectShow: run the capture graph without a reference clock | no doc change |  |
| f147792c7 | Heap buffer overflow in the FFmpeg video decoder on a VP8 or VP9 frame with an odd width or height (security fix) (GHSA-qmqf-6fxq-2rw3) | no doc change |  |
| 139377668 | Remote assertion failure on an invalid iLBC mode in SDP (security fix) (GHSA-3jxg-6355-fvgp) | no doc change |  |
| 75a9961b3 | Remote assertion failure on a long IPv4 address in SDP (security fix) (GHSA-gqvh-4r5f-pr4q) | no doc change |  |
| 4d9109e18 | Remote assertion failure in the DNS resolver on a long host name in a SIP request (security fix) (GHSA-887w-6cpp-ggvw) | no doc change |  |
| b70f1f5c9 | Remote assertion failure on an AMR mode-set without a valid mode (security fix) (GHSA-x7gw-cjvm-7h53) | no doc change |  |
| dfdaf4122 | SRTP keystream reuse after a replayed packet restarts the SRTP session (security fix) (GHSA-v3cw-mw2g-6pv3) | no doc change |  |
| b10501c3a | Third party can redirect a call's RTP media through remote address switching (security fix) (GHSA-5p4f-f3qx-364h) | updated | troubleshooting/audio/checks/rtp-transmit-address, guides/security/srtp |
| a56d4359e | Remote assertion failure in ICE when the peer nominates a candidate pair while PJSIP is the controlling agent (security fix) (GHSA-f796-gw97-3prr) | no doc change |  |
| 7370945e5 | Assertion failure and ineffective source check in DTLS-SRTP with PJMEDIA_SRTP_DTLS_CHECK_HELLO_ADDR (security fix) (GHSA-gmx9-pj5f-hmj7) | updated | guides/security/srtp |
| e23c2cd31 | Remote assertion failure on a G.722.1 RTP payload that is not a whole number of frames (security fix) (GHSA-3cqf-26jq-42w8) | no doc change |  |
| 5d6471c93 | Mandatory SRTP silently disabled by an SDP answer with an empty SDES key (security fix) (GHSA-5745-q8f3-88q3) | no doc change |  |
| a54ea186a | Use-after-free of the session timer when a session refresh races with its expiry (security fix) (GHSA-mp4j-j4r8-g4gw) | no doc change |  |
| 0c86a45dc | Heap buffer overflow when encoding video at a size requested by the remote party (security fix) (GHSA-ccvj-3v98-mp93) | no doc change |  |
| bd9850510 | NULL pointer dereference on an in-dialog request while a call redirection is pending (security fix) (GHSA-r44f-c6mp-wjjm) | updated | guides/sip/redirection |
| 96e4dabf4 | Unbounded PUBLISH retry loop on repeated 412 responses in pjsua-lib (security fix) (GHSA-vpj2-gwxw-8x2q) | no doc change |  |
| 269fe4587 | Remote assertion failure on an unauthenticated TURN ConnectionAttempt indication over UDP (security fix) (GHSA-hp97-j2f4-3cgr) | no doc change |  |
| 7e4e4a254 | Remote assertion failure in the iLBC encoder with a long remote packet time (incomplete fix of GHSA-9w8r-6vjq-cjwv) (security fix) (GHSA-hh4v-wgr7-j8mf) | no doc change |  |
| c2a66f4f2 | Memory growth on each presence or dialog event NOTIFY with an invalid body (security fix) (GHSA-jxc4-6pvv-r8p5) | no doc change |  |
| 916ffa4a2 | Assertion failure and header injection in attended call transfer (security fix) (GHSA-c984-gxpw-w2m7) | no doc change |  |
| ca269e30e | SIP header injection via line breaks in the Replaces header field of a transfer target (incomplete fix of GHSA-7c5m-w2r6-wgww) (security fix) (GHSA-j7xq-mqcr-98qr) | no doc change |  |
| bd28a9f54 | Remote assertion failure on a large H.264 video frame (security fix) (GHSA-q9wm-57rj-qpmv) | no doc change |  |
| 755ed23a9 | SIP header injection via line breaks in SIP URI parameters (incomplete fix of GHSA-7c5m-w2r6-wgww) (security fix) (GHSA-577r-8x69-g68v) | no doc change |  |
| ff5e4209a | API token of the PJSUA2 AI media port sent over unverified TLS (security fix) (GHSA-p86h-88j9-ph69) | updated | guides/media/ai-connectivity, pjsua2/using/media_audio, api/pjlib-util/features |
| #5625 | pjlib: fix use-after-free when an accepted SSL socket is closed in the accept callback | no doc change |  |
| 38a623376 | Remote crash on a TLS renegotiation in a server socket with the Schannel backend (security fix) (GHSA-mp4g-9pjc-q44p) | no doc change |  |
| 85bd1f5c2 | Remote assertion failure when a trickle ICE INFO arrives for a call whose ICE was stopped (security fix) (GHSA-7gh2-x8j8-r53j) | no doc change |  |
| #5621 | pjsip: run transport shutdown callbacks without transport locks | no doc change |  |
| df99b058e | Use-after-free in the pjturn-srv sample TURN server when a TCP client disconnects (security fix) (GHSA-p8c5-3v37-phvm) | updated | api/pjnath/samples |
| a49a58be2 | Remote assertion failure in the pjturn-srv sample TURN server on a STUN Binding response (security fix) (GHSA-j9mc-64cf-x965) | updated | api/pjnath/samples |
| #5614 | activesock: close a connection accepted while the socket is being closed | no doc change |  |
| #5597 | pjsip: fix an endless wait when restarting a UDP transport while it receives | no doc change |  |

## 2027-01-01: master up to 2026-12-30 (37f0e378a), 54 changes

| Change | Title | Verdict | Pages |
|---|---|---|---|
| #5598 | ioqueue (IOCP): reuse closed keys while the app's group lock is alive | no doc change |  |
| #5599 | ioqueue (IOCP): replace the pending operation in post_completion | no doc change |  |
| #5604 | Test SHA-256 Digest registration in Windows OpenSSL CI | no doc change |  |
| #5630 | pjsip: accept line folding in display names and quoted strings | no doc change |  |
| #5631 | pjsua-test: answer a PUBLISH refresh with 412 in 240_publish_scenarios | no doc change |  |
| #5632 | pjlib-util-test: guard the SRV result of the system resolver tests | no doc change |  |
| #5635 | Fix Coverity Scan defects reported 2026-12-28 | no doc change |  |
| #5606 | pjsua: add --srtp-crypto to choose the SRTP crypto suites | updated | guides/security/srtp |
| 713c86972 | Fix race on the TCP transport in pjturn-srv (GHSA-cqjx-xx86-gxqg) | no doc change |  |
| 350d009cb | Copy the packet in tcp_sendto() of pjturn-srv (GHSA-cqjx-xx86-gxqg) | no doc change |  |
| 4d7ef60a2 | Cache ALLOCATE responses only on UDP in pjturn-srv (GHSA-cqjx-xx86-gxqg) | no doc change |  |
| #5636 | README, SECURITY.md: say where to get the latest security fixes | updated | overview/security |
| 9160011d9 | Denial of service when rejecting an ALLOCATE request in the pjturn-srv sample TURN server (security fix) (GHSA-3p26-pq99-w3xw) | no doc change |  |
| #5459 | pjsua: build the Android pjsua sample with CMake | updated | get-started/android/cli-sip-client, get-started/android/build_cmake |
| #5638 | ci: cancel and delete superseded runs on maintenance branches too | no doc change |  |
| #5640 | pjlib-util-test: fix unlocked pool and timer heap in resolver_test | no doc change |  |
| 193c5b0d4 | Remote crash on a SIP URI with an unsupported transport type (security fix) (GHSA-hxf6-m6p4-53q7) | no doc change |  |
| #5642 | pjsua: don't pass a deleted PJSUA2 Call on to a new call | no doc change |  |
| #5644 | ci: cancel the runs of closed PRs on each push to master | no doc change |  |
| #5643 | pjsua: fix reading long lines in the config file | no doc change |  |
| #5641 | pjmedia: fix 40/60 ms stereo Opus frames and the stereo loss period | no doc change |  |
| cf0479df2 | Use-after-free in PJSUA2 when a call is transferred or replaced after an earlier transfer (security fix) (GHSA-24x5-8g3f-w45c) | updated | pjsua2/using/call-control |
| #5651 | pjsip: look for an IPv6 address of a host name before the initial dest | no doc change |  |
| 2e1a7d1d9 | Remote assertion failure on an unspecified mapped address from the STUN server (security fix) (GHSA-c9mm-f47v-334x) | no doc change |  |
| d7e11cd5b | Remote assertion failure on an unauthenticated TURN Data indication with trickle ICE (security fix) (GHSA-274m-qmqf-276c) | no doc change |  |
| 3396764c9 | Remote assertion failure when a re-INVITE adds media to a trickle ICE call (security fix) (GHSA-52gw-68c8-ggwj) | no doc change |  |
| 140bdb6f1 | Remote assertion failure on call hold with an unspecified address when ICE is enabled (security fix) (GHSA-p34q-4v48-99w8) | no doc change |  |
| fc454ee52 | NULL pointer dereference on an early ICE check for a component missing in the answer (security fix) (GHSA-r8hv-r7xc-chvf) | no doc change |  |
| 8bb66895f | Remote assertion failure when an INVITE is sent again after early media (security fix) (GHSA-hww4-g3gv-jvg3) | no doc change |  |
| 81a6ba45d | Remote assertion failure on a 2xx answer after failed early media (security fix) (GHSA-3fp6-mxw5-v72w) | no doc change |  |
| 8bcdbf711 | Remote assertion failure on an SDP answer that leaves out a media line (security fix) (GHSA-5mr3-5974-33w3) | no doc change |  |
| 5285ab286 | Remote assertion failure on the expiration value in a registration response (security fix) (GHSA-92v9-4g7c-mm2p) | no doc change |  |
| e1a04630a | Remote assertion failure on an IPv6 media address in SDP (security fix) (GHSA-j5f3-6g6m-386w) | no doc change |  |
| 81949af85 | Remote assertion failure on a video offer without a codec (security fix) (GHSA-63f4-jc9j-fp5m) | no doc change |  |
| 99fbb3700 | Remote crash on an unexpected Allocate or Refresh response from the TURN server (security fix) (GHSA-wcfg-4wf7-8jfv) | no doc change |  |
| #5658 | pjlib: document what the assertion macros may check | no doc change |  |
| 3a7f891a8 | Remote assertion failure on a re-INVITE before the call is confirmed (security fix) (GHSA-6r5p-2vmh-jhmj) | no doc change |  |
| #5655 | pjsua: don't keep a pointer to the application's custom Call-ID | no doc change |  |
| 3bcba7885 | Remote assertion failure when making an SDP offer after a rejected offer (security fix) (GHSA-r4v9-f4jw-95wg) | no doc change |  |
| 8de731edf | Remote denial of service in pj_dns_server on malformed DNS queries (security fix) (GHSA-22p8-p566-xq7x) | no doc change |  |
| ccb496cfd | SIP header fields can be hidden from a proxy with an ampersand or a bare carriage return (security fix) (GHSA-74wm-v637-742w) | no doc change |  |
| a2e66c5b6 | Use-after-free and heap memory disclosure in CLI telnet server on TAB completion under TCP send backpressure (security fix) (GHSA-gg48-p7xh-6mw6) | updated | samples/pjsua-cli-manual |
| #5647 | pjlib-util: use poll() in the STUN mapped address query | no doc change |  |
| c35d25597 | Use-after-free when an SSL socket is closed in the on_data_sent() callback after a TLS renegotiation (security fix) (GHSA-w66w-7p44-2763) | no doc change |  |
| df75fde98 | Deadlock and use-after-free on closing a TLS socket with the Apple SSL backend (security fix) (GHSA-xcpq-j5wm-fhj9) | no doc change |  |
| #5649 | pjlib: mark the UWP ioqueue and socket sources as deprecated | updated | guides/porting/porting-pjlib |
| #5645 | Fix Coverity Scan defects reported 2026-12-29 | no doc change |  |
| #5650 | pjlib-util: ignore stray STUN messages in the mapped address query | no doc change |  |
| 6b8df075c | Use-after-free when an accepted SSL socket or its listener is closed during a TLS handshake or on its failure (security fix) (GHSA-g9v6-v333-j5r6) | no doc change |  |
| #5657 | pjsip: limit the registration, publication and subscription refresh delay | no doc change |  |
| #5637 | pjmedia: fix Android MediaCodec audio going silent for good | no doc change |  |
| #5652 | pjsip: verify the TLS server with the URI host instead of its maddr | updated | guides/security/ssl-tls |
| #5665 | pjlib: note in the source that the Darwin SSL backend is deprecated by Apple | no doc change |  |
| #5664 | pjlib-test: fix unlocked timer heaps in close_in_handshake_test() | no doc change |  |

## 2027-01-01: master up to 2026-12-31 (efd296d01), 33 changes

| Change | Title | Verdict | Pages |
|---|---|---|---|
| #5568 | pjmedia: use the platform-preferred decoder in Android MediaCodec | updated | api/pjmedia/pjmedia-codec |
| #5663 | pjlib-test: fix missed renegotiation in close_in_delayed_sent_test() | no doc change |  |
| #5653 | pjlib: fix deadlock of a nested read lock with a waiting writer on macOS/iOS | updated | guides/porting/porting-pjlib |
| #5666 | pjsip-test: don't turn off the module lock while tests run in parallel | no doc change |  |
| #5667 | pjsip: join every fraction in parse_generic_string_hdr | no doc change |  |
| f96c82511 | Heap buffer overflow in the VPX decoder on a very large VP9 frame (security fix) (GHSA-gffh-72f8-93cr) | no doc change |  |
| b6eda612b | Buffer Overflow in pjsip_contact_hdr_print() via Negative q1000 from Unvalidated Fractional Characters (security fix) (GHSA-3hjp-3xfj-8w4g) | no doc change |  |
| f2c75eb51 | Out-of-bounds read when looking up unknown STUN error codes (security fix) (GHSA-4h84-m2gw-9wj3) | no doc change |  |
| de6e59762 | SIP message framing over TCP or TLS can be bypassed with malformed line breaks (security fix) (GHSA-268f-3xqq-wmjv) | no doc change |  |
| e26bbe2e9 | Certificate verification bypass and use-after-free in the Darwin Secure Transport SSL backend (security fix) (GHSA-vm9x-3256-74mm) | updated | guides/security/ssl-tls |
| c8828bb6b | Use-after-free of the dialog after a buddy subscription fails to end (security fix) (GHSA-qf4m-8vqw-hxrq) | no doc change |  |
| ad55e3504 | Client Certificate Verification (mTLS) Bypass on Windows Schannel TLS Servers (security fix) (GHSA-xhww-49p7-w8wr) | updated | guides/security/ssl-tls |
| 018607c98 | Use-after-free in the SNI and OCSP stapling callbacks of an OpenSSL TLS server (security fix) (GHSA-g7wx-gcmv-3pvg) | no doc change |  |
| 175567518 | Use-after-free of the presence, dialog event and MWI status (security fix) (GHSA-3m78-88m6-8wcv) | updated | pjsua-lib/presence-messaging, guides/sip/blf-dialog-event |
| 44d5f556d | Memory leak when a presence or MWI subscription is rejected (security fix) (GHSA-gjmq-7r5r-vmw7) | no doc change |  |
| #5673 | pjmedia: check the SDP attribute limit when encoding media attributes | no doc change |  |
| #5672 | pjsip: check for a missing header end when parsing a multipart part | no doc change |  |
| #5670 | pjsip-test, pjlib-util-test: fix races in msg_test and resolver_test | no doc change |  |
| #5671 | pjmedia: reserve decoder input padding in the AVI device and vid_streamutil | no doc change |  |
| 66f42e797 | Memory corruption or crash when changing the video of a call (security fix) (GHSA-c65w-jcx7-4qgq) | no doc change |  |
| a598cce76 | Race conditions in the trickle ICE timers of a call (security fix) (GHSA-f3xv-p7q5-vvqv) | no doc change |  |
| #5659 | pjlib: fix assert on an unset local address in pj_ssl_sock_get_info() | no doc change |  |
| #5675 | Fix out-of-bounds read when looking up unknown error codes in strerror functions | no doc change |  |
| #5668 | Fix Coverity Scan defect reported 2026-12-30 | no doc change |  |
| #5661 | pjlib: fix handling of a failed outgoing SSL connection | no doc change |  |
| 0f05c2c78 | Use-after-free in the CLI telnet server when a session ends, with the IOCP ioqueue (security fix) (GHSA-v6f4-78wx-4j7p) | no doc change |  |
| 9bfefb4b7 | Assertion failure on a second final response to an outgoing call (security fix) (GHSA-pmf2-fq6v-q3g5) | no doc change |  |
| #5678 | pjlib-test: don't let the SSL accept failure test wait for a complete record | no doc change |  |
| 4cec8045f | Apple SSL backends fall back to the system roots when the configured CA cannot be loaded (security fix) (GHSA-wv9m-2wc5-fp7c) | updated | guides/security/ssl-tls |
| #5679 | pjsua: keep a buddy subscription created in the callback of the previous one | no doc change |  |
| #5591 | pjnath: do not drop a TURN ChannelData split inside its padding | no doc change |  |
| 764596fbf | Assertion failures in the SIP invite session (security fix) (GHSA-w8xc-5cpp-4g4q) | no doc change |  |
| efd296d01 | Deadlock in PJSUA when an incoming presence subscription ends during its setup (security fix) (GHSA-jhmg-54pv-7fpv) | no doc change |  |
