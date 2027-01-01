CMake Options
=======================================================================================

.. contents:: Table of Contents
    :depth: 2

Options are set with ``-D<option>=<value>`` when configuring. Their current
values, with help text, are shown by ``cmake -LAH -N <build-dir>``, and
``cmake-gui`` or ``ccmake`` edit them interactively. Option names are
case-sensitive.

In the tables below, **auto** means the option is ``ON`` by default, but is
switched off at configure time when its dependency is not found; configure
then prints a ``Checking if ... is available - no`` line. An option for a platform the
build is not targeting is always ``OFF``.


General
-------

.. list-table::
   :header-rows: 1
   :widths: 35 15 50

   * - Option
     - Default
     - Notes
   * - ``CMAKE_BUILD_TYPE``
     - none
     - ``Debug``, ``Release``, ``RelWithDebInfo`` or ``MinSizeRel``. Without
       one, a single-config build gets ``-O2`` with assertions enabled, as
       the GNU build, unless ``CMAKE_C_FLAGS`` has an ``-O`` flag. Ignored
       by multi-config generators (Visual Studio, Xcode).
   * - ``BUILD_SHARED_LIBS``
     - ``OFF``
     - Shared libraries instead of static ones.
   * - ``BUILD_TESTING``
     - ``ON``
     - Build the test applications and register them with CTest.
   * - ``CMAKE_INSTALL_PREFIX``
     - platform default
     - Install destination.
   * - ``PJ_WITH_CXX``
     - ``ON``
     - Build the C++ components: pjsua2 and the C++ backends (WebRTC AEC3,
       libyuv, Lyra, OpenH264, Oboe, WASAPI, DirectShow, Android
       MediaCodec). ``OFF`` gives a pure C build, without them.
   * - ``PJ_BUILD_APPS``
     - ``ON``
     - Build pjsua and the sample applications. Never built for iOS.
   * - ``PJ_BUILD_PJSUA2``
     - ``ON`` (with ``PJ_WITH_CXX``)
     - Build the pjsua2 C++ library. ``OFF`` leaves out pjsua2 alone, keeping
       the C++ backends, like ``configure --disable-pjsua2``.


PJLIB
-----

.. list-table::
   :header-rows: 1
   :widths: 35 20 45

   * - Option
     - Default
     - Notes
   * - ``PJLIB_WITH_SSL``
     - ``auto``
     - ``auto``, ``openssl``, ``gnutls``, ``mbedtls``, ``darwin``,
       ``apple``, ``schannel``, or ``none`` (or empty) for no SSL. ``auto``
       uses the first of OpenSSL, GnuTLS and Mbed TLS that is found, and
       builds without SSL when there is none, as ``./configure``. A backend
       named explicitly stops the configure when it cannot be used.
       ``apple`` needs the ``select`` I/O queue; ``schannel`` needs MSVC.
       See :any:`/guides/security/ssl-tls`.
   * - ``PJLIB_WITH_IOQUEUE``
     - ``select``
     - ``select``, ``epoll`` (Linux), ``kqueue`` (macOS, BSD), ``iocp``
       (Windows).
   * - ``PJLIB_WITH_THREADS``
     - ``ON``
     - ``OFF`` builds without threads (``PJ_HAS_THREADS=0``); also turn off
       the components that need them, such as the WebRTC AEC.
   * - ``PJLIB_WITH_FLOATING_POINT``
     - ``ON``
     - Floating-point support.
   * - ``PJLIB_WITH_LIBUUID``
     - auto (Linux)
     - Use libuuid for GUID generation.


PJNATH
------

.. list-table::
   :header-rows: 1
   :widths: 35 20 45

   * - Option
     - Default
     - Notes
   * - ``PJNATH_WITH_UPNP``
     - auto
     - UPnP port mapping, with libupnp. See
       :any:`/guides/network/upnp`.


PJMEDIA
-------

