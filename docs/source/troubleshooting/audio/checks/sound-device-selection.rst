Checking that PJSIP Uses the Right Sound Device
===============================================
Some audio problems occur simply because the wrong device is being used by the application. 
One way to inspect which sound device is used is by setting the log level to 5 
(``--app-log-level=5`` argument with *pjsua*). Then when the the sound device is opened, 
for example when a call is established, it should display something like this:

::

 16:41:56.909            pjsua_aud.c  ..Opening sound device (speaker + mic) PCM@16000/1/20ms
 16:41:56.938             alsa_dev.c  ...Opened device alsa(pipewire) for playing, sample rate=16000, ch=1, bits=16, period size=320 frames, latency=140 ms
 16:41:56.973             alsa_dev.c  ...Opened device alsa(pipewire) for capture, sample rate=16000, ch=1, bits=16, period size=320 frames, latency=100 ms

The "Opened device" lines with the device's name come from the ALSA backend on Linux;
other backends (Core Audio, WMME, WASAPI, Android, iOS) do not log the name when they
open the device. On every platform, once the device is open, ``cl`` shows its name as
the name of port 0:

::

 Port #00[16KHz/20ms/1]             pipewire  transmitting to:

Check that the correct device is being used from the log above.


