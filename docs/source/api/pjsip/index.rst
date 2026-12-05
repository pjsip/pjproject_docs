PJSIP API Reference
===================

PJSIP is PJSIP's SIP stack: SIP messages and their parser, the UDP, TCP and TLS
transports, server resolution, authentication, transactions and dialogs, calls with the
INVITE session, registration, call transfer, presence and other SIP extensions. It is
built as three libraries, PJSIP (the core), PJSIP-UA and PJSIP-SIMPLE, on :doc:`PJLIB
</api/pjlib/index>` and :doc:`PJLIB-UTIL </api/pjlib-util/index>`, with :doc:`PJMEDIA
</api/pjmedia/index>` for SDP. :doc:`PJSUA-LIB </api/pjsua-lib/index>` and
:doc:`PJSUA2 </api/pjsua2/index>` are built on it. Its design is explained in the
:doc:`/guides/internals/pjsip-developer-guide`.

.. toctree::
   :maxdepth: 1
   :caption: Table of Contents

   Features <features>
   Using PJSIP <using>
   API groups <api-groups>
   Samples <samples>
