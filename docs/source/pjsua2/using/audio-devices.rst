Audio Devices in PJSUA2
=======================

A PJSUA2 application plays and captures audio with a sound device, which
:cpp:any:`pj::AudDevManager` manages. This page explains how to list and choose the
sound devices, when the sound device is open, how to run without one, and the echo
cancellation and device settings, in C++; the other languages use the same classes (see
:doc:`/pjsua2/getting-started/index`). It applies to the current PJSIP release; a
feature added recently says which release added it.

.. contents:: Table of Contents
    :depth: 2


Listing the sound devices
-------------------------

:cpp:any:`pj::Endpoint::audDevManager()` returns the manager.
:cpp:any:`pj::AudDevManager::enumDev2()` lists the sound devices that the library found
when it started, each an :cpp:any:`pj::AudioDevInfo`:

- ``id``: the device ID, its index in the list;
- ``name`` and ``driver``: the device's name, and the audio backend that provides it,
  such as ``ALSA``, ``core audio``, ``WASAPI`` or ``Oboe``;
- ``inputCount`` and ``outputCount``: its capture and playback channels, 0 for a device
  that only plays or only captures;
- ``caps`` and ``routes``: the device's capabilities and audio routes (see below).

:cpp:any:`pj::AudDevManager::getDevInfo()` gives one device, and
:cpp:any:`pj::AudDevManager::lookupDev()` finds a device's ID from its driver and name.
The list depends on the platform and the backend; on Linux, the ALSA backend leaves out
the devices it cannot open at that moment, such as hardware held by the sound server.

Device IDs change when devices are added or removed.
:cpp:any:`pj::AudDevManager::refreshDevs()` lists the devices again, after which the
application looks up the IDs again. PJSIP does not detect hot-plugging by itself; see
:doc:`/guides/audio/audio-device-changes`.


Choosing the sound device
-------------------------

:cpp:any:`pj::AudDevManager::setCaptureDev()` and
:cpp:any:`pj::AudDevManager::setPlaybackDev()` choose the microphone and the speaker, at
any time, also during a call; they do not open or close the device. By default they are
the system's default devices, ``PJMEDIA_AUD_DEFAULT_CAPTURE_DEV`` (-1) and
``PJMEDIA_AUD_DEFAULT_PLAYBACK_DEV`` (-2), which
:cpp:any:`pj::AudDevManager::getCaptureDev()` and
:cpp:any:`pj::AudDevManager::getPlaybackDev()` return until another one is chosen.

An application usually lets the user choose the microphone and the speaker, which are
often different devices, from the devices that can capture and those that can play. It
saves each choice by driver and name rather than by ID, since the IDs can change from
one run to the next, and looks the devices up again when it starts:

.. code-block:: c++

   AudDevManager &mgr = Endpoint::instance().audDevManager();

   /* The choices for the user */
   std::vector<AudioDevInfo> mics, speakers;
   for (const AudioDevInfo &info : mgr.enumDev2()) {
       if (info.inputCount > 0)
           mics.push_back(info);
       if (info.outputCount > 0)
           speakers.push_back(info);
   }

   /* The user's choices, saved by driver and name */
   try {
       mgr.setCaptureDev(mgr.lookupDev(mic_driver, mic_name));
       mgr.setPlaybackDev(mgr.lookupDev(speaker_driver, speaker_name));
   } catch (Error &) {
       /* A device is gone: the system's default stays in use */
   }

:cpp:any:`pj::AudDevManager::setSndDevMode()` sets how the device opens:
``PJSUA_SND_DEV_SPEAKER_ONLY`` opens the speaker without the microphone, and
``PJSUA_SND_DEV_NO_IMMEDIATE_OPEN`` leaves it closed until it is needed.


When the sound device is open
-----------------------------

The library opens the sound device when it is needed: when a port is connected to or
from it, port 0 of the conference bridge (see :doc:`media_audio`), as when a call's
audio is connected. It closes it once there has been no call and no connection in the bridge for
:cpp:any:`pj::MediaConfig::sndAutoCloseTime` seconds, 1 by default; -1 keeps it open.
:cpp:any:`pj::AudDevManager::sndIsActive()` tells whether it is open.


Running without a sound device
------------------------------

- :cpp:any:`pj::AudDevManager::setNullDev()` uses the null device, which plays and
  captures nothing, and only gives the conference bridge its clock: for servers, tests,
  and machines without a sound device. Since 2.18 (:pr:`5012`),
  :cpp:any:`pj::AudDevManager::setNullDev2()` can keep the clock running without a gap
  while it switches between a sound device and the null device.
- :cpp:any:`pj::AudDevManager::setNoDev()` disconnects the bridge from any device, and
  returns the bridge's port, which the application then drives with its own sound
  device or clock.
- :cpp:any:`pj::ExtraAudioDevice` opens a second sound device, as a port of the bridge,
  for example to play a ringtone on a loudspeaker while the call uses a headset.

Call :cpp:any:`pj::AudDevManager::setCaptureDev()` and
:cpp:any:`pj::AudDevManager::setPlaybackDev()` to use a sound device again.


