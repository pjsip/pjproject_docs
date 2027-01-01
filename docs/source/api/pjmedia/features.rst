PJMEDIA Key Concepts and Features
=================================

PJMEDIA is PJSIP's media stack: RTP and RTCP, SDP, codecs, audio and video devices, media
processing, and the media transports. It is built on :doc:`PJLIB </api/pjlib/index>`,
:doc:`PJLIB-UTIL </api/pjlib-util/index>` and :doc:`PJNATH </api/pjnath/index>`, and can
be used on its own, without SIP. This page explains the ideas behind it. For everything
PJMEDIA provides, see :doc:`api-groups`; for how to use it in an application, see
:doc:`using`.

.. contents:: Table of Contents
    :depth: 2


Four libraries
--------------

PJMEDIA is built as four libraries, with the headers of each in its own directory under
:sourcedir:`pjmedia/include`:

- **PJMEDIA** (``<pjmedia.h>``): the media framework and its components, the media
  endpoint, streams, transports, SDP, and the audio and video device APIs.
- **PJMEDIA-Codec** (``<pjmedia-codec.h>``): the codec implementations. Only the codecs
  that the application registers are linked in. See :doc:`pjmedia-codec`.
- **PJMEDIA-Audiodev** (``<pjmedia_audiodev.h>``): the audio device backends of each
  platform. See :doc:`pjmedia-audiodev`.
- **PJMEDIA-Videodev** (``<pjmedia_videodev.h>``): the video capture and rendering device
  backends. See :doc:`pjmedia-videodev`.


The media endpoint
------------------

An application creates one :doc:`media endpoint
</api/generated/pjmedia/group/group__PJMED__ENDPT>` (:cpp:any:`pjmedia_endpt`). It owns
the audio codec manager, where codecs are registered and found, the pool factory for media
objects, and the I/O queue and its worker threads that poll the sockets of the media
transports. Video codecs have their own manager, :cpp:any:`pjmedia_vid_codec_mgr`.


Media ports and the clock
-------------------------

Media components are :doc:`media ports </api/generated/pjmedia/group/group__PJMEDIA__PORT>`
(:cpp:any:`pjmedia_port`): a WAV file player or writer, a tone generator, a stream, the
conference bridge, a resampler, the echo canceller. Every port has the same interface: an
audio or video format, and ``get_frame()`` to take a frame from it and ``put_frame()`` to
give a frame to it.

Ports are passive. They do nothing until something calls them, so a chain of ports needs
a :doc:`clock </api/generated/pjmedia/group/group__PJMEDIA__PORT__CLOCK>` to move the
frames:

- the :doc:`sound device port </api/generated/pjmedia/group/group__PJMED__SND__PORT>`,
  timed by the sound hardware: it takes frames from a port for playback and gives it the
  frames it captures;
- the :doc:`master port </api/generated/pjmedia/group/group__PJMEDIA__MASTER__PORT>`,
  timed by a :doc:`clock generator </api/generated/pjmedia/group/group__PJMEDIA__CLOCK>`,
  to move frames between two ports without a sound device;
- the application itself, calling :cpp:any:`pjmedia_port_get_frame()` and
  :cpp:any:`pjmedia_port_put_frame()`, as the example in :doc:`using` does.

Ports that are connected must have the same clock rate, channel count and frame size, or
be connected through ports that convert them, such as the :doc:`resample port
</api/generated/pjmedia/group/group__PJMEDIA__RESAMPLE__PORT>` and the :doc:`stereo port
</api/generated/pjmedia/group/group__PJMEDIA__STEREO>`. See also
:doc:`/guides/audio/audio-media-flow`.


The conference bridge
---------------------

The :doc:`conference bridge </api/generated/pjmedia/group/group__PJMEDIA__CONF>` is a port
that routes and mixes audio among many ports, each on a slot of the bridge: any slot can
transmit to any number of others, and each slot hears the mix of what is sent to it. It
converts the clock rate and the frame size of the ports connected to it, but not their
channel count. Slot 0 is usually the sound device, which also gives the bridge its clock;
without a sound device, a master port does. See :doc:`/guides/audio/conference-bridge`.

