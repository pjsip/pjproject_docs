Audio Devices in PJSUA-LIB
==========================

A PJSUA-LIB application plays and captures audio with a sound device. This page explains
how to list and choose the sound devices, when the sound device is open, how to run
without one, and the echo cancellation and device settings, in C. It is part of the
:doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, and applies to the current PJSIP release; a
feature added recently says which release added it.

.. contents:: Table of Contents
    :depth: 2


Listing the sound devices
-------------------------

:cpp:any:`pjsua_enum_aud_devs()` lists the sound devices that the library found when it
started, each a :cpp:any:`pjmedia_aud_dev_info`, whose index in the list is the device
ID:

- ``name`` and ``driver``: the device's name, and the audio backend that provides it,
  such as ``ALSA``, ``core audio``, ``WASAPI`` or ``Oboe``;
- ``input_count`` and ``output_count``: its capture and playback channels, 0 for a device
  that only plays or only captures;
- ``caps`` and ``routes``: the device's capabilities and audio routes (see below).

:cpp:any:`pjmedia_aud_dev_lookup()` finds a device's ID from its driver and name. The
list depends on the platform and the backend; on Linux, the ALSA backend leaves out the
devices it cannot open at that moment, such as hardware held by the sound server.

Device IDs change when devices are added or removed. :cpp:any:`pjmedia_aud_dev_refresh()`
lists the devices again, after which the application looks up the IDs again. PJSIP does
not detect hot-plugging by itself; see :doc:`/guides/audio/audio-device-changes`.


Choosing the sound device
-------------------------

:cpp:any:`pjsua_set_snd_dev2()` chooses the microphone and the speaker, at any time,
also during a call, with a :cpp:any:`pjsua_snd_dev_param` filled by
:cpp:any:`pjsua_snd_dev_param_default()`: ``capture_dev`` and ``playback_dev``, by
default the system's default devices, ``PJMEDIA_AUD_DEFAULT_CAPTURE_DEV`` (-1) and
``PJMEDIA_AUD_DEFAULT_PLAYBACK_DEV`` (-2), and ``mode``:

- ``PJSUA_SND_DEV_NO_IMMEDIATE_OPEN``: if the sound device is closed, only remember the
  choice, and leave the device closed until it is needed. Without this flag, the
  library opens the device at once.
- ``PJSUA_SND_DEV_SPEAKER_ONLY``: open the speaker without the microphone.

:cpp:any:`pjsua_get_snd_dev2()` gives the current choice. :cpp:any:`pjsua_set_snd_dev()`
is the older function, which always opens the device.

An application usually lets the user choose the microphone and the speaker, which are
often different devices, from the devices that can capture and those that can play. It
saves each choice by driver and name rather than by ID, since the IDs can change from
one run to the next, and looks the devices up again when it starts:

.. code-block:: c

   /* Use the devices that the user chose, saved by driver and name */
   pj_status_t use_saved_devices(const char *mic_driver, const char *mic_name,
                                 const char *spk_driver, const char *spk_name)
   {
       pjsua_snd_dev_param prm;
       pj_status_t status;

       pjsua_snd_dev_param_default(&prm);
       status = pjmedia_aud_dev_lookup(mic_driver, mic_name, &prm.capture_dev);
       if (status == PJ_SUCCESS)
           status = pjmedia_aud_dev_lookup(spk_driver, spk_name,
                                           &prm.playback_dev);
       if (status != PJ_SUCCESS)
           return status;  /* a device is gone: the current one stays in use */

       prm.mode = PJSUA_SND_DEV_NO_IMMEDIATE_OPEN;
       return pjsua_set_snd_dev2(&prm);
   }

To offer the choices, list the devices with :cpp:any:`pjsua_enum_aud_devs()` and keep
those with ``input_count`` above 0 for the microphone, and those with ``output_count``
above 0 for the speaker.


When the sound device is open
-----------------------------

The library opens the sound device when it is needed: when a port is connected to or
from it, port 0 of the conference bridge (see :doc:`audio-media`), as when a call's audio
is connected. It closes it once there has been no call and no connection in the bridge
for :cpp:any:`pjsua_media_config::snd_auto_close_time` seconds, 1 by default; -1 keeps
it open. :cpp:any:`pjsua_snd_is_active()` tells whether it is open.


Running without a sound device
------------------------------

- :cpp:any:`pjsua_set_null_snd_dev()` uses the null device, which plays and captures
  nothing, and only gives the conference bridge its clock: for servers, tests, and
  machines without a sound device. :cpp:any:`pjsua_get_snd_dev()` then gives
  ``PJSUA_SND_NULL_DEV`` (-99) for both devices. Since 2.18 (:pr:`5012`),
  :cpp:any:`pjsua_set_null_snd_dev2()` with
  :cpp:any:`pjsua_null_snd_dev_param::avoid_clock_gap` keeps the clock running without a
  gap while it switches from a sound device to the null device, and at the next switch
  back to a sound device.
