Working with Audio Media in PJSUA-LIB
=====================================

The audio of a PJSUA-LIB application flows through a conference bridge, between its
ports: the sound device, calls, WAV file players and recorders, tone generators and
detectors, and ports of the application's own. This page explains how to connect them,
and how to use each kind, in C. It is part of the :doc:`PJSUA-LIB Guide
</pjsua-lib/intro>`, and applies to the current PJSIP release; a feature added recently
says which release added it.

.. contents:: Table of Contents
    :depth: 2


The conference bridge
---------------------

Every audio source and sink is a port of the conference bridge, identified by a
:cpp:any:`pjsua_conf_port_id`, its slot. Port 0 is the sound device: audio sent to it is
played on the speaker, and audio from it comes from the microphone.

A port sends audio to another with :cpp:any:`pjsua_conf_connect()`, and stops with
:cpp:any:`pjsua_conf_disconnect()`, each taking the slots of the source and the sink.
Each object that has a port gives its slot (see `The ports`_): for example
:cpp:any:`pjsua_player_get_conf_port()` that of a WAV file player, and
:cpp:any:`pjsua_call_get_conf_port()` that of a call. To play a player, ``player_id``,
on the speaker, and send the microphone to a call, ``call_id``:

.. code-block:: c

   pjsua_conf_port_id player_slot = pjsua_player_get_conf_port(player_id);
   pjsua_conf_port_id call_slot = pjsua_call_get_conf_port(call_id);

   pjsua_conf_connect(player_slot, 0);     /* the player to the speaker */
   pjsua_conf_connect(0, call_slot);       /* the microphone to the call */

Each connection goes one way, so a two-way flow takes two connections. The bridge mixes
the audio of the ports that send to the same port, and copies the audio of a port that
sends to several. It also converts between their clock rates and frame lengths. A new
port is connected to nothing.

The bridge runs on the clock of the sound device: each frame time, it gets a frame from
every port that sends audio and gives the mix to every port that receives it. Without a
sound device, the null device gives the clock (see :doc:`audio-devices`).

Since 2.15 (:pr:`3928`), the bridge changes its connections asynchronously:
:cpp:any:`pjsua_conf_connect()`, :cpp:any:`pjsua_conf_disconnect()`, and adding or
removing a port are queued, and the bridge carries them out, in order, at its next
frame. Since 2.16 (:pr:`4446`), :cpp:any:`pjsua_callback::on_conf_op_completed` reports
each operation when it is done, with its type, such as ``PJMEDIA_CONF_OP_REMOVE_PORT``,
its result and its ports, in a :cpp:any:`pjmedia_conf_op_info`. It usually runs in a
media thread, so keep it short. Until an operation is done, the port's information, such
as its listeners in :cpp:any:`pjsua_conf_get_port_info()`, may not show it yet.
:cpp:any:`pjsua_enum_conf_ports()` lists the ports. :doc:`/guides/audio/conference-bridge`
explains the bridge in detail.

**Levels.** :cpp:any:`pjsua_conf_adjust_tx_level()` and
:cpp:any:`pjsua_conf_adjust_rx_level()` change the level of the audio that the bridge
sends to a port and receives from it: 1.0 leaves it unchanged, 0 mutes it, and 2.0
doubles it. :cpp:any:`pjsua_conf_connect2()` sets the level of one connection, in a
:cpp:any:`pjsua_conf_connect_param`. :cpp:any:`pjsua_conf_get_signal_level()` returns
the last signal level, from 0 to 255.


The ports
---------

- The sound device: port 0 (see :doc:`audio-devices`).
- The audio of a call: :cpp:any:`pjsua_call_get_conf_port()`, or the ``conf_slot`` of
  each audio stream in :cpp:any:`pjsua_call_info::media`, while the call's audio is active
  (see :doc:`/pjsua-lib/calls/making-and-receiving-calls`).
- WAV file players and playlists: :cpp:any:`pjsua_player_get_conf_port()`.
- WAV file recorders: :cpp:any:`pjsua_recorder_get_conf_port()`.
- Tone detectors, since 2.18: :cpp:any:`pjsua_recorder_get_conf_port()` too.
- Any PJMEDIA port, added with :cpp:any:`pjsua_conf_add_port()`: tone generators, the
  AI port, and ports of the application's own.
- A second sound device: :cpp:any:`pjsua_ext_snd_dev_get_conf_port()` (see
  :doc:`audio-devices`).

PJSUA-LIB adds and removes the ports of calls itself. The application destroys the
players, recorders and detectors it creates; :cpp:any:`pjsua_destroy()` destroys those
that are left. It removes the ports it added with :cpp:any:`pjsua_conf_remove_port()`
itself, before :cpp:any:`pjsua_destroy()`.


Playing a WAV file
------------------

