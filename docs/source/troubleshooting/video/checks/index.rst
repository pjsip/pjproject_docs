PJSIP Video Troubleshooting Checks
==================================

Procedures for narrowing down video problems in PJSIP. The symptom pages in
:doc:`/troubleshooting/video/index` say which checks to run.

Video-specific checks
---------------------

.. toctree::
   :maxdepth: 1

   Stream statistics <video-stream-statistics>


Shared with audio troubleshooting
---------------------------------

The following checks under :ref:`Audio Troubleshooting
<audio_troubleshooting_toc>` are equally applicable to video calls
and are referenced from the symptom-based pages above:

- :doc:`/troubleshooting/audio/checks/rtp-received` —
  is RTP being received at all?
- :doc:`/troubleshooting/audio/checks/incoming-rtp-quality` —
  network impairments (loss / jitter / late) on the receive path.
- :doc:`/troubleshooting/audio/checks/rtp-transmit-address` —
  is the local RTP send address something the peer can actually
  reach?
- :doc:`/troubleshooting/audio/checks/cpu-usage` — is
  the host CPU a bottleneck?
- :doc:`/troubleshooting/audio/checks/microphone-loopback` —
  send to self to narrow down sender vs receiver. The audio
  technique applies to video by analogy (capture device →
  conference → renderer).
