Building PJSIP for Windows
==========================

This section builds PJSIP for Windows desktop applications. There are three ways to build it:

.. toctree::
   :maxdepth: 1
   :hidden:

   Visual Studio solution <build_vs>
   CMake <build_cmake>
   MinGW-w64 <mingw>

* :doc:`build_vs` uses the solution file shipped in pjproject, ``pjproject-vs14.sln``. It is
  the established way, and covers the 32-bit (``Win32``), ``x64`` and ``ARM64`` platforms. See
  :doc:`/get-started/build-systems/visual-studio`.
* :doc:`build_cmake` uses CMake to generate a Visual Studio solution and build it, since
  release 2.18. It is tested on ``x64`` and built for ``Win32``; see
  :doc:`/get-started/build-systems/cmake/index`.
* :doc:`mingw` builds with GCC in MSYS2, with CMake or the GNU build, without Visual Studio.
  It takes OpenSSL, SDL 2 and the other libraries from MSYS2's packages.

All three build the libraries and applications from source; pick one. ``config_site.h``, below,
applies to all three. The requirements, the C run-time library, TLS and video apply to the two
Visual Studio builds, and the page of each says how to turn TLS and video on with it; MinGW-w64
covers them on its own page.

To build the PJSUA2 binding for Python, Java or C#, see the page of the language:
:doc:`Python </get-started/python>`, :doc:`Java and Kotlin </get-started/java-kotlin>` or
:doc:`C# </get-started/csharp>`.

.. contents:: Table of Contents
   :depth: 2
   :local:


Requirements
------------

For the two Visual Studio builds:

- A Windows version that Visual Studio 2022 supports, such as Windows 10 or 11.
- **Visual Studio 2022**, any edition, with the **Desktop development with C++** workload,
  which includes the Windows SDK. For CMake, the *Build Tools for Visual Studio 2022* are
  enough.
- The PJSIP source, see :doc:`/get-started/getting`.

Visual Studio 2015 to 2019 are deprecated since release 2.18: they open the same solution, but
are no longer tested. Visual Studio 2005 to 2012 are no longer supported; see
:doc:`/get-started/build-systems/visual-studio`.

Windows on ARM (``ARM64``) is supported since release 2.12 (:pr:`2807`), with the Visual Studio
solution. Building for it needs the Visual Studio component *MSVC v143 - VS 2022 C++ ARM64/ARM64EC
build tools* (Visual Studio Installer, *Individual components*), and the libraries it uses, such
as OpenSSL, built for ARM64.


.. _windows_crt:

The C run-time library
----------------------

This applies to the two Visual Studio builds. An application, PJSIP, and every static library
they link, such as OpenSSL's or libvpx's, must use the same C run-time library: the static one
(``/MT``, or ``/MTd`` for debug) or the DLL (``/MD``, ``/MDd``). A mismatch fails at link time.
A C++ program, such as one on PJSUA2, gets ``LNK2038`` (*mismatch detected for
'RuntimeLibrary'*); a C program gets unresolved symbols of the run-time library, such as
``__imp_isdigit`` (``LNK2001``, ``LNK2019``), with the warning ``LNK4098`` (*defaultlib ...
conflicts with use of other libs*). A library used as a DLL, through its import library, such as
SDL 2 or OpenH264 built as below, is not affected.

The two builds differ in their defaults: the solution's ``Debug`` configuration uses ``/MTd``,
CMake's uses ``/MDd``. See the configurations of the solution in
:doc:`/get-started/build-systems/visual-studio`, and :ref:`the C runtime with CMake
<windows_cmake_crt>`.


``config_site.h``
-----------------

PJSIP's compile-time settings go in ``pjlib/include/pj/config_site.h``; see :ref:`config_site.h`.
The Visual Studio solution needs the file: create it before building, even empty. CMake and the
GNU build create an empty one if it is missing. CMake has options for many settings, which must
then not also be set in the file; see :ref:`windows_cmake_config_site`.


.. _windows_openssl:

