PJSUA2 Call Control: Hold, Transfer and DTMF
============================================

This page covers controlling a PJSUA2 call while it runs. It is part of the :doc:`PJSUA2 Guide </pjsua2/intro>`.

.. PLACEHOLDER: to be written

.. note::

   **To be written.** This page will cover:

   - hold and resume: :cpp:any:`pj::Call::setHold()`, and :cpp:any:`pj::Call::reinvite()` to resume
   - blind and attended transfer: :cpp:any:`pj::Call::xfer()`, :cpp:any:`pj::Call::xferReplaces()`, :cpp:any:`pj::Call::onCallTransferRequest()`
   - DTMF: :cpp:any:`pj::Call::dialDtmf()`, :cpp:any:`pj::Call::sendDtmf()`, :cpp:any:`pj::Call::onDtmfEvent()`; the methods are in :doc:`/guides/sip/dtmf`
   - re-INVITE and UPDATE: :cpp:any:`pj::Call::reinvite()`, :cpp:any:`pj::Call::update()`
   - redirection (3xx) responses; see :doc:`/guides/sip/redirection`
