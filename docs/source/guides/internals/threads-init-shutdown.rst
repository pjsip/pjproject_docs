Initializing and Shutting Down PJSUA-LIB in a Secondary Thread
==============================================================

To use PJSIP, it is recommended to call :cpp:any:`pj_init` and :cpp:any:`pj_shutdown()` from the main thread. After :cpp:any:`pj_init()` is completed, application can continue with the initialization or create a secondary/worker thread and register the thread by calling :cpp:any:`pj_thread_register()` 

Creating a secondary thread is especially recommended, sometimes necessary, for apps that require main thread to be responsive, such as GUI apps, or apps that use video, or real-time apps.

As described in :doc:`Basic API documentation </api/generated/pjsip/group/group__PJSUA__LIB__BASE>`, app needs to call :cpp:any:`pjsua_create()`, optionally :cpp:any:`pjsua_pool_create()`, and :cpp:any:`pjsua_init()` to perform the initialization. Then app must call :cpp:any:`pjsua_start()` to start PJSUA and finally after everything is done, call :cpp:any:`pjsua_destroy()` to shut it down. Sample code, where
``worker_thread()`` runs in a thread that the application created
without PJLIB, for example with the GUI framework or the OS's thread
API (a thread created with :cpp:any:`pj_thread_create()` is registered
already):

.. code-block:: c

 #include <pjsua-lib/pjsua.h>

 int main(void)
 {
     pj_init();

     // Continue with PJSUA initialization here, or create a secondary
     // thread that runs worker_thread() and wait until it has called
     // pjsua_destroy()

     pj_shutdown();
     return 0;
 }

 void worker_thread(void)
 {
     pj_thread_desc desc;
     pj_thread_t *thread;
     pj_pool_t *pool;

     // Register the thread, after pj_init() is called
     pj_bzero(desc, sizeof(desc));
     pj_thread_register("worker", desc, &thread);

     // Create pjsua and pool
     pjsua_create();
     pool = pjsua_pool_create("app", 1000, 1000);

     // Init pjsua
     pjsua_init(NULL, NULL, NULL);

     // Start pjsua
     pjsua_start();

     // Create transports and accounts, and run the application,
     // allocating from pool

     // Release the pool and destroy pjsua
     pj_pool_release(pool);
     pjsua_destroy();
 }

``desc`` must stay valid for as long as the thread uses PJLIB: here it
lives until ``worker_thread()`` returns, after :cpp:any:`pjsua_destroy()`.
:cpp:any:`pjsua_create()` calls :cpp:any:`pj_init()` and
:cpp:any:`pjsua_destroy()` calls :cpp:any:`pj_shutdown()`, so the calls
stay matched.


When restarting the library, after :cpp:any:`pjsua_destroy()` is completed, application needs to call :cpp:any:`pj_shutdown()` and :cpp:any:`pj_init()` in the main thread.

Application also needs to make sure that the number of calls to :cpp:any:`pj_shutdown()` matches with the calls to :cpp:any:`pj_init()`.
