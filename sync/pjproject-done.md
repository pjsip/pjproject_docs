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
