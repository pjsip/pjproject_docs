No Audio Heard in the Local Speaker in PJSIP
============================================

Checklists:

#. :any:`/troubleshooting/audio/checks/sound-device-selection`
#. Check that no other application is using the devices. It is common to not be 
   able to use sound device when other application is using the device.
#. :any:`/troubleshooting/audio/checks/microphone-loopback`. Check that speaker is functioning 
   properly by looping-back microphone to speaker device.
#. :any:`/troubleshooting/audio/checks/play-wav-file`.
#. :any:`/troubleshooting/audio/checks/rtp-received`
#. :any:`/guides/network/getting-around-nat`
#. :any:`/troubleshooting/audio/checks/conference-bridge-connections`. Check that the call is 
   connected to the sound device in the conference bridge.
#. :any:`/troubleshooting/audio/checks/cpu-usage`
