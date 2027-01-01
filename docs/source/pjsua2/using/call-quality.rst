PJSUA2 Call Quality and Statistics
==================================

This page explains how a PJSUA2 application measures the media quality of a call: the
codec and addresses of each stream, the RTP and RTCP statistics (packets, loss, jitter and
round-trip time), the jitter buffer, and the call report that PJSUA-LIB writes, in C++;
the other languages use the same classes (see :ref:`each language's page <by_language>`).
It builds on :doc:`call`, and applies to the current PJSIP release.

.. contents:: Table of Contents
    :depth: 2


Stream information
------------------

Each stream of a call has an index, its position in :cpp:any:`pj::CallInfo::media`.
While a stream is active, :cpp:any:`pj::Call::getStreamInfo()` describes it, as a
:cpp:any:`pj::StreamInfo`:

- ``type``, ``dir`` and ``proto``: the media type, the direction, and the transport
  protocol, such as RTP/AVP.
- ``codecName`` and ``codecClockRate``: the codec negotiated, such as ``speex`` at
  16000 Hz; ``audCodecParam`` or ``vidCodecParam`` hold its parameters.
- ``txPt`` and ``rxPt``: the RTP payload types sent and received; ``audTxEventPt`` and
  ``audRxEventPt`` those of DTMF events (``telephone-event``).
- ``remoteRtpAddress`` and ``remoteRtcpAddress``: where the stream sends RTP and RTCP,
  from the other side's SDP.
- ``jbInit``, ``jbMinPre``, ``jbMaxPre`` and ``jbMax``: the settings of the jitter
  buffer, in milliseconds.

:cpp:any:`pj::Call::getMedTransportInfo()` gives the addresses of the stream's media
transport, as a :cpp:any:`pj::MediaTransportInfo`: the local addresses it advertises,
``localRtpName`` and ``localRtcpName``, and the addresses that RTP and RTCP actually
come from, ``srcRtpName`` and ``srcRtcpName``. When the source differs from the address
in the SDP, the other side is usually behind a NAT.


Statistics
----------

:cpp:any:`pj::Call::getStreamStat()` returns the statistics of a stream, as a
:cpp:any:`pj::StreamStat`: the RTP and RTCP statistics in ``rtcp``, a
:cpp:any:`pj::RtcpStat`, and the jitter buffer's in ``jbuf``, a :cpp:any:`pj::JbufState`.

:cpp:any:`pj::RtcpStat` has one :cpp:any:`pj::RtcpStreamStat` for each direction:

- ``rxStat``, the packets received, counted as they arrive: ``pkt`` and ``bytes``;
  ``loss``, the packets missing from the sequence; ``discard``, the packets rejected by
  the sequence check, such as packets too far out of sequence; ``dup`` and ``reorder``,
  the duplicate and out-of-order packets; and ``jitterUsec``, the interarrival jitter of
  RFC 3550.
- ``txStat``, the packets sent: ``pkt`` and ``bytes`` are counted as they are sent, while
  ``loss`` and ``jitterUsec`` come from the receiver reports of the other side, in its
  RTCP packets.

``rttUsec`` is the round-trip time, measured from the RTCP reports of both sides.
``peerSdes`` holds the other side's RTCP SDES items, such as its CNAME.

Each side sends RTCP about every 5 seconds (``PJMEDIA_RTCP_INTERVAL``, randomized by
half a second either way), so in the first seconds of a call the figures taken from the
other side's reports, and the round-trip time, are still zero.

The jitter, loss period and round-trip time are :cpp:any:`pj::MathStat` values, in
microseconds: ``n``, the number of samples, and ``min``, ``max``, ``mean`` and ``last``.

:cpp:any:`pj::JbufState` describes the jitter buffer, which smooths the arrival of the
received packets before they are decoded: its current ``prefetch`` and ``size`` in
frames, its delay (``avgDelayMsec``, ``minDelayMsec``, ``maxDelayMsec`` and
``devDelayMsec``), and the frames it lost, discarded, or had none to give
(``lost``, ``discard`` and ``empty``). See :doc:`/guides/audio/jitter-buffer`.


The call report
---------------

:cpp:any:`pj::Call::dump()` returns a report of the call and, when its first argument is
true, of each stream: the figures above, formatted. PJSUA-LIB also logs this report
when a call ends, when the log level is 3 or more, as it is by default (see
:doc:`logging`).

The first lines give the call's state, its To header, and its times: how long it has
been established, and how long the first response and the connection took after the
INVITE. Then, for each stream:

