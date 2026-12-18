Using PJLIB in an Application
=============================

PJLIB is the base library of PJSIP. The libraries above it use it, and an application
can use it directly too, whichever PJSIP API it is written against (PJSUA2, PJSUA-LIB or
the lower layers). This page explains how to build and include PJLIB, and the rules for
using it correctly and portably. It is part of the :doc:`PJLIB API Reference <index>`.

To build PJSIP, PJLIB included, follow the steps for your target platform in the Get
Started section, starting from :doc:`/get-started/guidelines-platform`. To build an
application with it, see :doc:`/get-started/posix/using`,
:doc:`/get-started/windows/using` or :doc:`/get-started/build-systems/cmake/using`. With the GNU build,
the library is ``pjlib/lib/libpj-<target>.a``, and pkg-config (``libpjproject``) gives
the flags for all of PJSIP.


A minimal PJLIB program
-----------------------

This program initializes PJLIB, creates a memory pool, copies a string into it, logs the
string and cleans up. ``<pjlib.h>`` includes all of PJLIB; a program can include
individual headers instead, such as ``<pj/log.h>`` and ``<pj/pool.h>``.

.. code-block:: c

   #include <pjlib.h>

   #define THIS_FILE   "hello_pjlib.c"

   int main(void)
   {
       pj_caching_pool cp;
       pj_pool_t *pool;
       pj_str_t greeting;

       /* Initialize PJLIB before calling any other PJLIB function */
       if (pj_init() != PJ_SUCCESS)
           return 1;

       /* Create a pool factory, then a pool from it */
       pj_caching_pool_init(&cp, &pj_pool_factory_default_policy, 0);
       pool = pj_pool_create(&cp.factory, "hello", 1000, 1000, NULL);

       /* Copy a C string into the pool. The copy is not NUL-terminated. */
       pj_strdup2(pool, &greeting, "Hello, PJLIB!");

       /* Print a pj_str_t with "%.*s", giving its length */
       PJ_LOG(3, (THIS_FILE, "%.*s (%d characters)",
                  (int)greeting.slen, greeting.ptr, (int)greeting.slen));

       /* Release the pool and the factory, then shut down PJLIB */
       pj_pool_release(pool);
       pj_caching_pool_destroy(&cp);
       pj_shutdown();
       return 0;
   }

The output, after PJLIB's own log line:

.. code-block:: text

   15:51:34.460          hello_pjlib.c  Hello, PJLIB! (13 characters)

Used here: :cpp:any:`pj_init()`, :cpp:any:`pj_caching_pool_init()`,
:cpp:any:`pj_pool_create()`, :cpp:any:`pj_strdup2()`, :c:macro:`PJ_LOG`,
:cpp:any:`pj_pool_release()`, :cpp:any:`pj_caching_pool_destroy()` and
:cpp:any:`pj_shutdown()`.


Guidelines for using PJLIB
--------------------------

To use PJLIB correctly and portably:

- **Call** :cpp:any:`pj_init()` **first**, before any other PJLIB function, and
  :cpp:any:`pj_shutdown()` when done. Calls are counted: each :cpp:any:`pj_init()` needs
  its own :cpp:any:`pj_shutdown()`, and PJLIB shuts down only at the last one.
- **Register threads that PJLIB did not create.** A thread created by the application, or
  by another library such as an audio driver, must call :cpp:any:`pj_thread_register()`
  before it calls any PJLIB function. Otherwise PJLIB asserts with "Calling pjlib from
  unknown/external thread".
- **Compile the application with the same configuration as the libraries:** the same
  ``pj/config_site.h`` and the same macros on the command line. Many structures in the
  public headers depend on the configuration, so a mismatch gives the application and
  the libraries different layouts of the same structure.
- **Check every** :cpp:any:`pj_status_t`. :cpp:any:`PJ_SUCCESS` (zero) means success;
  :cpp:any:`pj_strerror()` gives the message for any other value.
- **Use** :cpp:any:`pj_str_t` **for strings.** PJLIB strings are not NUL-terminated; use the
  :doc:`string API </api/generated/pjlib/group/group__PJ__PSTR>` on them.
- **Allocate from pools**, not with ``malloc()``.
- **Log with** :c:macro:`PJ_LOG`, not with ``<stdio.h>``.
- **Use PJLIB's abstractions** rather than the C library and operating system APIs
  directly, so that the application ports wherever PJLIB does.
