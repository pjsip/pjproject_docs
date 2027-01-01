PJMEDIA API Reference
=====================

PJMEDIA is PJSIP's media stack: RTP and RTCP, SDP offer and answer, audio and video
codecs, audio and video devices, the conference bridge, media processing such as the
jitter buffer and echo cancellation, and the media transports, including ICE and SRTP. It
is built as four libraries, PJMEDIA, PJMEDIA-Codec, PJMEDIA-Audiodev and
PJMEDIA-Videodev, on :doc:`PJLIB </api/pjlib/index>`, :doc:`PJLIB-UTIL
</api/pjlib-util/index>` and :doc:`PJNATH </api/pjnath/index>`, and can be used on its
own, without SIP. PJSUA-LIB and PJSUA2 use it for the media of their calls.

.. toctree::
   :maxdepth: 1
   :caption: Table of Contents

   Features <features>
   Using PJMEDIA <using>
   API groups <api-groups>
   Codecs <pjmedia-codec>
   Audio devices <pjmedia-audiodev>
   Video devices <pjmedia-videodev>
   Samples <samples>