For video, the :doc:`video conference bridge
</api/generated/pjmedia/group/group__PJMEDIA__VID__CONF>` routes video between capture
devices, renderers and video streams in the same way. See
:doc:`/guides/video/video-conference`.


Streams and SDP
---------------

A :doc:`stream </api/generated/pjmedia/group/group__PJMED__STRM>` is the media of one
``m=`` line of SDP: it encodes and packetizes the frames put into it and sends them over
RTP, receives RTP into a :doc:`jitter buffer
</api/generated/pjmedia/group/group__PJMED__JBUF>`, decodes the frames taken from it, and
runs RTCP. A stream is a port, so it connects to the conference bridge or to any other
port. There are audio streams, :doc:`video streams
</api/generated/pjmedia/group/group__PJMED__VID__STRM>`, and :doc:`text streams
</api/generated/pjmedia/group/group__PJMED__TXT__STRM>` for real-time text (:rfc:`4103`,
since 2.16, :pr:`4344`).

A stream is created from a stream info, which :cpp:any:`pjmedia_stream_info_from_sdp()`
builds from the local and remote SDP. The :doc:`SDP negotiator
</api/generated/pjmedia/group/group__PJMEDIA__SDP__NEG>` runs the offer/answer model of
:rfc:`3264` to produce these SDPs; PJSIP's invite session uses it for every call. The
:doc:`media synchronizer </api/generated/pjmedia/group/group__PJMEDIA__AV__SYNC>` keeps
the audio and video streams of a call in sync (since 2.16, :pr:`4325`, see
:doc:`/guides/video/audio-video-sync`).


Media transports
----------------

A stream sends and receives its RTP and RTCP through a :doc:`media transport
</api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT>`, which also takes part in the
SDP offer and answer. The transports are:

- :doc:`UDP </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__UDP>`;
- :doc:`ICE </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__ICE>`, over
  PJNATH's ICE stream transport, with STUN and TURN;
- :doc:`SRTP </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__SRTP>`, with SDES or
  DTLS-SRTP keying, see :doc:`/guides/security/srtp`;
- :doc:`loopback </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__LOOP>`, for
  tests;
- the :doc:`sample transport adapter
  </api/generated/pjmedia/group/group__PJMEDIA__TRANSPORT__ADAPTER__SAMPLE>`, a template
  for writing one's own, see :doc:`/guides/media/media-transport-adapter`.

Transports chain: SRTP and adapters wrap another transport, such as SRTP over ICE.


Codecs
------

