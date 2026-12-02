Getting Started with the PJSIP Libraries: embedded_ua.c
=======================================================

This page walks through :source:`pjsip-apps/src/samples/embedded_ua.c`, a complete user
agent written on PJSIP and PJMEDIA without PJSUA-LIB, which also runs on Zephyr RTOS.
It is part of the :doc:`PJSIP Guide </pjsip-guide/index>`.

.. PLACEHOLDER: to be written

.. note::

   **To be written.** This page will cover:

   - initializing PJLIB, the SIP endpoint and the transports
   - the modules: the user agent layer, the INVITE session, and the application module
   - dialogs, INVITE sessions and SDP negotiation
   - media streams, and pacing them with a clock
   - running everything from one thread by polling
   - building it on a desktop, and on Zephyr: :doc:`/get-started/zephyr/index`
