Codecs in PJSUA-LIB
===================

The codecs of a PJSUA-LIB application encode and decode the audio and video of its
calls. This page explains how to list them, set their priorities, which decide the codec
of a call, and change their parameters, in C. It is part of the :doc:`PJSUA-LIB Guide
</pjsua-lib/intro>`, and applies to the current PJSIP release; a feature added recently
says which release added it.

.. contents:: Table of Contents
    :depth: 2


Listing the codecs
------------------

:cpp:any:`pjsua_enum_codecs()` lists the audio codecs, and
:cpp:any:`pjsua_vid_enum_codecs()` the video codecs, each a
:cpp:any:`pjsua_codec_info`, highest priority first:

- ``codec_id``: the codec's name, clock rate and, for audio, channel count, such as
  ``speex/16000/1``, ``PCMU/8000/1`` or ``opus/48000/2``; for video, the name and the
  RTP payload type, such as ``H264/97``;
- ``priority``: 0 to 255, where 0 means disabled;
- ``desc``: a description, which may be empty.

.. code-block:: c

   /* The audio codecs, highest priority first */
   pjsua_codec_info codecs[32];
   unsigned i, count = PJ_ARRAY_SIZE(codecs);

   if (pjsua_enum_codecs(codecs, &count) == PJ_SUCCESS) {
       for (i = 0; i < count; ++i) {
           printf("%d %.*s\n", codecs[i].priority,
                  (int)codecs[i].codec_id.slen, codecs[i].codec_id.ptr);
       }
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

:cpp:any:`pjsua_codec_set_priority()` and :cpp:any:`pjsua_vid_codec_set_priority()` set
a priority. The codec ID may be shortened: it applies to every codec whose ID starts
with it, so ``"speex"`` sets all the Speex codecs, and ``"PCMA/8000"`` the PCMA codec:

.. code-block:: c

   pj_str_t pcma = pj_str("PCMA/8000");
   pj_str_t speex = pj_str("speex");

   pjsua_codec_set_priority(&pcma, 255);     /* first */
   pjsua_codec_set_priority(&speex, 0);      /* never */

Codecs start at priority 128 (``PJMEDIA_CODEC_PRIO_NORMAL``). PJSUA-LIB then raises
``speex/16000`` to 130 and ``speex/8000`` to 129, and disables the L16 codecs.

The priorities apply to every account and call. For one call, the application can
remove codecs from the call's SDP in :cpp:any:`pjsua_callback::on_call_sdp_created`.


Codec parameters
----------------

:cpp:any:`pjsua_codec_get_param()` returns the parameters of an audio codec, a
:cpp:any:`pjmedia_codec_param`, and :cpp:any:`pjsua_codec_set_param()` sets them for the
following calls; NULL restores the library's defaults. Unlike the priority, the codec ID
must name one codec.

- ``info``, what the codec does: ``clock_rate``, ``channel_cnt``, ``avg_bps`` and
  ``max_bps``, ``frm_ptime`` (the frame length in milliseconds) and ``pt`` (the payload
  type);
- ``setting``, what can be changed: ``frm_per_pkt`` (frames per packet), ``vad``
  (silence detection), ``cng`` (comfort noise), ``plc`` (packet loss concealment), and
  the codec's SDP ``fmtp`` parameters, ``enc_fmtp`` and ``dec_fmtp``.

For example, to send two 20 ms frames of PCMA in each packet:

.. code-block:: c

   pj_str_t pcma = pj_str("PCMA/8000");
   pjmedia_codec_param param;

   status = pjsua_codec_get_param(&pcma, &param);
   if (status == PJ_SUCCESS) {
       param.setting.frm_per_pkt = 2;
       status = pjsua_codec_set_param(&pcma, &param);
   }

:cpp:any:`pjsua_media_config` also has codec settings for every codec: ``ptime``, the
packet length, and ``no_vad``, which disables silence detection; both default to each
codec's own value. ``quality``, 0 to 10, 8 by default, sets the quality of resampling (a
large filter from 5, a small one at 3 and 4, linear at 1 and 2) and the quality and
complexity of Speex.

**Opus.** :cpp:any:`pjmedia_codec_opus_get_config()` gives its sample rate, channels,
frame length, bit rate, expected packet loss, complexity and constant bit rate, in a
:cpp:any:`pjmedia_codec_opus_config`, and :cpp:any:`pjmedia_codec_opus_set_default_param()`
sets them, with the Opus codec parameters, when PJSIP is built with Opus
(:c:macro:`PJMEDIA_HAS_OPUS_CODEC`). Since 2.13 (:pr:`3189`),
:cpp:any:`pjsua_call_aud_stream_modify_codec_param()` changes the Opus bit rate and
bandwidth of a call while it runs.

**Video.** :cpp:any:`pjsua_vid_codec_get_param()` and
:cpp:any:`pjsua_vid_codec_set_param()` give and set a video codec's parameters, a
:cpp:any:`pjmedia_vid_codec_param`, such as the size, frame rate and bit rate of the
encoded video in ``enc_fmt``; NULL restores the defaults. Since 2.14 (:pr:`3556`),
:cpp:any:`pjsua_call_vid_stream_modify_codec_param()` changes the bit rate of a call's
video while it runs, with OpenH264 and Video Toolbox. See
:doc:`/guides/video/video-codec-parameters`.

Next, :doc:`/pjsua-lib/presence-messaging` explains buddies, presence and instant
messages.
