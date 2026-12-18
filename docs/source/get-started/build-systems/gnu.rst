Building PJSIP with GNU Autoconf and Make
=========================================

This page is the reference for the GNU build of PJSIP (``./configure`` and ``make``), which
several target platforms use: Linux, macOS, other Unix systems, embedded Linux, Android,
iOS, and Windows with MinGW-w64. The steps for each target are in its section:
:doc:`/get-started/posix/build_gnu`, :doc:`/get-started/android/build_gnu`,
:doc:`/get-started/ios/build_gnu` and :doc:`/get-started/windows/mingw`. The facts here are
for pjproject ``master`` as of December 1, 2026; the release that added an option is given with it.


Requirements
------------

- A POSIX shell, and GNU make. On BSD systems, GNU make is usually installed as ``gmake``.
- A C compiler, and a C++ compiler for PJSUA2: GCC or Clang, or the target's own, such as
  the Android NDK's or Xcode's.
- pkg-config, to find some of the optional libraries, such as FFmpeg.
- The development files of the optional libraries to use: an SSL library for TLS and
  SRTP keying, Opus, the video libraries, and so on. ``configure`` uses each one it finds.


The configure scripts
---------------------

``configure`` runs ``aconfigure``, the autoconf script. The two other scripts set up the
compiler for a mobile target and then run ``aconfigure`` too, so all three take the same
options:

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Script
     - Target
   * - ``./configure``
     - The build machine itself: Linux, macOS, other Unix, MinGW-w64 in MSYS2. With
       ``--host``, a cross-compiling target such as embedded Linux.
   * - ``./configure-android``
     - Android, with the NDK given by the ``ANDROID_NDK_ROOT`` environment variable.
       ``TARGET_ABI`` selects the ABI (default ``arm64-v8a``) and ``APP_PLATFORM`` the API
       level (default: the NDK's minimum, raised to 23).
   * - ``./configure-iphone``
     - iOS, with Xcode's iOS SDK. ``ARCH`` selects the architecture (default
       ``-arch arm64``), ``MIN_IOS`` the minimum iOS version, ``IPHONESDK`` the SDK, and
       ``DEVPATH`` the platform directory of Xcode.

``./configure-android --help`` and ``./configure-iphone --help`` list their variables.
Standard autoconf variables set the compiler and its flags, for example
``./configure CFLAGS="-g"``; without ``CFLAGS``, C code builds with ``-O2``.

``configure`` writes ``build.mak``, which the makefiles include, and the headers
``pjlib/include/pj/compat/os_auto.h`` and ``m_auto.h``,
``pjmedia/include/pjmedia/config_auto.h``, ``pjmedia/include/pjmedia-codec/config_auto.h``
and ``pjsip/include/pjsip/sip_autoconf.h``. Read its output: it says which SSL
library, sound device backend and video libraries it found.


Options
-------

By default, ``configure`` builds every feature whose libraries it finds. Options turn a
feature off (``--disable-<feature>``), turn on one that is off by default
(``--enable-<feature>``), or say where a library is (``--with-<package>=DIR``). To list
them all, with what each does:

.. code-block:: shell

   ./configure --help

For example, to build shared libraries, without video, with OpenSSL from
``/opt/openssl``, and to install in ``/opt/pjsip``:

.. code-block:: shell

   ./configure --enable-shared --disable-video --with-ssl=/opt/openssl --prefix=/opt/pjsip

To cross-compile with ``configure``, give the target with ``--host``, such as
``--host=arm-linux-gnueabihf``.


config_site.h and user.mak
--------------------------

The options above choose what is built and linked. The library's compile-time settings,
such as the maximum number of calls or ``PJMEDIA_HAS_VIDEO``, go in
``pjlib/include/pj/config_site.h``; see :ref:`config_site.h`. Every build system reads
that file, and the GNU build creates it empty if it does not exist.

Extra compiler and linker flags for every library and application go in ``user.mak``, in
the top directory, which the makefiles include if it exists. :source:`user.mak.sample`
shows the form:

.. code-block:: makefile

   export CFLAGS += -Wno-unused-label -Werror
   export LDFLAGS +=


Building
--------

.. code-block:: shell

   make -j4

builds the libraries, the applications and the samples. Each library's makefile is in its
``build`` directory, so ``make -C pjsip/build`` builds PJSIP alone. The libraries go in
each library's ``lib`` directory, named with the target, such as
``pjsip/lib/libpjsip-x86_64-pc-linux-gnu.a``; ``make infotarget`` prints that target
name. The applications go in ``pjsip-apps/bin``, and the samples in
``pjsip-apps/bin/samples/<target>``.

With GCC and Clang, the compiler records each object's header dependencies, so a changed
header rebuilds what includes it, and ``make dep`` is not needed (since release 2.18,
:pr:`5245`). Changed flags or options are not tracked: after running ``configure`` again,
or changing ``config_site.h`` or ``user.mak`` in a way that must apply everywhere, run
``make clean`` first. Switching the SSL library needs it too.

The make targets of the top directory:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Target
     - Effect
   * - ``all`` (the default)
     - Build the libraries, the applications and the samples.
   * - ``lib``
     - Build the libraries only.
   * - ``clean``
     - Remove the object files, and keep the libraries and programs.
   * - ``distclean``, ``realclean``
     - Remove everything the build and ``configure`` generated.
   * - ``dep``, ``depend``
     - Generate the dependencies, for compilers other than GCC and Clang; with those, it
       does nothing.
   * - ``install``, ``uninstall``
     - Install or remove the headers, the libraries and the pkg-config file.
   * - ``infotarget``
     - Print the target name used in the library file names.
   * - ``pjlib-test``, ``pjlib-util-test``, ``pjnath-test``, ``pjmedia-test``,
       ``pjsip-test``, ``pjsua-test``, ``selftest``
     - Run a library's test program, or all of them. ``pjsua-test`` needs Python. Each
       takes minutes.


Installing and using the libraries
----------------------------------

``make install`` copies the headers to ``$prefix/include``, the libraries to
``$prefix/lib``, and ``libpjproject.pc`` to ``$prefix/lib/pkgconfig``. ``DESTDIR`` installs
under another root, for packaging: ``make install DESTDIR=/tmp/stage``. An application
then gets its flags from pkg-config. With the static libraries, the default, add
``--static``, which adds the system libraries they need:

.. code-block:: shell

   cc -o myapp myapp.c $(pkg-config --cflags --libs --static libpjproject)

Without installing, an application's makefile can include ``build.mak`` from the
pjproject tree, which gives the compiler (``PJ_CC``), the flags (``PJ_CFLAGS``,
``PJ_LDFLAGS``) and the libraries (``PJ_LDLIBS``, and ``PJ_LDXXLIBS`` for PJSUA2), as
:doc:`/get-started/posix/using` shows.
