PJMEDIA API Groups
==================

This page lists the API of PJMEDIA, PJSIP's media stack, by topic, for its four libraries:
PJMEDIA, PJMEDIA-Codec, PJMEDIA-Audiodev and PJMEDIA-Videodev. Each link leads to the
reference of one group of functions, types and macros, generated from the PJMEDIA
headers. For how PJMEDIA is organized and what it implements, see :doc:`features`.

.. contents:: Table of Contents
    :depth: 2


Base types, configuration and errors
------------------------------------

- :doc:`Base Types and Configurations </api/generated/pjmedia/group/group__PJMEDIA__BASE>`

  - :doc:`Compile-time Configuration </api/generated/pjmedia/group/group__PJMEDIA__CONFIG>`
  - :doc:`Error Codes </api/generated/pjmedia/group/group__PJMEDIA__ERRNO>`
  - :doc:`Basic Types </api/generated/pjmedia/group/group__PJMEDIA__TYPES>`, with the
    :doc:`media format </api/generated/pjmedia/group/group__PJMEDIA__FORMAT>` and the
    :doc:`media frame </api/generated/pjmedia/group/group__PJMEDIA__FRAME>`
  - :doc:`Object Signatures </api/generated/pjmedia/group/group__PJMEDIA__SIG>`

- :doc:`Event Framework </api/generated/pjmedia/group/group__PJMEDIA__EVENT>`: events
  from media objects, such as a keyframe found or a video format changed


The media endpoint
------------------

- :doc:`The Endpoint </api/generated/pjmedia/group/group__PJMED__ENDPT>`: the
  application's one media endpoint, with the codec manager and the I/O queue


Media ports
-----------

- :doc:`Media Ports Framework </api/generated/pjmedia/group/group__PJMEDIA__PORT>`: the
  port interface
- :doc:`Clock/Timing </api/generated/pjmedia/group/group__PJMEDIA__PORT__CLOCK>`

  - :doc:`Sound Device Port </api/generated/pjmedia/group/group__PJMED__SND__PORT>`
  - :doc:`Master Port </api/generated/pjmedia/group/group__PJMEDIA__MASTER__PORT>`
  - :doc:`Clock Generator </api/generated/pjmedia/group/group__PJMEDIA__CLOCK>`
  - :doc:`Video Media Port </api/generated/pjmedia/group/group__PJMEDIA__VIDEO__PORT>`
  - :doc:`Portable Sound Hardware Abstraction
    </api/generated/pjmedia/group/group__PJMED__SND>`: the original sound device API,
    deprecated by the audio device API

- Conference bridges:

  - :doc:`Conference Bridge </api/generated/pjmedia/group/group__PJMEDIA__CONF>`
  - :doc:`Video Conference Bridge </api/generated/pjmedia/group/group__PJMEDIA__VID__CONF>`

- Files and memory:

  - :doc:`WAV File Player </api/generated/pjmedia/group/group__PJMEDIA__FILE__PLAY>`
  - :doc:`WAV File Writer (Recorder) </api/generated/pjmedia/group/group__PJMEDIA__FILE__REC>`
  - :doc:`WAV File Play List </api/generated/pjmedia/group/group__PJMEDIA__WAV__PLAYLIST>`
  - :doc:`AVI File Player </api/generated/pjmedia/group/group__PJMEDIA__AVI__FILE__PLAY>`
  - :doc:`AVI File Writer </api/generated/pjmedia/group/group__PJMEDIA__AVI__FILE__WRITE>`
  - :doc:`Memory/Buffer-based Playback Port </api/generated/pjmedia/group/group__PJMEDIA__MEM__PLAYER>`
  - :doc:`Memory/Buffer-based Capture Port </api/generated/pjmedia/group/group__PJMEDIA__MEM__CAPTURE>`