General
^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 35 20 45

   * - Option
     - Default
     - Notes
   * - ``PJMEDIA_WITH_VIDEO``
     - ``ON``
     - Video support. ``OFF`` for an audio-only build.
   * - ``PJMEDIA_WITH_SRTP``
     - ``ON``
     - SRTP and DTLS-SRTP, with libsrtp.
   * - ``PJMEDIA_WITH_RESAMPLE``
     - ``libresample``
     - ``libresample`` (bundled), ``libsamplerate`` (system), ``speex``, or
       ``none``.
   * - ``PJMEDIA_WITH_SPEEX_AEC``
     - ``ON``, ``OFF`` on iOS
     - Speex echo canceller.
   * - ``PJMEDIA_WITH_WEBRTC_AEC``
     - ``ON``
     - WebRTC echo canceller. Not in an Apple build for several
       architectures at once (e.g. ``arm64;x86_64``), nor on x86 without
       ``PJ_WITH_CXX``.
   * - ``PJMEDIA_WITH_WEBRTC_AEC3``
     - ``OFF``
     - WebRTC AEC3 echo canceller, as ``--enable-libwebrtc-aec3``. Only with
       ``PJ_WITH_CXX``. Not in an Apple build for several architectures at
       once, and the bundled copy cannot be built with MinGW.
   * - ``PJMEDIA_WITH_LIBYUV``
     - ``ON`` with video
     - libyuv for video format conversion.
   * - ``PJMEDIA_WITH_FFMPEG``
     - auto, with video
     - FFMPEG. Needs ``avutil``; ``PJMEDIA_WITH_FFMPEG_SWSCALE``,
       ``_AVCODEC``, ``_AVFORMAT`` and ``_AVDEVICE`` select the optional
       components, each auto.

Audio codecs
^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 40 20 40

   * - Option
     - Default
     - Notes
   * - ``PJMEDIA_WITH_G711_CODEC``
     - ``ON``
     -
   * - ``PJMEDIA_WITH_L16_CODEC``
     - ``ON``, ``OFF`` on iOS
     -
   * - ``PJMEDIA_WITH_G722_CODEC``
     - ``ON``
     -
   * - ``PJMEDIA_WITH_G7221_CODEC``
     - ``OFF``
     - Bundled.
   * - ``PJMEDIA_WITH_GSM_CODEC``
     - ``ON``
     - Bundled.
   * - ``PJMEDIA_WITH_ILBC_CODEC``
     - ``ON``
     - Bundled.
   * - ``PJMEDIA_WITH_SPEEX_CODEC``
     - ``ON``
     - Bundled.
   * - ``PJMEDIA_WITH_OPUS_CODEC``
     - auto
     - libopus.
   * - ``PJMEDIA_WITH_SILK_CODEC``
     - auto
     - SILK SDK.
   * - ``PJMEDIA_WITH_OPENCORE_AMRNB_CODEC``
     - auto
     - opencore-amrnb.
   * - ``PJMEDIA_WITH_OPENCORE_AMRWB_CODEC``
     - auto
     - opencore-amrwb and vo-amrwbenc.
   * - ``PJMEDIA_WITH_BCG729_CODEC``
     - auto
     - bcg729.
   * - ``PJMEDIA_WITH_LYRA_CODEC``
     - auto
     - Lyra.
   * - ``PJMEDIA_WITH_ANDROID_MEDIACODEC_CODEC``
     - auto (Android)
     - MediaCodec audio and video codecs.
   * - ``PJMEDIA_WITH_INTEL_IPP``
     - ``OFF``
     - Link the Intel IPP codec libraries, like ``configure --enable-ipp``; the
       codecs are enabled with ``PJMEDIA_HAS_INTEL_IPP`` in ``config_site.h``.

Video codecs
^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 40 20 40

   * - Option
     - Default
     - Notes
   * - ``PJMEDIA_WITH_OPEN_H264_CODEC``
     - auto, with video
     - OpenH264.
   * - ``PJMEDIA_WITH_VPX_CODEC``
     - auto, with video
     - libvpx, VP8 and VP9.
   * - ``PJMEDIA_WITH_VID_TOOLBOX_CODEC``
     - auto (Apple), with video
     - VideoToolbox H.264.