Audio codecs are created by codec factories registered with the endpoint's :doc:`codec
manager </api/generated/pjmedia/group/group__PJMEDIA__CODEC>`, which finds codecs by an ID
such as ``PCMU/8000/1`` or ``opus``, keeps their priorities, which decide their order in
the SDP offer, and their default parameters. :cpp:any:`pjmedia_codec_register_audio_codecs()`
registers all the audio codecs in the build. :doc:`Video codecs
</api/generated/pjmedia/group/group__PJMEDIA__VID__CODEC>` work in the same way with the
video codec manager. Some platforms have hardware codecs, such as Android MediaCodec and
Apple VideoToolbox. See :doc:`pjmedia-codec` for the codecs and how to enable them.


Audio and video devices
-----------------------

The :doc:`audio device API </api/generated/pjmedia/group/group__PJMEDIA__AUDIODEV__API>`
and the :doc:`video device API
</api/generated/pjmedia/group/group__video__device__reference>` give one interface to the
devices of every platform, through backends: ALSA, CoreAudio, WASAPI, Oboe and others for
audio, and Video4Linux, AVFoundation, DirectShow, SDL, OpenGL and others for video.
Several backends can be active at once, and the application can register its own.

A device reports what it can do as capabilities, which the application sets through the
API. For audio, these include the device's own echo cancellation, the input and output
route (such as the earpiece or the loudspeaker), volume, latency, and an encoded format,
for devices that take and deliver encoded audio, such as G.711 on WMME, used with the
passthrough codecs. For video, they include the format, the renderer's window, the
orientation, and switching devices while the stream runs. See
:doc:`pjmedia-audiodev` and :doc:`pjmedia-videodev` for the backends, and
:doc:`/guides/porting/porting-audio-video-codecs` for writing a new one.


Audio processing
----------------

PJMEDIA has its own implementations of the media processing a VoIP application needs:

- the adaptive :doc:`jitter buffer </api/generated/pjmedia/group/group__PJMED__JBUF>`, see
  :doc:`/guides/audio/jitter-buffer`;
- :doc:`packet loss concealment </api/generated/pjmedia/group/group__PJMED__PLC>`, with
  :doc:`WSOLA </api/generated/pjmedia/group/group__PJMED__WSOLA>`, or the codec's own
  when it has one;
- :doc:`echo cancellation </api/generated/pjmedia/group/group__PJMEDIA__Echo__Cancel>`,
  with the Speex, WebRTC and WebRTC AEC3 (since 2.12, :pr:`2722`) cancellers and a simple echo
  suppressor, see :doc:`/guides/audio/echo-cancellation`;
- :doc:`resampling </api/generated/pjmedia/group/group__PJMEDIA__RESAMPLE>`, with
  libresample (the default), Speex or libsamplerate, chosen with
  :c:macro:`PJMEDIA_RESAMPLE_IMP`;
- the :doc:`silence detector </api/generated/pjmedia/group/group__PJMEDIA__SILENCEDET>`,
  the :doc:`tone generator
  </api/generated/pjmedia/group/group__PJMEDIA__MF__DTMF__TONE__GENERATOR>` and the
  :doc:`tone detector </api/generated/pjmedia/group/group__PJMEDIA__TONE__DETECT>`.

The :doc:`AI media port </api/generated/pjmedia/group/group__PJMEDIA__AI__PORT>`
(experimental, since 2.17, :pr:`4866`) connects the conference bridge to real-time AI services over
WebSocket; see :doc:`/guides/media/ai-connectivity`.


Portability
-----------

PJMEDIA runs wherever PJLIB does, and is designed for small devices as well:

- Ports take any clock rate and channel count; the codecs and devices decide which are
  used.
- PJMEDIA can run without threads of its own: create the endpoint with no worker threads
  and poll its I/O queue (:cpp:any:`pjmedia_endpt_get_ioqueue()`), and run a clock
  generator created with :cpp:any:`PJMEDIA_CLOCK_NO_ASYNC` from the application's loop
  with :cpp:any:`pjmedia_clock_wait()`.
- Components such as the tone generator and WSOLA have fixed-point implementations for
  processors without a floating point unit, chosen when ``PJ_HAS_FLOATING_POINT`` is 0.
- Most components can be left out at compile time; see
  :doc:`/guides/performance/footprint-optimization`.


Where PJSUA-LIB uses PJMEDIA
----------------------------

PJSUA-LIB, and PJSUA2 on top of it, create and connect the PJMEDIA objects for the
application:

- one media endpoint, with the audio codecs registered;
- one audio conference bridge, with the sound device port on slot 0, or a master port and
  a null port when there is no sound device (:cpp:any:`pjsua_set_null_snd_dev()`); the
  ``pjsua_conf_*`` functions and PJSUA2's ``AudioMedia`` work on this bridge;
- for each media line of a call, a media transport (UDP or ICE, wrapped by SRTP when SRTP
  is used) and an audio, video or text stream, created from the SDP that the invite
  session negotiated;
- with video, the video conference bridge and the video device subsystem, and the media
  synchronizer for the streams of a call.

An application on PJSUA-LIB or PJSUA2 uses PJMEDIA's API directly mainly to write its own
media ports, which it adds to the bridge with :cpp:any:`pjsua_conf_add_port()`; see
:doc:`/guides/audio/custom-audio-stream-port`.
