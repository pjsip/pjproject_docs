Building PJSIP for Linux, macOS and Other Unix Systems
======================================================

This page builds PJSIP for Linux, macOS, other Unix systems such as FreeBSD, and embedded
Linux. It gives what is specific to these systems, and the commands of each build system;
the build systems themselves, with all their options, are described in
:doc:`/get-started/build-systems/gnu` and :doc:`/get-started/build-systems/cmake/index`.
:doc:`/get-started/guidelines-platform` lists which build system each platform supports.

There are three ways to build PJSIP here:

- :ref:`The GNU build <posix_gnu>`, ``./configure`` and ``make``. It works on every system
  on this page, including cross-compiling; pjproject's CI builds it on Linux and macOS.
- :ref:`CMake <posix_cmake>`, since release 2.16 (:pr:`4494`). pjproject's CI builds it on
  Linux and macOS; it is not validated on other Unix systems or for cross-compiling.
- On macOS, :doc:`framework`, experimental: a script that builds one fixed configuration
  into ``PJSIP.xcframework`` for an Xcode application.

The GNU build and CMake build the same libraries and applications; pick one of them. To
build the PJSUA2 binding for Python, Java or C#, see the page of the language:
:doc:`Python </get-started/python>`, :doc:`Java and Kotlin </get-started/java-kotlin>` or
:doc:`C# </get-started/csharp>`.

.. toctree::
   :hidden:

   framework

.. contents:: Table of Contents
    :depth: 2


Requirements
------------

- A C compiler, and a C++ compiler that supports C++11 or later for PJSUA2: GCC or Clang,
  or Apple Clang on macOS (Xcode or its command line tools).
- For the GNU build, GNU make. On FreeBSD and other BSD systems, it is installed as
  ``gmake``: use ``gmake`` wherever this page says ``make``.
- For CMake, CMake 3.28 or later, and Make or Ninja.
- pkg-config, which both builds use to find some libraries, such as FFmpeg.
- Optional, used when found:

  - On Linux, ALSA for the sound device; see :ref:`alsa`.
  - An SSL library for TLS and SRTP keying, such as OpenSSL or GnuTLS; on macOS,
    Apple's native SSL can be used instead: the Network framework, which needs the
    ``select`` I/O queue, with ``./configure --enable-apple-ssl``, or Secure Transport,
    deprecated by Apple, with ``--enable-darwin-ssl``, in pjproject ``master`` after 2.18
    (:pr:`5476`). See :doc:`/guides/security/ssl-tls`.
  - Other libraries, such as Opus, listed by ``./configure --help`` and in
    :doc:`/get-started/build-systems/cmake/options`.

On Debian and Ubuntu, the tools and the commonly wanted libraries (``cmake`` and
``ninja-build`` are for CMake):

.. code-block:: shell

   sudo apt install build-essential pkg-config libasound2-dev libssl-dev uuid-dev \
        cmake ninja-build

For Opus, add ``libopus-dev``; for UPnP, ``libupnp-dev``.

On macOS, with `Homebrew <https://brew.sh/>`__:

.. code-block:: shell

   brew install pkg-config openssl@3 cmake ninja

For Opus, add ``opus``. If Homebrew's OpenSSL is not found, see
:ref:`posix_cmake_tls` for CMake, and ``--with-ssl`` in
:doc:`/get-started/build-systems/gnu` for the GNU build. On an Intel Mac, Homebrew builds
most of these from source, which takes longer.


Video
-----

Video needs these libraries, which both builds use when they find them:

- `SDL <https://www.libsdl.org/>`__ version 2, for the video windows.
- For format conversion: libyuv, bundled in :sourcedir:`third_party/yuv` and built by
  default (see :ref:`guide_libyuv`), or :ref:`FFmpeg <ffmpeg>`.
- Video codecs:

  - H.264: :ref:`openh264`, :ref:`FFmpeg <ffmpeg>`, or on macOS VideoToolbox.
  - H.263: :ref:`FFmpeg <ffmpeg>`.
  - VP8 and VP9: :ref:`libvpx`.

- Cameras: on Linux, Video4Linux2; on macOS, AVFoundation, with Metal for rendering, both
  part of macOS.

On Debian and Ubuntu, add ``libsdl2-dev``, ``libv4l-dev``, ``libopenh264-dev`` and
``libvpx-dev``; with Homebrew, ``sdl2`` and ``libvpx``.

With the GNU build, video is off in the library even when ``configure`` finds these
libraries. Turn it on in :ref:`config_site.h`, and on macOS the VideoToolbox H.264 codec
too:

.. code-block:: c

   #define PJMEDIA_HAS_VIDEO 1
   #define PJMEDIA_HAS_VID_TOOLBOX_CODEC 1    /* macOS */

With CMake, video is on by default, VideoToolbox included on macOS, and
``-DPJMEDIA_WITH_VIDEO=OFF`` turns it off; nothing goes in ``config_site.h``.

The :source:`vidgui <pjsip-apps/src/vidgui/>` sample, a video GUI for pjsua, needs the
GNU build and `Qt <https://www.qt.io/>`__; without it, the pjsua console application has
video too. For using video, see :doc:`/pjsua2/using/media_video` and
:ref:`video_guide_toc`.


.. _posix_gnu:
.. _configure:

With the GNU build
------------------

In the top directory of pjproject:

.. code-block:: shell

   ./configure
   make -j4