Audio devices
^^^^^^^^^^^^^

``PJMEDIA_WITH_AUDIODEV`` (``ON``) is the master switch; ``OFF`` builds no
audio device support at all.

.. list-table::
   :header-rows: 1
   :widths: 40 20 40

   * - Option
     - Default
     - Platform
   * - ``PJMEDIA_WITH_AUDIODEV_ALSA``
     - auto
     - Linux
   * - ``PJMEDIA_WITH_AUDIODEV_COREAUDIO``
     - auto
     - macOS, iOS
   * - ``PJMEDIA_WITH_AUDIODEV_WMME``
     - ``ON``
     - Windows
   * - ``PJMEDIA_WITH_AUDIODEV_WASAPI``
     - ``OFF``
     - Windows desktop
   * - ``PJMEDIA_WITH_AUDIODEV_OBOE``
     - auto
     - Android; needs ``-DOboe_ROOT=``
   * - ``PJMEDIA_WITH_AUDIODEV_JNI``
     - ``ON``
     - Android
   * - ``PJMEDIA_WITH_AUDIODEV_PORTAUDIO``
     - ``OFF``
     - All; the PortAudio backend, like ``configure --with-external-pa``
   * - ``PJMEDIA_WITH_AUDIODEV_NULL``
     - ``OFF``
     - All; a device that plays and records nothing

Video devices
^^^^^^^^^^^^^

``PJMEDIA_WITH_VIDEODEV`` (``ON`` with video) is the master switch.

.. list-table::
   :header-rows: 1
   :widths: 40 20 40

   * - Option
     - Default
     - Notes
   * - ``PJMEDIA_WITH_VIDEODEV_SDL``
     - auto
     - SDL2 renderer, all platforms.
   * - ``PJMEDIA_WITH_VIDEODEV_AVI``
     - ``ON``
     - AVI file playback as a capture device.
   * - ``PJMEDIA_WITH_VIDEODEV_FFMPEG``
     - ``ON`` with FFMPEG ``avdevice``
     - FFMPEG capture.
   * - ``PJMEDIA_WITH_VIDEODEV_V4L2``
     - auto
     - Linux capture.
   * - ``PJMEDIA_WITH_VIDEODEV_DARWIN``
     - auto
     - macOS and iOS capture (AVFoundation).
   * - ``PJMEDIA_WITH_VIDEODEV_METAL``
     - auto
     - macOS and iOS renderer.
   * - ``PJMEDIA_WITH_VIDEODEV_QT``
     - ``OFF``
     - macOS capture (QTKit), deprecated; see :ref:`qtdev`.
   * - ``PJMEDIA_WITH_VIDEODEV_OPENGL``
     - auto
     - OpenGL ES renderer, Android and iOS.
   * - ``PJMEDIA_WITH_VIDEODEV_ANDROID``
     - ``ON``
     - Android capture.
   * - ``PJMEDIA_WITH_VIDEODEV_DSHOW``
     - ``OFF``
     - Windows capture (DirectShow).


PJSIP
-----

.. list-table::
   :header-rows: 1
   :widths: 35 20 45

   * - Option
     - Default
     - Notes
   * - ``PJSIP_WITH_TLS``
     - ``ON`` with SSL
     - SIP over TLS.
   * - ``PJSIP_WITH_DIGEST_AKA_AUTH``
     - ``OFF``
     - Digest AKAv1/AKAv2 authentication, with the bundled milenage.


Platform Integration
--------------------