- Other ports:

  - :doc:`Bidirectional Port </api/generated/pjmedia/group/group__PJMEDIA__BIDIRECTIONAL__PORT>`
  - :doc:`Echo Cancellation Port </api/generated/pjmedia/group/group__PJMEDIA__ECHO__PORT>`
  - :doc:`Media Channel Splitter/Combiner </api/generated/pjmedia/group/group__PJMEDIA__SPLITCOMB>`
  - :doc:`Multi-frequency Tone Generator </api/generated/pjmedia/group/group__PJMEDIA__MF__DTMF__TONE__GENERATOR>`
  - :doc:`Tone Detector </api/generated/pjmedia/group/group__PJMEDIA__TONE__DETECT>`
  - :doc:`Null Port </api/generated/pjmedia/group/group__PJMEDIA__NULL__PORT>`
  - :doc:`Resample Port </api/generated/pjmedia/group/group__PJMEDIA__RESAMPLE__PORT>`
  - :doc:`Video Source Duplicator </api/generated/pjmedia/group/group__PJMEDIA__VID__TEE>`
  - :doc:`AI Media Port </api/generated/pjmedia/group/group__PJMEDIA__AI__PORT>`
    (experimental, since 2.17, :pr:`4866`)


Streams, RTP and SDP
--------------------

- :doc:`Streams </api/generated/pjmedia/group/group__PJMED__STRM>`: audio streams

  - :doc:`Common Stream Definitions </api/generated/pjmedia/group/group__PJMED__STRM__COMMON>`:
    the stream information shared by audio, video and text streams

- :doc:`Video Streams </api/generated/pjmedia/group/group__PJMED__VID__STRM>`
- :doc:`Text Streams </api/generated/pjmedia/group/group__PJMED__TXT__STRM>` (:rfc:`4103`)
- :doc:`Media Sessions </api/generated/pjmedia/group/group__PJMEDIA__SESSION>`

  - :doc:`RTP Session and Encapsulation </api/generated/pjmedia/group/group__PJMED__RTP>`
    (:rfc:`3550`)
  - :doc:`RTCP Session and Encapsulation </api/generated/pjmedia/group/group__PJMED__RTCP>`
    (:rfc:`3550`)
  - :doc:`RTCP Feedback </api/generated/pjmedia/group/group__PJMED__RTCP__FB>` (:rfc:`4585`)
  - :doc:`RTCP Extended Report (XR) </api/generated/pjmedia/group/group__PJMED__RTCP__XR>`
    (:rfc:`3611`)
  - :doc:`SDP Parsing and Data Structure </api/generated/pjmedia/group/group__PJMEDIA__SDP>`
  - :doc:`SDP Negotiation State Machine </api/generated/pjmedia/group/group__PJMEDIA__SDP__NEG>`
    (offer/answer, :rfc:`3264`)
  - :doc:`Inter-media Synchronization </api/generated/pjmedia/group/group__PJMEDIA__AV__SYNC>`


Media transports
----------------

- :doc:`Media Transport </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT>`: the
  transport interface

  - :doc:`UDP Media Transport </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__UDP>`
  - :doc:`ICE Media Transport </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__ICE>`
  - :doc:`Secure RTP (SRTP) Media Transport </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__SRTP>`
  - :doc:`Loopback Media Transport </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__LOOP>`
  - :doc:`Sample Transport Adapter </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__ADAPTER__SAMPLE>`


Audio processing
----------------

