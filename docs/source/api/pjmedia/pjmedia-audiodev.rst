PJSIP Audio Devices and Backends (PJMEDIA-Audiodev)
===================================================

PJMEDIA-Audiodev is the library of PJMEDIA's audio device backends, one for each platform
audio API. They are used through the :doc:`audio device API
</api/generated/pjmedia/group/group__PJMEDIA__AUDIODEV__API>`, which gives one interface
to the sound devices of every platform. This page explains the API's design, and lists
the backends, what each does and how to enable it. It applies to every API layer:
PJSUA-LIB and PJSUA2 use these devices for calls. For the API, see the audio device groups
in :doc:`api-groups`; for audio in general, see :doc:`/guides/audio/index`.

.. contents:: Table of Contents
    :depth: 3


The audio device API
--------------------

The audio device API is a cross-platform API for VoIP and other audio streaming
applications. It replaced PJMEDIA's original :doc:`sound device API
</api/generated/pjmedia/group/group__PJMED__SND>` in PJSIP 1.1.

- **Backends:** each platform audio API is a backend (a factory, or driver, in the code).
  Several backends can be active at once, and backends can be added and removed at run
  time with :cpp:any:`pjmedia_aud_register_factory()` and
  :cpp:any:`pjmedia_aud_unregister_factory()`, up to 16
  (``PJMEDIA_AUD_MAX_DRIVERS``). :cpp:any:`pjmedia_aud_dev_refresh()` lists the devices
  again, after one is plugged in or removed; see :doc:`/guides/audio/audio-device-changes`.
- **Capabilities:** a device reports what it can do as capabilities
  (:cpp:any:`pjmedia_aud_dev_cap`), which the application sets when it opens a stream or
  while the stream runs: input and output latency and volume, the input source and output
  route (such as the earpiece or the loudspeaker), the device's own echo cancellation,
  and an encoded format.
- **Encoded audio:** a device that takes and delivers encoded audio can be used in
  encoded mode (:cpp:any:`PJMEDIA_AUD_DEV_CAP_EXT_FORMAT`), with the passthrough codecs
  (see :doc:`pjmedia-codec`), so that the device does the encoding. WMME and the UWP
  WASAPI backend support it for G.711.
- **Custom backends:** an application can add its own backend by implementing the
  :doc:`implementor's API
  </api/generated/pjmedia/group/group__s8__audio__device__implementors__api>` and
  registering it; see :doc:`/guides/porting/porting-audio-video-codecs`.

The audio subsystem (:cpp:any:`pjmedia_aud_subsys_init()`, called by
:cpp:any:`pjmedia_endpt_create()` and by PJSUA-LIB) registers the enabled backends in
this order: Oboe, OpenSL ES, Android JNI, ALSA, CoreAudio, PortAudio, WMME, bdIMAD,
WASAPI, null. The default capture and playback devices are those of the first backend
that has them.


.. _audiodev_supported_devs:

Supported devices
-----------------

.. include:: ../../common/common_audiodev.rst

Each backend is controlled by a ``PJMEDIA_AUDIO_DEV_HAS_*`` macro, given below with its
default and how ``configure`` and CMake set it. Two build options control all of them:
``./configure --disable-sound`` builds no backend, and ``--enable-ext-sound`` builds none
either, for an application that registers its own; with CMake, ``PJMEDIA_WITH_AUDIODEV``
(on by default) does the same as the first.


.. _alsa:

ALSA (Linux)
~~~~~~~~~~~~

The backend for Linux, on ALSA.

- Macro: ``PJMEDIA_AUDIO_DEV_HAS_ALSA``, default 0. ``configure`` enables it when it finds
  ``alsa/version.h`` (unless ``--with-external-pa`` is given). With CMake,
  ``PJMEDIA_WITH_AUDIODEV_ALSA`` is on for Unix targets other than Apple, Android and
  Cygwin, when ALSA is found.
- If ALSA is not detected, install its development package (on Debian:
  ``libasound2-dev``). Without it, ``configure`` builds no sound device backend. Its
  output when it finds ALSA:

  .. code-block:: text

     checking for alsa/version.h... yes
     Checking sound device backend... alsa

- :cpp:any:`pjmedia_aud_alsa_set_devices()` selects the ALSA devices to use, see
  :doc:`ALSA Audio Device </api/generated/pjmedia/group/group__PJMED__AUDDEV__ALSA>`.

With ALSA, PJSIP logs the devices it found at log level 4:

.. code-block:: text

  $ pjsip-apps/bin/pjsua-x86_64-pc-linux-gnu --log-level 5
  ..
  07:46:25.081             alsa_dev.c  ..ALSA driver found 32 devices
  07:46:25.081             alsa_dev.c  ..ALSA initialized
  ..


.. _jnisound:

Android JNI
~~~~~~~~~~~

The default backend for Android, on Android's Java `AudioTrack
<https://developer.android.com/reference/android/media/AudioTrack>`__ and `AudioRecord
<https://developer.android.com/reference/android/media/AudioRecord>`__ through JNI. It
records with the VOICE_COMMUNICATION input source by default, which the application can
change with :cpp:any:`PJMEDIA_AUD_DEV_CAP_INPUT_SOURCE`. It was donated by Regis Montoya
from his CSIPSimple project.

