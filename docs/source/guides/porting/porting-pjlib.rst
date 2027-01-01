Porting PJLIB to a New Operating System, RTOS or CPU
====================================================

This page explains how to port PJLIB, the base library of PJSIP, to a new operating
system, a real-time operating system (RTOS), a new CPU architecture or a new compiler.
PJLIB-UTIL, PJNATH, PJMEDIA, PJSIP, PJSUA-LIB and PJSUA2 reach the platform only through
PJLIB (threads, memory, clocks, sockets, the I/O event dispatcher), so once PJLIB runs on
a platform, the libraries above it need little or no porting. What is left, above all the
sound device, is in :doc:`porting-audio-video-codecs`.

It describes pjproject after release 2.18, with the port to Zephyr RTOS (:pr:`5406`),
which is the most recent port and the worked example this page refers to: :doc:`How the
PJSIP Zephyr Port Works </get-started/zephyr/port-internals>` lists every file of it.


.. contents:: Table of Contents
    :depth: 2


How much porting a platform needs
---------------------------------

Find the platform in this table first. Most ports are smaller than expected, because PJLIB
already has a POSIX backend and a BSD socket backend, and both are written to be reused.

.. list-table::
   :header-rows: 1

   * - The platform has
     - Size of the port
     - What it consists of
   * - A POSIX-like operating system with a hosted toolchain, such as a Unix, a BSD, or
       Linux on a new CPU
     - Usually none
     - ``./configure`` or CMake probes the compiler, the CPU and the operating system.
       Build, run ``pjlib-test``, fix what fails.
   * - An RTOS with a POSIX layer: pthreads (or no threads at all), BSD sockets and
       ``select()``
     - Small
     - One platform header, a place in :source:`pj/config.h <pjlib/include/pj/config.h>`,
       perhaps one source file for what POSIX does not cover, and the build integration.
       The Zephyr port is this case.
   * - An RTOS with its own kernel API for threads and locks, and BSD-style sockets from
       its IP stack
     - Medium
     - The above, plus a new core source file (``os_core_xos.c``) for threads, mutexes,
       semaphores and sleep.
   * - No BSD-style sockets
     - Large
     - The above, plus a socket layer of your own and, if there is no ``select()``, an I/O
       queue backend: `Platforms without BSD-style sockets`_.


A platform does not need threads. PJLIB builds single threaded with ``PJ_HAS_THREADS`` set
to 0, and the whole of PJSIP then runs from one thread that polls (`Threads, or a single
thread`_ below). PJSUA-LIB, which needs worker threads, does not work in such a build. On a small RTOS this is the simplest configuration to bring up first.


The plan of a port
------------------

The order below is the one the Zephyr port followed, and it applies to any RTOS. Each step
is described under its own heading further down.

#. **Prepare the platform without PJLIB.** Have a toolchain, a console, a working IP stack
   (prove it with a UDP echo), and a way to run images quickly, preferably an emulator as
   well as a board. Problems in these are much harder to find through PJLIB.