- :doc:`Audio Manipulation Algorithms </api/generated/pjmedia/group/group__PJMEDIA__FRAME__OP>`

  - :doc:`Adaptive Jitter Buffer </api/generated/pjmedia/group/group__PJMED__JBUF>`
  - :doc:`Packet Loss Concealment (PLC) </api/generated/pjmedia/group/group__PJMED__PLC>`
  - :doc:`Waveform Similarity Based Overlap-Add (WSOLA) </api/generated/pjmedia/group/group__PJMED__WSOLA>`
  - :doc:`Resampling Algorithm </api/generated/pjmedia/group/group__PJMEDIA__RESAMPLE>`
  - :doc:`Mono and Multichannel Audio Frame Converter </api/generated/pjmedia/group/group__PJMEDIA__STEREO>`
  - :doc:`Adaptive Silence Detection </api/generated/pjmedia/group/group__PJMEDIA__SILENCEDET>`
  - :doc:`Adaptive Delay Buffer </api/generated/pjmedia/group/group__PJMED__DELAYBUF>`
  - :doc:`Circular Buffer </api/generated/pjmedia/group/group__PJMED__CIRCBUF>`
  - :doc:`A-law and U-law Conversion </api/generated/pjmedia/group/group__PJMEDIA__ALAW__ULAW>`
  - :doc:`Format Converter </api/generated/pjmedia/group/group__PJMEDIA__CONVERTER>`: video
    format and size conversion

- :doc:`Acoustic Echo Cancellation API </api/generated/pjmedia/group/group__PJMEDIA__Echo__Cancel>`
- :doc:`File Formats </api/generated/pjmedia/group/group__PJMEDIA__FILE__FORMAT>`:
  :doc:`WAVE </api/generated/pjmedia/group/group__PJMEDIA__WAVE>` and :doc:`AVI
  </api/generated/pjmedia/group/group__PJMEDIA__AVI>` headers


Codecs (PJMEDIA-Codec)
----------------------

See :doc:`pjmedia-codec` for what each codec supports and how to enable it.

- :doc:`Codec Framework </api/generated/pjmedia/group/group__PJMEDIA__CODEC>`: the audio
  codec manager and codec interface

  - :doc:`PJMEDIA-Codec Compile-time Settings </api/generated/pjmedia/group/group__pjmedia__codec__config>`
  - :doc:`PJMEDIA-Codec Types and Constants </api/generated/pjmedia/group/group__pjmedia__codec__types>`

- :doc:`Supported Audio Codecs </api/generated/pjmedia/group/group__PJMEDIA__CODEC__CODECS>`

  - :doc:`Codec Registration Helper </api/generated/pjmedia/group/group__PJMEDIA__CODEC__REGISTER__ALL>`:
    registers all the audio codecs in the build
  - :doc:`G.711 </api/generated/pjmedia/group/group__PJMED__G711>`
  - :doc:`G.722 </api/generated/pjmedia/group/group__PJMED__G722>`
  - :doc:`G.722.1 (Siren7/Siren14) </api/generated/pjmedia/group/group__PJMED__G7221__CODEC>`
  - :doc:`GSM 06.10 </api/generated/pjmedia/group/group__PJMED__GSM>`
  - :doc:`iLBC </api/generated/pjmedia/group/group__PJMED__ILBC>`
  - :doc:`L16 Codec Family </api/generated/pjmedia/group/group__PJMED__L16>`
  - :doc:`Speex Codec Family </api/generated/pjmedia/group/group__PJMED__SPEEX>`
  - :doc:`Opus Codec Family </api/generated/pjmedia/group/group__PJMED__OPUS>`
  - :doc:`SILK Codec Family </api/generated/pjmedia/group/group__PJMED__SILK>`
  - :doc:`BCG729 (G.729) </api/generated/pjmedia/group/group__PJMED__BCG729>`
  - :doc:`OpenCORE AMR </api/generated/pjmedia/group/group__PJMED__OC__AMR>`
  - :doc:`AMR Codec Helper </api/generated/pjmedia/group/group__PJMED__AMR__CODEC__HELPER>`
  - :doc:`Android MediaCodec Audio </api/generated/pjmedia/group/group__PJMEDIA__CODEC__AUD__MEDIACODEC>`
  - :doc:`IPP Codecs </api/generated/pjmedia/group/group__PJMED__IPP__CODEC>`
  - :doc:`Lyra (experimental) </api/generated/pjmedia/group/group__PJMED__LYRA>`
  - :doc:`Passthrough Codecs </api/generated/pjmedia/group/group__PJMED__PASSTHROUGH__CODEC>`

