.. Converted from pjproject README_Zephyr.md, section "8. Configuration". The README
   is the master copy: change it first, then port the change here. Mapping:
   sync/upstream-docs.toml.

PJSIP Configuration Reference for Zephyr
========================================

.. include:: availability.txt

This page is the reference for configuring pjproject on Zephyr: the Kconfig options,
``config_site.h`` and the embedded_ua sample's own options. It is part of the
:doc:`PJSIP on Zephyr RTOS <index>` guide; :doc:`setup` has the minimum for a first
build.

.. contents:: Table of Contents
    :depth: 2


Kconfig options
---------------

The Kconfig options cover what the build has to know: whether to build pjproject at
all, with threads, with TLS and with floating point. Everything else about pjproject,
which codecs, how much logging, how many sockets an I/O queue watches, is set in
``config_site.h`` as on every other platform, so that each setting has one place. The
options live under "PJSIP (pjproject)" in ``west build -t menuconfig``, or in
``prj.conf``:

.. list-table::
   :header-rows: 1

   * - Option
     - Default
     - What it does
   * - ``CONFIG_PJPROJECT``
     - n
     - Build pjproject. Requires ``POSIX_API``, ``NETWORKING``, ``NET_SOCKETS``,
       ``NET_IPV4``.
   * - ``CONFIG_PJPROJECT_THREADS``
     - n
     - Build PJLIB with threads over pthreads. Off, PJLIB is single threaded and no
       pthread function is linked. See the note below.
   * - ``CONFIG_PJPROJECT_TLS``
     - n
     - SIP over TLS with Zephyr's Mbed TLS. Requires ``MBEDTLS`` and ``NET_TCP``; the
       sample's ``overlay-tls.conf`` has the Mbed TLS options a TLS client needs.
   * - ``CONFIG_PJPROJECT_FLOATING_POINT``
     - follows ``FPU``
     - Floating point arithmetic in PJLIB. Off saves the soft-float helpers on a core
       without an FPU.

What the module builds:

- The bundled libsrtp and libresample always, and G.711, G.722 and L16 need no
  library. They are static archives, so an application that does not use one does not
  link it.
- Not the other codecs (Opus, Speex, iLBC, GSM, G.722.1, AMR), video, the echo
  cancellers or the sound device backends. Media comes from the network and goes back
  to it.
- Video has not been tried at all: pjmedia-videodev is declared and gets Zephyr's flags
  like every other library, so that an application linking pjsua-lib, which depends on
  it, compiles; with ``PJMEDIA_HAS_VIDEO`` off in the preset every one of its files is
  empty.

A note on threads. The sample runs single threaded by default, which needs nothing
special and is the smallest build. Built with
``-DEXTRA_CONF_FILE=overlay-threads.conf``, pjsip runs in one pthread and the media
clock and RTP in another. The overlay shows what a threaded build needs besides
``CONFIG_PJPROJECT_THREADS``, with the reason for each setting; what to know when
writing one:

- pjlib creates its threads at run time, from heap-allocated stacks. A thread created
  with an explicit stack size gets one of that size from the same heap; Zephyr frees it
  only when the thread's attributes are destroyed after it has ended, which pjlib does
  in ``pj_thread_join()`` or ``pj_thread_destroy()``. Join or destroy the threads you
  create to get their stacks back.
- Zephyr keeps pthread key values only for threads created with ``pthread_create()``,
  not for its main thread, so on Zephyr pjlib keeps its per-thread data in compiler
  thread-local storage instead (``PJ_THREAD_LOCAL_USE_COMPILER_TLS`` in
  ``os_zephyr.h``). The application can use pjlib from ``main()`` as on any other
  platform.
- Zephyr takes that storage off the top of every thread's stack, kernel threads
  included, so each stack loses pjlib's share of about 270 bytes. The overlay raises
  the idle thread's stack, whose default is smaller than that; the net stack's small
  kernel stacks were checked to still have room.


config_site.h
-------------

