PJSIP Video Capture and Rendering Devices (PJMEDIA-Videodev)
============================================================

PJMEDIA-Videodev is the library of PJMEDIA's video device backends: cameras and other
capture devices, and renderers that display video. They are used through the :doc:`video
device API </api/generated/pjmedia/group/group__video__device__reference>`, which gives
one interface to the devices of every platform. This page lists the backends, what each
does and how to enable it. It applies to every API layer: PJSUA-LIB and PJSUA2 use these
devices for video calls. For the API, see the video device groups in :doc:`api-groups`;
for video in general, see :doc:`/guides/video/index`.

.. contents:: Table of Contents
    :depth: 3


Enabling video
--------------

No video device is built unless video is enabled with ``PJMEDIA_HAS_VIDEO``:

- **GNU build (configure):** the default is 0. Declare ``#define PJMEDIA_HAS_VIDEO 1`` in
  :ref:`config_site.h`. With MinGW, ``./configure --enable-video`` enables video and
  DirectShow (since 2.11, :pr:`2589`). ``--disable-video`` also disables the detection of SDL,
  FFmpeg, Video4Linux, OpenH264, libyuv and libvpx.
- **CMake:** the option ``PJMEDIA_WITH_VIDEO`` is on by default, see
  :doc:`/get-started/build-systems/cmake/build_instructions`.
- **Visual Studio, Android, iOS:** see the build instructions of the platform in Get
  Started.

Each backend then has its own ``PJMEDIA_VIDEO_DEV_HAS_*`` macro, listed below with its
default and how ``configure`` and CMake set it. The video device subsystem
(:cpp:any:`pjmedia_vid_dev_subsys_init()`, called by PJSUA-LIB) registers the enabled
backends in this order: Video4Linux, QuickTime, Metal, OpenGL, AVFoundation, DirectShow,
FFmpeg, SDL, Android, colorbar, null. The colorbar and null devices come last, so that a
real device becomes the default.


Supported devices
-----------------

.. include:: ../../common/common_videodev.rst


.. _android_cam:

Android Camera2
~~~~~~~~~~~~~~~

A capture device for Android, on the `Camera2 framework
<https://developer.android.com/training/camera2>`__ (since 2.12, :pr:`2797`; the first Android
capturer was :issue:`1822`).

- Macro: ``PJMEDIA_VIDEO_DEV_HAS_ANDROID``, default 0. ``configure`` sets it to 1 for
  Android targets unless video is disabled; with CMake, ``PJMEDIA_WITH_VIDEODEV_ANDROID``
  is on for Android.
- The device calls Java helper classes, in :sourcedir:`pjmedia/src/pjmedia-videodev/android`,
  which must be in the application in the package ``org.pjsip``. The Java SWIG build and
  the CMake build copy them.


.. _avi_device:

AVI virtual device
~~~~~~~~~~~~~~~~~~

A virtual capture device that plays an AVI file, so that a file can be streamed as if it
came from a camera. See :doc:`AVI Player Virtual Device
</api/generated/pjmedia/group/group__avi__dev>`.

- Macro: ``PJMEDIA_VIDEO_DEV_HAS_AVI``, default 1; CMake option
  ``PJMEDIA_WITH_VIDEODEV_AVI``, on by default.
- It is not registered by the subsystem: the application creates its factory with
  :cpp:any:`pjmedia_avi_dev_create_factory()` and a device for a file with
  :cpp:any:`pjmedia_avi_dev_alloc()`. PJSUA-LIB does this in
  :cpp:any:`pjsua_avi_player_create()`.


.. _avfoundation:

AVFoundation (macOS and iOS) and UIView (iOS)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A capture device on AVFoundation for macOS and iOS (driver "AVF"), and on iOS a renderer
that draws into a UIView (driver "iOS").

