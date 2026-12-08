Codecs in PJSUA2
================

The codecs of a PJSUA2 application encode and decode the audio and video of its calls.
This page explains how to list them, set their priorities, which decide the codec of a
call, and change their parameters, in C++; the other languages use the same classes (see
:doc:`/pjsua2/getting-started/index`). It applies to the current PJSIP release; a feature
added recently says which release added it.

.. contents:: Table of Contents
    :depth: 2


Listing the codecs
------------------

:cpp:any:`pj::Endpoint::codecEnum2()` lists the audio codecs, and
:cpp:any:`pj::Endpoint::videoCodecEnum2()` the video codecs, each a
:cpp:any:`pj::CodecInfo`, highest priority first:

- ``codecId``: the codec's name, clock rate and, for audio, channel count, such as
  ``speex/16000/1``, ``PCMU/8000/1`` or ``opus/48000/2``; for video, the name and the
  RTP payload type, such as ``H264/97``;
- ``priority``: 0 to 255, where 0 means disabled;
- ``desc``: a description, which may be empty.

Which codecs are there depends on how PJSIP was built and on the platform: G.711 (PCMU
and PCMA), G.722, GSM, iLBC and Speex are built in by default, and Opus, AMR, H.264, VP8
and others need their libraries. See :doc:`/overview/features_codec`.


Codec priorities
----------------

The priority of a codec decides its place in the SDP offer of a call, and so the codec
that the call uses: the answerer takes the first codec in the offer that it supports,
since it follows the offerer's order by default. A codec with priority 0 is not offered
or accepted.

:cpp:any:`pj::Endpoint::codecSetPriority()` and
:cpp:any:`pj::Endpoint::videoCodecSetPriority()` set a priority. The codec ID may be
shortened: it applies to every codec whose ID starts with it, so ``"speex"`` sets all
the Speex codecs, and ``"PCMA/8000"`` the PCMA codec:

.. code-block:: c++

   Endpoint &ep = Endpoint::instance();
   ep.codecSetPriority("PCMA/8000", 255);    /* first */
   ep.codecSetPriority("speex", 0);          /* never */

Codecs start at priority 128 (``PJMEDIA_CODEC_PRIO_NORMAL``). PJSUA-LIB then raises
``speex/16000`` to 130 and ``speex/8000`` to 129, and disables the L16 codecs.

The priorities apply to every account and call. For one call, the application can
remove codecs from the call's SDP in :cpp:any:`pj::Call::onCallSdpCreated()`.


Codec parameters
----------------

:cpp:any:`pj::Endpoint::codecGetParam()` returns the parameters of an audio codec, a
:cpp:any:`pj::CodecParam`, and :cpp:any:`pj::Endpoint::codecSetParam()` sets them for
the following calls:

- ``info``, what the codec does: ``clockRate``, ``channelCnt``, ``avgBps`` and
  ``maxBps``, ``frameLen`` (the frame length in milliseconds) and ``pt`` (the payload
  type);
- ``setting``, what can be changed: ``frmPerPkt`` (frames per packet), ``vad`` (silence
  detection), ``cng`` (comfort noise), ``plc`` (packet loss concealment), and the
  codec's SDP ``fmtp`` parameters, ``encFmtp`` and ``decFmtp``.

:cpp:any:`pj::MediaConfig` also has codec settings for every codec: ``ptime``, the
packet length, and ``noVad``, which disables silence detection; both default to each
codec's own value. ``quality``, 0 to 10, 8 by default, sets the quality of
resampling (a large filter from 5, a small one at 3 and 4, linear at 1 and 2) and the
quality and complexity of Speex.

**Opus.** :cpp:any:`pj::Endpoint::getCodecOpusConfig()` and
:cpp:any:`pj::Endpoint::setCodecOpusConfig()` give and set its sample rate, channels,
frame length, bit rate, expected packet loss, complexity and constant bit rate, in a
:cpp:any:`pj::CodecOpusConfig`. They throw ``PJ_ENOTSUP`` if PJSIP is built without
Opus. Since 2.13 (:pr:`3189`), :cpp:any:`pj::Call::audStreamModifyCodecParam()` changes
the Opus bit rate and bandwidth of a call while it runs.

