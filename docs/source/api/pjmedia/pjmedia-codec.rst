PJSIP Audio and Video Codecs (PJMEDIA-Codec)
============================================

.. _pjmedia-codec:

PJMEDIA-Codec is the library of PJMEDIA's codec implementations, audio and video. This
page lists the codecs, and for each, whether it is built by default and how to enable it.
It applies to every API layer: PJSUA-LIB and PJSUA2 use these codecs for calls. For the
codec framework, see :doc:`features`; for the API, see the codec groups in
:doc:`api-groups`.

.. contents:: Table of Contents
    :depth: 3


Registering codecs and their priority
-------------------------------------

A codec is built when its ``PJMEDIA_HAS_*`` macro is set, by default, by ``configure``
or CMake when they find its library, or in :ref:`config_site.h`. The application then
registers it with the endpoint's codec manager.
:cpp:any:`pjmedia_codec_register_audio_codecs()` registers every audio codec in the
build; PJSUA-LIB calls it. Video codecs are registered with their own functions, such as
:cpp:any:`pjmedia_codec_openh264_vid_init()`; PJSUA-LIB registers those in the build when
video is enabled.

Each codec has a priority, which decides its order in the SDP offer; priority 0
(:cpp:any:`PJMEDIA_CODEC_PRIO_DISABLED`) disables it. PJSUA-LIB raises the priority of
``speex/16000`` and ``speex/8000``, and disables all L16 codecs. To change a priority,
use :cpp:any:`pjsua_codec_set_priority()` or PJSUA2's ``Endpoint::codecSetPriority()``.


Supported codecs
----------------

The codecs below are in alphabetical order. A heading names the codec, or for a library
with several codecs, the library and its codecs. For the codecs grouped as audio and
video, see :doc:`/overview/features_codec`.


.. _amediacodec:

Android MediaCodec: AMR-NB, AMR-WB, H.264, VP8, VP9
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The codecs of Android's native MediaCodec API (AMediaCodec), often in hardware: AMR-NB
and AMR-WB audio, and H.264, VP8 and VP9 video (since 2.11, :pr:`2552`). They need Android API level
28 or later at run time; on older devices they are not registered.

- Macro: ``PJMEDIA_HAS_ANDROID_MEDIACODEC``. ``configure`` enables it for Android when it
  finds libmediandk (``--disable-android-mediacodec`` disables it); with CMake,
  ``PJMEDIA_WITH_ANDROID_MEDIACODEC_CODEC`` is on for Android when C++ is enabled.
- Each codec has its own macro, all default 1: ``PJMEDIA_HAS_AND_MEDIA_AMRNB``,
  ``PJMEDIA_HAS_AND_MEDIA_AMRWB``, ``PJMEDIA_HAS_AND_MEDIA_H264``,
  ``PJMEDIA_HAS_AND_MEDIA_VP8`` and ``PJMEDIA_HAS_AND_MEDIA_VP9``.
- ``PJMEDIA_AND_MEDIA_PRIO_SW_VID_ENC`` and ``PJMEDIA_AND_MEDIA_PRIO_SW_VID_DEC`` (both
  default 1) prefer the software video encoder and decoder when a device has both.
- ``PJMEDIA_AND_MEDIA_PREFER_PLATFORM_VID_DEC`` (default 1) decodes video with the decoder
  the platform prefers, usually a hardware one, in pjproject ``master`` after 2.18
  (:pr:`5568`). The decoder that ``PJMEDIA_AND_MEDIA_PRIO_SW_VID_DEC`` chooses is then only
  the fallback. Set it to 0 to let ``PJMEDIA_AND_MEDIA_PRIO_SW_VID_DEC`` choose, as in 2.18.
- H.264 supports the non-interleaved packetization mode only.
- Code documentation: :doc:`Audio MediaCodec
  </api/generated/pjmedia/group/group__PJMEDIA__CODEC__AUD__MEDIACODEC>` and
  :doc:`Android MediaCodec </api/generated/pjmedia/group/group__PJMEDIA__HAS__ANDROID__MEDIACODEC>`