- Macro: ``PJMEDIA_VIDEO_DEV_HAS_DARWIN``. ``configure`` sets it when the AVFoundation
  framework is found; with CMake, ``PJMEDIA_WITH_VIDEODEV_DARWIN`` is on for Apple
  targets when AVFoundation is found. A build without either must define it.


.. _colorbar:

Colorbar
~~~~~~~~

A virtual camera that generates color bars, useful for testing and for a first port to a
new platform. It provides two capture devices: "Colorbar generator", which produces a
frame when asked, and "Colorbar-active", which runs its own clock.

- Macro: ``PJMEDIA_VIDEO_DEV_HAS_CBAR_SRC``, default 1.


.. _dshow:

DirectShow (Windows)
~~~~~~~~~~~~~~~~~~~~

A capture device for Windows, on DirectShow (driver "dshow").

- Macro: ``PJMEDIA_VIDEO_DEV_HAS_DSHOW``, default 0. With Visual Studio, declare
  ``#define PJMEDIA_VIDEO_DEV_HAS_DSHOW 1`` in :ref:`config_site.h`, with
  ``PJMEDIA_HAS_VIDEO``.
- With MinGW, ``./configure --enable-video`` enables it (since 2.11, :pr:`2589`).
- With CMake, ``PJMEDIA_WITH_VIDEODEV_DSHOW`` is on for Windows; it needs C++
  (``PJ_WITH_CXX``).


.. _ffmpeg_capture:

FFmpeg
~~~~~~

A capture device on FFmpeg's libavdevice (driver "ffmpeg"); FFmpeg also provides video
codecs and format conversion, see :ref:`guide_ffmpeg`.

- Macro: ``PJMEDIA_VIDEO_DEV_HAS_FFMPEG``, default 0. ``configure`` does not set it:
  declare it in :ref:`config_site.h`. With CMake, ``PJMEDIA_WITH_VIDEODEV_FFMPEG`` is on
  when libavdevice is found.


.. _metal:

Metal (macOS and iOS)
~~~~~~~~~~~~~~~~~~~~~

A renderer for macOS and iOS on Apple's Metal and MetalKit frameworks (since 2.15, :pr:`3841`). The
device ("Metal") is listed on macOS 10.14 and iOS 12 or later, when the system has a
Metal device.

- Macro: ``PJMEDIA_VIDEO_DEV_HAS_METAL``. ``configure`` sets it when the Metal framework
  is found; with CMake, ``PJMEDIA_WITH_VIDEODEV_METAL`` is on for Apple targets when Metal
  is found.


.. _null_video:

Null device
~~~~~~~~~~~

A capture device ("Null capture") and a renderer ("Null renderer") that do nothing
(since 2.18, :pr:`4994`), for tests and for video calls that are signaled but not displayed. Unlike
the real renderers, it never blocks on initialization in headless runs.

- Macro: ``PJMEDIA_VIDEO_DEV_HAS_NULL``, default 1.


.. _opengl:

OpenGL ES (Android and iOS)
~~~~~~~~~~~~~~~~~~~~~~~~~~~

A renderer on OpenGL ES 2 (device "OpenGL renderer"), for Android (:issue:`1790`) and iOS
(:issue:`1757`). Only OpenGL ES is supported: there is no desktop OpenGL renderer of its
own; on desktops, use SDL with OpenGL (see :ref:`sdl_opengl`).

- Macros: ``PJMEDIA_VIDEO_DEV_HAS_ANDROID_OPENGL`` or ``PJMEDIA_VIDEO_DEV_HAS_IOS_OPENGL``,
  default 0. Setting either to 1 enables ``PJMEDIA_VIDEO_DEV_HAS_OPENGL_ES`` and
  ``PJMEDIA_VIDEO_DEV_HAS_OPENGL``.
- ``configure`` sets the Android macro when the GLESv2 and EGL libraries are found, and
  the iOS macro when the OpenGLES framework is found. With CMake,
  ``PJMEDIA_WITH_VIDEODEV_OPENGL`` is on for Android and iOS.


.. _sdl:

SDL
~~~

