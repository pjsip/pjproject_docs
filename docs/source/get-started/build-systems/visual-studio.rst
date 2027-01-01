Building PJSIP with Visual Studio
=================================

This page is the reference for the Visual Studio solution of PJSIP, on Windows: its
projects, configurations and platforms, and where the output goes. The steps are in
:doc:`/get-started/windows/build_vs`, and the SSL library and the video libraries in
:doc:`/get-started/windows/build_instructions`. CMake
can also generate a Visual Studio solution: see :doc:`/get-started/windows/build_cmake`.


The solution and Visual Studio versions
---------------------------------------

The solution is ``pjproject-vs14.sln``, in the top directory, for Visual Studio 2022 with
the "Desktop development with C++" workload. Since release 2.18, Visual Studio 2015 to 2019
are deprecated: they open the same solution but are no longer tested. The Visual Studio
2005 solution and Visual Studio 2005 to 2012 are no longer supported; use release 2.17 or
earlier for them.

The projects build with the ``v143`` toolset, Visual Studio 2022's. To use another, set
``BuildToolset`` in :source:`build/vs/pjproject-vs14-common-config.props`. The settings
shared by every project are in the property sheets in :sourcedir:`build/vs`.


Projects
--------

The solution has a project for each library, which builds a static library:

- PJLIB, PJLIB-UTIL and PJNATH: ``pjlib``, ``pjlib_util``, ``pjnath``.
- PJMEDIA: ``pjmedia``, ``pjmedia_codec``, ``pjmedia_audiodev``, ``pjmedia_videodev``.
- PJSIP: ``pjsip_core``, ``pjsip_ua``, ``pjsip_simple``, and the high-level APIs
  ``pjsua_lib`` (PJSUA-LIB) and ``pjsua2_lib`` (PJSUA2).
- The bundled third-party libraries, from :sourcedir:`third_party`: ``libsrtp``,
  ``libspeex``, ``libgsmcodec``, ``libilbccodec``, ``libg7221codec``, ``libresample``,
  ``libyuv``, ``libwebrtc``, ``libwebrtc_aec3``, ``libmilenage``, and
  ``libbaseclasses`` for the DirectShow video capture device.
- ``libpjproject``, which combines all the libraries into one, so that an application
  links one library.

And projects that use them:

- ``pjsua``, the reference application (:doc:`/samples/pjsua`), and ``pjsystest``, which
  tests the sound device and the system.
- ``samples``, which builds the samples in :sourcedir:`pjsip-apps/src/samples`, and
  ``sample_debug``, which builds one of them for debugging in the IDE: the sample that
  :source:`pjsip-apps/src/samples/debug.cpp` includes.
- The test programs of each library: ``pjlib_test``, ``pjlib_util_test``, ``pjnath_test``,
  ``pjmedia_test``, ``pjsip_test``, ``pjsua2_test``.
- The PJSUA2 bindings: ``swig_java_pjsua2`` and ``swig_csharp_pjsua2``, with the C#
  sample ``SimplePjsua2CS`` (:doc:`/get-started/java-kotlin`,
  :doc:`/get-started/csharp`).
- ``python_pjsua``, the old Python module on PJSUA-LIB, and the WinRT projects of pjsua
  for Windows Phone 8 and UWP.

Building a project builds the libraries it depends on.


Configurations and platforms
----------------------------

Each project has six configurations, which differ in optimization and in the C run-time
library they link:

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Configuration
     - Build
   * - ``Debug``, ``Debug-Static``
     - Debug, static run-time (``/MTd``)
   * - ``Debug-Dynamic``
     - Debug, run-time DLL (``/MDd``)
   * - ``Release``, ``Release-Dynamic``
     - Release, run-time DLL (``/MD``)
   * - ``Release-Static``
     - Release, static run-time (``/MT``)

An application and every library it links must use the same run-time library, so build
PJSIP in the configuration that matches the application, and build the other libraries
it uses, such as OpenSSL or libvpx, the same way.

The platforms are ``Win32`` (32-bit x86), ``x64`` and ``ARM64``; Windows on ARM was added
in 2.12 by :pr:`2807`.


Output
------

Each library goes in the ``lib`` directory of its library, and each program in the
``bin`` directory next to its project's ``build`` directory. The names carry the
library, the processor (``i386``, ``x86_64`` or ``ARM64``), the platform, ``vc14``
whatever the Visual Studio version, and the configuration. For example, for ``x64`` in
``Release``:

- ``pjsip/lib/pjsua-lib-x86_64-x64-vc14-Release.lib``, PJSUA-LIB,
- ``lib/libpjproject-x86_64-x64-vc14-Release.lib``, the combined library, in the top
  directory's ``lib``,
- ``pjsip-apps/bin/pjsua-x86_64-x64-vc14-Release.exe``.

The intermediate files go in each project's ``output`` directory.


config_site.h
-------------

The library's compile-time settings go in ``pjlib/include/pj/config_site.h``; see
:ref:`config_site.h`. The Visual Studio build does not create it: create it before
building, even empty. The features that ``configure`` detects in the GNU build are
enabled there too: TLS and video, see :ref:`windows_vs_tls` and :ref:`windows_vs_video`.


Using PJSIP in your own project
-------------------------------

Add the ``include`` directories of the libraries to the include path, and the libraries,
or ``libpjproject`` alone, to the linker input, in the configuration that matches your
project's run-time library. :doc:`/get-started/windows/using` has the steps.