A program
---------

This program lists the sound devices that can both capture and play, opens the sound
device by playing a beep, lets it close by itself, and then switches to the null
device. The beep is a :cpp:any:`pj::ToneDesc`, 440 Hz for 500 ms, in a
:cpp:any:`ToneDescVector` that a :cpp:any:`pj::ToneGenerator` plays (see "Playing
tones" in :doc:`media_audio`):

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <iostream>

   using namespace pj;

   static void print_state(AudDevManager &mgr)
   {
       std::cout << "Capture device " << mgr.getCaptureDev()
                 << ", playback device " << mgr.getPlaybackDev() << ", "
                 << (mgr.sndIsActive() ? "open" : "closed") << std::endl;
   }

   /* The tone generator is destroyed when this function returns, before the
    * library
    */
   static void demo(Endpoint &ep)
   {
       AudDevManager &mgr = ep.audDevManager();

       /* The sound devices of this machine that can both capture and play */
       for (const AudioDevInfo &info : mgr.enumDev2()) {
           if (info.inputCount == 0 || info.outputCount == 0)
               continue;
           std::cout << "Device " << info.id << ": " << info.name << " ("
                     << info.driver << ")" << std::endl;
       }
       print_state(mgr);

       /* The sound device opens when a port is connected to it: here a tone
        * generator playing a 440 Hz beep for half a second
        */
       ToneDesc tone;
       tone.freq1 = 440;
       tone.on_msec = 500;
       ToneDescVector tones;
       tones.push_back(tone);

       ToneGenerator beep;
       beep.createToneGenerator();
       beep.play(tones);
       beep.startTransmit(mgr.getPlaybackDevMedia());
       pj_thread_sleep(500);
       print_state(mgr);

       /* It closes one second after nothing uses it (sndAutoCloseTime) */
       beep.stopTransmit(mgr.getPlaybackDevMedia());
       pj_thread_sleep(1500);
       print_state(mgr);

       /* No sound device at all: the null device only gives the timing */
       mgr.setNullDev();
       print_state(mgr);
   }

   int main()
   {
       Endpoint ep;

       try {
           ep.libCreate();

           EpConfig ep_cfg;
           /* Short output for the sample; the default, 4, aids troubleshooting */
           ep_cfg.logConfig.consoleLevel = 2;
           ep.libInit(ep_cfg);
           ep.libStart();

           demo(ep);

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output, on a Linux machine with PipeWire:

.. code-block:: text

   08:11:51.531         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   08:11:51.531         sip_endpoint.c  .Creating endpoint instance...
   08:11:51.532                  pjlib  .select() I/O Queue created (0x646b0311f218)
   08:11:51.532         sip_endpoint.c  .Module "mod-msg-print" registered
   08:11:51.532        sip_transport.c  .Transport manager created.
   08:11:51.532           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Device 0: pipewire (ALSA)
   Device 1: default (ALSA)
   Capture device -1, playback device -2, closed
   Capture device -1, playback device -2, open
   Capture device -1, playback device -2, closed
   Capture device -99, playback device -99, closed

The capture and playback devices stay -1 and -2, the system's defaults, while the
device opens and closes; with the null device, they are ``PJSUA_SND_NULL_DEV`` (-99).


Echo cancellation
-----------------

When the microphone hears the speaker, the other side hears its own voice back. The
echo canceller removes it, with its settings in :cpp:any:`pj::MediaConfig`:
``ecTailLen``, the length of echo it removes, 200 ms by default, and ``ecOptions``, the
algorithm, 0 for the default one. A device with echo cancellation of its own, such as
Core Audio's voice processing unit on iOS, uses that instead.
:cpp:any:`pj::AudDevManager::setEcOptions()` changes the settings at any time, and a tail
length of 0 disables the echo canceller. See :doc:`/guides/audio/echo-cancellation`.


Device settings
---------------

Other settings of :cpp:any:`pj::AudDevManager` apply to the device if its ``caps`` say
it supports them, and throw otherwise. With ``keep`` set, the default, they are kept for
the next time a device opens:

- :cpp:any:`pj::AudDevManager::setInputVolume()` and
  :cpp:any:`pj::AudDevManager::setOutputVolume()`, in percent;
- :cpp:any:`pj::AudDevManager::setInputLatency()` and
  :cpp:any:`pj::AudDevManager::setOutputLatency()`, in milliseconds; the defaults are in
  :cpp:any:`pj::MediaConfig`, ``sndRecLatency`` (100 ms) and ``sndPlayLatency`` (140
  ms);
- :cpp:any:`pj::AudDevManager::setInputRoute()` and
  :cpp:any:`pj::AudDevManager::setOutputRoute()`, for example the loudspeaker or the
  earpiece of a phone;
- :cpp:any:`pj::AudDevManager::setVad()`, :cpp:any:`pj::AudDevManager::setCng()` and
  :cpp:any:`pj::AudDevManager::setPlc()`, for devices that do these themselves.

:cpp:any:`pj::AudDevManager::capName()` gives the name of a capability.

Next, :doc:`media_video` explains video calls.
