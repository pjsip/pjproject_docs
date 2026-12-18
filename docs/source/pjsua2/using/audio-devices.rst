Audio Devices in PJSUA2
=======================

A PJSUA2 application plays and captures audio with a sound device, which
:cpp:any:`pj::AudDevManager` manages. This page explains how to list and choose the sound
devices, when the sound device is open, how to run without one, and the echo cancellation
and device settings, in C++; the other languages use the same classes (see :ref:`each
language's page <by_language>`). It applies to the current PJSIP release; a feature added
recently says which release added it.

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
one run to the next, and looks the devices up again when it starts, here from the saved
strings ``mic_driver``, ``mic_name``, ``speaker_driver`` and ``speaker_name``:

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
  and machines without a sound device. :cpp:any:`pj::AudDevManager::getCaptureDev()` and
  :cpp:any:`pj::AudDevManager::getPlaybackDev()` then return ``PJSUA_SND_NULL_DEV``
  (-99). Since 2.18 (:pr:`5012`),
  :cpp:any:`pj::AudDevManager::setNullDev2()` can keep the clock running without a gap
  while it switches between a sound device and the null device.
- :cpp:any:`pj::AudDevManager::setNoDev()` disconnects the bridge from any device, and
  returns the bridge's port, which the application then drives with its own sound
  device or clock.
- :cpp:any:`pj::ExtraAudioDevice` opens a second sound device, as a port of the bridge,
  for example to play a ringtone on a loudspeaker while the call uses a headset.

Call :cpp:any:`pj::AudDevManager::setCaptureDev()` and
:cpp:any:`pj::AudDevManager::setPlaybackDev()` to use a sound device again.


Echo cancellation
-----------------

When the microphone hears the speaker, the other side hears its own voice back. An echo
canceller removes it, with its settings in :cpp:any:`pj::MediaConfig`: ``ecTailLen``,
the length of echo it removes, 200 ms by default, where 0 means no echo cancellation; and
``ecOptions``, the algorithm, 0 for the default one.

Each time the library opens the sound device, it uses one of two echo cancellers:

- **The device's own**, if the device has one (``PJMEDIA_AUD_DEV_CAP_EC`` in its
  ``caps``): Core Audio's voice processing unit on iOS, and on macOS where it is
  available. Put ``PJMEDIA_ECHO_USE_SW_ECHO`` in ``ecOptions`` to use the software one
  instead.
- **PJMEDIA's software echo canceller**, otherwise.

:cpp:any:`pj::AudDevManager::setEcOptions()` saves new settings for the next time the
device opens, and applies them at once if the device is open:

- **Software echo canceller:** it is recreated with the new settings.
- **The device's own:** a tail length of 0 turns it off, and any other length turns it
  on. A device that cannot set the tail length, such as Core Audio, then throws
  ``PJMEDIA_EAUD_INVCAP``, although its echo canceller is on.

A change between the two kinds, with ``PJMEDIA_ECHO_USE_SW_ECHO``, takes effect only the
next time the device opens. :cpp:any:`pj::AudDevManager::getEcTail()` returns the saved
tail length, not the device's state. See :doc:`/guides/audio/echo-cancellation`.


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
