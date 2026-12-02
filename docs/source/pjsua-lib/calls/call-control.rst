PJSUA-LIB Call Control: Hold, Transfer and DTMF
===============================================

This page covers controlling a PJSUA-LIB call while it runs. It is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`.

.. PLACEHOLDER: to be written

.. note::

   **To be written.** This page will cover:

   - hold and resume: :cpp:any:`pjsua_call_set_hold2()`, :cpp:any:`pjsua_call_reinvite2()`
   - blind and attended transfer: :cpp:any:`pjsua_call_xfer()`, :cpp:any:`pjsua_call_xfer_replaces()`
   - DTMF: :cpp:any:`pjsua_call_dial_dtmf()`, :cpp:any:`pjsua_call_send_dtmf()`; the methods are in
     :doc:`/guides/sip/dtmf`
   - re-INVITE and UPDATE: :cpp:any:`pjsua_call_reinvite2()`, :cpp:any:`pjsua_call_update2()`
   - redirection (3xx) responses; see :doc:`/guides/sip/redirection`
