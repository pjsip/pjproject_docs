PJSUA-LIB Programming Guidelines: Threads, Pools and Error Handling
===================================================================

This page gives the rules for using PJSUA-LIB correctly. It is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`.

.. PLACEHOLDER: partly written

.. note::

   **To be written.** The summary below comes from the PJSUA-LIB reference. Still to
   add, each in its own section:

   - worker threads and polling: :cpp:any:`pjsua_handle_events()`; registering threads created
     by the application; see :doc:`/guides/internals/threads-init-shutdown`
   - which thread callbacks run on, and what they may do
   - memory pools
   - error handling with ``pj_status_t``
   - locking; see :doc:`/guides/internals/group-lock`


Summary
-------

- **Follow the lifecycle:** :cpp:any:`pjsua_create()`, :cpp:any:`pjsua_init()`, the
  transports and accounts, :cpp:any:`pjsua_start()`, and :cpp:any:`pjsua_destroy()` at
  the end. Fill each settings structure with its ``_default()`` function before changing
  it.
- **Create at least one transport before the accounts,** and one account, local or
  registered, before making or receiving calls.
- **Keep callbacks short.** They run in PJSUA-LIB's threads, often with the library's
  locks held; do not block or wait in them. Hand long work to a thread of your own.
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
