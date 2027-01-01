PJSUA-LIB Call Quality and Statistics
=====================================

This page explains how a PJSUA-LIB application measures the media quality of a call: the
codec and addresses of each stream, the RTP and RTCP statistics (packets, loss, jitter
and round-trip time), the jitter buffer, and the call report that PJSUA-LIB writes, in
C. It is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, builds on
:doc:`making-and-receiving-calls`, and applies to the current PJSIP release.

.. contents:: Table of Contents
    :depth: 2


Stream information
------------------

Each stream of a call has an index, its position in :cpp:any:`pjsua_call_info::media`.
While a stream is active, :cpp:any:`pjsua_call_get_stream_info()` describes it, in a
:cpp:any:`pjsua_stream_info`: the media ``type``, and in ``info`` the stream's
information for that type. For audio, ``info.aud`` is a
:cpp:any:`pjmedia_stream_info`:

- ``type``, ``dir`` and ``proto``: the media type, the direction, and the transport
  protocol, such as RTP/AVP.
- ``fmt``: the codec negotiated, with its ``encoding_name``, such as ``speex``, and
  ``clock_rate``, such as 16000; ``param`` holds its parameters.
- ``tx_pt`` and ``rx_pt``: the RTP payload types sent and received; ``tx_event_pt`` and
  ``rx_event_pt`` those of DTMF events (``telephone-event``).
- ``rem_addr`` and ``rem_rtcp``: where the stream sends RTP and RTCP, from the other
  side's SDP.
- ``jb_init``, ``jb_min_pre``, ``jb_max_pre`` and ``jb_max``: the settings of the jitter
  buffer, in milliseconds.

:cpp:any:`pjsua_call_get_med_transport_info()` gives the addresses of the stream's media
transport, in a :cpp:any:`pjmedia_transport_info`: the local addresses it advertises, in
``sock_info.rtp_addr_name`` and ``sock_info.rtcp_addr_name``, and the addresses that RTP
and RTCP actually come from, ``src_rtp_name`` and ``src_rtcp_name``. When the source
differs from the address in the SDP, the other side is usually behind a NAT.


Statistics
----------

:cpp:any:`pjsua_call_get_stream_stat()` returns the statistics of a stream, in a
:cpp:any:`pjsua_stream_stat`: the RTP and RTCP statistics in ``rtcp``, a
:cpp:any:`pjmedia_rtcp_stat`, and the jitter buffer's in ``jbuf``, a
:cpp:any:`pjmedia_jb_state`.

:cpp:any:`pjmedia_rtcp_stat` has one :cpp:any:`pjmedia_rtcp_stream_stat` for each
direction:

- ``rx``, the packets received, counted as they arrive: ``pkt`` and ``bytes``; ``loss``,
  the packets missing from the sequence; ``discard``, the packets rejected by the
  sequence check, such as packets too far out of sequence; ``dup`` and ``reorder``, the
  duplicate and out-of-order packets; and ``jitter``, the interarrival jitter of
  RFC 3550.
- ``tx``, the packets sent: ``pkt`` and ``bytes`` are counted as they are sent, while
  ``loss`` and ``jitter`` come from the receiver reports of the other side, in its RTCP
  packets.

``rtt`` is the round-trip time, measured from the RTCP reports of both sides.
``peer_sdes`` holds the other side's RTCP SDES items, such as its CNAME.

Each side sends RTCP about every 5 seconds (``PJMEDIA_RTCP_INTERVAL``, randomized by
half a second either way), so in the first seconds of a call the figures taken from the
other side's reports, and the round-trip time, are still zero.

The jitter, loss period and round-trip time are :cpp:any:`pj_math_stat` values, in
microseconds: ``n``, the number of samples, and ``min``, ``max``, ``mean`` and ``last``.

:cpp:any:`pjmedia_jb_state` describes the jitter buffer, which smooths the arrival of the
received packets before they are decoded: its current ``prefetch`` and ``size`` in
frames, its delay in milliseconds (``avg_delay``, ``min_delay``, ``max_delay`` and
``dev_delay``), and the frames it lost, discarded, or had none to give (``lost``,
``discard`` and ``empty``). See :doc:`/guides/audio/jitter-buffer`.


The call report
---------------

:cpp:any:`pjsua_call_dump()` writes a report of the call into a buffer and, when
``with_media`` is true, of each stream: the figures above, formatted. PJSUA-LIB also logs
this report when a call ends, when the log level is 3 or more, as it is by default (see
:doc:`/pjsua-lib/logging`).

The first lines give the call's state, its To header, and its times: how long it has
been established, and how long the first response and the connection took after the
INVITE. Then, for each stream:

- the stream's index, type, codec, direction and the remote RTP address
  (``peer=``), and whether SRTP is active (see
  :doc:`/pjsua-lib/network-security/tls-srtp`);
- **RX**, the packets received: the totals with their average bit rate, without and
  with the IP, UDP and RTP headers (40 bytes per packet), then the loss, discarded,
  duplicate and out-of-order packets, with their percentage, and the loss period and
  jitter, in milliseconds;