#. **Take inventory.** Compare what the platform provides with `What PJLIB needs from the
   platform`_. The gaps are the port.
#. **Decide the threading model**: pthreads, the RTOS's native threads, or a single
   thread.
#. **Write the platform header** ``pjlib/include/pj/compat/os_xos.h`` and select it in
   :source:`pjlib/include/pj/config.h`.
#. **Choose the source files**: reuse the POSIX and BSD socket backends where the platform
   has those APIs, and write only what is missing.
#. **Add the platform to a build**: the RTOS's own build system in most cases.
#. **Write** ``config_site.h`` with sizes that suit the target.
#. **Build PJLIB and run** ``pjlib-test``, a few tests at a time, on the emulator and then
   on hardware.
#. **Size the heap and the stacks** from measurements.
#. **Build the libraries above PJLIB**, run their test suites, then a sample application.
#. **Add the port to continuous integration**, so that it keeps building.


What PJLIB needs from the platform
----------------------------------

.. list-table::
   :header-rows: 1

   * - Facility
     - Needed for
     - Required
   * - C compiler with a 64-bit integer type
     - Everything; ``pj_int64_t`` is used for timestamps
     - Yes [1]_
   * - C library: ``string.h``, ``stdlib.h``, ``setjmp.h``, ``time.h``, ``errno``, and
       ``snprintf()`` and ``vsnprintf()`` from ``stdio.h``
     - Strings, formatting into a buffer (``pj_ansi_snprintf()``), log messages
       (``pj_ansi_vsnprintf()`` in ``pj_log()`` and ``pj_perror()``), exceptions
       (``PJ_TRY``, ``PJ_CATCH``), calendar time, error codes
     - Yes
   * - ``printf()`` and standard output
     - The default log writer, :cpp:any:`pj_log_write()`, and the terminal colours
     - No [2]_
   * - A heap: a way to allocate a block of memory and to free it
     - The pool factory's policy, where every PJLIB pool gets its blocks
     - Yes [3]_
   * - Threads, recursive and non-recursive mutexes, semaphores, condition variables,
       thread-local storage
     - :cpp:any:`pj_thread_create()`, :cpp:any:`pj_mutex_t`, :cpp:any:`pj_sem_t`,
       :cpp:any:`pj_event_t`, :cpp:any:`pj_thread_local_alloc()`
     - No: ``PJ_HAS_THREADS`` 0 builds without them
   * - A wall clock and a monotonic high resolution clock
     - :cpp:any:`pj_gettimeofday()`, :cpp:any:`pj_get_timestamp()`, the timer heap
     - Yes
   * - A way to suspend the caller for some milliseconds
     - :cpp:any:`pj_thread_sleep()`
     - Yes [4]_
   * - A socket API for UDP: bind to a port, send to and receive from an address, without
       blocking or with completion notices
     - Wrapped into PJLIB's own BSD-style API, ``pj_sock_*()``; SIP over UDP, RTP.
       BSD-style sockets need no wrapper
     - Yes [5]_
   * - TCP
     - SIP over TCP and TLS, TURN over TCP
     - No: :c:macro:`PJ_HAS_TCP` 0
   * - Socket I/O multiplexing: a readiness API such as ``select()``, epoll or kqueue, or
       a completion API such as Windows I/O completion ports (IOCP)
     - The I/O queue (:cpp:any:`pj_ioqueue_t`), which every transport uses; it has a
       backend for each of these
     - Yes
   * - Name resolution: ``getaddrinfo()``, or ``gethostbyname()``
     - :cpp:any:`pj_getaddrinfo()`, :cpp:any:`pj_gethostbyname()`
     - One of the two
   * - The list of local IP addresses and the default route
     - :cpp:any:`pj_enum_ip_interface()`, :cpp:any:`pj_gethostip()`: the address PJSIP
       puts in Via and Contact
     - Yes
   * - Random numbers, seeded
     - :cpp:any:`pj_rand()`: initial CSeq numbers, RTP SSRCs, sequence numbers and
       timestamps. In 2.18 also the ICE tie-breaker and credentials, STUN transaction
       IDs and, with the simple GUID generator, Call-IDs, tags and branch parameters,
       which come from :cpp:any:`pj_rand_bytes()` in pjproject ``master`` after 2.18
       (:pr:`5605`)
     - Yes
   * - A cryptographically secure random generator, from the platform or from the TLS
       library
     - SRTP keys: :cpp:any:`pj_csrand_bytes()`, then :cpp:any:`pj_ssl_rand_bytes()`;
       the nonce and opaque of a SIP server's digest challenges, and in pjproject
       ``master`` after 2.18 (:pr:`5605`) the values above from :cpp:any:`pj_rand_bytes()`:
       :cpp:any:`pj_csrand_bytes()`, or :cpp:any:`pj_rand()` where there is none
     - For SRTP and digest challenges [6]_
   * - A file system
     - :cpp:any:`pj_file_open()` and the WAV player and recorder above it
     - No
   * - A TLS library
     - :cpp:any:`pj_ssl_sock_t`: SIP over TLS
     - No: :c:macro:`PJ_HAS_SSL_SOCK` 0
   * - A floating point unit (FPU)
     - Nothing: with :c:macro:`PJ_HAS_FLOATING_POINT` 0 the libraries, PJMEDIA included,
       do their arithmetic in integers
     - No [7]_


.. [1] A 64-bit integer type, not a 64-bit ``long``. PJLIB's API provides for a compiler
   without one, but the current sources no longer build that way: see `Porting to a new
   compiler`_.


.. [2] Only the default log writer calls ``printf()`` (apart from one error message of the
   Android DNS resolver), and it can be replaced: see `Logging`_.


.. [3] ``malloc()`` and ``free()`` themselves are not required; the pools can be given
   another allocator: see `Memory`_.


.. [4] The library does not sleep in its normal event path, and it needs the function
   without threads too: see `Clocks and sleeping`_.


.. [5] The platform's socket API need not be BSD-style: see `Platforms without BSD-style
   sockets`_.


.. [6] SRTP needs it, and either source will do; so do the digest challenges of a SIP
   server (a UAS or proxy that authenticates requests), which use only the platform's
   generator. Without it, both fall back to an insecure stand-in: see `Random numbers`_.


.. [7] None of the libraries needs an FPU, and the Zephyr port was verified without one:
   see `Porting to a new CPU architecture`_.


How PJLIB selects the compiler, the operating system and the CPU
----------------------------------------------------------------

:source:`pjlib/include/pj/config.h` is included by every PJLIB source file. It describes
the platform in this order:

#. **The compiler**, from the compiler's own predefined macro:
   :source:`pj/compat/cc_msvc.h <pjlib/include/pj/compat/cc_msvc.h>`, ``cc_clang.h``,
   ``cc_gcc.h``, ``cc_armcc.h`` and a few older ones. An unknown compiler stops the build
   with "Unknown compiler."
#. **The operating system.** The first branch that matches wins:

   - ``__ZEPHYR__``: :source:`pj/compat/os_zephyr.h
     <pjlib/include/pj/compat/os_zephyr.h>`.
   - ``PJ_AUTOCONF``: ``pj/compat/os_auto.h``, a generated header. ``./configure`` writes
     it from ``os_auto.h.in``, and CMake writes it from ``os_auto.h.cm``.
   - Then the hand-written headers, each selected by a ``PJ_<OS>`` macro or by the
     compiler's macro for that system: ``os_win32.h``, ``os_linux.h``, ``os_sunos.h``,
     ``os_darwinos.h``, ``os_rtems.h`` and some for systems no longer in use.
   - Nothing matched: "Please specify target os."

#. **The CPU.** With ``PJ_AUTOCONF``, the generated ``pj/compat/m_auto.h``. Otherwise one
   of the branches written in ``config.h`` itself (i386, x86_64, ia64, m68k, alpha, MIPS,
   SPARC, ARM including ARM64, PowerPC, Nios II), or "Please specify target machine."
#. :source:`pj/compat/size_t.h <pjlib/include/pj/compat/size_t.h>`, then
   ``pj/config_site.h``, the user's own settings.
#. The default of every setting not defined so far, and then the sanity checks.

Both build systems define ``PJ_AUTOCONF``: the GNU build in ``build/os-auto.mak.in`` (and
for applications in ``build.mak.in``), CMake in
:source:`pjlib/CMakeLists.txt`. A build that uses either therefore takes the generated
headers unless an earlier branch matches, which is why Zephyr's branch comes first.

.. note::

   The files :source:`pjlib/include/pj/compat/m_i386.h`, ``m_x86_64.h``, ``m_powerpc.h``
   and the other ``m_<arch>.h`` are not included by anything; the CPU settings are in
   ``config.h``. Likewise ``build/os-*.mak``, ``build/m-*.mak`` and
   ``pjlib/build/os-*.mak`` other than the ``auto`` ones belong to the build that preceded
   autoconf: ``build.mak.in`` always sets ``OS_NAME`` and ``MACHINE_NAME`` to ``auto``. Do
   not model a port on any of them.


The settings config.h insists on
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The sanity checks of ``config.h`` stop the build when one of these is undefined (the
check of ``PJ_ALIGN_DATA`` comes right after the compiler headers, the others at the end
of the file):

.. list-table::
   :header-rows: 1

   * - Macro
     - Defined by
     - Meaning
   * - ``PJ_ALIGN_DATA``
     - compiler header
     - How to declare aligned data
   * - ``PJ_IS_LITTLE_ENDIAN``, ``PJ_IS_BIG_ENDIAN``
     - CPU section
     - Byte order; exactly one is 1
   * - ``PJ_HAS_PENTIUM``
     - CPU section
     - 1 only for the x86 and IA-64 branches (the generated ``m_auto.h`` sets 0);
       deprecated, but checked
   * - ``PJ_HAS_HIGH_RES_TIMER``
     - OS header
     - The platform has a high resolution clock
   * - ``PJ_EMULATE_RWMUTEX``
     - OS header
     - 1 builds the reader/writer mutex from a mutex and a semaphore instead of using the
       OS's
   * - ``PJ_THREAD_SET_STACK_SIZE``
     - OS header
     - 1 makes :cpp:any:`pj_thread_create()` pass the caller's stack size to the OS
   * - ``PJ_THREAD_ALLOCATE_STACK``
     - OS header
     - 1 makes :cpp:any:`pj_thread_create()` allocate the stack from the pool and give it
       to the OS


A few other settings have no default and must come from the OS header:
``PJ_HAS_THREADS`` (undefined, it reads as 0, a single threaded build), ``PJ_OS_NAME``,
``PJ_ATOMIC_VALUE_TYPE``, ``PJ_HAS_ERRNO_VAR``, ``PJ_BLOCKING_ERROR_VAL``,
``PJ_BLOCKING_CONNECT_ERROR_VAL`` and the ``PJ_HAS_*_H`` macros. Everything else has a
default in ``config.h``, and the defaults describe a desktop: check each setting in `The
settings of the OS header`_ rather than relying on them.


Porting to a new compiler
-------------------------

Most RTOS toolchains are GCC or Clang, which need nothing. For another compiler:

#. Create ``pjlib/include/pj/compat/cc_<name>.h`` from ``cc_gcc.h``. It defines
   ``PJ_CC_NAME`` and ``PJ_CC_VER_1`` to ``PJ_CC_VER_3``; ``PJ_HAS_INT64`` with the types
   ``pj_int64_t`` and ``pj_uint64_t`` and the macros ``PJ_INT64()``, ``PJ_UINT64()`` and
   ``PJ_INT64_FMT``; ``PJ_INLINE_SPECIFIER``; ``PJ_THREAD_FUNC``; ``PJ_NORETURN``,
   ``PJ_ATTR_NORETURN`` and ``PJ_ATTR_MAY_ALIAS``; ``PJ_UNREACHED()``; ``PJ_ALIGN_DATA()``
   with ``PJ_ALIGN_DATA_PREFIX()`` and ``PJ_ALIGN_DATA_SUFFIX()``; and ``PJ_THREAD_LOCAL``
   if the compiler has thread-local variables (``__thread`` in ``cc_gcc.h``).
#. Add a branch for the compiler's predefined macro at the top of ``config.h``, before any
   compiler that also defines it (Clang defines ``__GNUC__``, so ``cc_clang.h`` is tested
   before ``cc_gcc.h``).

**The 64-bit integer type.** What is needed is a 64-bit integer type, not a 64-bit
``long``: a 32-bit ``long`` is fine, and the compiler headers take the type from ``long
long``, ``int64_t`` or ``__int64``. PJLIB's API does provide for a compiler without any 64-bit type,
through ``PJ_HAS_INT64`` 0: :cpp:any:`pj_timestamp` is then two 32-bit halves,
:cpp:any:`pj_off_t` becomes :cpp:any:`pj_ssize_t` and :cpp:any:`pj_uint_t` a 32-bit
type, and the timestamp
arithmetic in :source:`pjlib/include/pj/os.h` and
:source:`pjlib/src/pj/os_timestamp_common.c` has a branch for it. The current sources no
longer build that way, however. ``os_timestamp_posix.c`` and ``os_timestamp_win32.c``
write the 64-bit member of :cpp:any:`pj_timestamp` directly, and above PJLIB so do
:source:`pjsip/src/pjsip/sip_transport.c`, many PJMEDIA files and the bundled libsrtp;
:source:`pjnath/src/pjnath/ice_session.c` computes pair priorities in
``pj_uint64_t``.
Every compiler header in the tree defines ``PJ_HAS_INT64`` as 1, and no build tests the
other setting. A port to a compiler without a 64-bit type would have to fix those files
first.


Porting to a new CPU architecture
---------------------------------

With ``./configure`` or CMake there is normally nothing to do: both detect the byte order
(``AC_C_BIGENDIAN``, CMake's ``test_big_endian()``) and write it to ``m_auto.h`` with the
CPU's name as ``PJ_M_NAME``. A CPU that neither knows by name still builds; its name is
passed through unchanged.

In a build without ``PJ_AUTOCONF``, add a branch to the CPU section of ``config.h``,
modelled on the Nios II branch:

.. code-block:: c

   #elif defined(PJ_M_XCPU) || defined(__xcpu__)
       /*
        * XCPU, little endian
        */
   #   undef PJ_M_XCPU
   #   define PJ_M_XCPU            1
   #   define PJ_M_NAME            "xcpu"
   #   define PJ_HAS_PENTIUM       0
   #   define PJ_IS_LITTLE_ENDIAN  1
   #   define PJ_IS_BIG_ENDIAN     0


For a CPU that runs in either byte order, take the order from the compiler's macros or
from the build, as the ARM branch does.

Three settings depend on the CPU rather than on the operating system:

- :c:macro:`PJ_POOL_ALIGNMENT`: the alignment of pool allocations, ``sizeof(void*)`` by
  default (:source:`pjlib/include/pj/pool.h`). The generated headers set it to 8 with
  64-bit pointers and 4 otherwise. Raise it if the CPU needs stricter alignment for
  ``double`` or 64-bit integers than its pointer size.
- :c:macro:`PJ_HAS_FLOATING_POINT`: 1 by default. Set it to 0 on a CPU without an FPU
  (``--disable-floating-point``, or ``PJLIB_WITH_FLOATING_POINT=OFF`` in CMake). No
  library needs an FPU, PJMEDIA included. With the setting at 0:

  - PJLIB keeps its statistics (:cpp:any:`pj_math_stat`) and its high precision arithmetic
    (``pj_highprec_t``, in :source:`pjlib/include/pj/compat/high_precision.h`) in integers
    instead of ``float`` and ``double``.
  - PJMEDIA uses the integer path of its packet loss concealment and time scaling
    (``wsola.c``), and generates tones with a fixed point algorithm (:c:macro:`PJMEDIA_TONEGEN_ALG` becomes
    :c:macro:`PJMEDIA_TONEGEN_FIXED_POINT_CORDIC`). The G.711 and G.722 codecs use
    integers only in any case, and the bundled Speex code is built as fixed point.
  - A few places still use ``float`` or ``double`` whatever the setting:
    :cpp:any:`pj_strtof()`, JSON numbers in PJLIB-UTIL, the tone detector, the echo
    suppressor, the stream's DTMF durations for Opus and G.722, the bundled resampler
    (libresample), and statistics, level conversions and the keep-alive timer in
    PJSUA-LIB. PJMEDIA's clock and format calculations use 64-bit integers whatever the
    setting. On a CPU without an FPU the compiler's soft-float
    routines serve them, and an application that does not call them does not link those
    routines.


  All of the Zephyr port's testing was done this way: Zephyr's ``CONFIG_FPU`` was not
  enabled in the builds for any of the three targets, so the five test suites, the calls
  with G.711 and SRTP, and the PJSUA-LIB sample all ran with
  :c:macro:`PJ_HAS_FLOATING_POINT` 0.
- Pointer size changes memory use. Figures measured on a 32-bit target do not hold for the
  same code on a 64-bit simulator of it.


Porting to a new operating system
---------------------------------

The examples use ``xos`` as the name of the new system.


Create the OS header and select it in config.h
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Create ``pjlib/include/pj/compat/os_xos.h``. Start from ``os_zephyr.h`` for an RTOS, or
from ``os_linux.h`` for a full POSIX system. Then select it in the operating system
section of ``config.h``, **before** the ``PJ_AUTOCONF`` branch, on a macro that every
build for the system defines, ideally one its toolchain or build system defines by itself:

.. code-block:: c

   #if defined(__ZEPHYR__)
   #   undef PJ_ZEPHYR
   #   define PJ_ZEPHYR        1
   #   include <pj/compat/os_zephyr.h>

   #elif defined(__XOS__)
       /*
        * XOS. Checked before PJ_AUTOCONF: the build systems' probes do not
        * describe it.
        */
   #   undef PJ_XOS
   #   define PJ_XOS           1
   #   include <pj/compat/os_xos.h>

   #elif defined(PJ_AUTOCONF)
   #   include <pj/compat/os_auto.h>


A branch added after ``PJ_AUTOCONF`` is never reached in a GNU or CMake build.

Why a hand-written header rather than the probes: the probes compile and link small test
programs, and when cross-compiling for an RTOS they answer for the wrong system or cannot
link at all. A header also records why each setting has its value. ``os_auto.h`` is still
generated in such a build, but nothing includes it.

Where the RTOS publishes its configuration as macros, as Zephyr does with its ``CONFIG_``
macros, derive the settings that follow the application's configuration from them
(threads, TCP, TLS), each inside ``#ifndef`` so that a build can still override it
(Zephyr's IPv6 stays off for now, whatever ``CONFIG_NET_IPV6`` says: see
:source:`os_zephyr.h <pjlib/include/pj/compat/os_zephyr.h>`):

.. code-block:: c

   #ifndef PJ_HAS_TCP
   #   if defined(CONFIG_NET_TCP)
   #       define PJ_HAS_TCP           1
   #   else
   #       define PJ_HAS_TCP           0
   #   endif
   #endif


The settings of the OS header
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``os_zephyr.h`` is the complete, commented example. The settings fall into these groups:

.. list-table::
   :header-rows: 1

   * - Group
     - Macros
     - Notes
   * - Name
     - ``PJ_OS_NAME``
     - A string, shown by :cpp:any:`pj_dump_config()`
   * - Headers
     - ``PJ_HAS_<NAME>_H`` for each of ``arpa/inet.h``, ``assert.h``, ``ctype.h``,
       ``errno.h``, ``fcntl.h``, ``limits.h``, ``netdb.h``, ``netinet/in.h``,
       ``netinet/tcp.h``, ``net/if.h``, ``ifaddrs.h``, ``setjmp.h``, ``stdarg.h``,
       ``stddef.h``, ``stdio.h``, ``stdint.h``, ``stdlib.h``, ``string.h``,
       ``sys/ioctl.h``, ``sys/select.h``, ``sys/socket.h``, ``sys/time.h``,
       ``sys/types.h``, ``sys/utsname.h``, ``time.h``, ``unistd.h``, ``semaphore.h`` and
       the others listed in ``os_zephyr.h``
     - 1 or 0. Define every one: the files in ``pj/compat/`` include the system headers
       according to these.
   * - C library
     - ``PJ_HAS_LOCALTIME_R``, ``PJ_HAS_ERRNO_VAR``, ``PJ_JMP_BUF_LONGS``
     - ``PJ_HAS_ERRNO_VAR`` 1 means errors are read from ``errno``; without it
       :source:`pj/compat/errno.h <pjlib/include/pj/compat/errno.h>` stops the build.
       ``PJ_JMP_BUF_LONGS`` is only for a platform whose linked ``setjmp()`` needs a
       larger buffer than its header declares.
   * - Socket functions
     - ``PJ_SOCK_HAS_INET_ATON``, :c:macro:`PJ_SOCK_HAS_INET_ADDR`,
       ``PJ_SOCK_HAS_INET_PTON``, ``PJ_SOCK_HAS_INET_NTOP``, ``PJ_SOCK_HAS_GETADDRINFO``,
       :c:macro:`PJ_SOCK_HAS_GETHOSTBYNAME`, ``PJ_SOCK_HAS_SOCKETPAIR``
     - :c:macro:`PJ_SOCK_HAS_INET_ADDR` 0 requires ``PJ_SOCK_HAS_INET_PTON`` when
       ``PJ_SOCK_HAS_INET_ATON`` is 0 too;
       :c:macro:`PJ_SOCK_HAS_GETHOSTBYNAME` 0 requires ``PJ_SOCK_HAS_GETADDRINFO``. Both
       default to 1.
   * - Socket behaviour
     - :c:macro:`PJ_SOCK_NONBLOCK_USE_FCNTL`, ``PJ_HAS_SO_ERROR``,
       ``PJ_BLOCKING_ERROR_VAL``, ``PJ_BLOCKING_CONNECT_ERROR_VAL``,
       ``PJ_SELECT_NEEDS_NFDS``
     - :c:macro:`PJ_SOCK_NONBLOCK_USE_FCNTL` 1 sets non-blocking mode with ``fcntl()``
       instead of the ``FIONBIO`` ioctl. The two error values are what a non-blocking call
       and a non-blocking ``connect()`` return while in progress, usually ``EAGAIN`` and
       ``EINPROGRESS``. ``PJ_SELECT_NEEDS_NFDS`` 1 passes the highest descriptor to
       ``select()``.
   * - Socket addresses
     - ``PJ_SOCKADDR_HAS_LEN``, :c:macro:`PJ_SOCKADDR_IN_SIN_ZERO_LEN`,
       ``PJ_HAS_SOCKLEN_T``
     - ``PJ_SOCKADDR_HAS_LEN`` 1 when ``sockaddr`` starts with a length byte, as on BSD.
       :c:macro:`PJ_SOCKADDR_IN_SIN_ZERO_LEN` is the padding of ``sockaddr_in``, 8 by
       default and 0 on Zephyr. See `Sockets and name resolution`_.
   * - Protocols
     - :c:macro:`PJ_HAS_TCP`, :c:macro:`PJ_HAS_IPV6`, ``PJ_SOCK_HAS_IPV6_V6ONLY``
     -
   * - Threads
     - ``PJ_HAS_THREADS``, :c:macro:`PJ_THREAD_LOCAL_USE_COMPILER_TLS`,
       :c:macro:`PJ_HAS_SCHED_YIELD`, ``PJ_HAS_PTHREAD_NP_H``, ``PJ_ATOMIC_VALUE_TYPE``,
       ``PJ_EMULATE_RWMUTEX``, ``PJ_THREAD_SET_STACK_SIZE``, ``PJ_THREAD_ALLOCATE_STACK``,
       :c:macro:`PJ_OS_HAS_CHECK_STACK`
     - See `Threads, or a single thread`_.
   * - Clock
     - ``PJ_HAS_HIGH_RES_TIMER``
     -
   * - TLS
     - :c:macro:`PJ_HAS_SSL_SOCK`, :c:macro:`PJ_SSL_SOCK_IMP`
     - See `TLS sockets`_.
   * - Other
     - ``PJ_NATIVE_STRING_IS_UNICODE`` (0 unless the OS API takes wide strings),
       :c:macro:`PJ_HAS_ATOMIC_QUEUE` (0: it is C++, for Android backends)
     -


Reuse or write the platform sources
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The platform-specific parts of PJLIB are separate files in :sourcedir:`pjlib/src/pj`. For
each part, reuse an implementation where the platform has the API it is written against,
and write a new file only for what is left. :source:`pjlib/CMakeLists.txt` is the
reference for which files a platform compiles.

.. list-table::
   :header-rows: 1

   * - Part
     - Implementations
     - For a new operating system
   * - Core: :cpp:any:`pj_init()`, threads, thread-local storage, atomic variables,
       mutexes, semaphores, event objects, :cpp:any:`pj_thread_sleep()`
     - ``os_core_unix.c`` (pthreads, or no threads), with ``os_core_darwin.m`` added on
       Apple systems; ``os_core_win32.c``
     - Reuse ``os_core_unix.c`` with pthreads or with ``PJ_HAS_THREADS`` 0. Otherwise
       write ``os_core_xos.c``.
   * - Wall clock: :cpp:any:`pj_gettimeofday()`
     - ``os_time_unix.c`` (``gettimeofday()``), ``os_time_win32.c``
     - Reuse, or write one function
   * - Timestamps: :cpp:any:`pj_get_timestamp()`, :cpp:any:`pj_get_timestamp_freq()`
     - ``os_timestamp_posix.c`` (``clock_gettime(CLOCK_MONOTONIC)``, else
       ``gettimeofday()``), ``os_timestamp_win32.c``
     - Reuse, or write two functions
   * - OS error text: ``platform_strerror()``
     - ``os_error_unix.c`` (``strerror()``), ``os_error_win32.c``
     - Reuse
   * - Sockets
     - ``sock_bsd.c``, with ``sock_select.c`` for :cpp:any:`pj_sock_select()`
     - Reuse on any BSD-style socket API
   * - Name resolution
     - ``addr_resolv_sock.c``
     - Reuse
   * - I/O queue
     - ``ioqueue_select.c``, ``ioqueue_epoll.c``, ``ioqueue_kqueue.c``,
       ``ioqueue_winnt.c`` (I/O completion ports), ``ioqueue_dummy.c`` (none)
     - ``ioqueue_select.c``; see `The I/O queue`_
   * - Network interfaces and routes
     - ``ip_helper_generic.c`` (``getifaddrs()`` or interface ioctls),
       ``ip_helper_win32.c``, ``ip_helper_zephyr.c``
     - Often a new file: see `Network interfaces`_
   * - Random numbers
     - ``rand.c``, with :source:`pj/compat/rand.h <pjlib/include/pj/compat/rand.h>`
     - An ``#elif`` in each; see `Random numbers`_
   * - Pool memory
     - ``pool_policy_malloc.c``
     - Reuse
   * - Log output
     - ``log_writer_stdout.c`` (``printf()``)
     - Reuse, replace at run time, or compile a :cpp:any:`pj_log_write()` of your own
       instead
   * - Unique identifiers
     - ``guid_simple.c`` (no OS support; from :cpp:any:`pj_rand_bytes()` in pjproject
       ``master`` after 2.18, :pr:`5605`, from :cpp:any:`pj_rand()` in 2.18), ``guid_uuid.c``
       (libuuid), ``guid_bsd.c``, ``guid_darwin.c``, ``guid_android.c``, ``guid_win32.c``
     - ``guid_simple.c``
   * - Socket QoS
     - ``sock_qos_bsd.c``, ``sock_qos_darwin.c``
     - ``sock_qos_bsd.c``
   * - Files
     - ``file_io_ansi.c`` (``fopen()``), ``file_access_unistd.c`` (``stat()``,
       ``unlink()``), and the Win32 pair
     - Reuse; they need a file system only when called
   * - Unicode conversion
     - ``unicode_win32.c``
     - Not needed unless ``PJ_NATIVE_STRING_IS_UNICODE``
   * - TLS sockets
     - ``ssl_sock_ossl.c``, ``ssl_sock_gtls.c``, ``ssl_sock_mbedtls.c``,
       ``ssl_sock_darwin.c``, ``ssl_sock_apple.m``, ``ssl_sock_schannel.c``
     - See `TLS sockets`_


Everything else in :sourcedir:`pjlib/src/pj` is portable C: pools, strings, lists, hash
tables, the timer heap, the lock abstraction, the active socket, exceptions, logging.

When an existing file needs a small difference for the new system, prefer, in this order:

#. a setting in ``os_xos.h`` that an existing ``#if`` already tests;
#. a new setting, tested in the source by what it means
   (:c:macro:`PJ_SOCK_NONBLOCK_USE_FCNTL`), not by the system's name;
#. an ``#elif`` for the system in the existing file;
#. a new source file.

The Zephyr port added one source file to PJLIB, ``ip_helper_zephyr.c``, and otherwise used
the first three.


Threads, or a single thread
~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Single thread.** With ``PJ_HAS_THREADS`` 0 (``./configure --disable-threads``, or
``PJLIB_WITH_THREADS=OFF`` in CMake), ``os_core_unix.c`` calls no pthread function, so it
links against a C library that has none. Mutexes and semaphores do nothing, thread-local
storage is a static array, and :cpp:any:`pj_thread_create()`, :cpp:any:`pj_thread_join()`
and :cpp:any:`pj_thread_register()` assert and fail with :c:macro:`PJ_EINVALIDOP`. PJLIB then assumes
that exactly one thread ever calls it. The application drives everything by polling:
:cpp:any:`pj_ioqueue_poll()` and :cpp:any:`pj_timer_heap_poll()` in PJLIB terms,
:cpp:any:`pjsip_endpt_handle_events()` for a SIP endpoint. The contract is in the
:doc:`PJ_THREAD </api/generated/pjlib/group/group__PJ__THREAD>` section of
:source:`pjlib/include/pj/os.h`. This costs the least memory, since there are no extra
stacks, and is the place to start on an RTOS.

**pthreads.** ``os_core_unix.c`` needs thread creation and joining, mutexes including the
recursive type, condition variables, POSIX semaphores, and either pthread keys or compiler
thread-local storage. What to check on an RTOS's POSIX layer:

- **Thread-local storage.** By default each slot is a pthread key. Set
  :c:macro:`PJ_THREAD_LOCAL_USE_COMPILER_TLS` to 1 to keep the slots in a
  ``PJ_THREAD_LOCAL`` array instead, when keys do not work for every thread that calls
  PJLIB. On Zephyr they do not work for the main thread, which is not created by
  ``pthread_create()``. Compiler thread-local storage must then really be per thread:
  Zephyr needs ``CONFIG_THREAD_LOCAL_STORAGE`` for that, and ``os_core_unix.c`` stops the
  build without it (except on ``native_sim``, ``CONFIG_ARCH_POSIX``). PJLIB's exception handling and logging both use thread-local storage,
  so a fault here shows up very early.
- **Stack size.** An RTOS cannot grow a stack, so set ``PJ_THREAD_SET_STACK_SIZE`` to 1:
  :cpp:any:`pj_thread_create()` then passes its ``stack_size`` argument to
  ``pthread_attr_setstacksize()``. A size of 0 leaves the choice to the OS.
  :c:macro:`PJ_THREAD_DEFAULT_STACK_SIZE` is 8192 bytes by default.
- **Thread attributes.** ``os_core_unix.c`` keeps a thread's ``pthread_attr_t`` until the
  thread is joined or destroyed, because on Zephyr ``pthread_attr_init()`` allocates the
  stack and only ``pthread_attr_destroy()`` frees it.
- **Reader/writer locks.** PJLIB needs a thread that holds the lock for reading to be able
  to lock it again while a writer waits. Set ``PJ_EMULATE_RWMUTEX`` to 1 unless
  ``pthread_rwlock`` is present and allows this, as glibc's default does; the emulation
  (``os_rwmutex.c``) costs little. On macOS and iOS with threads, PJLIB always uses the
  emulation in pjproject ``master`` after 2.18 (:pr:`5653`).
- **Yield.** :c:macro:`PJ_HAS_SCHED_YIELD` 1 if ``sched_yield()`` exists;
  ``pj_thread_sleep(0)`` uses it.
- **Atomic variables** use C11 ``<stdatomic.h>`` when the compiler has it, else a mutex
  per variable.
- **Limits.** RTOS POSIX layers often have fixed numbers of threads, mutexes, semaphores
  and keys. PJSIP creates many mutexes: every I/O queue key has one, and so has every
  group lock. Size the RTOS's tables for that.


**Native threads.** Without pthreads, write ``os_core_xos.c`` against the RTOS's kernel
API. It implements every function of the groups :doc:`PJ_THREAD
</api/generated/pjlib/group/group__PJ__THREAD>`, :doc:`PJ_TLS
</api/generated/pjlib/group/group__PJ__TLS>`, :doc:`PJ_ATOMIC
</api/generated/pjlib/group/group__PJ__ATOMIC>`, :doc:`PJ_MUTEX
</api/generated/pjlib/group/group__PJ__MUTEX>`, :doc:`PJ_CRIT_SEC
</api/generated/pjlib/group/group__PJ__CRIT__SEC>`, :doc:`PJ_SEM
</api/generated/pjlib/group/group__PJ__SEM>`, :doc:`PJ_EVENT
</api/generated/pjlib/group/group__PJ__EVENT>` and :doc:`PJ_BARRIER_SEC
</api/generated/pjlib/group/group__PJ__BARRIER__SEC>` declared in :source:`pj/os.h
<pjlib/include/pj/os.h>`, together with :cpp:any:`pj_init()`, :cpp:any:`pj_shutdown()`,
:cpp:any:`pj_atexit()` and :cpp:any:`pj_getpid()`, and :cpp:any:`pj_run_app()` and
:cpp:any:`pj_set_cloexec_flag()`, which the socket code calls (a stub that returns
``PJ_ENOTSUP`` will do, as on Windows); include ``os_rwmutex.c`` for the
reader/writer mutex, as ``os_core_unix.c`` does. Follow ``os_core_unix.c`` function by
function: its ``PJ_HAS_THREADS`` 0 branches show the least each function must do. Three
things PJLIB relies on:

- :cpp:any:`pj_init()` registers the calling thread as the main thread and allocates the
  exception identifier for out-of-memory. Any other thread not created by
  :cpp:any:`pj_thread_create()` must call :cpp:any:`pj_thread_register()` before it calls
  PJLIB.
- :cpp:any:`pj_mutex_create()` must provide both a recursive and a non-recursive mutex.
- PJLIB must not be called from an interrupt handler. Hand the work to a thread.


Clocks and sleeping
~~~~~~~~~~~~~~~~~~~

- :cpp:any:`pj_gettimeofday()` is the wall clock, used for log timestamps among other
  things. It must advance; a TLS library also needs the correct date from the platform to
  verify certificates.
- :cpp:any:`pj_get_timestamp()` with :cpp:any:`pj_get_timestamp_freq()` is the monotonic
  clock behind :cpp:any:`pj_gettickcount()`, the timer heap, RTP timing and every timeout.
  Its resolution should be a millisecond or better. An RTOS tick of 10 ms makes media
  timing coarse: check the tick rate and whether the clock source is finer than the tick.
- :cpp:any:`pj_thread_sleep()` suspends the caller for a number of milliseconds; in
  ``os_core_unix.c`` it uses ``usleep()`` in chunks of at most 500 ms (``nanosleep()``
  on RTEMS), and ``sched_yield()`` for a duration of 0 when
  :c:macro:`PJ_HAS_SCHED_YIELD` is 1. It is not a thread feature: the single-thread
  build compiles the same code and needs it. The library does not sleep in its normal
  event path, where it waits only in :cpp:any:`pj_ioqueue_poll()`, for the caller's
  timeout. The function is used for:

  - the wait when the I/O queue has no socket registered, in place of a ``select()`` on
    empty sets;
  - a back-off after an error: :cpp:any:`pjsip_endpt_handle_events()` sleeps briefly when
    the poll fails, so that a broken socket does not turn the loop into a busy spin;
  - waiting for another thread: a yield when a lock or a pending write is contended, and
    short waits for a callback that is running in another thread to finish. These do not
    arise in a single-thread build;
  - the pacing of worker threads such as PJMEDIA's clock thread.

- ``os_time_common.c`` converts calendar time with ``localtime_r()`` or ``localtime()``,
  and ``mktime()``.
- On an emulator, check that the clock runs at real speed before measuring anything.
  QEMU's AN521 model ran 20% slow until the Zephyr port corrected the clock rate for that
  board, and on Zephyr's native simulator time does not advance while a thread is busy.


Sockets and name resolution
~~~~~~~~~~~~~~~~~~~~~~~~~~~

``sock_bsd.c`` runs on any BSD-style socket API; the settings in the OS header absorb the
differences. The ones that mattered on Zephyr:

- **The size and layout of socket addresses.** PJLIB's :cpp:any:`pj_sockaddr_in` and
  :cpp:any:`pj_sockaddr_in6` are passed to the socket calls unconverted, so they must
  match the system's ``sockaddr_in`` and ``sockaddr_in6`` byte for byte. Compare the
  structures in the RTOS's headers with those in :source:`pjlib/include/pj/sock.h`.
  Zephyr's ``sockaddr_in`` has no ``sin_zero`` padding, which
  :c:macro:`PJ_SOCKADDR_IN_SIN_ZERO_LEN` 0 describes. Its ``sockaddr_in6`` has no flow
  label and an 8-bit scope identifier, which no setting describes yet, so
  :c:macro:`PJ_HAS_IPV6` is 0 there.
- **Missing obsolete functions.** A newer socket layer has ``inet_pton()``,
  ``inet_ntop()`` and ``getaddrinfo()`` but not ``inet_aton()``, ``inet_addr()`` or
  ``gethostbyname()``; set the ``PJ_SOCK_HAS_*`` macros accordingly.
- **Non-blocking mode**: ``fcntl()`` or the ``FIONBIO`` ioctl.
- **Descriptor numbers.** ``select()`` only serves descriptors below ``FD_SETSIZE``. On an
  RTOS where sockets share one descriptor table with files and other objects, size that
  table for the sockets PJSIP opens.
- **Sending to itself.** Zephyr drops a datagram whose source and destination are the same
  address and port. Applications never do this, but tests did.


Platforms without BSD-style sockets
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The platform's socket API does not have to be BSD-style. Where it is, PJLIB's wrapper for
it already exists (``sock_bsd.c``) and there is nothing to write. Where it is not, the
port writes its own wrapper. :source:`pjlib/include/pj/sock.h` is an abstraction:
:source:`pjlib/src/pj/sock_common.c` implements part of its functions portably, and a
backend supplies the rest (:cpp:any:`pj_sock_socket()`, :cpp:any:`pj_sock_bind()`,
:cpp:any:`pj_sock_sendto()`, :cpp:any:`pj_sock_recvfrom()`,
:cpp:any:`pj_sock_setsockopt()`, :cpp:any:`pj_inet_pton()` and so on) together with the
address family and socket option constants. Nothing above the socket layer calls the
operating system's socket functions: PJLIB's portable files, PJLIB-UTIL, PJNATH, PJMEDIA
and PJSIP use ``pj_sock_*()`` and :cpp:any:`pj_sockaddr`, and name socket errors through
the ``OSERR_*`` macros of :source:`pjlib/include/pj/compat/socket.h`.

A platform without BSD-style sockets therefore needs:

- a socket file that implements those functions and the constants, converting between
  :cpp:any:`pj_sockaddr` and the platform's address type;
- an I/O queue backend of its own, with a new ``PJ_IOQUEUE_IMP_*`` value, since
  ``ioqueue_select.c`` needs ``select()``;
- name resolution and interface enumeration files.

Two such backends are in the tree as models, neither built or tested today:

- Symbian's: ``sock_symbian.cpp``, ``ioqueue_symbian.cpp``, ``sock_select_symbian.cpp``,
  ``addr_resolv_symbian.cpp`` and ``ip_helper_symbian.cpp``. Only
  :source:`build.symbian/pjlib.mmp` builds them, and ``sock_symbian.cpp`` lacks
  :cpp:any:`pj_sock_setsockopt_params()`.
- One for the Windows UWP socket classes: ``sock_uwp.cpp`` and ``ioqueue_uwp.cpp``, which
  no project file refers to. They are marked deprecated, with known object lifetime
  issues, in pjproject ``master`` after 2.18 (:pr:`5649`); UWP builds use
  ``ioqueue_select.c`` and ``sock_bsd.c``.

Expect to fix what has drifted since they were last built;
:source:`pjlib-util/src/pjlib-util/cli_telnet.c`, for one, names ``EADDRINUSE`` directly.


The I/O queue
~~~~~~~~~~~~~

The I/O queue backend is chosen by the macro :c:macro:`PJ_IOQUEUE_IMP`, not by which file
is compiled: ``ioqueue_select.c``, ``ioqueue_epoll.c``, ``ioqueue_kqueue.c`` and
``ioqueue_dummy.c`` are all compiled, and each is empty unless :c:macro:`PJ_IOQUEUE_IMP`
has its value (:c:macro:`PJ_IOQUEUE_IMP_SELECT`, the default,
:c:macro:`PJ_IOQUEUE_IMP_EPOLL`, :c:macro:`PJ_IOQUEUE_IMP_KQUEUE`,
:c:macro:`PJ_IOQUEUE_IMP_NONE`). ``./configure`` uses select unless ``--enable-epoll`` or
``--enable-kqueue`` is given, both marked experimental; CMake has ``PJLIB_WITH_IOQUEUE``.

Use the select backend on an RTOS. What it needs:

- :c:macro:`PJ_IOQUEUE_MAX_HANDLES`, 64 by default, must not exceed ``FD_SETSIZE``; a
  static assertion in ``ioqueue_select.c`` checks it. Lower it to what the application
  registers: with :c:macro:`PJ_IOQUEUE_HAS_SAFE_UNREG` 1, the default, every key and its
  lock are allocated when the I/O queue is created.
- Keep :c:macro:`PJ_IOQUEUE_HAS_SAFE_UNREG` at 1, also in a single-thread build. Without
  it a key lives in the pool of the object that registered the socket, and the I/O queue
  still uses the key after a callback that closed the socket and released that pool.
- ``select()`` on the RTOS may have its own limit on descriptors, separate from
  ``FD_SETSIZE``.

A platform with a different readiness API needs a backend of its own: a new
``PJ_IOQUEUE_IMP_*`` value in ``config.h`` and a file that includes
``ioqueue_common_abs.c`` for the shared code, as ``ioqueue_epoll.c`` does.


Network interfaces
~~~~~~~~~~~~~~~~~~

:cpp:any:`pj_enum_ip_interface()`, :cpp:any:`pj_enum_ip_interface2()` and
:cpp:any:`pj_enum_ip_route()` are how PJLIB finds the host's addresses;
:cpp:any:`pj_gethostip()` builds on them (:cpp:any:`pj_getdefaultipinterface()` instead
connects a UDP socket and reads its local address), and
PJSIP uses the result in Via and Contact headers and in SDP. ``ip_helper_generic.c``
implements them with ``getifaddrs()`` or with interface ioctls. An RTOS usually has
neither and has its own interface API instead, so this is the file most ports write.
``ip_helper_zephyr.c`` is the model, under 200 lines: it walks Zephyr's interfaces and
returns the addresses of those that are up.

If the address is wrong or missing, registration and calls fail in ways that look like
network faults, so test this part early: :cpp:any:`pj_gethostip()` should return the
address of the interface that reaches the SIP server.


Random numbers
~~~~~~~~~~~~~~

- :cpp:any:`pj_rand()` calls ``platform_rand()`` from
  :source:`pjlib/include/pj/compat/rand.h`, by default the C library's ``rand()``, seeded
  by :cpp:any:`pj_srand()`. On an RTOS nothing may seed it, and the device then produces
  the same RTP sequence numbers at every boot, and the same Call-IDs and tags, which a
  registrar can reject as replays (in pjproject ``master`` after 2.18, :pr:`5605`, only
  without a secure generator, below). Map ``platform_rand()`` to the RTOS's seeded generator, as the Zephyr
  branch of that header does.
- :cpp:any:`pj_csrand_bytes()` in ``rand.c`` returns cryptographically secure bytes from
  the system's generator: ``getrandom()``, ``arc4random_buf()``, ``/dev/urandom``, the
  Windows API, or Zephyr's ``sys_csrand_get()``. Add a branch for the RTOS's generator
  backed by the hardware. Where there is none, the function returns :c:macro:`PJ_ENOTSUP`.
- SRTP is what needs those bytes, for the keys it offers in SDP
  (:source:`pjmedia/src/pjmedia/transport_srtp_sdes.c`). It takes them from
  :cpp:any:`pj_csrand_bytes()` first, and if that is not available, from the TLS library
  through :cpp:any:`pj_ssl_rand_bytes()`, which every TLS backend implements. A secure
  generator is therefore required for SRTP unless the build has a TLS library
  (:c:macro:`PJ_HAS_SSL_SOCK` 1). With neither, PJMEDIA logs "Warning: simple random
  generator is used for generating SRTP key" and builds each key byte from
  :cpp:any:`pj_rand()` and the timestamp, sleeping up to 10 ms at random between bytes.
  That stand-in is not secure, and it is slow: about 40 ms on average for a 30-byte key,
  and an SDES offer generates one key for each enabled crypto suite (two with the Zephyr
  preset, about 85 ms), during which the calling thread is blocked. Do not ship a
  product on it.
- A SIP server's digest challenges also need those bytes, in pjproject ``master`` after
  2.18 (:pr:`5491`): when the application leaves the nonce and opaque to the library,
  :cpp:any:`pjsip_auth_srv_challenge2()` takes them from :cpp:any:`pj_csrand_bytes()`
  only, not from the TLS library. Where it returns :c:macro:`PJ_ENOTSUP`, PJLIB logs
  "Warning: no secure random generator, pj_rand_bytes() uses pj_rand()" the first time
  and falls back to :cpp:any:`pj_rand()`, which is not secure; any other error fails the
  challenge. In 2.18 they always come from :cpp:any:`pj_rand()`.
- Other values that should be unpredictable come from :cpp:any:`pj_rand_bytes()` in
  pjproject ``master`` after 2.18 (:pr:`5605`): random strings
  (:cpp:any:`pj_create_random_string()`), ICE credentials and tie-breaker, STUN
  transaction IDs, and the identifiers of ``guid_simple.c``. It takes them from
  :cpp:any:`pj_csrand_bytes()`, and from :cpp:any:`pj_rand()` with the warning above where
  that returns :c:macro:`PJ_ENOTSUP`. Any other error is returned, and the callers that
  can report it, such as :cpp:any:`pj_create_random_string2()` and ICE, fail.


Memory
~~~~~~

All memory in PJSIP comes from pools (:cpp:any:`pj_pool_t`), and the pools get their
blocks from a pool factory. The default factory policy, in ``pool_policy_malloc.c``, calls
``malloc()`` and ``free()``. To take memory from elsewhere, such as the RTOS's own heap or
a static region, give :cpp:any:`pj_caching_pool_init()` a policy of your own instead of
:cpp:any:`pj_pool_factory_default_policy`: a policy (:cpp:any:`pj_pool_factory_policy`) is
a function that allocates a block, one that frees it, and the callback for when a pool
cannot get memory. Apart from the default policy and the pool debugging build
(:c:macro:`PJ_POOL_DEBUG`), nothing in the portable code of PJLIB, PJLIB-UTIL, PJNATH, PJMEDIA or PJSIP calls
``malloc()`` (some platform files do, for Windows, Apple and one Windows sound device).
The bundled libsrtp does call ``calloc()`` and ``free()`` itself, and so do the bundled
Speex and GSM codecs.

What a small target must know:

- **Running out of memory.** When a pool cannot be created, the creating function returns
  an error. When an existing pool cannot grow, the pool's callback raises the exception
  ``PJ_NO_MEMORY_EXCEPTION``, and unless the code that was running catches it with
  ``PJ_TRY``, the program stops in an assertion. Size the heap so that this cannot happen,
  and have the application refuse new work before memory runs out.
- **Measuring.** :cpp:any:`pj_caching_pool` counts ``used_size`` and ``peak_used_size``,
  and :cpp:any:`pj_pool_factory_dump()` lists every pool with its size. Measure the peak
  in the busiest case, on the target's own pointer size, and add a margin for the heap's
  bookkeeping and fragmentation.
- **Lingering memory.** Memory of a finished SIP transaction or call is released when its
  timers have run out, tens of seconds later, not when it ends. The heap must hold the new
  work and what is lingering.


Logging
~~~~~~~

``pj_log()``, behind the :c:macro:`PJ_LOG` macro, formats each message with
``vsnprintf()`` and hands it to the log writer. The default writer is
:cpp:any:`pj_log_write()` in ``log_writer_stdout.c``, which prints with ``printf()``.

- **Logging elsewhere.** Call :cpp:any:`pj_log_set_log_func()` at start-up with a writer
  of your own, for the platform's console, a buffer or a network.
- **Leaving** ``printf()`` **out of the image.** ``printf()`` is called only by that
  default writer. Changing the writer at run time is not enough to drop it, because
  :source:`pjlib/src/pj/log.c` still refers to :cpp:any:`pj_log_write()` as the initial
  writer. Do not compile ``log_writer_stdout.c``, and supply a :cpp:any:`pj_log_write()`
  of your own instead. Set :c:macro:`PJ_TERM_HAS_COLOR` to 0 as well: the colour functions
  in ``os_core_unix.c`` write escape codes to ``stdout``. Above PJLIB, PJLIB-UTIL's CLI
  console front end also calls ``printf()``; an application that does not use it does not
  link it.
- ``vsnprintf()`` **stays required.** The only way to do without it is to compile logging
  out with :c:macro:`PJ_LOG_MAX_LEVEL` 0, which is not recommended.
- **Stack.** Each log call formats into a buffer of :c:macro:`PJ_LOG_MAX_SIZE` bytes, 4000
  by default, on the caller's stack (:c:macro:`PJ_LOG_USE_STACK_BUFFER` 1): lower the size
  on small stacks.
- **Flash and time.** :c:macro:`PJ_LOG_MAX_LEVEL` compiles out the messages above a level.
  On a slow serial console, logging blocks the thread that logs.


Exceptions, errors and files
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Exceptions.** ``PJ_TRY`` and ``PJ_CATCH`` are ``setjmp()`` and ``longjmp()`` through
  :source:`pj/compat/setjmp.h <pjlib/include/pj/compat/setjmp.h>`. They work wherever the
  C library has them. Check that the ``jmp_buf`` of the header is the one the linked
  ``setjmp()`` expects; on Zephyr's native simulator it is not, and ``PJ_JMP_BUF_LONGS``
  gives PJLIB a larger buffer.
- **Errors.** :cpp:any:`pj_get_os_error()` reads ``errno`` (``os_error_unix.c``), and
  ``PJ_HAS_ERRNO_VAR`` 1 makes the native error macros of ``pj/compat/errno.h`` read it
  too; and :cpp:any:`pj_strerror()` gets the text from ``strerror()``.
  :c:macro:`PJ_HAS_ERROR_STRING` 0 leaves PJLIB's own error strings out to save flash.
- **Files.** The file functions compile against the C library and need a file system only
  if they are called.


TLS sockets
~~~~~~~~~~~

SIP over TLS uses PJLIB's secure socket, :cpp:any:`pj_ssl_sock_t`, whose backend is chosen
by :c:macro:`PJ_SSL_SOCK_IMP` when :c:macro:`PJ_HAS_SSL_SOCK` is 1: OpenSSL, GnuTLS, Mbed
TLS, and the native ones of Apple systems and Windows. On an RTOS the usual choice is Mbed
TLS (:c:macro:`PJ_SSL_SOCK_IMP_MBEDTLS`, ``ssl_sock_mbedtls.c``); see :doc:`Mbed TLS
</guides/security/mbed-tls>`. TLS needs :c:macro:`PJ_HAS_TCP`, a secure random generator,
and far more heap and flash than the rest of PJLIB, so add it after everything else works.


Adding the platform to the build systems
----------------------------------------

pjproject has three build systems. A port supports the ones that can build for the
platform, not all three: the Zephyr port supports only CMake, because Zephyr applications
are built with CMake.


The RTOS's own build system
~~~~~~~~~~~~~~~~~~~~~~~~~~~

An RTOS normally builds its applications with a build system of its own, and PJLIB has to
become a component of that. Two ways:

- **The RTOS builds with CMake.** Drive pjproject's own ``CMakeLists.txt`` files from the
  RTOS's build, so that no list of sources is duplicated. :source:`zephyr/CMakeLists.txt`
  is the example: it maps the RTOS's configuration onto pjproject's CMake options
  (``PJLIB_WITH_THREADS``, ``PJLIB_WITH_IOQUEUE``, ``PJLIB_WITH_SSL`` and those of the
  other libraries), adds the library directories with ``add_subdirectory()``, gives every
  pjproject target the RTOS's include paths and compiler flags, and defines one target for
  applications to link. Two settings were needed for pjproject's configure-time checks,
  which compile and link test programs: ``CMAKE_TRY_COMPILE_TARGET_TYPE`` set to
  ``STATIC_LIBRARY``, so that the checks only compile, and ``CMAKE_HAVE_LIBC_PTHREAD``
  set, since there is no separate pthread library to find.

- **Any other build system.** List the sources yourself: the files of ``add_library(pjlib
  ...)`` in :source:`pjlib/CMakeLists.txt`, plus the platform files chosen in `Reuse or
  write the platform sources`_. Add :sourcedir:`pjlib/include` to the include path and
  define the macro that selects the OS header. Without ``PJ_AUTOCONF``, ``config.h`` must
  also recognise the CPU from the compiler's macros (`Porting to a new CPU
  architecture`_). This way of building PJLIB has not been tested recently.

In :source:`pjlib/CMakeLists.txt`, the platform sources are chosen in the block under the
comment "system APIs": a Windows branch, and a branch for everything else that compiles
the POSIX files, with one case inside it for Zephyr that replaces ``ip_helper_generic.c``.
A new system adds its case the same way, tested on a variable its toolchain file or build
sets:

.. code-block:: cmake

   if(ZEPHYR_BASE)
     target_sources(pjlib PRIVATE src/pj/ip_helper_zephyr.c)
   elseif(XOS)
     target_sources(pjlib PRIVATE src/pj/ip_helper_xos.c)
   else()
     target_sources(pjlib PRIVATE src/pj/ip_helper_generic.c)
   endif()


The GNU build
~~~~~~~~~~~~~

For a system built with ``./configure --host=<triplet>``, ``aconfigure.ac`` chooses the
platform objects in ``ac_os_objs`` by matching the target triplet, and defines the
system's macro in the same way (``PJ_RTEMS`` for ``*rtems*``). Add the system's pattern to
those ``case`` statements. After editing ``aconfigure.ac``, regenerate ``aconfigure`` with
``autoconf -o aconfigure aconfigure.ac``, using autoconf 2.72; other versions rewrite
thousands of unrelated lines. See :doc:`build systems </get-started/build-systems/index>`.


Visual Studio
~~~~~~~~~~~~~

The Visual Studio projects are for Windows targets only. A port to another system does not
touch them, except that a new source file common to all platforms is added to
:source:`pjlib/build/pjlib.vcxproj` as well.


config_site.h
~~~~~~~~~~~~~

Every build needs ``pjlib/include/pj/config_site.h``, which the user writes; it is not in
the repository. CMake creates an empty one if it is missing, and an empty one builds with
desktop sizes that do not fit a small target. A port should therefore provide a preset for
the platform in :source:`pjlib/include/pj/config_site_sample.h`, as ``PJ_CONFIG_ZEPHYR``
is, and check in its build that ``config_site.h`` selects it:

.. code-block:: c

   #define PJ_CONFIG_ZEPHYR 1
   #include <pj/config_site_sample.h>


Settings that describe the platform belong in the OS header. Settings that size the
library for a kind of device belong in the preset.


Sizing PJLIB for a small target
-------------------------------

The defaults assume a desktop. On a target with hundreds of kilobytes of RAM, set at least
these, and measure rather than estimate:

.. list-table::
   :header-rows: 1

   * - What
     - Setting
     - Default
     - Note
   * - Sockets per I/O queue
     - :c:macro:`PJ_IOQUEUE_MAX_HANDLES`
     - 64
     - 16 in the Zephyr preset; each key with its lock is allocated up front
   * - Thread stacks
     - :c:macro:`PJ_THREAD_DEFAULT_STACK_SIZE`, and the size each
       :cpp:any:`pj_thread_create()` asks for
     - 8192
     - The RTOS's main thread stack is set in the RTOS
   * - Log buffer on the stack
     - :c:macro:`PJ_LOG_MAX_SIZE`
     - 4000
     -
   * - Log messages compiled in
     - :c:macro:`PJ_LOG_MAX_LEVEL`
     - 5
     - Keep 5 while bringing the port up; lower it to save flash
   * - Group lock pool
     - :c:macro:`PJ_GRP_LOCK_POOL_SIZE`
     - 512
     -
   * - Floating point
     - :c:macro:`PJ_HAS_FLOATING_POINT`
     - 1
     - 0 without an FPU


Stack use is found by measurement. Build with :c:macro:`PJ_OS_HAS_CHECK_STACK` 1 and PJLIB
records each thread's deepest stack use at every :c:macro:`PJ_CHECK_STACK`;
:cpp:any:`pj_thread_get_stack_max_usage()` returns it and ``pjlib-test`` prints it at the
end ("Stack max usage"). Turn on the RTOS's stack overflow detection as well, so that an
overflow faults instead of corrupting memory.

The memory of the libraries above PJLIB is sized by their own settings; see :doc:`Memory
footprint on Zephyr </get-started/zephyr/memory-footprint>` for measured figures and
:doc:`footprint optimization </guides/performance/footprint-optimization>`.


Testing the port
----------------

``pjlib-test``, in :sourcedir:`pjlib/src/pjlib-test`, tests the operating system
abstraction above all, which makes it the test of a port. Its tests, as ``pjlib-test
--list`` shows them:

.. list-table::
   :header-rows: 1

   * - Area
     - Tests
   * - C library and basics
     - ``errno_test``, ``exception_test``, ``string_test``, ``list_test``,
       ``atomic_slist_test``, ``pool_test``, ``fifobuf_test``, ``rbtree_test``,
       ``hash_test``, ``rand_test``, ``csrand_test``
   * - OS core
     - ``os_test``, ``atomic_test``, ``mutex_test``, ``thread_test``, ``sleep_test``,
       ``timestamp_test``, ``timer_test``
   * - Sockets
     - ``sock_test``, ``select_test``
   * - I/O queue
     - ``udp_ioqueue_test``, ``tcp_ioqueue_test``, ``udp_ioqueue_unreg_test``,
       ``ioqueue_stress_test``, ``activesock_test``, and ``iocp_unregister_test`` (with
       threads, for any I/O queue backend)
   * - TLS
     - ``ssl_sock_test``, ``ssl_sock_stress_test``
   * - Files
     - ``file_test``
   * - Benchmarks
     - ``pool_perf_test``, ``sock_perf_test``, ``ioqueue_perf_test0``,
       ``ioqueue_perf_test1``


Run them in roughly that order while bringing a port up, a few at a time: name the tests
on the command line, and add ``--stop-err`` and ``--log-no-cache`` so that output appears
as it is produced. A failure in a later group is often a fault in an earlier one.


Building pjlib-test for an RTOS
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An RTOS image has no command line, may never exit, and has little RAM.
:sourcedir:`zephyr/tests/pjlib` shows what that takes:

- **A main without arguments.** :source:`pjlib/src/pjlib-test/main.c` has a Zephyr variant
  of ``main()`` that takes the arguments from a build setting and always passes
  ``--ci-mode -w 0``: wider timing tolerances, and no worker thread, so that tests run one
  at a time.
- **The sources as a list.** :source:`pjlib/CMakeLists.txt` puts the test sources in an
  interface target, ``pjlib-test-sources``, so that the RTOS application compiles the same
  list as the desktop test.
- **A network of its own.** The socket tests talk to themselves over loopback, so the
  image needs a loopback interface, enough sockets and network buffers for the tests that
  open many at once, and a resolver that answers for ``localhost``.
- **Test sizes that follow the target.** :source:`pjlib/src/pjlib-test/test_profile.h`
  holds the facts about the target that tests scale by, each of which the build can set:
  ``PJTEST_TARGET_RAM_KB``, the RAM that sizes allocations and counts;
  ``PJTEST_SLOW_CPU``, which shortens loops; ``PJTEST_TIME_PASSES_WHEN_BUSY``, 0 on a
  simulator whose clock stops while code runs; ``PJTEST_HAS_OUTSIDE_ROUTE``, 0 when
  loopback is the only interface. ``test.h`` in the same directory has an
  ``INCLUDE_<NAME>_TEST`` macro per test for leaving one out.
- **Larger limits than the product's.** The tests register more sockets than a product
  does, so the test application raises :c:macro:`PJ_IOQUEUE_MAX_HANDLES` in its own build
  rather than in ``config_site.h``.

When a test fails on the new platform, first decide whether the platform, the port or the
test is at fault. Several tests assumed a desktop, such as a million-byte buffer or a
socket sending to itself; fix those in the test, in a way that still tests the desktop,
and run the changed test on the desktop and on the target before submitting it.


What to run
~~~~~~~~~~~

- Every configuration the port supports: with threads and single threaded at least.
- An emulator and real hardware. An emulator is quick and can run in CI, but it has faults
  of its own: the Zephyr port met an emulated Ethernet controller that dropped full-size
  frames and an emulated clock that ran slow. Results on hardware decide.
- The suites of the other libraries once PJLIB passes: ``pjlib-util-test``,
  ``pjnath-test``, ``pjmedia-test`` and ``pjsip-test``. They found faults that
  ``pjlib-test`` did not.
- A real call. For Zephyr this was the sample
  :source:`pjsip-apps/src/samples/embedded_ua.c`, a SIP user agent on PJSIP and PJMEDIA
  without PJSUA-LIB, registering to a SIP server and taking four calls at once with SRTP.

The Zephyr port runs the five suites on three targets, a native simulator, a Cortex-M33
under QEMU and a NUCLEO-H563ZI board, in both threading configurations, except the
threaded pjsip-test, which does not fit the board's 640 KB. CI builds every suite and
sample for the simulator and for QEMU, and runs ``pjlib-test``, on every push to
``master`` and on every pull request that is not a draft and changes the libraries, the
samples or the Zephyr files: :doc:`test suites on Zephyr </get-started/zephyr/test-suites>`.


Beyond PJLIB
------------

With PJLIB ported, the rest is mostly configuration, except for the sound device; see
:doc:`porting-audio-video-codecs`.


Lessons from the Zephyr port
----------------------------

What was not obvious, and applies to any RTOS:

- **A POSIX layer is not POSIX.** Every difference found was small and each took a
  setting: pthread keys that do not serve the main thread, thread attributes that own the
  stack, a ``sockaddr_in`` without padding, no ``FIONBIO``, no ``getifaddrs()``, no
  ``inet_aton()``. Expect a dozen such differences and give each a named setting in the OS
  header with a comment saying why.
- **Describe the platform in a header, do not probe it.** Configure-time probes run on the
  build machine's idea of the system. Zephyr's branch in ``config.h`` is first for this
  reason.
- **Unseeded random numbers look like a protocol fault.** The second registration was
  rejected because the identifiers repeated from the previous boot.
- **Structure layouts are assumed.** Socket address structures are passed straight to the
  OS; compare them before the first socket test.
- **Size from measurements, and expect the peak, not the steady state.** With desktop pool
  sizes one call used 82 KB of heap, and 46 KB after sizing. The peak comes while a call
  is being answered, with memory of earlier calls still held by transaction timers.
- **Out of memory is fatal unless prevented.** The sample refuses a new call when the free
  heap is below what a call needs, rather than run out while setting it up.
- **Keep the defaults that protect memory.** Turning off the I/O queue's safe
  unregistration saves 13 KB for sixteen keys, and lets the I/O queue use a key after the
  pool that holds it has been released. The Zephyr preset keeps it on.
- **Emulators lie in their own ways.** Check the clock rate and the network path of the
  emulator before trusting a measurement or blaming the port.
- **Logging changes timing.** At a high log level on a slow serial console, the thread
  that logs stalls and media breaks up.
- ``exit()`` **may not end anything.** Test harnesses must detect the end of a run from
  the output.
- **Tests carry desktop assumptions.** Budget time for the test suites themselves: sizes,
  timing, the number of sockets, and the ability to reach other hosts.
- **Keep the port in the main tree and in CI.** A port kept outside the tree stops
  building with the next unrelated change.


Checklist
---------

#. The platform's toolchain, console, IP stack and emulator work without PJLIB.
#. ``pjlib/include/pj/compat/os_xos.h`` exists, with every setting commented, and
   ``config.h`` selects it before ``PJ_AUTOCONF``.
#. The byte order and pointer alignment of the CPU are right.
#. The threading model is chosen; thread-local storage works in every thread that calls
   PJLIB, the main thread included.
#. :cpp:any:`pj_sockaddr_in` and :cpp:any:`pj_sockaddr_in6` match the system's structures,
   or IPv6 is off.
#. :cpp:any:`pj_gethostip()` returns the device's address.
#. :cpp:any:`pj_rand()` differs from boot to boot, and SRTP gets its keys from the
   hardware generator through :cpp:any:`pj_csrand_bytes()`, or from the TLS library.
#. The clock advances at real speed, with millisecond resolution.
#. The platform builds from the RTOS's build system, with a ``config_site.h`` preset.
#. ``pjlib-test`` passes, in every threading configuration, on the emulator and on
   hardware.
#. The heap and every stack are sized from measured peaks, with stack overflow detection
   on.
#. The test suites of the other libraries pass, and a call works.
#. CI builds the port.
