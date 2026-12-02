PJSUA-LIB Programming Guidelines: Threads, Pools and Error Handling
===================================================================

This page gives the rules for using PJSUA-LIB correctly. It is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`.

.. PLACEHOLDER: to be written

.. note::

   **To be written.** This page will cover:

   - worker threads and polling: :cpp:any:`pjsua_handle_events()`; registering threads created
     by the application; see :doc:`/guides/internals/threads-init-shutdown`
   - which thread callbacks run on, and what they may do
   - memory pools
   - error handling with ``pj_status_t``
   - locking; see :doc:`/guides/internals/group-lock`