TLS
---

TLS needs an SSL backend (see :doc:`/guides/security/ssl-tls`). With the two Visual Studio
builds, there are two common choices:

- **Schannel**, the TLS of Windows itself, since release 2.15 (:pr:`3867`). It needs no library.
- **OpenSSL**, from the `Win64 OpenSSL <https://slproweb.com/products/Win32OpenSSL.html>`__
  installer. Install the full package, not the "Light" one, which has no headers, for example
  with winget:

  .. code-block:: powershell

     > winget install --id ShiningLight.OpenSSL.Dev --exact

  The installer asks for administrator rights, for itself and for the Visual C++
  Redistributable it needs; approve the prompts. OpenSSL goes in
  ``C:\Program Files\OpenSSL-Win64``: the headers in ``include``, the libraries ``libssl`` and
  ``libcrypto`` in ``lib\VC\x64``, in one directory per C run-time library (``MD``, ``MDd``,
  ``MT``, ``MTd``), and the DLLs in ``bin``. By default, the installer also copies the DLLs to
  the Windows system directory, where applications find them; otherwise, put ``bin`` on
  ``PATH`` to run an application.

To turn TLS on, see :ref:`windows_vs_tls` for the Visual Studio solution, and
:ref:`windows_cmake_tls` for CMake.


.. _windows_video:

Video
-----

For the two Visual Studio builds, video uses these components (for MinGW-w64, see
:doc:`mingw`):

- **DirectShow**, for camera capture. It is part of the Windows SDK, and the DirectShow base
  classes it needs are bundled in :source:`third_party/BaseClasses`.
- **SDL 2**, for rendering. Get the ``SDL2-devel-<version>-VC.zip`` package from the
  `SDL releases <https://github.com/libsdl-org/SDL/releases>`__ and unpack it, for example to
  ``C:\deps``: it has the headers in ``include``, and ``SDL2.lib`` and ``SDL2.dll`` in
  ``lib\x64`` (``lib\x86`` for 32-bit).
- **libyuv**, for format conversion. It is bundled in :source:`third_party/yuv`; see
  :ref:`libyuv <guide_libyuv>`.
- At least one video codec:

  - H.264 with OpenH264 (recommended), see :ref:`windows_openh264` below;
  - VP8 and VP9 with libvpx, see :ref:`windows_libvpx` below;
  - H.263 and H.264 with FFmpeg, see :ref:`ffmpeg_windows` below.

To run an application, the DLLs it uses, such as ``SDL2.dll`` and OpenH264's, must be on
``PATH`` or next to the executable.

To turn video on, see :ref:`windows_vs_video` for the Visual Studio solution, and
:ref:`windows_cmake_video` for CMake. For using video, see :any:`/pjsua2/using/media_video` and
the pages under :ref:`video_guide_toc`.

The video GUI sample, :sourcedir:`pjsip-apps/src/vidgui`, also needs
`Qt <https://www.qt.io/>`__ and is built with Qt's ``qmake``. Without it, pjsua has video too.
On Windows, its ``vidgui.pro`` needs changes before it builds: it links
``libpjproject-i386-Win32-vc8-*.lib``, older than the solution's library names (see
:doc:`/get-started/build-systems/visual-studio`), and gives no include path for SDL 2's
``SDL.h``. With MinGW-w64, qmake also defines ``UNICODE``, which PJLIB supports only with
Visual Studio (*Implement Unicode string functions*).


.. _windows_openh264:

OpenH264
~~~~~~~~

Cisco's prebuilt OpenH264 for Windows is a DLL without headers or import library, so build
OpenH264 from source (see also :ref:`openh264`). Its build needs Meson, Ninja and
`NASM <https://www.nasm.us/>`__: install Meson and Ninja with ``py -m pip install meson ninja``,
and put the directory of ``nasm.exe``, from NASM's ``win64`` zip, on ``PATH``. Then, in a
*Developer PowerShell for VS 2022*:

.. code-block:: powershell

   > git clone -b v2.7.0 https://github.com/cisco/openh264.git
   > cd openh264
   > meson setup build --buildtype=release --prefix=C:/deps/openh264 -Dtests=disabled
   > meson install -C build

This installs the headers in ``C:\deps\openh264\include\wels``, the import library
``openh264.lib`` in ``lib``, and the DLL in ``bin``, named after the library's major version, for
example ``openh264-8.dll`` for 2.7.0.


.. _windows_libvpx:

libvpx
~~~~~~

`libvpx <https://www.webmproject.org/code/>`__ provides VP8 and VP9, supported since release 2.10
(:issue:`2253`; see :ref:`libvpx`). Build it in an MSYS console (see :doc:`mingw`), for example
for ``x64`` and Visual Studio 2022 (``./configure --help`` lists the other targets):

.. code-block:: shell

   $ ./configure --target=x86_64-win64-vs17 --disable-examples --disable-docs --disable-tools --enable-static --enable-vp8 --enable-vp9 --enable-static-msvcrt
   $ make

``make`` generates a Visual Studio solution; build the static library with it.
``--enable-static-msvcrt`` builds libvpx with the static C run-time library (``/MT``, ``/MTd``),
as the solution's ``Debug`` and ``*-Static`` configurations use. Leave it out for the DLL
run-time library, which the solution's ``Release`` and ``*-Dynamic`` configurations, and CMake,
use; see :ref:`windows_crt`.


.. _ffmpeg_windows:

FFmpeg
~~~~~~

FFmpeg provides format conversion and video manipulation, and the H.263-1998 codec, and the
H.264 codec together with libx264. If H.263 is not needed, libyuv and OpenH264 can be used
instead.

PJMEDIA supports FFmpeg version 2.8 or newer by default (see :issue:`1897`); older versions are
possible, see the issue.

- A binary distribution of FFmpeg with the development files (headers and import libraries),
  usually called a "shared" or "dev" build, may be used. It is not tested thoroughly.
- To build FFmpeg on Windows, use MSYS2 and MinGW-w64, in the UCRT64 shell; see :doc:`mingw`,
  and install ``make``, ``diffutils`` and ``mingw-w64-ucrt-x86_64-nasm`` too. To avoid
  problems, put the sources of libx264 and FFmpeg in directories without spaces. Then
  configure and build:

  .. code-block:: shell

     $ ./configure --enable-shared --disable-static
     $ make && make install

  For H.264, build `libx264 <https://www.videolan.org/developers/x264.html>`__ first, in the
  same shell:

  .. code-block:: shell

     $ ./configure --enable-static
     $ make && make install-lib-static

  This installs libx264 in ``/usr/local``, where the UCRT64 shell's ``pkg-config`` does not
  look, so configure FFmpeg with ``PKG_CONFIG_PATH`` set; without it, FFmpeg's ``configure``
  stops with *x264 not found using pkg-config*:

  .. code-block:: shell

     $ PKG_CONFIG_PATH=/usr/local/lib/pkgconfig:$PKG_CONFIG_PATH \
         ./configure --enable-shared --disable-static --enable-gpl --enable-libx264
     $ make && make install

  ``make install`` puts the headers in ``C:\msys64\usr\local\include``, and the DLLs, with an
  import library for Visual Studio for each (``avcodec.lib`` and so on), in
  ``C:\msys64\usr\local\bin``. Add these as the include and library directories (see
  :ref:`windows_vs_lib_dirs`), and :ref:`enable FFmpeg <windows_vs_video>` in
  ``config_site.h``. To run the application, put ``C:\msys64\usr\local\bin`` and
  ``C:\msys64\ucrt64\bin`` on ``PATH``: FFmpeg's DLLs need MinGW-w64's run-time DLLs, and the
  libraries that FFmpeg's ``configure`` found in MSYS2. Without them, the application does not
  start (status ``0xC0000135``, a DLL not found).

  This was tested with FFmpeg 9.1, libx264 0.165 and Visual Studio 2022, for x64.