.. _bcg729:

BCG729 (G.729)
~~~~~~~~~~~~~~

A G.729 codec, with Annex A and Annex B, on Belledonne Communications' `bcg729
<https://github.com/BelledonneCommunications/bcg729>`__ library (:issue:`2029`). See
:doc:`/overview/license_3rd_party` for its license.

- Macro: ``PJMEDIA_HAS_BCG729``, default 0. ``configure`` enables it with
  ``--with-bcg729=DIR`` (``--disable-bcg729`` disables it); with CMake,
  ``PJMEDIA_WITH_BCG729_CODEC`` is on when bcg729 is found.
- Code documentation: :doc:`BCG729 </api/generated/pjmedia/group/group__PJMED__BCG729>`


.. _ffmpeg:

FFmpeg: H.263-1998, H.264, VP8, VP9
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Video codecs of FFmpeg's libavcodec. Those that can be used in calls are H.263-1998
(H263-1998), H.264, VP8 and VP9 (since 2.12, :pr:`2863`); FFmpeg's H.261, H.263, MJPEG and MPEG-4
are also listed, but have no RTP packetization, so PJSUA-LIB does not use them. See
:ref:`guide_ffmpeg` for building FFmpeg and enabling it.

- Macro: ``PJMEDIA_HAS_FFMPEG_VID_CODEC``, enabled when FFmpeg's libavformat is found
  (``--with-ffmpeg=DIR``, ``--disable-ffmpeg``; with CMake, ``PJMEDIA_WITH_FFMPEG``).
- FFmpeg's H.264 is disabled when :ref:`openh264` is enabled, and its VP8 and VP9 when
  :ref:`libvpx` is (``PJMEDIA_HAS_FFMPEG_CODEC_H264``, ``PJMEDIA_HAS_FFMPEG_CODEC_VP8``,
  ``PJMEDIA_HAS_FFMPEG_CODEC_VP9``).
- Code documentation: :doc:`FFmpeg </api/generated/pjmedia/group/group__PJMEDIA__CODEC__VID__FFMPEG>`


.. _g711:

G.711
~~~~~

The ITU-T G.711 codec (PCMU and PCMA), built into PJMEDIA itself.

- Macro: ``PJMEDIA_HAS_G711_CODEC``, default 1 (``--disable-g711-codec``; CMake
  ``PJMEDIA_WITH_G711_CODEC``). It is disabled when the PCMU or PCMA passthrough codec is
  enabled.
- ``PJMEDIA_HAS_ALAW_ULAW_TABLE`` (default 1) uses lookup tables for the conversion; 0
  computes it, which is smaller and slower.
- Code documentation: :doc:`G.711 </api/generated/pjmedia/group/group__PJMED__G711>`


.. _g722:

G.722
~~~~~

The ITU-T G.722 wideband codec, included in PJSIP.

- Macro: ``PJMEDIA_HAS_G722_CODEC``, default 1 (``--disable-g722-codec``; CMake
  ``PJMEDIA_WITH_G722_CODEC``). It is disabled when the G.722 passthrough codec is
  enabled.
- Code documentation: :doc:`G.722 </api/generated/pjmedia/group/group__PJMED__G722>`


.. _g7221:

G.722.1 and G.722.1 Annex C (Siren7 and Siren14)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ITU-T G.722.1 codec and its Annex C, also known as Siren7 and Siren14, included in
PJSIP.

- Beware of the licensing requirement of this codec. We have acquired a license from
  Polycom to distribute the codec with PJSIP; however you (the user of PJSIP software)
  MUST acquire the license from Poly (previously Polycom) yourself to use the codec and/or
  distribute software linked with the codec.
- Because of this, it is disabled by default. To enable it, declare in
  :ref:`config_site.h`:

  .. code-block:: c

     #define PJMEDIA_HAS_G7221_CODEC  1

  With CMake, set ``PJMEDIA_WITH_G7221_CODEC`` instead.
- It cannot be enabled together with the Intel IPP G.722.1 codec.
- Code documentation: :doc:`G.722.1 </api/generated/pjmedia/group/group__PJMED__G7221__CODEC>`