- **TX**, the packets sent, with the loss and jitter that the other side reports;
- **RTT**, the round-trip time.

"last update" is the time since this side sent its last RTCP report (RX) or received the
other side's (TX); "never" in TX means that no RTCP has arrived from the other side.
"dev" is the standard deviation.


A program
---------

This program calls its own address, talks for 6 seconds, long enough for the first RTCP
reports, and prints the information and statistics of the caller's audio stream, then
the call report. It builds on the program in :doc:`making-and-receiving-calls`, and
turns off silence detection, as explained below:

.. code-block:: c

   #include <pjsua-lib/pjsua.h>
   #include <stdio.h>

   #define THIS_FILE   "quality_demo.c"

   /* Log the error and clean up if a call to the library fails */
   #define CHECK(expr) \
       do { \
           status = (expr); \
           if (status != PJ_SUCCESS) { \
               pjsua_perror(THIS_FILE, #expr, status); \
               goto on_return; \
           } \
       } while (0)

   /* Set in the callbacks, read by main() */
   static volatile pjsip_inv_state out_state = PJSIP_INV_STATE_NULL;

   /* Audio-only calls */
   static pjsua_call_setting call_opt;

   /* Answer every incoming call */
   static void on_incoming_call(pjsua_acc_id acc_id, pjsua_call_id call_id,
                                pjsip_rx_data *rdata)
   {
       PJ_UNUSED_ARG(acc_id);
       PJ_UNUSED_ARG(rdata);
       pjsua_call_answer2(call_id, &call_opt, PJSIP_SC_OK, NULL, NULL);
   }

   static void on_call_state(pjsua_call_id call_id, pjsip_event *e)
   {
       pjsua_call_info ci;

       PJ_UNUSED_ARG(e);
       pjsua_call_get_info(call_id, &ci);
       if (ci.role == PJSIP_ROLE_UAC)
           out_state = ci.state;
   }

   /* Connect the call's audio to the sound device when media is active */
   static void on_call_media_state(pjsua_call_id call_id)
   {
       pjsua_call_info ci;
       unsigned i;

       pjsua_call_get_info(call_id, &ci);
       for (i = 0; i < ci.media_cnt; ++i) {
           if (ci.media[i].type == PJMEDIA_TYPE_AUDIO &&
               ci.media[i].status == PJSUA_CALL_MEDIA_ACTIVE)
           {
               pjsua_conf_port_id slot = ci.media[i].stream.aud.conf_slot;

               pjsua_conf_connect(slot, 0);
               pjsua_conf_connect(0, slot);
           }
       }
   }

   /* Print the stream information and statistics of the audio stream */
   static void print_quality(pjsua_call_id call_id)
   {
       pjsua_call_info ci;
       unsigned i;

       pjsua_call_get_info(call_id, &ci);
       for (i = 0; i < ci.media_cnt; ++i) {
           pjsua_stream_info si;
           pjsua_stream_stat ss;
           const pjmedia_stream_info *aud;
           const pjmedia_rtcp_stream_stat *rx, *tx;
           char addr[PJ_INET6_ADDRSTRLEN + 10];

           if (ci.media[i].type != PJMEDIA_TYPE_AUDIO ||
               ci.media[i].status != PJSUA_CALL_MEDIA_ACTIVE ||
               pjsua_call_get_stream_info(call_id, i, &si) != PJ_SUCCESS ||
               pjsua_call_get_stream_stat(call_id, i, &ss) != PJ_SUCCESS)
           {
               continue;
           }

           aud = &si.info.aud;
           rx = &ss.rtcp.rx;
           tx = &ss.rtcp.tx;

           printf("Codec: %.*s, %u Hz, payload type %u\n",
                  (int)aud->fmt.encoding_name.slen, aud->fmt.encoding_name.ptr,
                  aud->fmt.clock_rate, aud->tx_pt);
           printf("Remote RTP address: %s\n",
                  pj_sockaddr_print(&aud->rem_addr, addr, sizeof(addr), 3));
           printf("Received: %u packets, %u lost, %u discarded, "
                  "jitter %.3f ms (max %.3f)\n",
                  rx->pkt, rx->loss, rx->discard,
                  rx->jitter.mean / 1000.0, rx->jitter.max / 1000.0);
           printf("Sent: %u packets, %u lost according to the remote's "
                  "reports\n", tx->pkt, tx->loss);
           printf("Round-trip time: %.3f ms (RTCP reports: %u)\n",
                  ss.rtcp.rtt.mean / 1000.0, ss.rtcp.rtt.n);
           printf("Jitter buffer: %u ms average delay, %u frames lost, "
                  "%u discarded\n",
                  ss.jbuf.avg_delay, ss.jbuf.lost, ss.jbuf.discard);
       }
   }

   int main(void)
   {
       pjsua_config cfg;
       pjsua_logging_config log_cfg;
       pjsua_media_config med_cfg;
       pjsua_transport_config tp_cfg;
       pjsua_transport_id tp_id;
       pjsua_acc_id acc_id;
       pjsua_call_id call_id;
       pj_str_t uri = pj_str("sip:127.0.0.1:50060");
       static char report[4000];
       int i;
       pj_status_t status;

       if (pjsua_create() != PJ_SUCCESS)
           return 1;

       pjsua_config_default(&cfg);
       cfg.cb.on_incoming_call = &on_incoming_call;
       cfg.cb.on_call_state = &on_call_state;
       cfg.cb.on_call_media_state = &on_call_media_state;
       pjsua_logging_config_default(&log_cfg);
       /* Short output for the sample; the default, 4, aids troubleshooting */
       log_cfg.console_level = 2;
       pjsua_media_config_default(&med_cfg);
       /* Send every frame, even silence, so that the counts are predictable */
       med_cfg.no_vad = PJ_TRUE;
       CHECK( pjsua_init(&cfg, &log_cfg, &med_cfg) );

       pjsua_transport_config_default(&tp_cfg);
       tp_cfg.port = 50060;
       CHECK( pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, &tp_id) );

       CHECK( pjsua_start() );
       CHECK( pjsua_acc_add_local(tp_id, PJ_TRUE, &acc_id) );

       /* An audio-only call to our own address */
       pjsua_call_setting_default(&call_opt);
       call_opt.vid_cnt = 0;
       call_opt.txt_cnt = 0;
       CHECK( pjsua_call_make_call(acc_id, &uri, &call_opt, NULL, NULL,
                                   &call_id) );

       /* Talk for 6 seconds, long enough for the first RTCP reports,
        * then look at the caller's audio stream
        */
       for (i = 0; i < 500 && out_state != PJSIP_INV_STATE_CONFIRMED; ++i)
           pj_thread_sleep(10);
       if (out_state == PJSIP_INV_STATE_CONFIRMED) {
           pj_thread_sleep(6000);
           print_quality(call_id);
           pjsua_call_dump(call_id, PJ_TRUE, report, sizeof(report), "  ");
           printf("\n%s\n", report);
       }

       pjsua_call_hangup_all();
       for (i = 0; i < 500 && pjsua_call_get_count() > 0; ++i)
           pj_thread_sleep(10);

   on_return:
       pjsua_destroy();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

Its output:

.. code-block:: text

   11:46:31.496         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   11:46:31.496         sip_endpoint.c  .Creating endpoint instance...
   11:46:31.496                  pjlib  .select() I/O Queue created (0x59bf3b8881c8)
   11:46:31.496         sip_endpoint.c  .Module "mod-msg-print" registered
   11:46:31.496        sip_transport.c  .Transport manager created.
   11:46:31.496           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Codec: speex, 16000 Hz, payload type 96
   Remote RTP address: 192.168.1.19:4002
   Received: 299 packets, 0 lost, 0 discarded, jitter 0.126 ms (max 0.250)
   Sent: 299 packets, 0 lost according to the remote's reports
   Round-trip time: 0.137 ms (RTCP reports: 1)
   Jitter buffer: 20 ms average delay, 0 frames lost, 0 discarded

     [CONFIRMED] To: sip:127.0.0.1;tag=7b5d6f75-30bb-494a-929a-4bb6283b22eb
       Call time: 00h:00m:06s, 1st res in 3 ms, conn in 3ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4002
          SRTP status: Not active Crypto-suite:
          RX pt=96, last update:00h:00m:00.992s ago
             total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.8Kbps/43.7Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.126   0.250   0.187   0.048
          TX pt=96, ptime=20, last update:00h:00m:01.112s ago
             total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.8Kbps/43.7Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.016   0.062   0.062   0.026
          RTT msec      :   0.137   0.137   0.137   0.137   0.000

The call is on one machine, so nothing is lost, and the jitter and round-trip time are
a fraction of a millisecond. The caller sent 299 packets in 6 seconds, one every 20 ms.

The call's codec, Speex, has silence detection (VAD) on by default: no packets are sent
while the microphone picks up silence. The program turns it off with
:cpp:any:`pjsua_media_config::no_vad`, so that every run sends the same number of
packets; with silence detection on, three runs of the same program sent 293, 120 and 44
packets, depending on the sound in the room.


What the figures say
--------------------

- **No packets received** (RX total 0): RTP does not reach this side, usually because of
  a NAT or firewall. See :doc:`/troubleshooting/audio/checks/rtp-received` and
  :doc:`/troubleshooting/audio/no-audio-local`.
- **Loss in RX**: packets are lost on the way to this side; **loss in TX**: on the way to
  the other side, as it reports. Loss above a few percent is heard as gaps; see
  :doc:`/troubleshooting/audio/audio-breaking-up`.
- **High jitter**, or jitter buffer delay and discards: the packets arrive unevenly, and
  the jitter buffer grows to absorb it, which adds delay. High jitter in TX can come
  from this side's sound device; see :doc:`/troubleshooting/audio/high-tx-jitter`.
- **High round-trip time**: the delay of the network path. Above about 300 ms, 150 ms
  each way (ITU-T G.114), conversation becomes difficult.
- **Few packets in a quiet call**: silence detection, as above, not a fault.

:doc:`/troubleshooting/audio/index` lists the audio problems and the checks for each.

Next, :doc:`/pjsua-lib/media/index` explains how to work with the media of calls.