- Macro: ``PJMEDIA_AUDIO_DEV_HAS_ANDROID_JNI``, on by default on Android. With CMake,
  ``PJMEDIA_WITH_AUDIODEV_JNI`` is on for Android.
- When Oboe is enabled, its devices come first, so they become the default.


.. _oboe:

Android Oboe
~~~~~~~~~~~~

A backend for Android on Google's `Oboe <https://github.com/google/oboe>`__ library,
which uses AAudio or OpenSL ES, for low latency (since 2.12, :pr:`2707`).

- Macro: ``PJMEDIA_AUDIO_DEV_HAS_OBOE``, default 0. With the GNU build, give the Oboe
  directory to ``./configure-android --with-oboe=DIR``; see
  :doc:`/get-started/android/build_gnu`. With CMake, ``PJMEDIA_WITH_AUDIODEV_OBOE`` is on
  for Android when C++ is enabled and Oboe is found.
- ``PJMEDIA_OBOE_USE_LOWLATENCY`` (default 1) requests Oboe's low latency mode.
- The device list needs the Java class ``org.pjsip.PjAudioDevInfo``, in
  :sourcedir:`pjmedia/src/pjmedia-audiodev/android`, in the application.


.. _opensl:

Android OpenSL ES
~~~~~~~~~~~~~~~~~

A backend for Android on OpenSL ES.

- Macro: ``PJMEDIA_AUDIO_DEV_HAS_OPENSL``, default 0: declare it in
  :ref:`config_site.h` to enable it. With CMake, set ``PJMEDIA_WITH_AUDIODEV_OPENSL`` (off
  by default).
- :ref:`oboe` and :ref:`jnisound` are the usual choices on Android.


.. _coreaudio:

CoreAudio (macOS and iOS)
~~~~~~~~~~~~~~~~~~~~~~~~~

The backend for macOS and iOS, on CoreAudio.

- Macro: ``PJMEDIA_AUDIO_DEV_HAS_COREAUDIO``. ``configure`` enables it on macOS, and
  ``configure-iphone`` builds it for iOS, where the macro comes from the iOS settings of
  ``config_site_sample.h``. With CMake, ``PJMEDIA_WITH_AUDIODEV_COREAUDIO`` is on for
  Apple targets.
- On macOS, it lists every CoreAudio device. On iOS, it has one device, "iPhone IO
  device", and supports the output route: loudspeaker, earpiece or Bluetooth.
- It supports the system's echo cancellation (:cpp:any:`PJMEDIA_AUD_DEV_CAP_EC`), with
  the voice processing unit; on macOS only with the default devices.
- On iOS, the application sets up the audio session itself (as for CallKit).
- From PJSIP 2.18, on macOS 14 and iOS 17 or later, ``PJMEDIA_AUDIO_DEV_COREAUDIO_ADVANCED_DUCKING``
  and ``PJMEDIA_AUDIO_DEV_COREAUDIO_DUCKING_LEVEL`` control how other audio is ducked
  during a call.


.. _wmme:

WMME (Windows)
~~~~~~~~~~~~~~

The default backend for Windows desktop, on the Windows Multimedia API (waveIn and
waveOut). Its first device, "Wave mapper", follows the system's default device.

- Macro: ``PJMEDIA_AUDIO_DEV_HAS_WMME``, on by default on Windows, except UWP and Windows
  Phone. With CMake, ``PJMEDIA_WITH_AUDIODEV_WMME`` is on for Windows.
- It supports encoded G.711 (:cpp:any:`PJMEDIA_AUD_DEV_CAP_EXT_FORMAT`).


.. _wasapi:

WASAPI (Windows)
~~~~~~~~~~~~~~~~

Backends on the Windows Audio Session API, in two implementations:

- **UWP and Windows Phone 8:** the only backend there, on by default, built from the
  Visual Studio projects.
