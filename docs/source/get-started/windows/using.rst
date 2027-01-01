Using PJSIP in Windows applications
=====================================================

These steps use the libraries built with :doc:`build_vs`. For the libraries built with
:doc:`build_cmake`, see :doc:`/get-started/build-systems/cmake/using`; for MinGW-w64, see
:doc:`mingw`.

#. Put these include directories in the include search path of your project:

   * pjlib/include
   * pjlib-util/include
   * pjnath/include
   * pjmedia/include
   * pjsip/include

#. Put the combined library directory **lib**, in the top directory of pjproject, in the library
   search path.
#. Include the PJSIP header files that the application uses. For example, these include all the
   APIs:

   .. code-block:: c

      #include <pjlib.h>
      #include <pjlib-util.h>
      #include <pjnath.h>
      #include <pjsip.h>
      #include <pjsip_ua.h>
      #include <pjsip_simple.h>
      #include <pjsua-lib/pjsua.h>
      #include <pjmedia.h>
      #include <pjmedia-codec.h>

   The documentation of each library says which header file declares its APIs. A PJSUA2
   program includes ``<pjsua2.hpp>`` instead; ``libpjproject`` contains PJSUA2 too.

#. Link with ``libpjproject``, which combines all the PJSIP libraries. Its name has the target
   and the configuration added, for example ``libpjproject-x86_64-x64-vc14-Release.lib``.

#. Build the application with the same C run-time library as PJSIP, for example ``/MTd`` for
   PJSIP's ``Debug`` configuration; see :ref:`windows_crt`.

#. Link with the system libraries, as the ``pjsua`` project does: ws2_32.lib, mswsock.lib,
   iphlpapi.lib, netapi32.lib, ole32.lib, user32.lib, gdi32.lib, advapi32.lib, dsound.lib,
   dxguid.lib. PJSIP links the SSL and video libraries it was built with by itself, with
   ``#pragma comment(lib, ...)``; their library directories must be in the library search path
   (see :ref:`windows_vs_lib_dirs`).

#. To use video, see :any:`/pjsua2/using/media_video` and the pages under
   :ref:`video_guide_toc`.