**Video.** :cpp:any:`pj::Endpoint::getVideoCodecParam()` and
:cpp:any:`pj::Endpoint::setVideoCodecParam()` give and set a video codec's parameters,
a :cpp:any:`pj::VidCodecParam`, such as the size, frame rate and bit rate of the encoded
video in ``encFmt``; :cpp:any:`pj::Endpoint::resetVideoCodecParam()` restores the
defaults. Since 2.14 (:pr:`3556`), :cpp:any:`pj::Call::vidStreamModifyCodecParam()`
changes the bit rate of a call's video while it runs, with OpenH264 and Video Toolbox.
See :doc:`/guides/video/video-codec-parameters`.


A program
---------

This program lists the audio codecs, gives PCMA the highest priority, prints its
parameters, and calls its own address, where both ends of the call use PCMA. It uses
the classes of :doc:`call`:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>

   using namespace pj;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> call_count(0);
   static std::atomic<int> active_count(0);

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

           /* The call is no longer valid once this callback returns */
           if (ci.state == PJSIP_INV_STATE_DISCONNECTED)
               delete this;
       }

       /* Print the codec of the audio stream, and connect the audio */
       void onCallMediaState(OnCallMediaStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();
           AudDevManager &mgr = Endpoint::instance().audDevManager();

           for (unsigned i = 0; i < ci.media.size(); ++i) {
               if (ci.media[i].type == PJMEDIA_TYPE_AUDIO &&
                   ci.media[i].status == PJSUA_CALL_MEDIA_ACTIVE)
               {
                   StreamInfo si = getStreamInfo(i);
                   std::cout << "Call " << ci.id << ": " << si.codecName << "/"
                             << si.codecClockRate << std::endl;

                   AudioMedia aud_med = getAudioMedia(i);
                   aud_med.startTransmit(mgr.getPlaybackDevMedia());
                   mgr.getCaptureDevMedia().startTransmit(aud_med);
                   ++active_count;
               }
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
           ep.libInit(ep_cfg);

           TransportConfig tp_cfg;
           tp_cfg.port = 50060;
           ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           ep.libStart();

           /* The audio codecs, highest priority first */
           for (const CodecInfo &info : ep.codecEnum2()) {
               std::cout << (int)info.priority << " " << info.codecId
                         << std::endl;
           }

           /* Prefer G.711 A-law */
           ep.codecSetPriority("PCMA/8000", 255);

           CodecParam param = ep.codecGetParam("PCMA/8000");
           std::cout << "PCMA: " << param.info.clockRate << " Hz, "
                     << param.info.frameLen * param.setting.frmPerPkt
                     << " ms per packet, PLC "
                     << (param.setting.plc ? "on" : "off") << std::endl;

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
           wait_until([] { return active_count == 2; });

           ep.hangupAllCalls();
           wait_until([] { return call_count == 0; });

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output, with the codecs of a PJSIP built with the default options on Linux:

.. code-block:: text

   08:12:17.109         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   08:12:17.110         sip_endpoint.c  .Creating endpoint instance...
   08:12:17.110                  pjlib  .select() I/O Queue created (0x581161b31218)
   08:12:17.110         sip_endpoint.c  .Module "mod-msg-print" registered
   08:12:17.110        sip_transport.c  .Transport manager created.
   08:12:17.110           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   130 speex/16000/1
   129 speex/8000/1
   128 speex/32000/1
   128 iLBC/8000/1
   128 GSM/8000/1
   128 PCMU/8000/1
   128 PCMA/8000/1
   128 G722/16000/1
   0 L16/44100/1
   0 L16/44100/2
   PCMA: 8000 Hz, 20 ms per packet, PLC on
   Call 1: PCMA/8000
   Call 0: PCMA/8000

Each end prints the codec of its audio stream, in :cpp:any:`pj::Call::onCallMediaState()`
(see :doc:`call-quality` for the other stream information).

Next, :doc:`presence` explains buddies, presence and instant messages.