:cpp:any:`pjsua_player_create()` opens a WAV file, 16-bit PCM, A-law or µ-law, at any
clock rate, and adds the player to the bridge. The file must be mono, or have the
bridge's channel count, :cpp:any:`pjsua_media_config::channel_count` (1 by default). The
player plays while it is connected to a port:

.. code-block:: c

   pj_str_t file = pj_str("hello.wav");
   pjsua_player_id player_id;

   status = pjsua_player_create(&file, PJMEDIA_FILE_NO_LOOP, &player_id);
   if (status == PJ_SUCCESS)
       pjsua_conf_connect(pjsua_player_get_conf_port(player_id), 0);

- The file plays in a loop, unless ``PJMEDIA_FILE_NO_LOOP`` is given; then the player
  gives silence after the end.
- To be told at each end of the file, set a callback on the player's port, from
  :cpp:any:`pjsua_player_get_port()`, with :cpp:any:`pjmedia_wav_player_set_eof_cb2()`.
  To stop there, disconnect the player in the callback, and destroy it with
  :cpp:any:`pjsua_player_destroy()` only once all its connections are removed.
- Disconnecting the player pauses it, and connecting it again resumes it.
  :cpp:any:`pjsua_player_get_pos()` and :cpp:any:`pjsua_player_set_pos()` give and set
  the position, in samples, and :cpp:any:`pjsua_player_get_info()` the length and format
  of the file.
- :cpp:any:`pjsua_playlist_create()` plays several files in turn; they must have the
  same clock rate, channel count and sample size.


Recording to a WAV file
-----------------------

:cpp:any:`pjsua_recorder_create()` creates a WAV file, 16-bit PCM by default, or A-law or
µ-law with ``PJMEDIA_FILE_WRITE_ALAW`` or ``PJMEDIA_FILE_WRITE_ULAW`` in its options, and
adds the recorder to the bridge. It records what the ports connected to it send:

.. code-block:: c

   pj_str_t file = pj_str("recording.wav");
   pjsua_recorder_id rec_id;

   status = pjsua_recorder_create(&file, 0, NULL, 0, 0, &rec_id);
   if (status == PJ_SUCCESS)
       pjsua_conf_connect(0, pjsua_recorder_get_conf_port(rec_id));

The encoder type, encoder parameter and maximum size must be 0, NULL and 0. Disconnecting
the recorder pauses the recording. The file is complete only once the recorder is
destroyed with :cpp:any:`pjsua_recorder_destroy()`, and then only once the bridge has
removed it, as :cpp:any:`pjsua_callback::on_conf_op_completed` reports.


Playing tones
-------------

PJMEDIA's tone generator plays tones of one or two frequencies, such as a ringback tone,
or DTMF digits, while it is connected to a port. PJSUA-LIB has no function of its own
for it: create it with :cpp:any:`pjmedia_tonegen_create()` and add it to the bridge with
:cpp:any:`pjsua_conf_add_port()`. For example, a ringback tone, 440 and 480 Hz for 2
seconds, then 4 seconds of silence, repeated:

.. code-block:: c

   /* Create a ringback tone generator and add it to the bridge */
   pj_status_t create_ringback(pj_pool_t *pool, pjsua_conf_port_id *p_slot)
   {
       pjmedia_port *tonegen;
       pjmedia_tone_desc tone;
       pj_status_t status;

       /* 8 kHz, mono, 20 ms frames, 16 bits; the bridge converts the rate */
       status = pjmedia_tonegen_create(pool, 8000, 1, 160, 16,
                                       PJMEDIA_TONEGEN_LOOP, &tonegen);
       if (status != PJ_SUCCESS)
           return status;

       pj_bzero(&tone, sizeof(tone));
       tone.freq1 = 440;
       tone.freq2 = 480;
       tone.on_msec = 2000;
       tone.off_msec = 4000;
       pjmedia_tonegen_play(tonegen, 1, &tone, PJMEDIA_TONEGEN_LOOP);

       return pjsua_conf_add_port(pool, tonegen, p_slot);
   }

The pool comes from :cpp:any:`pjsua_pool_create()`. Connect the slot to port 0 to hear
the tone, or to a call. :cpp:any:`pjmedia_tonegen_play_digits()` plays DTMF digits, and
:cpp:any:`pjmedia_tonegen_stop()` stops. Connected to a call's audio, a tone generator
sends DTMF as tones in the audio, for peers that do not take RFC 2833 events; see
:doc:`/guides/sip/dtmf`.


Detecting tones
---------------

Since 2.18 (:pr:`5013`), :cpp:any:`pjsua_tone_detector_create()` creates a detector of
call-progress tones, such as a ringback or busy tone: it watches the audio for one to
four frequencies at once, and calls its callback the first time they are all present for
about 60 ms. It is a sink, with an ID like a recorder's: connect a call's audio to
:cpp:any:`pjsua_recorder_get_conf_port()` of it.

