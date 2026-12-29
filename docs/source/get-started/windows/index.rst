PJSIP on Windows
****************

This section builds PJSIP for Windows desktop applications, 32-bit (Win32), x64 and
ARM64, and shows how to use the libraries in an application, and common issues.

.. toctree::
   :maxdepth: 1
   :caption: Table of Contents

   Building PJSIP <build_instructions>
   Using PJSIP <using>
   Common issues <issues>


Build platforms
---------------

PJSIP for Windows is built on Windows. There are three ways to build it:

- the Visual Studio solution, ``pjproject-vs14.sln``, for Visual Studio 2022, for Win32,
  x64 and ARM64 (:doc:`build_vs`). pjproject's CI tests it on Win32, and on x64 in one
  job; the ARM64 build is not tested.
- CMake with Visual Studio 2022, since release 2.18 (:doc:`build_cmake`). pjproject's CI
  tests it on x64; the 32-bit and ARM64 builds are not tested.
- MinGW-w64 in MSYS2, with CMake or the GNU build (:doc:`mingw`). pjproject's CI tests
  the CMake build (UCRT64); the GNU build is not tested. Video needs Visual Studio: the
  DirectShow capture device does not build with MinGW-w64.

All the target and build platforms are in :doc:`/get-started/guidelines-platform`.