.. _gsm:

GSM 06.10 (GSM FR)
~~~~~~~~~~~~~~~~~~

The GSM full rate codec, included in PJSIP.

- Macro: ``PJMEDIA_HAS_GSM_CODEC``, default 1 (``--disable-gsm-codec``; CMake
  ``PJMEDIA_WITH_GSM_CODEC``). ``--with-external-gsm`` uses the system's libgsm instead.
- Code documentation: :doc:`GSM 06.10 </api/generated/pjmedia/group/group__PJMED__GSM>`


.. _ilbc:

iLBC
~~~~

The iLBC codec, included in PJSIP.

- Macro: ``PJMEDIA_HAS_ILBC_CODEC``, default 1 (``--disable-ilbc-codec``; CMake
  ``PJMEDIA_WITH_ILBC_CODEC``).
- On macOS and iOS, Apple's iLBC implementation in AudioToolbox can be used instead. The
  iOS settings of ``config_site_sample.h`` enable it; otherwise declare in
  :ref:`config_site.h`:

  .. code-block:: c

     #define PJMEDIA_ILBC_CODEC_USE_COREAUDIO 1

- Code documentation: :doc:`iLBC </api/generated/pjmedia/group/group__PJMED__ILBC>`


.. _ipp:

Intel IPP codecs
~~~~~~~~~~~~~~~~

G.722.1, G.723.1, G.726, G.728, G.729, AMR and AMR-WB, on the Intel Integrated
Performance Primitives samples.

- Macro: ``PJMEDIA_HAS_INTEL_IPP``, default 0; each codec has its own
  ``PJMEDIA_HAS_INTEL_IPP_CODEC_*`` macro, default 1.
- Installation: :ref:`guide_ipp`
- Code documentation: :doc:`IPP Codecs </api/generated/pjmedia/group/group__PJMED__IPP__CODEC>`


.. _l16:

L16 (linear PCM)
~~~~~~~~~~~~~~~~

Uncompressed 16-bit linear PCM, mono and stereo, included in PJMEDIA.

- Macro: ``PJMEDIA_HAS_L16_CODEC``, default 1 (``--disable-l16-codec``; CMake
  ``PJMEDIA_WITH_L16_CODEC``). It registers L16 at 44.1 kHz, mono and stereo, on their
  static payload types.
- The 8, 16 and 48 kHz variants, on dynamic payload types, are disabled by default. To
  enable them, set the ones you want to 1 in :ref:`config_site.h`:

  .. code-block:: c

     #define PJMEDIA_CODEC_L16_HAS_8KHZ_MONO     1
     #define PJMEDIA_CODEC_L16_HAS_8KHZ_STEREO   1
     #define PJMEDIA_CODEC_L16_HAS_16KHZ_MONO    1
     #define PJMEDIA_CODEC_L16_HAS_16KHZ_STEREO  1
     #define PJMEDIA_CODEC_L16_HAS_48KHZ_MONO    1
     #define PJMEDIA_CODEC_L16_HAS_48KHZ_STEREO  1

- PJSUA-LIB disables all L16 codecs: raise the priority of the ones to use (see
  `Registering codecs and their priority`_).
- Code documentation: :doc:`L16 </api/generated/pjmedia/group/group__PJMED__L16>`


.. _lyra:

Lyra (experimental)
~~~~~~~~~~~~~~~~~~~

Google's open-source neural speech codec, for low bit rates (3200, 6000 and 9200 bps)
(since 2.15, :pr:`3949`).

- **Experimental.** Lyra is not standardized: there is no RFC, no IANA-registered media
  type, and no specified SDP or RTP payload format. The ``fmtp:bitrate=N`` parameter
  PJSIP advertises is its own convention; expect interoperability only with peers running
  the same PJSIP Lyra integration.
- External dependency: build the Lyra library from https://github.com/google/lyra first.
- Macro: ``PJMEDIA_HAS_LYRA_CODEC``, default 0. ``configure`` enables it with
  ``--with-lyra=DIR``; with CMake, ``PJMEDIA_WITH_LYRA_CODEC`` is on when C++ is enabled
  and Lyra is found. A build without either must define the macro and link the Lyra
  libraries itself.
