Building PJSIP for Windows with MinGW-w64
=========================================

This page builds PJSIP with GCC from `MSYS2 <https://www.msys2.org/>`__'s MinGW-w64, without
Visual Studio, with CMake or with the GNU build. MinGW-w64 is supported since release 2.11
(:pr:`2598`), and video with it too (:pr:`2589`). :doc:`build_instructions` lists the other
ways to build PJSIP for Windows.

pjproject's CI tests the CMake build in the *UCRT64* environment, MSYS2's default; the GNU build
is not tested. The commands below are for UCRT64. In the *MINGW64* environment, the package
names start with ``mingw-w64-x86_64-`` instead; this has not been tested.

.. contents:: Table of Contents
   :depth: 2
   :local:


Requirements
------------

Install MSYS2, and open its *UCRT64* shell. Install the compiler and the build tools, with
OpenSSL for TLS:

.. code-block:: shell

   $ pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-cmake \
         mingw-w64-ucrt-x86_64-ninja mingw-w64-ucrt-x86_64-pkgconf \
         mingw-w64-ucrt-x86_64-openssl make

``make`` is for the GNU build only. For video rendering and the H.264 codec, also install SDL 2
and OpenH264:

.. code-block:: shell

   $ pacman -S --needed mingw-w64-ucrt-x86_64-SDL2 mingw-w64-ucrt-x86_64-openh264

Other libraries that PJSIP uses, such as Opus and libvpx, are packaged the same way, and found
the same way; this has not been tested, except for FFmpeg with CMake, below.

Get the PJSIP source (:doc:`/get-started/getting`), and run the commands below from its top
directory, in the UCRT64 shell. Both builds create an empty ``pjlib/include/pj/config_site.h`` if
it is missing; see :ref:`config_site.h`.


Building with CMake
-------------------

.. code-block:: shell

   $ cmake -B cmake-build -G Ninja -DCMAKE_BUILD_TYPE=Release
   $ cmake --build cmake-build

``pjsua`` goes in ``cmake-build/pjsip-apps/bin/pjsua.exe``, and the samples in
``cmake-build/pjsip-apps/bin/samples``. See :doc:`/get-started/build-systems/cmake/index` for
CMake in general, and :doc:`/get-started/build-systems/cmake/options` for the options.

By default:

- TLS uses OpenSSL. Schannel needs MSVC: ``-DPJLIB_WITH_SSL=schannel`` stops with an error.
- Video is on, with DirectShow capture. SDL 2 and OpenH264 are used if installed. Check the
  output of ``cmake``:

  .. code-block::

     -- [pjlib] SSL backend: openssl
     -- [pjmedia] Checking if OpenH264 is available - yes (PJMEDIA_WITH_OPEN_H264_CODEC)
     -- [pjmedia] Checking if SDL2 is available - yes (PJMEDIA_WITH_VIDEODEV_SDL)

- The bundled WebRTC AEC is built. WebRTC AEC3 cannot be built with MinGW-w64.

With FFmpeg (``pacman -S mingw-w64-ucrt-x86_64-ffmpeg``), CMake also builds the FFmpeg capture
device, which does not compile with MinGW-w64's GCC (*incompatible pointer type* in
``ffmpeg_dev.c``). Turn it off; FFmpeg's codecs are still built:

.. code-block:: shell

   $ cmake -B cmake-build -G Ninja -DCMAKE_BUILD_TYPE=Release -DPJMEDIA_WITH_VIDEODEV_FFMPEG=OFF

The package brings libx264 for H.264, and libvpx, which CMake then uses for VP8 and VP9.

The other Windows-native options of :doc:`build_cmake` (IOCP, WASAPI) are accepted too; they
have not been tested with MinGW-w64.


Building with the GNU build
---------------------------

.. code-block:: shell

   $ ./configure
   $ make

Video is off by default with MinGW-w64. To build it, with DirectShow capture, and with SDL 2 and
OpenH264 if installed:

.. code-block:: shell

   $ ./configure --enable-video
   $ make

``pjsua`` goes in ``pjsip-apps/bin``, as ``pjsua-x86_64-w64-mingw32.exe``, the samples in
``pjsip-apps/bin/samples/x86_64-w64-mingw32``, and the libraries in the ``lib`` directory of each
library, for example ``pjlib/lib/libpj-x86_64-w64-mingw32.a``. After changing the ``configure``
options, run ``make clean`` before ``make``. See :doc:`/get-started/build-systems/gnu` for the
GNU build in general.

.. note::

   With ``--enable-video`` and SDL 2 installed, the GNU build compiles every program with SDL's ``-Dmain=SDL_main`` and links it
   with ``SDL2main``. The C++ programs that use PJSUA2, ``pjsua2-test`` and the PJSUA2 samples,
   then fail to link with *undefined reference to 'SDL_main'*, and ``make`` stops there, before
   building ``pjsua``. The CMake build does not have this problem; use it for video with SDL.


Running pjsua
-------------

Run the programs from the UCRT64 shell, which puts the DLLs they use, from GCC, OpenSSL, SDL 2
and OpenH264, on ``PATH``:

.. code-block:: shell

   $ ./cmake-build/pjsip-apps/bin/pjsua.exe

To run them from elsewhere, put ``C:\msys64\ucrt64\bin`` on ``PATH``, or copy the DLLs next to
the executable.


Using PJSIP in your application
-------------------------------

Install the headers and the libraries, with ``cmake --install cmake-build --prefix <dir>`` or,
for the GNU build, with ``make install`` (see :doc:`/get-started/build-systems/gnu`). Both
install a pkg-config file, ``libpjproject.pc``, in ``<prefix>/lib/pkgconfig``; with the static
libraries, the default, build an application with:

.. code-block:: shell

   $ export PKG_CONFIG_PATH=<prefix>/lib/pkgconfig
   $ gcc -o myapp myapp.c $(pkg-config --static --cflags --libs libpjproject)

The CMake build also installs a CMake package, for ``find_package(Pj)``; see
:doc:`/get-started/build-systems/cmake/using`.
