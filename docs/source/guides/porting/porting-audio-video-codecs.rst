Porting PJSIP Beyond PJLIB: Audio, Video and Codecs
===================================================

This page covers what a port of PJSIP to a new platform needs beyond PJLIB: the sound
device above all, then video and codecs. It assumes that PJLIB already runs on the
platform; for that, see :doc:`porting-pjlib`. It describes pjproject after release 2.18,
with the port to Zephyr RTOS (:pr:`5406`) as the worked example.

.. contents:: Table of Contents
    :depth: 2


PJLIB-UTIL, PJNATH and PJSIP
----------------------------

They are portable C on PJLIB, and need no porting, only sizes that suit the target in
``config_site.h``. SRTP uses the bundled libsrtp, and needs a secure random generator for
its keys, from the platform or from the TLS library; see the random numbers section of
:doc:`porting-pjlib`.

The sound device
----------------

PJMEDIA reaches sound hardware through its :doc:`audio device API
</api/pjmedia/pjmedia-audiodev>`, with one backend per platform audio API in
:sourcedir:`pjmedia/src/pjmedia-audiodev`: ALSA (``alsa_dev.c``), Core Audio
(``coreaudio_dev.m``), Oboe, OpenSL ES and the Android JNI (``oboe_dev.cpp``,
``opensl_dev.c``, ``android_jni_dev.c``), WASAPI and the Windows multimedia API
(``wasapi_dev.cpp``, ``wmme_dev.c``), and PortAudio (``pa_dev.c``), which itself runs on
many systems. A device whose audio API none of these covers needs a backend of its own.

A backend is a factory and a stream, two tables of functions declared in
:source:`pjmedia/include/pjmedia-audiodev/audiodev_imp.h`:

- the factory (:cpp:any:`pjmedia_aud_dev_factory`) lists the devices and creates
  streams: ``init``, ``destroy``, ``get_dev_count``, ``get_dev_info``,
  ``default_param``, ``create_stream`` and ``refresh``;
- the stream (:cpp:any:`pjmedia_aud_stream`) runs one device: ``get_param``,
  ``get_cap``, ``set_cap``, ``start``, ``stop`` and ``destroy``.

A running stream calls the application's callbacks, :cpp:any:`pjmedia_aud_rec_cb` with
each captured frame and :cpp:any:`pjmedia_aud_play_cb` for each frame to play, one frame
of the configured length at a time, usually from the device's own thread. These calls are
also the media clock: the sound port (:cpp:any:`pjmedia_snd_port`) and the conference
bridge run at their pace, unless the sound port uses a software clock
(``PJMEDIA_SND_PORT_USE_SW_CLOCK``), as PJSUA-LIB's does by default since 2.16
(:pr:`4255`). ``null_dev.c`` is the skeleton to start from: it implements
every function of both tables, but its stream moves no audio and never calls back.

A backend is compiled in with a ``PJMEDIA_AUDIO_DEV_HAS_*`` setting and listed in
:source:`pjmedia/src/pjmedia-audiodev/audiodev.c`, or registered at run time, from outside
pjproject, with :cpp:any:`pjmedia_aud_register_factory()`.

**Without a sound device.** A device with no audio hardware, or a first bring-up, needs
none:

- An application on PJSIP and PJMEDIA can drive a media stream itself. ``embedded_ua.c``
  takes each decoded frame from the stream's port with :cpp:any:`pjmedia_port_get_frame()`
  and gives it back with :cpp:any:`pjmedia_port_put_frame()`, on its own timer, so that the
  far end hears itself.
- In PJSUA-LIB, :cpp:any:`pjsua_set_null_snd_dev()` runs the conference bridge on a timer
  instead of a device, and :cpp:any:`pjsua_set_no_snd_dev()` hands the bridge's port to the
  application, which can then connect it to a device of its own.
- A :cpp:any:`pjmedia_master_port` gives any two media ports a clock without a device.