- the stream's index, type, codec, direction and the remote RTP address
  (``peer=``), and whether SRTP is active (see :doc:`tls-srtp`);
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
the call report. It uses the classes of :doc:`call`, and turns off silence detection,
as explained below:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>

   using namespace pj;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> call_count(0);
   static std::atomic<int> out_state(PJSIP_INV_STATE_NULL);

   class MyCall : public Call
   {
   public:
       MyCall(Account &acc, int call_id = PJSUA_INVALID_ID)
       : Call(acc, call_id)
       {
           ++call_count;
       }

       ~MyCall()
       {
           --call_count;
       }

       void onCallState(OnCallStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();

           if (ci.role == PJSIP_ROLE_UAC)
               out_state = ci.state;

           /* The call is no longer valid once this callback returns */
           if (ci.state == PJSIP_INV_STATE_DISCONNECTED)
               delete this;
       }

       /* Connect the call's audio to the sound device when media is active */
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
       }

       /* Print the stream information and statistics of the audio stream */
       void printQuality()
       {
           CallInfo ci = getInfo();

           for (unsigned i = 0; i < ci.media.size(); ++i) {
               if (ci.media[i].type != PJMEDIA_TYPE_AUDIO ||
                   ci.media[i].status != PJSUA_CALL_MEDIA_ACTIVE)
               {
                   continue;
               }

               StreamInfo si = getStreamInfo(i);
               StreamStat ss = getStreamStat(i);
               const RtcpStreamStat &rx = ss.rtcp.rxStat;
               const RtcpStreamStat &tx = ss.rtcp.txStat;

               std::cout << "Codec: " << si.codecName << ", "
                         << si.codecClockRate << " Hz, payload type "
                         << si.txPt << std::endl
                         << "Remote RTP address: " << si.remoteRtpAddress
                         << std::endl
                         << "Received: " << rx.pkt << " packets, "
                         << rx.loss << " lost, " << rx.discard
                         << " discarded, jitter " << rx.jitterUsec.mean / 1000.0
                         << " ms (max " << rx.jitterUsec.max / 1000.0 << ")"
                         << std::endl
                         << "Sent: " << tx.pkt << " packets, "
                         << tx.loss << " lost according to the remote's reports"
                         << std::endl
                         << "Round-trip time: " << ss.rtcp.rttUsec.mean / 1000.0
                         << " ms (RTCP reports: " << ss.rtcp.rttUsec.n << ")"
                         << std::endl
                         << "Jitter buffer: " << ss.jbuf.avgDelayMsec
                         << " ms average delay, " << ss.jbuf.lost
                         << " frames lost, " << ss.jbuf.discard
                         << " discarded" << std::endl;
           }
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
       Endpoint ep;

       try {
           ep.libCreate();

           EpConfig ep_cfg;
           /* Short output for the sample; the default, 4, aids troubleshooting */
           ep_cfg.logConfig.consoleLevel = 2;
           /* Send every frame, even silence, so that the counts are predictable */
           ep_cfg.medConfig.noVad = true;
           ep.libInit(ep_cfg);

           TransportConfig tp_cfg;
           tp_cfg.port = 50060;
           ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           ep.libStart();

           MyAccount acc;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:127.0.0.1:50060";
           acc.create(acc_cfg);

           /* An audio-only call to our own address */
           MyCall *call = new MyCall(acc);
           CallOpParam prm(true);
           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           try {
               call->makeCall("sip:127.0.0.1:50060", prm);
           } catch (Error &) {
               delete call;
               throw;
           }

           /* Talk for 6 seconds, long enough for the first RTCP reports,
            * then look at the caller's audio stream
            */
           if (wait_until([] {
                   return out_state == PJSIP_INV_STATE_CONFIRMED; }))
           {
               pj_thread_sleep(6000);
               call->printQuality();
               std::cout << std::endl << call->dump(true, "  ") << std::endl;
           }

           ep.hangupAllCalls();
           wait_until([] { return call_count == 0; });

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output:

.. code-block:: text

   12:22:23.642         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   12:22:23.642         sip_endpoint.c  .Creating endpoint instance...
   12:22:23.643                  pjlib  .select() I/O Queue created (0x61a4d45d9218)
   12:22:23.643         sip_endpoint.c  .Module "mod-msg-print" registered
   12:22:23.643        sip_transport.c  .Transport manager created.
   12:22:23.643           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Codec: speex, 16000 Hz, payload type 96
   Remote RTP address: 192.168.1.19:4002
   Received: 299 packets, 0 lost, 0 discarded, jitter 0.169 ms (max 0.375)
   Sent: 299 packets, 0 lost according to the remote's reports
   Round-trip time: 0.274 ms (RTCP reports: 1)
   Jitter buffer: 20 ms average delay, 0 frames lost, 0 discarded

     [CONFIRMED] To: sip:127.0.0.1;tag=4c798823-0e20-476f-b780-6d1bd6870840
       Call time: 00h:00m:06s, 1st res in 2 ms, conn in 3ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4002
          SRTP status: Not active Crypto-suite:
          RX pt=96, last update:00h:00m:00.533s ago
             total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.8Kbps/43.7Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.169   0.375   0.250   0.073
          TX pt=96, ptime=20, last update:00h:00m:00.573s ago
             total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.8Kbps/43.7Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.031   0.125   0.125   0.054
          RTT msec      :   0.274   0.274   0.274   0.274   0.000

The call is on one machine, so nothing is lost, and the jitter and round-trip time are
a fraction of a millisecond. The caller sent 299 packets in 6 seconds, one every 20 ms.

The call's codec, Speex, has silence detection (VAD) on by default: no packets are sent
while the microphone picks up silence. The program turns it off with
:cpp:any:`pj::MediaConfig::noVad`, so that every run sends the same number of packets;
with silence detection on, the count depends on the sound in the room and changes from
run to run.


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
- **Few packets in a quiet call**: silence detection, as above, not a
  fault.

:doc:`/troubleshooting/audio/index` lists the audio problems and the checks for each.

Next, :doc:`media` explains how to work with the media of calls.