- :doc:`Video Codecs </api/generated/pjmedia/group/group__PJMEDIA__VID__CODEC>`: the
  video codec manager and codec interface

  - :doc:`Video Codec Utilities </api/generated/pjmedia/group/group__PJMEDIA__VID__CODEC__UTIL>`
  - :doc:`H.263 Packetizer </api/generated/pjmedia/group/group__PJMEDIA__H263__PACKETIZER>`
  - :doc:`H.264 Packetizer </api/generated/pjmedia/group/group__PJMEDIA__H264__PACKETIZER>`
  - :doc:`VP8 and VP9 Packetizer </api/generated/pjmedia/group/group__PJMEDIA__VPX__PACKETIZER>`

- :doc:`Supported Video Codecs </api/generated/pjmedia/group/group__PJMEDIA__CODEC__VID__CODECS>`

  - :doc:`OpenH264 </api/generated/pjmedia/group/group__PJMEDIA__CODEC__OPENH264>`
  - :doc:`VP8 and VP9 (libvpx) </api/generated/pjmedia/group/group__PJMEDIA__CODEC__VPX>`
  - :doc:`FFmpeg </api/generated/pjmedia/group/group__PJMEDIA__CODEC__VID__FFMPEG>`
  - :doc:`Android MediaCodec Video </api/generated/pjmedia/group/group__PJMEDIA__HAS__ANDROID__MEDIACODEC>`
  - :doc:`VideoToolbox </api/generated/pjmedia/group/group__PJMEDIA__CODEC__VID__TOOLBOX>`


Audio devices (PJMEDIA-Audiodev)
--------------------------------

See :doc:`pjmedia-audiodev` for the backends and how to enable them.

- :doc:`Audio Device API </api/generated/pjmedia/group/group__audio__device__api>`: an
  overview, with examples

  - :doc:`Audio Device API Reference </api/generated/pjmedia/group/group__PJMEDIA__AUDIODEV__API>`
  - :doc:`Audio Subsystem API Reference </api/generated/pjmedia/group/group__PJMEDIA__AUDIODEV__SUBSYSTEM__API>`:
    initializing the subsystem and registering backends
  - :doc:`Audio Device Implementors API </api/generated/pjmedia/group/group__s8__audio__device__implementors__api>`
  - :doc:`Compile-time Configurations </api/generated/pjmedia/group/group__s1__audio__device__config>`
  - :doc:`Error Codes </api/generated/pjmedia/group/group__error__codes>`
  - :doc:`Audio Tests Utility </api/generated/pjmedia/group/group__s30__audio__test__utility>`
  - :doc:`ALSA Audio Device </api/generated/pjmedia/group/group__PJMED__AUDDEV__ALSA>`
  - :doc:`WASAPI Audio Device </api/generated/pjmedia/group/group__PJMED__AUDDEV__WASAPI>`


Video devices (PJMEDIA-Videodev)
--------------------------------

See :doc:`pjmedia-videodev` for the backends and how to enable them.

- :doc:`Video Device API </api/generated/pjmedia/group/group__video__device__api>`: an
  overview

  - :doc:`Video Device API Reference </api/generated/pjmedia/group/group__video__device__reference>`
  - :doc:`Video Subsystem API Reference </api/generated/pjmedia/group/group__PJMEDIA__VIDEODEV__SUBSYSTEM__API>`:
    initializing the subsystem and registering backends
  - :doc:`Video Device Implementors API </api/generated/pjmedia/group/group__s8__video__device__implementors__api>`
  - :doc:`Compile-time Configurations </api/generated/pjmedia/group/group__s1__video__device__config>`
  - :doc:`Error Codes </api/generated/pjmedia/group/group__video__device__error__codes>`
  - :doc:`AVI Player Virtual Device </api/generated/pjmedia/group/group__avi__dev>`