pjproject's compile-time settings beyond Kconfig are in
``pjlib/include/pj/config_site.h`` in the pjproject tree, the file every pjproject
build uses and :doc:`setup` had you create. Nothing is generated: the Zephyr build reads
that file as the Linux, Windows and macOS builds do. On Zephyr it must select the
Zephyr preset, at minimum:

.. code-block:: c

   #ifdef __ZEPHYR__
   #   define PJ_CONFIG_ZEPHYR 1
   #   include <pj/config_site_sample.h>
   #endif

The ``PJ_CONFIG_ZEPHYR`` preset in ``pjlib/include/pj/config_site_sample.h`` holds the
Zephyr settings, each with the reason next to it: which codecs and media features are
built, and the sizes of pjsip's and pjmedia's tables, pools, messages and packets,
chosen for a few calls on a 640 KB board. Read it to see exactly what is set. The sizes
an application may need larger, such as ``PJSIP_MAX_PKT_LEN``, ``PJMEDIA_MAX_MTU``,
``PJMEDIA_MAX_MRU`` and the SDP limits, are behind ``#ifndef``, so a definition before
the include overrides them. What is a fact of the platform rather than a choice, such as
pjlib keeping its per-thread data in compiler thread-local storage, is in
``os_zephyr.h`` and applies whatever ``config_site.h`` says.

To change any of this, add to the same file. The codec, logging, I/O queue, SRTP and
resampling settings, and the few sizes the preset guards with ``#ifndef``, take
whatever is defined before the preset is included; the rest is overridden after it:

.. code-block:: c

   #ifdef __ZEPHYR__
   #   define PJMEDIA_HAS_G722_CODEC 1    /* G.722 as well as G.711 */
   #   define PJMEDIA_RESAMPLE_IMP PJMEDIA_RESAMPLE_LIBRESAMPLE  /* needed to switch between the two mid-call */
   #   define PJMEDIA_HAS_SRTP 0          /* plain RTP; libsrtp stays out of the image. embedded_ua then needs CONFIG_EMBUA_USE_SRTP=0 */
   #   define PJ_LOG_MAX_LEVEL 3          /* info and below */
   #   define PJ_IOQUEUE_MAX_HANDLES 32   /* CONFIG_ZVFS_OPEN_MAX must be at least this */

   #   define PJ_CONFIG_ZEPHYR 1
   #   include <pj/config_site_sample.h>

   #   undef PJSIP_MAX_TSX_COUNT
   #   define PJSIP_MAX_TSX_COUNT 15
   #endif

The ``#ifdef __ZEPHYR__`` keeps all of it out of a host build of the same tree, as in
:doc:`setup`.

The test applications in ``zephyr/tests`` need larger limits than the preset's, a
64-socket I/O queue among them, and get them from compile definitions in their
``CMakeLists.txt``, so that they build with the plain preset above and leave the tree's
``config_site.h`` to the user.


The sample's own options
------------------------

The sample's build settings are ``CONFIG_EMBUA_*`` macros that ``embedded_ua.c`` reads
on every platform; on Zephyr they are options in the sample's Kconfig, set in
``prj.conf``, in menuconfig or with ``-DCONFIG_...`` on the west command line, each
described there. Three things the help text cannot say:

- ``CONFIG_EMBUA_AUDIO_CODEC`` set to G.722 also needs ``PJMEDIA_HAS_G722_CODEC`` in
  ``config_site.h``; the transport and media thread options follow
  ``CONFIG_PJPROJECT_TLS`` and ``CONFIG_PJPROJECT_THREADS`` by default, while SRTP is on
  unless ``CONFIG_EMBUA_USE_SRTP=0``, which a build with ``PJMEDIA_HAS_SRTP`` 0 must
  set.
- ``CONFIG_EMBUA_LOG_LEVEL`` above 3 stalls the media while a call is set up on a slow
  UART: each line is written to the console by the thread that logs it.
- The on/off settings are ints rather than Kconfig bools, so that the macro is always
  defined. Without registration the sample is reached at ``sip:<address>:55060``.
