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