A renderer on `SDL <https://www.libsdl.org/>`__ (Simple DirectMedia Layer), version 2 or
1.3, for desktops (driver "SDL").

.. _guide_sdl:

Adding SDL support
^^^^^^^^^^^^^^^^^^

On Debian based distributions:

.. code-block:: shell

   sudo apt-get install libsdl2-dev

For other systems, follow the instructions on https://www.libsdl.org/, and make sure the
headers and libraries are in the build's search paths.

Building PJSIP with SDL support
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

**GNU build:** ``configure`` detects SDL with ``sdl2-config`` (or ``sdl-config``) and
enables it (macro ``PJMEDIA_VIDEO_DEV_HAS_SDL``):

.. code-block:: text

   checking for sdl2-config... /usr/bin/sdl2-config
   checking SDL availability... 2.0.10

``--with-sdl=DIR`` looks for ``sdl2-config`` in ``DIR/bin``. When cross-compiling, SDL is
used only if ``--with-sdl`` is given. ``--disable-sdl`` disables it.

**CMake:** ``PJMEDIA_WITH_VIDEODEV_SDL`` is on when the SDL2 package is found.

**Visual Studio:** declare this in :ref:`config_site.h`, with ``PJMEDIA_HAS_VIDEO``, and
rebuild:

.. code-block:: c

   #define PJMEDIA_VIDEO_DEV_HAS_SDL     1

The SDL library (``sdl2.lib``) is linked automatically; set ``PJMEDIA_SDL_LIB`` to use
another name, or ``PJMEDIA_AUTO_LINK_SDL_LIBS`` to 0 to link it yourself.

.. _sdl_opengl:

Using OpenGL with SDL
^^^^^^^^^^^^^^^^^^^^^

SDL can also render with OpenGL, as a second device, "SDL openGL renderer". To enable it:

#. Install the OpenGL development headers and SDL2. On Debian and Ubuntu:

   .. code-block:: shell

      sudo apt-get install libgl-dev libsdl2-dev

#. Declare this in :ref:`config_site.h`:

   .. code-block:: c

      #define PJMEDIA_VIDEO_DEV_SDL_HAS_OPENGL    1

#. Link the OpenGL library into the application. With the GNU build, add this to
   ``user.mak`` in the root PJSIP directory (Visual Studio links ``OpenGL32.lib``
   automatically):

   .. code-block:: make

      export LDFLAGS += -lGL

#. Rebuild PJSIP, and choose the "SDL openGL renderer" device as the renderer.


.. _video4linux:

Video4Linux
~~~~~~~~~~~

A capture device for Linux on Video4Linux2, through libv4l2.

.. _guide_video4linux:

Adding Video4Linux support
^^^^^^^^^^^^^^^^^^^^^^^^^^

On Debian based systems:

.. code-block:: shell

   sudo apt-get install libv4l-dev

For other systems, install libv4l2 and make sure the headers and libraries are in the
build's search paths.

Building PJSIP with Video4Linux support
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

**GNU build:** ``configure`` detects libv4l2 and enables it (macro
``PJMEDIA_VIDEO_DEV_HAS_V4L2``):

.. code-block:: text

   checking for v4l2_open in -lv4l2... yes

``--disable-v4l2`` disables it.

**CMake:** ``PJMEDIA_WITH_VIDEODEV_V4L2`` is on for Unix targets other than Apple and
Android when libv4l2 is found.


No longer supported
-------------------

.. _qtdev:

QuickTime
~~~~~~~~~

A capture device for macOS on QuickTime's QTKit, which Apple deprecated; use
:ref:`avfoundation` instead. The source is still in the tree, but ``configure`` no
longer detects it (:issue:`1931`), and it does not compile with current macOS SDKs, which
do not have the QTKit headers. Macro: ``PJMEDIA_VIDEO_DEV_HAS_QT``, default 0; CMake
option ``PJMEDIA_WITH_VIDEODEV_QT``, off by default.
