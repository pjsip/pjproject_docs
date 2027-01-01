Building PJSIP for Windows with Visual Studio
=============================================

This page builds PJSIP with the Visual Studio solution shipped in pjproject,
``pjproject-vs14.sln``. The requirements, the C run-time library, and the SSL and video libraries
are in :doc:`build_instructions`. The solution's projects, configurations and output names are
in :doc:`/get-started/build-systems/visual-studio`. See :doc:`build_cmake` for the CMake
alternative.

.. contents:: Table of Contents
   :depth: 2
   :local:


Preparation
-----------

#. :doc:`Get the source code </get-started/getting>`.
#. Create ``pjlib/include/pj/config_site.h``, even empty, and put PJSIP's settings in it; see
   :ref:`config_site.h`. The solution does not create it, and the build fails without it.


.. _windows_vs_lib_dirs:

Adding the directories of other libraries
-----------------------------------------

The solution does not know where libraries such as OpenSSL, SDL 2 or OpenH264 are. Add their
``include`` directories to the include path and their library directories to the library path,
in one of these ways:

- In the per-user property sheet, ``%LOCALAPPDATA%\Microsoft\MSBuild\v4.0\Microsoft.Cpp.x64.user.props``
  (``Win32`` and ``ARM64`` have their own), which every project of the solution imports. It
  applies to every Visual Studio project of the user. For example, for SDL 2 and OpenH264 in
  ``C:\deps``:

  .. code-block:: xml

     <?xml version="1.0" encoding="utf-8"?>
     <Project xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
       <PropertyGroup>
         <IncludePath>C:\deps\SDL2-2.32.10\include;C:\deps\openh264\include;$(IncludePath)</IncludePath>
         <LibraryPath>C:\deps\SDL2-2.32.10\lib\x64;C:\deps\openh264\lib;$(LibraryPath)</LibraryPath>
       </PropertyGroup>
     </Project>

- In the *VC++ Directories* page of the properties of each project that needs them, for each
  configuration and platform.

PJSIP links the libraries it uses itself, with ``#pragma comment(lib, ...)``, so they need not
be added to the linker input. To link one in your project instead, for example as part of a
combined library, set its switch to 0 in ``config_site.h`` (since release 2.18):
``PJ_AUTO_LINK_SSL_LIBS``, ``PJMEDIA_AUTO_LINK_SDL_LIBS``, ``PJMEDIA_AUTO_LINK_OPENH264_LIBS``,
``PJMEDIA_AUTO_LINK_VPX_LIBS``, ``PJMEDIA_AUTO_LINK_OPUS_LIBS`` or
``PJMEDIA_AUTO_LINK_FFMPEG_LIBS``.


.. _windows_vs_tls:

Enabling TLS
------------

To use Windows' own Schannel, which needs no library, add to ``config_site.h``:

.. code-block:: c

   #define PJ_HAS_SSL_SOCK   1
   #define PJ_SSL_SOCK_IMP   PJ_SSL_SOCK_IMP_SCHANNEL

To use OpenSSL instead (see :ref:`windows_openssl`), add its ``include`` directory, for example
``C:\Program Files\OpenSSL-Win64\include``, and its library directory for the C run-time library
of the configuration, for example ``C:\Program Files\OpenSSL-Win64\lib\VC\x64\MD`` for
``Release``, as described :ref:`above <windows_vs_lib_dirs>`. Then add to ``config_site.h``:

.. code-block:: c

   #define PJ_HAS_SSL_SOCK   1

OpenSSL is the default backend when ``PJ_HAS_SSL_SOCK`` is set. PJSIP links ``libssl`` and
``libcrypto`` (``ssleay32`` and ``libeay32`` before OpenSSL 1.1). See
:doc:`/guides/security/ssl-tls` for using TLS.


.. _windows_vs_video:

Enabling video
--------------

Get the video libraries, see :ref:`windows_video`, and add the directories of SDL 2 and of the
codec libraries, as described :ref:`above <windows_vs_lib_dirs>`. Then add to ``config_site.h``:

.. code-block:: c

   #define PJMEDIA_HAS_VIDEO             1
   #define PJMEDIA_HAS_OPENH264_CODEC    1
   #define PJMEDIA_HAS_LIBYUV            1
   #define PJMEDIA_VIDEO_DEV_HAS_SDL     1
   #define PJMEDIA_VIDEO_DEV_HAS_DSHOW   1

DirectShow and libyuv are built by the solution, by its ``libbaseclasses`` and ``libyuv``
projects. For libvpx, add:

.. code-block:: c

   #define PJMEDIA_HAS_VPX_CODEC         1    /* VP8 */
   #define PJMEDIA_HAS_VPX_CODEC_VP9     1    /* and VP9 */

For FFmpeg, add:

.. code-block:: c

   #define PJMEDIA_HAS_FFMPEG            1

To run the applications, put the directories of ``SDL2.dll`` and OpenH264's DLL on ``PATH``.


Building
--------

In Visual Studio:

#. Open ``pjproject-vs14.sln``.
#. Set ``pjsua`` as the startup project.
#. Select the platform: ``Win32``, ``x64`` or ``ARM64``.
#. Select the configuration. ``Debug`` and ``Release`` differ in the C run-time library too
   (``/MTd`` and ``/MD``); for an application, choose the one that matches its run-time library,
   see :ref:`windows_crt`.
#. Build. This builds ``pjsua`` and the libraries it needs.

Or from a *Developer PowerShell for VS 2022*, in the top directory of pjproject:

.. code-block:: powershell

   > msbuild pjproject-vs14.sln /t:pjsua /p:Configuration=Release /p:Platform=x64 /m

``pjsua`` goes in ``pjsip-apps\bin``, for example ``pjsua-x86_64-x64-vc14-Release.exe``, and the
libraries in the ``lib`` directory of each library. The ``libpjproject`` project, built with
``pjsua``, combines them into one, for example ``lib\libpjproject-x86_64-x64-vc14-Release.lib``.
See :doc:`/get-started/build-systems/visual-studio` for the other configurations and the output
names.

PJSIP has no DLL projects for Windows; to build PJSIP as a DLL, see
:doc:`Building Dynamic Link Libraries </api/generated/pjlib/group/group__pj__dll__target>`.


Building the samples
--------------------

Build the ``samples`` project the same way. The sample programs go in
``pjsip-apps\bin\samples\<target>``, for example ``pjsip-apps\bin\samples\x86_64-x64-vc14-release``.

The samples are built with a makefile, so they cannot be debugged in Visual Studio directly. To
debug one, edit :source:`pjsip-apps/src/samples/debug.cpp` to include the sample's source file,
and build and debug the ``sample_debug`` project.