- :cpp:any:`pjsua_set_no_snd_dev()` disconnects the bridge from any device, and returns
  the bridge's port, which the application then drives with its own sound device or
  clock.
- :cpp:any:`pjsua_ext_snd_dev_create()` opens a second sound device, as a port of the
  bridge, for example to play a ringtone on a loudspeaker while the call uses a headset.
  :cpp:any:`pjsua_ext_snd_dev_get_conf_port()` gives its port. It is mono only, and does
  not close by itself when idle.

Call :cpp:any:`pjsua_set_snd_dev2()` to use a sound device again.


Echo cancellation
-----------------

When the microphone hears the speaker, the other side hears its own voice back. An echo
canceller removes it, with its settings in :cpp:any:`pjsua_media_config`: ``ec_tail_len``,
the length of echo it removes, 200 ms by default, where 0 means no echo cancellation; and
``ec_options``, the algorithm, 0 for the default one.

Each time the library opens the sound device, it uses one of two echo cancellers:

- **The device's own**, if the device has one (``PJMEDIA_AUD_DEV_CAP_EC`` in its
  ``caps``): Core Audio's voice processing unit on iOS, and on macOS where it is
  available. Put ``PJMEDIA_ECHO_USE_SW_ECHO`` in ``ec_options`` to use the software one
  instead.
- **PJMEDIA's software echo canceller**, otherwise.

:cpp:any:`pjsua_set_ec()` saves new settings for the next time the device opens, and
applies them at once if the device is open:

- **Software echo canceller:** it is recreated with the new settings.
- **The device's own:** a tail length of 0 turns it off, and any other length turns it
  on. A device that cannot set the tail length, such as Core Audio, then returns
  ``PJMEDIA_EAUD_INVCAP``, although its echo canceller is on.

A change between the two kinds, with ``PJMEDIA_ECHO_USE_SW_ECHO``, takes effect only the
next time the device opens. Do not set echo cancellation with
:cpp:any:`pjsua_snd_set_setting()`. :cpp:any:`pjsua_get_ec_tail()` returns the saved
tail length, not the device's state. See :doc:`/guides/audio/echo-cancellation`.


Device settings
---------------

:cpp:any:`pjsua_snd_set_setting()` changes a setting of the sound device, a
:cpp:any:`pjmedia_aud_dev_cap`, if its ``caps`` say it supports it, and fails otherwise.
With ``keep`` set, the setting is kept for the next time a device opens, also another
device; :cpp:any:`pjsua_snd_dev_param::use_default_settings` in
:cpp:any:`pjsua_set_snd_dev2()` clears the kept settings. The settings include:

- ``PJMEDIA_AUD_DEV_CAP_INPUT_VOLUME_SETTING`` and
  ``PJMEDIA_AUD_DEV_CAP_OUTPUT_VOLUME_SETTING``, in percent;
- ``PJMEDIA_AUD_DEV_CAP_INPUT_LATENCY`` and ``PJMEDIA_AUD_DEV_CAP_OUTPUT_LATENCY``, in
  milliseconds; the defaults are in :cpp:any:`pjsua_media_config`, ``snd_rec_latency``
  (100 ms) and ``snd_play_latency`` (140 ms);
- ``PJMEDIA_AUD_DEV_CAP_INPUT_ROUTE`` and ``PJMEDIA_AUD_DEV_CAP_OUTPUT_ROUTE``, for
  example the loudspeaker or the earpiece of a phone;
- ``PJMEDIA_AUD_DEV_CAP_VAD``, ``PJMEDIA_AUD_DEV_CAP_CNG`` and
  ``PJMEDIA_AUD_DEV_CAP_PLC``, for devices that do these themselves.

For example, to play through the loudspeaker of a phone:

.. code-block:: c

   pjmedia_aud_dev_route route = PJMEDIA_AUD_DEV_ROUTE_LOUDSPEAKER;

   status = pjsua_snd_set_setting(PJMEDIA_AUD_DEV_CAP_OUTPUT_ROUTE, &route,
                                  PJ_TRUE);

:cpp:any:`pjsua_snd_get_setting()` reads a setting, and
:cpp:any:`pjmedia_aud_dev_cap_name()` gives the name of a capability. Echo cancellation
is set with :cpp:any:`pjsua_set_ec()` instead.

Next, :doc:`video-media` explains video calls.
