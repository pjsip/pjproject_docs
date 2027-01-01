No Audio Heard by the Remote Party in PJSIP
===========================================

Checklists:

#. :any:`/troubleshooting/audio/checks/sound-device-selection`
#. :any:`Check that microphone is functioning properly</troubleshooting/audio/checks/microphone-loopback>`
   by looping-back microphone to speaker device.
#. Check that no other application is using the sound devices. It is common to not be 
   able to use sound device when other application is using the device.
#. :any:`Check that the microphone is connected to the call in the conference bridge </troubleshooting/audio/checks/conference-bridge-connections>` 
#. :any:`/troubleshooting/audio/checks/rtp-transmit-address`.
#. Use *pjsua* on the remote side to check that packets are received. Follow 
   :any:`/troubleshooting/audio/checks/rtp-received` on how to use *pjsua* to verify 
   receipt of incoming RTP packets.
#. :any:`/troubleshooting/audio/checks/cpu-usage`

