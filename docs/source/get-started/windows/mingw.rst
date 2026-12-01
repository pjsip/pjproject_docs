Building PJSIP with MinGW-w64
=============================

For the CMake build with MinGW-w64, see :ref:`cmake_windows_mingw`.
Please see issue :pr:`2598` for more information.

Note that video feature is currently only supported on Microsoft 
Visual Studio build tools because some video components, 
e.g: **DirectShow** video capture device, can only be built using 
Visual Studio and Windows SDK.
