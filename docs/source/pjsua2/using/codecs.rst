Codecs in PJSUA2
================

The codecs of a PJSUA2 application encode and decode the audio and video of its calls.
This page explains how to list them, set their priorities, which decide the codec of a
call, and change their parameters, in C++; the other languages use the same classes (see
:ref:`each language's page <by_language>`). It applies to the current PJSIP release; a
feature added recently says which release added it.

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

.. code-block:: c++

   /* The audio codecs, highest priority first */
   for (const CodecInfo &info : Endpoint::instance().codecEnum2()) {
       std::cout << (int)info.priority << " " << info.codecId << std::endl;
   }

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

For example, to print the packet length of PCMA and whether it conceals packet loss:

.. code-block:: c++

   CodecParam param = Endpoint::instance().codecGetParam("PCMA/8000");
   std::cout << "PCMA: " << param.info.clockRate << " Hz, "
             << param.info.frameLen * param.setting.frmPerPkt
             << " ms per packet, PLC "
             << (param.setting.plc ? "on" : "off") << std::endl;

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

Next, :doc:`presence` explains buddies, presence and instant messages.
