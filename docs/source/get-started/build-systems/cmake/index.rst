Building PJSIP with CMake
*************************

PJSIP can be built with CMake 3.28 or newer, as an alternative to the GNU
build (``./configure && make``) and the Visual Studio solution. The CMake
build also installs a ``find_package(Pj)`` package for use by other CMake
projects.

The status of CMake support per platform:

.. list-table::
   :header-rows: 1
   :widths: 35 20 45

   * - Platform
     - Status
     - Notes
   * - Linux x86_64
     - CI
     -
   * - macOS
     - CI
     - CI runs on Apple Silicon.
   * - Android (arm64-v8a, armeabi-v7a, x86_64, x86)
     - CI
     - Also builds the pjsua2 JNI bindings and the AAR.
   * - Windows x64, Visual Studio 2022
     - CI
     -
   * - Windows 32-bit (Win32), Visual Studio 2022
     - CI
     - Built and installed; the tests are not run.
   * - iOS (device, simulator)
     - Verified manually
     - Also used to build the PJSIP XCFramework.
   * - Windows, MinGW-w64 (MSYS2)
     - CI
     - CI runs in the UCRT64 environment.
   * - Other targets (BSD, RTEMS, other cross builds)
     - Not validated
     - Use the GNU build.

The GNU build, and on Windows the Visual Studio solution, remain the
reference builds.

.. note::

   iOS (:pr:`5263`), Android (:pr:`5270`) and Windows (:pr:`5295`) support
   are newer than 2.17. Use the master branch, or a later release.

.. toctree::
   :maxdepth: 1
   :caption: Table of Contents

   Build instructions <build_instructions>
   options
   Using PJSIP <using>