.. list-table::
   :header-rows: 1
   :widths: 35 20 45

   * - Option
     - Default
     - Notes
   * - ``PJ_BUILD_SWIG_JAVA``
     - ``OFF``
     - Build the pjsua2 Java bindings: the JNI library and the Java
       sources, and on desktop also ``pjsua2.jar``. Not on iOS. Needs SWIG
       4.0+, and on desktop a JDK.
   * - ``PJ_BUILD_SWIG_PYTHON``
     - ``OFF``
     - Build the pjsua2 Python module. Not on Android or iOS. Needs SWIG
       4.0+ and Python 3 with its headers.
   * - ``PJ_BUILD_SWIG_CSHARP``
     - ``OFF``
     - Build the pjsua2 C# bindings: the C# sources and the native library
       they call. Needs SWIG 4.0+.
   * - ``PJSUA2_CSHARP_NAMESPACE``
     - ``libpjsua2.maui``
     - Namespace of the generated C# bindings, with ``PJ_BUILD_SWIG_CSHARP``;
       the default is what the MAUI sample uses.
   * - ``PJSUA2_ANDROID_DIR``
     - the sample's ``pjsua2/src/main`` (Android)
     - Android source set that the build copies ``libpjsua2.so``,
       ``libc++_shared.so`` and the Java classes into, with
       ``PJ_BUILD_SWIG_JAVA``. Empty for none. See
       :doc:`/get-started/android/build_cmake`.
   * - ``PJSUA2_MAUI_DIR``
     - the sample's ``pjsua2maui/pjsua2maui`` (Android, iOS)
     - .NET MAUI project that the build copies the C# bindings into, with
       ``PJ_BUILD_SWIG_CSHARP``. Empty for none.
   * - ``PJ_IOS_SAMPLE_LIBS``
     - ``ON`` (iOS)
     - Copy the built libraries into the bundled iOS sample projects.
   * - ``PJ_IOS_SAMPLE_HEADERS``
     - ``ON`` (iOS)
     - Also copy the generated headers into the source tree, where the
       sample projects look for them.


Third-party Libraries
---------------------

The libraries in :source:`third_party/` are built from source
(``bundled``). Those with a ``system`` provider can use an installed copy
instead, found with ``find_package()``. ``none`` leaves the library out,
and the features that need it switch themselves off. The default, ``auto``,
uses the bundled copy, or the system one when its ``<Package>_ROOT`` is
given.

.. list-table::
   :header-rows: 1
   :widths: 30 25 45

   * - Option
     - Values
     - Library
   * - ``PJ_DEP_SRTP``
     - ``auto``, ``bundled``, ``system``, ``none``
     - libsrtp. The bundled copy uses OpenSSL's AES-GCM when OpenSSL is
       found (``SRTP_WITH_OPENSSL``, ``ON``).
   * - ``PJ_DEP_SPEEX``
     - ``auto``, ``bundled``, ``system``, ``none``
     - Speex codec. With ``system``, the Speex AEC and resampler use
       libspeexdsp.
   * - ``PJ_DEP_GSM``
     - ``auto``, ``bundled``, ``system``, ``none``
     - GSM 06.10.
   * - ``PJ_DEP_G7221``
     - ``auto``, ``bundled``, ``none``
     - G.722.1.
   * - ``PJ_DEP_YUV``
     - ``auto``, ``bundled``, ``system``, ``none``
     - libyuv. Only with ``PJ_WITH_CXX``.
   * - ``PJ_DEP_RESAMPLE``
     - ``auto``, ``bundled``, ``system``, ``none``
     - libresample.
   * - ``PJ_DEP_ILBC``
     - ``auto``, ``bundled``, ``none``
     - iLBC.
   * - ``PJ_DEP_WEBRTC``
     - ``auto``, ``bundled``, ``system``, ``none``
     - WebRTC AEC. Not in an Apple build for several architectures at
       once, nor on x86 without ``PJ_WITH_CXX``.
   * - ``PJ_DEP_WEBRTC_AEC3``
     - ``auto``, ``bundled``, ``system``, ``none``
     - WebRTC AEC3, with ``PJMEDIA_WITH_WEBRTC_AEC3``. Not in an Apple
       build for several architectures at once; the bundled copy cannot be
       built with MinGW. Only with ``PJ_WITH_CXX``.