- **Windows desktop:** an experimental backend with a lower latency than WMME, off by
  default (PJSIP 2.18). Its devices come after the WMME ones, the first named "Wave
  mapper" with the driver name "WASAPI". It stays on the endpoints it opened: when an
  endpoint disappears, or a direction moves no data for 3 seconds, it stops the stream
  and publishes ``PJMEDIA_EVENT_AUD_DEV_ERROR``. ``PJMEDIA_WASAPI_DEV_USE_RAW_MODE``
  (default 0, Windows 8.1 or later) bypasses the endpoint's audio effects.
  ``PJMEDIA_WASAPI_DEV_USE_COMMUNICATIONS_CATEGORY`` (default 0, Windows 8.1 or later,
  in pjproject ``master`` after 2.18, :pr:`5503`) puts the streams in the
  Communications category instead, so that Windows can apply the endpoint's
  communications processing, such as echo cancellation and noise suppression, if its
  driver has any; a stream opens without the category when the endpoint refuses it.
  The backend still does not report ``PJMEDIA_AUD_DEV_CAP_EC``, so the application
  keeps its software echo canceller, and the two options cannot be combined.
  :cpp:any:`pjmedia_wasapi_get_endpoint()` gives a device's endpoint ID, see
  :doc:`WASAPI Audio Device </api/generated/pjmedia/group/group__PJMED__AUDDEV__WASAPI>`.

To enable the desktop backend, declare this in :ref:`config_site.h` and rebuild:

.. code-block:: c

   #define PJMEDIA_AUDIO_DEV_HAS_WASAPI  1

With CMake, configure with ``-DPJMEDIA_WITH_AUDIODEV_WASAPI=ON`` instead (it needs C++),
see :doc:`/get-started/windows/build_cmake`.


.. _portaudio:

PortAudio
~~~~~~~~~

A backend on `PortAudio <http://portaudio.com/>`__, the portable audio library, for
Windows, macOS and Unix. PJSIP has native backends on these platforms, so PortAudio is
optional and off by default (``PJMEDIA_AUDIO_DEV_HAS_PORTAUDIO``, default 0).

#. Download and build PortAudio for your platform.
#. **GNU build:** run ``configure`` with ``--with-external-pa``. It finds the PortAudio
   headers and libraries in the standard locations; otherwise set ``CFLAGS`` and
   ``LDFLAGS``. It replaces ALSA on Linux, and WMME on Windows.

   .. code-block:: shell

     $ ./configure --with-external-pa
     $ make

#. **CMake:** configure with ``-DPJMEDIA_WITH_AUDIODEV_PORTAUDIO=ON``.
#. **Visual Studio:**

   #. Add the PortAudio include and library directories to the ``pjmedia_audiodev``
      project, if they are not in the standard locations, and add the PortAudio library
      to the application.
   #. Add this to your :ref:`config_site.h`, and rebuild:

      .. code-block:: c

         #define PJMEDIA_AUDIO_DEV_HAS_PORTAUDIO 1


.. _bdsound:

bdIMAD by bdSound
~~~~~~~~~~~~~~~~~

bdIMAD (bdSound IMproved Audio Device) is bdSound's audio device for PJSIP, with its own
speech processing: full duplex acoustic echo cancellation, noise reduction, automatic
level control, loudness management and adaptive comfort noise. It supports the device's
echo cancellation, volume and output route capabilities. See https://www.bdsound.com/ for
the library and its platforms.

- Macro: ``PJMEDIA_AUDIO_DEV_HAS_BDIMAD``, default 0: declare it in :ref:`config_site.h`.
  There is no ``configure`` or CMake option.
- PJSIP includes the bdIMAD header (:sourcedir:`third_party/bdsound`); the library comes
  from bdSound and is linked by the application.


.. _null_audio:

Null audio device
~~~~~~~~~~~~~~~~~

A device ("null device") that does nothing: it opens and starts, but never captures or
plays, and provides no clock. It is for builds without a sound device, such as the Zephyr
port.

- Macro: ``PJMEDIA_AUDIO_DEV_HAS_NULL_AUDIO``, default 0. With CMake, set
  ``PJMEDIA_WITH_AUDIODEV_NULL`` (off by default).
- It is not the same as PJSUA-LIB's null sound device
  (:cpp:any:`pjsua_set_null_snd_dev()`, pjsua's ``--null-audio``), which runs the
  conference bridge from a master port instead of a sound device.


No longer supported
-------------------

The source still has backends for platforms that PJSIP no longer supports, off by
default: BlackBerry BB10 (``PJMEDIA_AUDIO_DEV_HAS_BB10``), and for Symbian, the Nokia
Audio Proxy Server (APS), Nokia VoIP Audio Services (VAS) and the multimedia framework
(MMF). An adapter for implementations of the old sound device API
(``PJMEDIA_AUDIO_DEV_HAS_LEGACY_DEVICE``) is also kept.