- Clock rate: 16 kHz only by default; the ``PJMEDIA_CODEC_LYRA_HAS_8KHZ``, ``_32KHZ`` and
  ``_48KHZ`` macros add the others. The default bit rate is 3200
  (``PJMEDIA_CODEC_LYRA_DEFAULT_BIT_RATE``).
- It needs four model files (``lyra_config.binarypb``, ``lyragan.tflite``,
  ``quantizer.tflite``, ``soundstream_encoder.tflite``) in the configured model path
  (``PJMEDIA_CODEC_LYRA_DEFAULT_MODEL_PATH``).
- License: Apache 2.0. See :doc:`/overview/license_3rd_party`.
- Code documentation: :doc:`Lyra </api/generated/pjmedia/group/group__PJMED__LYRA>`


.. _opencore_amr:

OpenCORE AMR-NB and AMR-WB
~~~~~~~~~~~~~~~~~~~~~~~~~~

AMR-NB and AMR-WB on the OpenCORE AMR libraries (AMR-WB also needs VisualOn's
vo-amrwbenc for encoding).

- Macros: ``PJMEDIA_HAS_OPENCORE_AMRNB_CODEC`` and ``PJMEDIA_HAS_OPENCORE_AMRWB_CODEC``,
  default 0. ``configure`` enables them when it finds the libraries
  (``--with-opencore-amr=DIR``, ``--with-opencore-amrwbenc=DIR``,
  ``--disable-opencore-amr``); with CMake, ``PJMEDIA_WITH_OPENCORE_AMRNB_CODEC`` and
  ``PJMEDIA_WITH_OPENCORE_AMRWB_CODEC``.
- Installation: :doc:`/guides/third-party/opencore-amr`
- Code documentation: :doc:`OpenCORE AMR </api/generated/pjmedia/group/group__PJMED__OC__AMR>`


.. _openh264:

OpenH264
~~~~~~~~

The H.264 video codec on Cisco's `OpenH264 <https://www.openh264.org/>`__ library.
Alternatively, FFmpeg with libx264 provides H.264.

- Supports Windows, POSIX (macOS, Linux), iOS and Android.
- You may install it from the binary packages of your platform, if available. On Debian
  and Ubuntu:

  .. code-block:: shell

     $ sudo apt-get install libopenh264-dev

  See https://www.openh264.org/ for other platforms.
- Macro: ``PJMEDIA_HAS_OPENH264_CODEC``. ``configure`` detects OpenH264 and enables it,
  or use ``--with-openh264=DIR`` (needed when cross-compiling); ``--disable-openh264``
  disables it. With CMake, ``PJMEDIA_WITH_OPEN_H264_CODEC`` is on with video and C++,
  when OpenH264 is found.
- When it is enabled, FFmpeg's H.264 is disabled.
- More detailed instructions: see :issue:`1947`.
- Code documentation: :doc:`OpenH264 </api/generated/pjmedia/group/group__PJMEDIA__CODEC__OPENH264>`


.. _opus:

Opus
~~~~

`Opus <https://opus-codec.org/>`__ is an open, royalty-free and versatile audio codec
(:issue:`1904`).

- Supports Windows, POSIX (macOS, Linux), iOS and Android.
- You may install it from the binary packages of your platform, if available. On Debian
  and Ubuntu:

  .. code-block:: shell

     $ sudo apt-get install libopus-dev

- Macro: ``PJMEDIA_HAS_OPUS_CODEC``, default 0. ``configure`` enables it when it finds
  libopus (``--with-opus=DIR``, ``--disable-opus``); with CMake,
  ``PJMEDIA_WITH_OPUS_CODEC`` is on when libopus is found.
- Defaults: 48 kHz sample rate (``PJMEDIA_CODEC_OPUS_DEFAULT_SAMPLE_RATE``), complexity 5,
  variable bit rate. For changing them, see :doc:`Opus
  </api/generated/pjmedia/group/group__PJMED__OPUS>`.