Echo cancellation runs in PJMEDIA, independent of the backend, unless the device does it
itself and reports it (:cpp:any:`PJMEDIA_AUD_DEV_CAP_EC`).

Video
-----

Video is off by default (``PJMEDIA_HAS_VIDEO`` 0) and is normally left out of an embedded
port. Video devices have the same structure as sound devices: backends in
:sourcedir:`pjmedia/src/pjmedia-videodev`, such as ``v4l2_dev.c`` for Video4Linux2, and
:cpp:any:`pjmedia_vid_register_factory()` for a backend of one's own.

Codecs
------

Choose codecs by their cost in CPU, memory and flash. G.711 and G.722 are built in, use
integers only, and need no external library; the Zephyr preset enables G.711 alone, and
G.722 as an option. Other codecs either come with pjproject (GSM, iLBC, Speex, G.722.1)
or need an external library (Opus, AMR, G.729 and others), which must then be ported too.
See :doc:`/get-started/zephyr/memory-footprint` and :doc:`/get-started/zephyr/cpu-usage`
for measured costs on a microcontroller, and :doc:`/api/pjmedia/pjmedia-codec` for the
full list of codecs.

**Hardware codecs.** Many platforms encode and decode in hardware, in a DSP, the sound
chip or a video engine. Using them saves CPU and battery, and can make a codec possible
that the CPU could not run, so look for them early in a port. PJMEDIA can use them in two
ways:

- **As a codec module** that calls the platform's codec API, registered with the codec
  manager like any other codec. Android's MediaCodec is used this way for AMR-NB and
  AMR-WB audio and for H.264, VP8 and VP9 video (``and_aud_mediacodec.cpp``,
  ``and_vid_mediacodec.cpp``; see :ref:`amediacodec`), and Apple's VideoToolbox for H.264
  (``vid_toolbox.m``; see :ref:`videotoolbox`), all in
  :sourcedir:`pjmedia/src/pjmedia-codec`. A platform with its own codec API gets a module
  of its own, modelled on these.
- **In the sound device**, when the audio hardware itself encodes and decodes. The backend
  reports :cpp:any:`PJMEDIA_AUD_DEV_CAP_EXT_FORMAT`, and the stream is opened with the
  encoded format in :cpp:any:`pjmedia_aud_param::ext_fmt`. The frames then pass through
  PJMEDIA encoded: the :ref:`passthrough codecs <passthrough>`
  (``PJMEDIA_HAS_PASSTHROUGH_CODECS``) only pack them into RTP and parse them out, for
  AMR, G.722 (since 2.16, :pr:`4390`), G.729, iLBC, PCMU and PCMA. The conference bridge cannot mix encoded audio, so
  :c:macro:`PJMEDIA_CONF_USE_SWITCH_BOARD` replaces it with a switchboard that routes
  frames without mixing. In the tree, the WASAPI and WMME backends (``wasapi_dev.cpp``,
  ``wmme_dev.c``) accept G.711 (PCMA and PCMU) this way, and the Symbian backends, no
  longer maintained, did so for AMR, G.729, iLBC and G.711.

PJSUA-LIB and PJSUA2
--------------------

They work once the libraries below them do, but they are sized for desktops and phones;
on a small target, an application directly on PJSIP and PJMEDIA uses far less flash and
less heap per call. See :ref:`the footprint of pjsua-lib on Zephyr
<zephyr_pjsua_lib_footprint>` for figures of both, and :doc:`PJSIP on Zephyr
RTOS </get-started/zephyr/index>` for the guide as a whole.


Checklist
---------

#. PJLIB is ported and ``pjlib-test`` passes: see :doc:`porting-pjlib`.
#. Audio works: a backend for the device's audio API, or media driven without one.
#. The codecs are chosen for their cost, and any external codec library is ported.
#. The test suites of the other libraries pass, and a call works.
