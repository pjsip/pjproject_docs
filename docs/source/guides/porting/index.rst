Porting PJSIP to a New Platform
===============================

How to port PJSIP to a new operating system, RTOS or CPU. Most of a port is porting
PJLIB, PJSIP's base library, which the other libraries use for everything that depends on
the platform; the rest is the sound device and the choice of codecs. Both pages are
written from the port to Zephyr RTOS (in pjproject ``master`` after 2.18, :pr:`5406`), the most recent port.

.. toctree::
   :maxdepth: 1

   Porting PJLIB <porting-pjlib>
   Audio, video and codecs <porting-audio-video-codecs>

For the Zephyr port itself, see :doc:`/get-started/zephyr/index`.
