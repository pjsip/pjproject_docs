Windows
*****************************************

This section builds PJSIP for Windows desktop applications, 32-bit (Win32), x64 and
ARM64, and shows how to use the libraries in an application, and common issues.

.. toctree::
   :maxdepth: 1
   :caption: Table of Contents

   Building PJSIP <build_instructions>
   MinGW-w64 <mingw>
   Using PJSIP <using>
   Common issues <issues>


Build platforms
---------------

PJSIP for Windows is built on Windows. There are three ways to build it:

- the Visual Studio solution, ``pjproject-vs14.sln``, for Visual Studio 2022, for Win32,
  x64 and ARM64 (:doc:`build_vs`); pjproject's CI builds it,
- CMake with Visual Studio 2022, since release 2.18 (:doc:`build_cmake`); pjproject's CI
  builds it for x64, and the 32-bit and ARM64 builds are not validated,
- MinGW-w64 in MSYS2, with the GNU build or CMake (:doc:`mingw`); pjproject's CI builds
  it with CMake. Video needs Visual Studio: the DirectShow capture device does not build
  with MinGW-w64.

All the target and build platforms are in :doc:`/get-started/guidelines-platform`.
