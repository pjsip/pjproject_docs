PJSIP Target and Build Platforms
================================

This page lists the platforms PJSIP runs on and how to build it for each. The **target
platform** is where the application runs. The **build platform** is the machine where
PJSIP is compiled: the same machine for a desktop target, another one when
cross-compiling for a phone or an embedded board. A **build system** does the build:
the GNU build (``configure`` and ``make``), CMake, the Visual Studio solution, or Zephyr's
own build. The pages for each build system are under :doc:`/get-started/build-systems/index`.

The facts here are for pjproject ``master`` as of December 1, 2026. The CMake build of
each target, the XCFrameworks and the Android Archive (AAR) are available since release
2.18; Zephyr RTOS (:pr:`5406`) is in pjproject ``master`` after 2.18, not yet in a
release.


Target platforms
----------------

"CI" marks a build that pjproject's continuous integration runs on every change; the others
are maintained but not built by CI.

.. list-table::
   :header-rows: 1
   :widths: 13 13 42 32
   :class: fixed-widths

   * - Target
     - Built on
     - Build systems
     - Platform Guide
   * - Android
     - Linux, macOS
     - - :doc:`GNU </get-started/build-systems/gnu>` (``configure-android``)
       - :doc:`CMake </get-started/build-systems/cmake/index>` (CI)
       - :doc:`AAR script </get-started/android/aar>` (experimental)
     - :doc:`/get-started/android/index`
   * - iOS
     - macOS, with Xcode
     - - :doc:`GNU </get-started/build-systems/gnu>` (``configure-iphone``)
       - :doc:`CMake </get-started/build-systems/cmake/index>`
       - no build: the prebuilt :doc:`XCFramework </get-started/ios/framework>`
     - :doc:`/get-started/ios/index`
   * - macOS
     - macOS
     - - :doc:`GNU </get-started/build-systems/gnu>` (CI)
       - :doc:`CMake </get-started/build-systems/cmake/index>` (CI)
       - :doc:`XCFramework script </get-started/posix/framework>` (experimental)
     - :doc:`/get-started/posix/index`
   * - Linux
     - Linux
     - - :doc:`GNU </get-started/build-systems/gnu>` (CI)
       - :doc:`CMake </get-started/build-systems/cmake/index>` (CI)
     - :doc:`/get-started/posix/index`
   * - Embedded Linux
     - Linux, cross-compiling
     - - :doc:`GNU </get-started/build-systems/gnu>` (``configure --host``)
       - :doc:`CMake </get-started/build-systems/cmake/index>` with a toolchain file (not validated)
     - :doc:`/get-started/posix/index`
   * - Other Unix: FreeBSD, OpenBSD, Solaris
     - the target itself
     - - :doc:`GNU </get-started/build-systems/gnu>`
       - :doc:`CMake </get-started/build-systems/cmake/index>` (not validated)
     - :doc:`/get-started/posix/index`
   * - Windows
     - Windows
     - - :doc:`Visual Studio solution </get-started/build-systems/visual-studio>` (CI), for
         Win32, x64 and ARM64
       - :doc:`CMake </get-started/build-systems/cmake/index>` with Visual Studio 2022 (CI, x64
         and Win32)
       - :doc:`MinGW-w64 </get-started/windows/mingw>` in MSYS2, with CMake (CI) or GNU
     - :doc:`/get-started/windows/index`
   * - Zephyr RTOS
     - Linux (the guide's steps are for Ubuntu)
     - - :doc:`Zephyr's build </get-started/zephyr/setup>` (``west`` and CMake), with
         pjproject as a Zephyr module (CI)
     - :doc:`/get-started/zephyr/index`

Notes for each target:

- **Android:** an application uses PJSUA2 from Java or Kotlin, through the JNI binding
  the build generates, or from C# with .NET MAUI (sample in
  :sourcedir:`pjsip-apps/src/swig/csharp/pjsua2maui`). Audio goes through Android's Java audio API
  (JNI), the default, or through Oboe or OpenSL ES when enabled. Check the audio quality and the echo canceller on the devices you support: they
  vary from one device to another.
- **iOS:** to receive calls in the background, an application uses PushKit and CallKit;
  see :doc:`/get-started/ios/push-notifications`. A phone changes networks often, so
  handle IP address changes (:doc:`/guides/network/ip-address-change`). TLS can use
  Apple's Network framework, with no OpenSSL to build; see :ref:`guide_ssl`.
- **macOS:** CMake can generate an Xcode project (``-G Xcode``), and the XCFramework
  packages PJSIP for an Xcode application.
- **Linux:** the GNU build uses the native ALSA sound device backend when the ALSA
  development headers are installed, and the null sound device when they are not.
  PortAudio is used only when given with ``--with-external-pa``.
- **Embedded Linux:** the same as Linux, cross-compiled. The sound device is usually the
  weak point: many boards have high audio jitter and latency, which add to the delay and
  weaken the echo canceller. Prefer ALSA.
- **Other Unix:** PJSIP has been run on FreeBSD, OpenBSD and Solaris, sometimes with small
  fixes. No CI covers them. The GNU build finds no sound device backend there unless ALSA
  is installed, so give it PortAudio with ``--with-external-pa``.
- **Windows:** the Visual Studio solution, ``pjproject-vs14.sln``, is for Visual Studio
  2022. Since release 2.18, Visual Studio 2015 to 2019 are deprecated, and Visual Studio
  2005 to 2012 are no longer supported. Video needs a Visual Studio build: the DirectShow
  capture device does not build with MinGW-w64.
- **Zephyr RTOS:** pjproject builds as a Zephyr module, configured through Kconfig and
  ``config_site.h``, and is tested on native_sim, on a Cortex-M33 under QEMU and on the
  NUCLEO-H563ZI board, with registration, up to four concurrent calls, SIP over UDP or
  TLS, G.711 or G.722, and SDES-SRTP (in pjproject ``master`` after 2.18, :pr:`5406`). There is no Zephyr sound device
  backend.


Build platforms
---------------

What each build machine can build:

- **Linux:** Linux and embedded Linux, with the GNU build or CMake; Android, with the GNU
  build, CMake or the AAR script; Zephyr RTOS.
- **macOS:** macOS, with the GNU build, CMake or the XCFramework script; iOS, with the GNU
  build or CMake; Android, with the GNU build, CMake or the AAR script.
- **Windows:** Windows, with the Visual Studio solution, CMake, or MinGW-w64 in MSYS2.
- **Other Unix systems:** themselves, with the GNU build.


Other platforms
---------------

PJSIP is portable: the code that depends on the operating system is in PJLIB, and in
PJMEDIA's sound and video device backends. Users have run it on QNX and other POSIX
systems with the GNU build; these are not supported, and need a sound device backend for
their audio hardware. To port PJSIP to another operating system, or to a device with no
operating system, see :doc:`/guides/porting/index`: once ``pjlib-test`` passes, most of the
port is done.


No longer supported
-------------------

These platforms were supported in the past. Their guides were on the PJSIP trac wiki,
which is retired. The copies below, from the Internet Archive, are obsolete and kept for
reference only:

- Symbian: https://web.archive.org/web/20240715212708/https://trac.pjsip.org/repos/wiki/Getting-Started/Symbian
- BlackBerry 10, supported from release 2.2: https://web.archive.org/web/20241104040322/https://trac.pjsip.org/repos/wiki/Getting-Started/BB10
- Windows Mobile, based on Windows CE: https://web.archive.org/web/20240715233544/https://trac.pjsip.org/repos/wiki/Getting-Started/Windows-Mobile
