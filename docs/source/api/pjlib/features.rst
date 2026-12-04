PJLIB Key Concepts and Features
===============================

PJLIB is the base library of PJSIP, the lowest layer under PJLIB-UTIL, PJNATH, PJMEDIA,
PJSIP, PJSUA-LIB and PJSUA2. This page explains the ideas behind it. For everything PJLIB
provides, see :doc:`api-groups`; for how to use it in an application, see :doc:`using`.

.. contents:: Table of Contents
    :depth: 2


Portability
-----------

PJLIB runs on 32-bit and 64-bit processors, big or little endian, with or without threads,
with or without a floating point unit, and with or without a memory management unit (MMU):
the Zephyr RTOS port runs on Cortex-M33 microcontrollers, which have none. Everything
that differs between operating systems, such as threads, locks, clocks, sockets and files,
is behind PJLIB's own API, so code written against PJLIB ports wherever PJLIB does. It is
known to run on these platforms:

.. include:: /common/common_os_list.rst

To port PJLIB to another platform, see :doc:`/guides/porting/porting-pjlib`.


Small footprint
---------------

Most features can be enabled or disabled at compile time, to trade size for functionality;
see :doc:`Build Configuration </api/generated/pjlib/group/group__pj__config>` and
:doc:`/guides/performance/footprint-optimization`.

For measured figures, see :doc:`/get-started/zephyr/memory-footprint`. There, a complete
SIP user agent with SRTP calls (the embedded_ua sample), together with Zephyr and its
network stack, takes roughly 350 KB of flash and 180 KB of RAM for one call over UDP on a
Cortex-M33.


Memory pools instead of malloc()
--------------------------------

PJLIB and the libraries above it do not call ``malloc()`` and ``free()`` for their
objects. Memory comes from :doc:`pools </api/generated/pjlib/group/group__PJ__POOL__GROUP>`:

- an object, such as a SIP transaction or a media stream, gets a pool and allocates
  everything it needs from it;
- allocating from a pool is a fast O(1) operation, and there is no ``free()`` for a single
  allocation;
- when the object is destroyed, its pool is released, and everything allocated from it
  with it.

Allocation is fast and predictable, and no single allocation can be forgotten: it is
freed with its pool. A pool is not thread safe: the object that owns it is expected to serialize
access to it. Pools get their memory from a pool factory, usually the caching pool
(:cpp:any:`pj_caching_pool`), which keeps released memory for reuse.


Strings that are not NUL-terminated
-----------------------------------

A PJLIB string, :cpp:any:`pj_str_t`, is a pointer and a length, and is not NUL-terminated.
A string can therefore point into a larger buffer, such as a part of a received packet,
without being copied, which is how PJSIP parses messages. Use the :doc:`string API
</api/generated/pjlib/group/group__PJ__PSTR>` on these strings, not the functions of
``<string.h>``, and print them with ``"%.*s"`` and the length; :doc:`using` has an
example.


Asynchronous network I/O
------------------------

PJLIB's network I/O is asynchronous. Sockets are registered with an :doc:`I/O queue
</api/generated/pjlib/group/group__PJ__IOQUEUE>`, which follows the proactor pattern: the
application starts an operation, such as a receive, and is called back when it completes.
The application runs the I/O queue either by polling it from its own loop, or from worker
threads.

The I/O queue has backends for ``select()``, the default on every platform, and for epoll,
kqueue and Windows I/O completion ports, chosen at build time with
:c:macro:`PJ_IOQUEUE_IMP`. Above it, the :doc:`active socket
</api/generated/pjlib/group/group__PJ__ACTIVESOCK>` simplifies common uses, and the
:doc:`secure socket </api/generated/pjlib/group/group__PJ__SSL__SOCK>` adds TLS over
OpenSSL, GnuTLS, Mbed TLS, Apple's Network framework or Secure Transport, or Windows
Schannel (see :doc:`/guides/security/ssl-tls`). For tuning, see
:doc:`/guides/performance/performance-optimization`.


Threads are optional
--------------------

PJLIB can be built without threads (``PJ_HAS_THREADS`` set to 0, on POSIX platforms). The
whole of PJSIP then runs from one thread, which polls the I/O queue and the :doc:`timer
heap </api/generated/pjlib/group/group__PJ__TIMER>`. This suits small devices, and is the
simplest way to bring up a new platform.

With threads, PJLIB provides :doc:`threads </api/generated/pjlib/group/group__PJ__THREAD>`
and the usual means to synchronize them, from :doc:`mutexes
</api/generated/pjlib/group/group__PJ__MUTEX>` to the :doc:`group lock
</api/generated/pjlib/group/group__PJ__GRP__LOCK>` that PJSIP uses for its objects. A
thread that PJLIB did not create must be registered with :cpp:any:`pj_thread_register()`
before it calls PJLIB.


Errors and exceptions
---------------------

Functions return :cpp:any:`pj_status_t`: :cpp:any:`PJ_SUCCESS`, or an error code. The
codes of PJLIB, of the libraries above it and of the operating system share one number
space, so one code identifies an error anywhere in PJSIP, and :cpp:any:`pj_strerror()`
gives the message for any of them. See :doc:`Error Subsystem
</api/generated/pjlib/group/group__pj__errno>`.

Inside the libraries, PJLIB also has a ``PJ_TRY``/``PJ_CATCH`` construct to propagate
errors, used by the memory pool and by PJLIB-UTIL's scanner. See :doc:`Exception Handling
</api/generated/pjlib/group/group__PJ__EXCEPT>`.

.. code-block:: c

   #define SYNTAX_ERROR  1

   PJ_TRY {
       msg = NULL;
       msg = parse_msg(buf, len);
   }
   PJ_CATCH (SYNTAX_ERROR) {
       /* handle the error */
   }
   PJ_END;


Logging
-------

All of PJSIP logs through PJLIB's :doc:`logging facility
</api/generated/pjlib/group/group__PJ__LOG>`. The level of detail is set at compile time
(:c:macro:`PJ_LOG_MAX_LEVEL`, which also controls the library size) and at run time
(:cpp:any:`pj_log_set_level()`). The output goes to the console by default, or to a
function of the application (:cpp:any:`pj_log_set_log_func()`), and what each line shows,
such as the time and the thread, is configurable (:cpp:any:`pj_log_set_decor()`).