.. code-block:: c

   static void on_tone(pjmedia_port *port, void *user_data,
                       const pjmedia_tone_detect_event *event)
   {
       printf("Tone detected after %u ms\n", event->duration_ms);
   }

   /* Watch a call for the US ringback tone, 440 + 480 Hz */
   pj_status_t watch_ringback(pjsua_conf_port_id call_slot,
                              pjsua_recorder_id *p_id)
   {
       static const unsigned freqs[] = { 440, 480 };
       pj_status_t status;

       status = pjsua_tone_detector_create(&on_tone, NULL, freqs, 2, p_id);
       if (status == PJ_SUCCESS)
           status = pjsua_conf_connect(call_slot,
                                       pjsua_recorder_get_conf_port(*p_id));
       return status;
   }

The callback runs in PJMEDIA's event thread. Destroy the detector with
:cpp:any:`pjsua_tone_detector_destroy()`. It does not detect DTMF digits: see
:doc:`/guides/sip/dtmf`.


A port of the application's own
-------------------------------

A :cpp:any:`pjmedia_port` of the application's own gives it the audio frames of a port.
Fill its information with :cpp:any:`pjmedia_port_info_init()`, set its ``put_frame``,
to take a frame from the bridge, and ``get_frame``, to give the bridge one, and add it
with :cpp:any:`pjsua_conf_add_port()`:

.. code-block:: c

   /* A frame from the bridge, when the port receives audio */
   static pj_status_t my_put_frame(pjmedia_port *port, pjmedia_frame *frame)
   {
       if (frame->type == PJMEDIA_FRAME_TYPE_AUDIO) {
           /* frame->buf holds frame->size bytes of 16-bit samples */
       }
       return PJ_SUCCESS;
   }

   /* A frame for the bridge, when the port sends audio: here silence */
   static pj_status_t my_get_frame(pjmedia_port *port, pjmedia_frame *frame)
   {
       pj_bzero(frame->buf, frame->size);
       frame->type = PJMEDIA_FRAME_TYPE_AUDIO;
       return PJ_SUCCESS;
   }

   /* 16-bit PCM, 16 kHz, mono, 20 ms frames */
   pj_status_t add_my_port(pj_pool_t *pool, pjsua_conf_port_id *p_slot)
   {
       pjmedia_port *port = PJ_POOL_ZALLOC_T(pool, pjmedia_port);
       pj_str_t name = pj_str("myport");

       pjmedia_port_info_init(&port->info, &name,
                              PJMEDIA_SIG_CLASS_APP('m', 'y', 'p'),
                              16000, 1, 16, 320);
       port->put_frame = &my_put_frame;
       port->get_frame = &my_get_frame;
       return pjsua_conf_add_port(pool, port, p_slot);
   }

The callbacks run in the bridge's thread, every frame time, so keep them short. Remove
the port with :cpp:any:`pjsua_conf_remove_port()`, and release its pool only once
:cpp:any:`pjsua_callback::on_conf_op_completed` reports the removal: the bridge may call
the port until then.

To change the audio of a call's stream itself, before it reaches the bridge, see
:doc:`/guides/audio/custom-audio-stream-port`.


Connecting to an AI service
---------------------------

PJMEDIA's AI port connects the bridge to a real-time AI service over WebSocket, since
2.17 (:pr:`4870`), with a backend for the OpenAI Realtime API. The feature is
experimental. Create it with :cpp:any:`pjmedia_ai_port_create()`, add its port,
:cpp:any:`pjmedia_ai_port_get_port()`, with :cpp:any:`pjsua_conf_add_port()`, and connect
it to a call's audio both ways; the AI service then talks with the caller. See
:doc:`/guides/media/ai-connectivity`.


Calls and conferences
---------------------

The audio of a call is connected like any other port. To talk in a call, connect the
microphone to the call, and the call to the speaker:

.. code-block:: c

   pjsua_conf_port_id call_slot = pjsua_call_get_conf_port(call_id);

   pjsua_conf_connect(0, call_slot);
   pjsua_conf_connect(call_slot, 0);

:cpp:any:`pjsua_call_get_conf_port()` returns the slot of the call's first audio stream.
Do this in :cpp:any:`pjsua_callback::on_call_media_state`, when the audio is active (see
:doc:`/pjsua-lib/calls/making-and-receiving-calls`).

- **Two calls**: connect the second call in the same way, and the user talks with both,
  but they do not hear each other.
- **A conference**: connect the two calls to each other as well, both ways, with
  ``call2_slot`` the slot of the second call:

  .. code-block:: c

     pjsua_conf_connect(call_slot, call2_slot);
     pjsua_conf_connect(call2_slot, call_slot);

- **Recording the conference**: connect the microphone and both calls to a recorder.
- **Testing the sound device**: connect the microphone to the speaker, to hear oneself.

Next, :doc:`audio-devices` explains how to choose and manage the sound device.
