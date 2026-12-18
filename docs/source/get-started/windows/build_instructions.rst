Building PJSIP for Windows
==========================

There are two ways to build PJSIP for Windows with Microsoft Visual Studio:

.. toctree::
   :maxdepth: 1

   build_vs
   Build with CMake <build_cmake>

* :doc:`build_vs` uses the solution files shipped in pjproject, e.g. ``pjproject-vs14.sln``. It
  is the established way, covers the 32-bit, x64 and ARM64 targets, and is what the rest of this
  guide was written with. Since release 2.18, Visual Studio 2015 to 2019 are deprecated, and
  Visual Studio 2005 to 2012 are no longer supported.
* :doc:`build_cmake` uses CMake to generate a Visual Studio solution and build it. It is newer,
  tested on x64 with Visual Studio 2022; see :doc:`/get-started/build-systems/cmake/index`.

Both build the same libraries and applications from source; pick one.

.. note::

   For building with MinGW-w64, see :any:`/get-started/windows/mingw`.

To build the PJSUA2 binding for Python, Java or C#, see the page of the language:
:doc:`Python </get-started/python>`,
:doc:`Java and Kotlin </get-started/java-kotlin>` or :doc:`C# </get-started/csharp>`.
