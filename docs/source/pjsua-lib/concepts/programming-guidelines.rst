PJSUA-LIB Programming Guidelines: Threads, Pools and Error Handling
===================================================================

The rules that every PJSUA-LIB application follows: how it receives events, handles
errors, works with the library's threads, manages memory and strings, and keeps the IDs
of objects valid. It is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`; the
objects and callbacks are introduced in :doc:`overview`.

.. contents:: Table of Contents
    :depth: 2


Callbacks
---------

The library reports events through the callbacks in :cpp:any:`pjsua_callback` (see
:doc:`overview`). A callback runs in one of the library's threads (see `Threads`_),
sometimes with a lock of the library held, such as the lock of a call's dialog, and the
library waits for it, so:

- **Return quickly.** Hand long work, and anything that waits for the user, to another
  thread.
- **Do not wait for another thread** that may call PJSUA-LIB: it may need a lock that
  the callback's thread holds, and both then wait forever.
- **Protect shared data.** The application's data that callbacks and other threads use
  needs the application's own locking. Do not hold such a lock while calling PJSUA-LIB,
  for the same reason.

A callback may call PJSUA-LIB, for example to answer a call in
:cpp:any:`pjsua_callback::on_incoming_call`, as :doc:`/pjsua-lib/getting-started` does.


Error handling
--------------

Most functions return a ``pj_status_t``: ``PJ_SUCCESS`` (0) when they succeed, and an
error code otherwise. Check it after every call that can fail. To show an error:

- :cpp:any:`pjsua_perror()` logs a message, the operation and the error's description,
  as the ``CHECK()`` macro of :doc:`/pjsua-lib/getting-started` does.
- :cpp:any:`pj_strerror()` writes the error's description to a buffer of
  :c:macro:`PJ_ERR_MSG_SIZE` characters.

The error codes are in ranges, one per source:

- from 70000: PJLIB's own errors, such as ``PJ_ENOMEM`` or ``PJ_ETIMEDOUT``;
- from 120000: the operating system's errors, 120000 plus the system's error number;
- from 170000: PJSIP's; 170000 plus a SIP status code is that status as an error, such as
  170408 for 408 Request Timeout (:c:macro:`PJSIP_ERRNO_FROM_SIP_STATUS`), and PJSIP's
  own errors start at 171000;
- from 220000: PJMEDIA's; from 320000: PJLIB-UTIL's; from 370000: PJNATH's.

For example, the program in `Threads`_ creates a second UDP transport on a port that is
in use. The library logs the error itself, and the program prints it with
:cpp:any:`pj_strerror()`:

.. code-block:: text

   10:15:06.373           pjsua_core.c  bind() error: Address already in use [status=120098]
   Error 120098: Address already in use

120098 is the operating system's error 98, ``EADDRINUSE`` on Linux.


Asynchronous operations
-----------------------

Every operation that sends a SIP request is asynchronous: the function returns once the
request is sent, and a callback reports the result later. For example,
:cpp:any:`pjsua_call_make_call()` returning ``PJ_SUCCESS`` means that the call has
started, not that it is answered; :cpp:any:`pjsua_callback::on_call_state` reports its
progress. Likewise, :cpp:any:`pjsua_callback::on_reg_state2` reports the result of a
registration, and :cpp:any:`pjsua_callback::on_acc_send_request` the response to
:cpp:any:`pjsua_acc_send_request()`.


Threads
-------

The PJSUA-LIB API is thread-safe: any registered thread may call it. By default the
library has:

- one worker thread (:cpp:any:`pjsua_config::thread_cnt`, 1 by default), which receives
  the SIP messages and runs the timers, and where most callbacks run;
- one media thread (:cpp:any:`pjsua_media_config::thread_cnt`, 1 by default), which
  receives the RTP and RTCP packets.

Some callbacks run in other threads, such as the media threads for
:cpp:any:`pjsua_callback::on_media_event`. A callback may also run in the application's
thread, during the PJSUA-LIB function that it called. The application must be ready for
its callbacks to run in any of these threads.

With :cpp:any:`pjsua_config::thread_cnt` set to 0, the library creates no worker thread,
and the application polls it with :cpp:any:`pjsua_handle_events()`; the callbacks then
run in the thread that polls. This suits an application with an event loop of its own.
This program polls the library from its main thread, and shows where a timer callback
runs. It also creates a second transport on a port that is in use, to show an error:

.. code-block:: c

   #include <pjsua-lib/pjsua.h>
   #include <stdio.h>

   #define THIS_FILE   "poll_demo.c"

   static pj_thread_t *main_thread;
   static pj_bool_t timer_done = PJ_FALSE;

   /* With no worker thread, this runs in the thread that polls the library */
   static void on_timer(void *user_data)
   {
       PJ_UNUSED_ARG(user_data);
       printf("Timer callback in the main thread: %s\n",
              pj_thread_this() == main_thread ? "yes" : "no");
       timer_done = PJ_TRUE;
   }

   int main(void)
   {
       pjsua_config cfg;
       pjsua_logging_config log_cfg;
       pjsua_transport_config tp_cfg;
       char errmsg[PJ_ERR_MSG_SIZE];
       pj_status_t status;

       if (pjsua_create() != PJ_SUCCESS)
           return 1;
       main_thread = pj_thread_this();

       pjsua_config_default(&cfg);
       cfg.thread_cnt = 0;             /* no worker thread: the program polls */
       pjsua_logging_config_default(&log_cfg);
       log_cfg.console_level = 1;
       status = pjsua_init(&cfg, &log_cfg, NULL);
       if (status != PJ_SUCCESS)
           goto on_return;

       /* A second transport on the same port fails */
       pjsua_transport_config_default(&tp_cfg);
       tp_cfg.port = 50060;
       status = pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, NULL);
       if (status == PJ_SUCCESS)
           status = pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tp_cfg, NULL);
       if (status != PJ_SUCCESS) {
           pj_strerror(status, errmsg, sizeof(errmsg));
           printf("Error %d: %s\n", status, errmsg);
       }

       status = pjsua_start();
       if (status != PJ_SUCCESS)
           goto on_return;

       /* Poll the library until the timer has elapsed */
       pjsua_schedule_timer2(&on_timer, NULL, 100);
       while (!timer_done)
           pjsua_handle_events(10);

   on_return:
       pjsua_destroy();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

Its output:

.. code-block:: text

   10:15:06.162         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   10:15:06.163         sip_endpoint.c  .Creating endpoint instance...
   10:15:06.163                  pjlib  .select() I/O Queue created (0x5e7efa84c1c8)
   10:15:06.163         sip_endpoint.c  .Module "mod-msg-print" registered
   10:15:06.163        sip_transport.c  .Transport manager created.
   10:15:06.163           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   10:15:06.373           pjsua_core.c  bind() error: Address already in use [status=120098]
   Error 120098: Address already in use
   Timer callback in the main thread: yes


Registering the application's threads
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

PJLIB keeps information about each thread that calls it. The thread that called
:cpp:any:`pjsua_create()` is registered by it, and threads created with PJLIB's
:cpp:any:`pj_thread_create()` are registered when they start. A thread created in any
other way, with the platform's API or by a language runtime or a GUI toolkit, must
register with :cpp:any:`pj_thread_register()` before it calls PJSUA-LIB, or PJLIB
asserts. The ``pj_thread_desc`` that it passes must stay valid as long as the thread
calls PJSIP, so declare it where it lives that long, such as the thread's top function:

.. code-block:: c

   /* A thread created with the platform's API, here POSIX threads */
   static void *app_thread(void *arg)
   {
       pj_thread_desc desc;
       pj_thread_t *thread;

       PJ_UNUSED_ARG(arg);
       if (!pj_thread_is_registered()) {
           pj_bzero(desc, sizeof(desc));
           if (pj_thread_register("app_thread", desc, &thread) != PJ_SUCCESS)
               return NULL;
       }

       /* The thread may call PJSUA-LIB now, while desc is in scope */
       printf("Calls: %u\n", pjsua_call_get_count());
       return NULL;
   }

:cpp:any:`pj_thread_is_registered()` says whether the current thread is registered.


Running PJSUA-LIB in a thread of its own
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An application whose main thread must stay responsive, such as one with a GUI, may run
PJSUA-LIB in a thread of its own. :cpp:any:`pjsua_create()` calls :cpp:any:`pj_init()`,
and :cpp:any:`pjsua_destroy()` calls :cpp:any:`pj_shutdown()`; both are counted, so PJLIB
is shut down only by the last :cpp:any:`pj_shutdown()`. So:

#. In the main thread, call :cpp:any:`pj_init()` first.
#. Create the thread, which registers itself if it was not created with PJLIB, then
   calls :cpp:any:`pjsua_create()`, :cpp:any:`pjsua_init()` and the rest, and
   :cpp:any:`pjsua_destroy()` at the end.
#. In the main thread, after the library is destroyed, call :cpp:any:`pj_shutdown()`,
   as many times as :cpp:any:`pj_init()`.

PJLIB then stays initialized while PJSUA-LIB is destroyed and created again, and the
main thread stays registered. See also :doc:`/guides/internals/threads-init-shutdown`.


Memory pools
------------

PJSIP allocates memory from pools (:doc:`/api/generated/pjlib/group/group__PJ__POOL__GROUP`):
an application allocates from a pool many times, and frees the whole pool at once, not
each allocation. An application that needs memory for its use of PJSIP, for example for a
media port it adds to the conference bridge, creates a pool with
:cpp:any:`pjsua_pool_create()`, allocates from it with :cpp:any:`pj_pool_alloc()` or
:cpp:any:`pj_pool_zalloc()`, and releases it with :cpp:any:`pj_pool_release()` when
done:

.. code-block:: c

   pj_pool_t *pool;
   char *buf;

   /* A pool that starts with 1000 bytes and grows by 1000 bytes */
   pool = pjsua_pool_create("app", 1000, 1000);
   if (!pool)
       return PJ_ENOMEM;

   buf = (char*)pj_pool_alloc(pool, 200);
   pj_ansi_strxcpy(buf, "valid until the pool is released", 200);

   pj_pool_release(pool);

Release the pools before :cpp:any:`pjsua_destroy()`: it releases the pools left over,
with a log message at level 4, and a pointer into one of them is then invalid. The
library copies the settings structures and their strings that it keeps (see
:doc:`overview`), so these need no pool.


Strings
-------

PJSIP's strings are ``pj_str_t``: a pointer and a length, ``ptr`` and ``slen``. They are
not always terminated by a NUL character:

- Print one with ``"%.*s"``: ``printf("%.*s", (int)s.slen, s.ptr)``.
- :cpp:any:`pj_str()` makes one from a C string, without copying it.
- :cpp:any:`pj_strdup()` and :cpp:any:`pj_strdup2_with_null()` copy one into a pool.
- Compare them with :cpp:any:`pj_strcmp()`, :cpp:any:`pj_stricmp()` and
  :cpp:any:`pj_strcmp2()`, not with ``strcmp()``.

A ``pj_str_t`` that a callback receives as an argument is valid only during the
callback; copy what the application keeps. An information structure that the application
fills, such as a :cpp:any:`pjsua_call_info` from :cpp:any:`pjsua_call_get_info()`, has
its own buffer for its strings, so they are valid as long as the structure.


The lifetime of IDs
-------------------

- **Calls:** a call ID is valid until :cpp:any:`pjsua_callback::on_call_state` reports the
  call DISCONNECTED; the next call may get the same ID. Forget it there, with the
  application's data for the call.
- **Accounts:** :cpp:any:`pjsua_acc_del()` does not hang up the account's calls, which
  go on without it, with a warning in the log. Hang them up and wait until they are
  disconnected before deleting the account, or, at shutdown, call
  :cpp:any:`pjsua_destroy()` instead. See :doc:`/pjsua-lib/accounts`.
- **Shutdown:** :cpp:any:`pjsua_destroy()` hangs up what is left of the calls,
  unregisters the accounts and frees every object, so no ID is valid after it. See
  :doc:`/pjsua-lib/initialization`.


Summary
-------

- **Follow the life cycle:** :cpp:any:`pjsua_create()`, :cpp:any:`pjsua_init()`, the
  transports and accounts, :cpp:any:`pjsua_start()`, and :cpp:any:`pjsua_destroy()` at
  the end. Fill each settings structure with its ``_default()`` function before changing
  it.
- **Create at least one transport before the accounts,** and one account, local or
  registered, before making or receiving calls.
- **Keep callbacks short.** They run in PJSUA-LIB's threads, sometimes with a lock of
  the library held; do not block or wait in them. Hand long work to a thread of your own.
- **Register your own threads.** A thread that the application creates must call
  :cpp:any:`pj_thread_register()` before it calls PJSUA-LIB.
- **Connect the media yourself.** The conference bridge connects nothing by default;
  connect a call's port to the sound device (slot 0) and back with
  :cpp:any:`pjsua_conf_connect()` when its media is active, in
  :cpp:any:`pjsua_callback::on_call_media_state`.
- **Do not keep IDs of objects that are gone.** A call ID is free again after the call
  is disconnected, and may be given to the next call.
- **Check the return values** of the API, and print errors with
  :cpp:any:`pjsua_perror()`.
- **Use the lower layers through PJSUA-LIB:** :cpp:any:`pjsua_get_pjsip_endpt()` to add
  a SIP module, and :cpp:any:`pjsua_conf_add_port()` to add a custom media port, rather
  than creating another endpoint.

Next, :doc:`/pjsua-lib/initialization` explains how to start and stop the library.
