High Jitter Reported by the Remote Party in PJSIP
=================================================

Checklists:

#. Check if this is a network condition rather than problem with transmission.
#. When the transmission of the RTP packet is driven by the sound device clock
   (see :any:`/guides/audio/audio-media-flow` page for the complete explanation),
   the performance of the transmission is affected by the performance of the sound
   device. Since 2.16 (:pr:`4255`), PJSUA-LIB and PJSUA2 use a software clock by
   default instead (:cpp:any:`pjsua_media_config::snd_use_sw_clock`), which paces the
   transmission; the sound device then matters only when that setting is off. If the sound device doesn't deliver the captured frame in timely manner,
   the outgoing RTP transmission will have jitter in it. See
   :any:`/troubleshooting/audio/checks/sound-device-quality`
   for more information.

Note that normally a jitter in the transmission shouldn't cause problems, since 
the jitter is not very big and the receiving party should be able to accomodate this
with a de-jitter buffer.