.. _passthrough:

Passthrough codecs
~~~~~~~~~~~~~~~~~~

Passthrough codecs are not actual codecs: they only pack and parse encoded audio into
and from RTP payloads. They serve ports that work with encoded audio, such as encoded
audio files and sound devices with codec support (see :doc:`pjmedia-audiodev`), so that
the frames pass through PJMEDIA without being encoded and decoded.

- Formats: AMR, G.722 (since 2.16, :pr:`4390`), G.729, iLBC, PCMU and PCMA.
- Macro: ``PJMEDIA_HAS_PASSTHROUGH_CODECS``, default 0, in :ref:`config_site.h` (there is
  no ``configure`` or CMake option). Each format has its own
  ``PJMEDIA_HAS_PASSTHROUGH_CODEC_*`` macro, default 1.
- The PCMU and PCMA passthrough codecs replace :ref:`g711`, and the G.722 one replaces
  :ref:`g722`.
- Code documentation: :doc:`Passthrough </api/generated/pjmedia/group/group__PJMED__PASSTHROUGH__CODEC>`


.. _silk:

SILK
~~~~

The SILK codec (:issue:`1586`).

- Supports Windows, POSIX (macOS, Linux), iOS and Android.
- Macro: ``PJMEDIA_HAS_SILK_CODEC``, default 0. ``configure`` enables it when it finds
  the SILK SDK (``--with-silk=DIR``, ``--disable-silk``); with CMake,
  ``PJMEDIA_WITH_SILK_CODEC``.
- Code documentation: :doc:`SILK </api/generated/pjmedia/group/group__PJMED__SILK>`


.. _speex:

Speex
~~~~~

The Speex codec, in narrowband, wideband and ultra-wideband, included in PJSIP.

- Macro: ``PJMEDIA_HAS_SPEEX_CODEC``, default 1 (``--disable-speex-codec``; CMake
  ``PJMEDIA_WITH_SPEEX_CODEC``). ``--with-external-speex`` uses the system's libspeex
  instead.
- Code documentation: :doc:`Speex </api/generated/pjmedia/group/group__PJMED__SPEEX>`


.. _vid_toolbox_codec:

VideoToolbox H.264 (macOS and iOS)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The H.264 video codec of Apple's VideoToolbox framework, in hardware, for macOS and iOS
(:issue:`2022`).

- Macro: ``PJMEDIA_HAS_VID_TOOLBOX_CODEC``. ``configure`` links the framework but does
  not set the macro: declare it in :ref:`config_site.h`. With CMake,
  ``PJMEDIA_WITH_VID_TOOLBOX_CODEC`` is on for Apple targets with video.
- See also :ref:`videotoolbox` for iOS.
- Code documentation: :doc:`Video Toolbox </api/generated/pjmedia/group/group__PJMEDIA__CODEC__VID__TOOLBOX>`


.. _libvpx:

VP8 and VP9 (libvpx)
~~~~~~~~~~~~~~~~~~~~

The VP8 and VP9 video codecs on the WebM project's libvpx (:issue:`2253`).

- On Debian and Ubuntu, libvpx is in the ``libvpx-dev`` package:

  .. code-block:: shell

    $ sudo apt-get install libvpx-dev

  See the `WebM website <https://www.webmproject.org/code/>`__ for other platforms.
- Macro: ``PJMEDIA_HAS_VPX_CODEC``. ``configure`` enables it when it finds libvpx
  (``--with-vpx=DIR``, ``--disable-vpx``); with CMake, ``PJMEDIA_WITH_VPX_CODEC`` is on
  with video when libvpx is found.
- VP8 is enabled by default, VP9 is not: set ``PJMEDIA_HAS_VPX_CODEC_VP9`` to 1 to
  enable it (``PJMEDIA_HAS_VPX_CODEC_VP8``, default 1).
- When it is enabled, FFmpeg's VP8 and VP9 are disabled.
- Code documentation: :doc:`VP8 and VP9 </api/generated/pjmedia/group/group__PJMEDIA__CODEC__VPX>`