Without options, ``configure`` builds every feature whose libraries it finds, in release
mode (``-O2``). Read its output: it says which SSL library, sound device backend and video
libraries it found. Options turn features off or on, and say where libraries are;
``./configure --help`` lists them, and they vary between versions. For example, to build without video and with OpenSSL
from ``/opt/openssl``:

.. code-block:: shell

   ./configure --disable-video --with-ssl=/opt/openssl

and for a debug build:

.. code-block:: shell

   ./configure CFLAGS="-g -O0"

``make`` builds the libraries, the applications, such as pjsua in ``pjsip-apps/bin``, and
the samples. After running ``configure`` again, or changing ``config_site.h``, run
``make clean`` first. ``make install`` installs the headers, the libraries and
``libpjproject.pc`` under the prefix, ``/usr/local`` unless ``configure`` was given
``--prefix=DIR``.

.. _posix_openssl:

:doc:`/get-started/build-systems/gnu` describes the options, ``config_site.h`` and
``user.mak``, the make targets and installing. For TLS, see
:doc:`/guides/security/ssl-tls`.


.. _posix_cmake:

With CMake
----------

In the top directory of pjproject:

.. code-block:: shell

   cmake -B cmake-build
   cmake --build cmake-build -j

Do not name the build directory ``build``: :sourcedir:`build` is a source directory of
pjproject. The libraries go in the build directory, such as
``cmake-build/pjlib/lib/libpj.a``, and the applications in
``cmake-build/pjsip-apps/bin``.

Without a build type, the libraries are built with ``-O2`` and assertions, as with the
GNU build; ``-DCMAKE_BUILD_TYPE=Debug`` builds a debug version. Options are given as
``-D<option>=<value>``; ``cmake -LH -N cmake-build`` lists them. For example, to use the
system's native I/O queue instead of ``select``:

.. code-block:: shell

   cmake -B cmake-build -DPJLIB_WITH_IOQUEUE=epoll     # Linux
   cmake -B cmake-build -DPJLIB_WITH_IOQUEUE=kqueue    # macOS

``cmake --install cmake-build --prefix /opt/pjsip`` installs PJSIP, with a pkg-config file
and a CMake package for ``find_package(Pj)``.

Libraries are searched in the standard locations, and in the prefixes of the directories
on ``PATH``, which is how Homebrew's are found. For one in another location, give its
prefix in ``CMAKE_PREFIX_PATH`` or ``<Package>_ROOT``, such as ``-DSDL2_ROOT=/opt/sdl2``.
A library that is not found is left out: its line in the output says
``Checking if ... is available - no``.

:doc:`/get-started/build-systems/cmake/build_instructions` describes the options,
``config_site.h`` with CMake, tests, installing, and the CMake equivalent of each
``./configure`` option; :doc:`/get-started/build-systems/cmake/options` lists the
options.

.. _posix_cmake_tls:

TLS with CMake
~~~~~~~~~~~~~~

By default, the first SSL library found is used: OpenSSL, then GnuTLS, then Mbed TLS;
without any, PJSIP is built without TLS. The output says which:

.. code-block:: text

   -- [pjlib] SSL backend: openssl

``PJLIB_WITH_SSL`` chooses the backend; configuring then stops if it cannot be used.
Homebrew's ``openssl@3`` is found when Homebrew has linked it into its prefix. If it is not
found, point at it:

.. code-block:: shell

   cmake -B cmake-build -DOPENSSL_ROOT_DIR="$(brew --prefix openssl@3)"

On macOS, ``-DPJLIB_WITH_SSL=apple`` uses Apple's Network framework instead, which needs
no SSL library; it works only with the default ``select`` I/O queue. See
:doc:`/guides/security/ssl-tls` for the backends.


Building for the other Mac architecture
---------------------------------------

To build for Intel (``x86_64``) on Apple Silicon, or for Apple Silicon (``arm64``) on
Intel, with the GNU build:

.. code-block:: shell

   CFLAGS="-arch x86_64" LDFLAGS="-arch x86_64" ./configure --host=x86_64-apple-darwin
   CFLAGS="-arch arm64" LDFLAGS="-arch arm64" ./configure --host=arm-apple-darwin

and with CMake, which needs no toolchain file:

.. code-block:: shell

   cmake -B cmake-x86_64 -DCMAKE_OSX_ARCHITECTURES=x86_64
   cmake -B cmake-arm64 -DCMAKE_OSX_ARCHITECTURES=arm64

CMake also builds both at once, a universal binary:

.. code-block:: shell

   cmake -B cmake-universal "-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64" -DPJLIB_WITH_SSL=apple

Homebrew's libraries on Apple Silicon are built for ``arm64`` only, so a build for
``x86_64`` or a universal one leaves them out, OpenSSL included: use
``-DPJLIB_WITH_SSL=apple`` for TLS, or libraries built for the other architecture. In a
universal build, the bundled WebRTC echo canceller is left out too, with a ``[!]`` line.


Cross-compiling
---------------

To build for another system, such as embedded Linux or RTEMS, use the GNU build: give the
target with ``--host``, with the cross-compiler in the ``PATH``:

.. code-block:: shell

   ./configure --host=arm-linux-gnueabihf

Cross-compiling is tested less often than native builds: check in ``configure``'s output
that it found what the target has. CMake cross-compiles with a toolchain file
(``-DCMAKE_TOOLCHAIN_FILE=...``), but this is not validated. To port PJSIP to a new
platform, see :doc:`/guides/porting/index`.


Next
----

:doc:`using` builds an application with PJSIP, installed or not.
