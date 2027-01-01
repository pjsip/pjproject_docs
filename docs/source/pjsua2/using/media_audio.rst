Working with Audio Media in PJSUA2
==================================

The audio of a PJSUA2 application flows through a conference bridge, between audio media
objects: the sound device, calls, WAV file players and recorders, tone generators, and
ports of the application's own. This page explains how to connect them, and how to use
each kind, in C++; the other languages use the same classes (see :ref:`each language's
page <by_language>`). It applies to the current PJSIP release; a feature added recently
says which release added it.

.. contents:: Table of Contents
    :depth: 2


The conference bridge
---------------------

Every audio media object, an :cpp:any:`pj::AudioMedia`, is a port of PJSUA-LIB's
conference bridge, with a port number, :cpp:any:`pj::AudioMedia::getPortId()`. Port 0 is
the sound device: audio sent to it is played on the speaker, and audio from it comes
from the microphone.

A port sends audio to another with :cpp:any:`pj::AudioMedia::startTransmit()`, and stops
with :cpp:any:`pj::AudioMedia::stopTransmit()`. For example, to play a WAV file player,
``player`` (see `Playing a WAV file`_), on the speaker, and send the microphone to a
call, ``call``:

.. code-block:: c++

   AudDevManager &mgr = Endpoint::instance().audDevManager();
   AudioMedia &speaker = mgr.getPlaybackDevMedia();
   AudioMedia &mic = mgr.getCaptureDevMedia();
   AudioMedia call_audio = call->getAudioMedia(-1);

   player.startTransmit(speaker);      /* the player to the speaker */
   mic.startTransmit(call_audio);      /* the microphone to the call */

Each connection goes one way, so a two-way flow takes two connections. The bridge mixes
the audio of the ports that send to the same port, and copies the audio of a port that
sends to several. It also converts between their clock rates and frame lengths. A new
port is connected to nothing.

The bridge runs on the clock of the sound device: each frame time, it gets a frame from
every port that sends audio and gives the mix to every port that receives it. Without a
sound device, the null device gives the clock (see :doc:`audio-devices`).

Since 2.15 (:pr:`3928`), the bridge changes its connections asynchronously:
:cpp:any:`pj::AudioMedia::startTransmit()`, :cpp:any:`pj::AudioMedia::stopTransmit()`,
and adding or removing a port (creating or deleting an audio media object) are queued,
and the bridge carries them out, in order, at its next frame. Since 2.16 (:pr:`4446`),
:cpp:any:`pj::Endpoint::onAudioMediaOpCompleted()` reports each operation when it is
done. Until then, the port's information, such as its listeners in
:cpp:any:`pj::AudioMedia::getPortInfo()`, may not show it yet.
:doc:`/guides/audio/conference-bridge` explains the bridge in detail.

**Levels.** :cpp:any:`pj::AudioMedia::adjustTxLevel()` and
:cpp:any:`pj::AudioMedia::adjustRxLevel()` change the level of the audio that a port
sends to the bridge and receives from it: 1.0 leaves it unchanged, 0 mutes it, and 2.0
doubles it. :cpp:any:`pj::AudioMedia::startTransmit2()` sets the level of one connection.
:cpp:any:`pj::AudioMedia::getTxLevel()` and :cpp:any:`pj::AudioMedia::getRxLevel()`
return the last signal level, in percent.


The audio media objects
-----------------------

- The sound device: :cpp:any:`pj::AudDevManager::getCaptureDevMedia()` and
  :cpp:any:`pj::AudDevManager::getPlaybackDevMedia()`, both port 0 (see
  :doc:`audio-devices`).
- The audio of a call: :cpp:any:`pj::Call::getAudioMedia()`, while the call's audio is
  active (see :doc:`call`).
- :cpp:any:`pj::AudioMediaPlayer`, which plays WAV files.
- :cpp:any:`pj::AudioMediaRecorder`, which records to a WAV file.
- :cpp:any:`pj::ToneGenerator`, which plays tones and DTMF digits.
- :cpp:any:`pj::AudioMediaPort`, a port of the application's own, since 2.14
  (:pr:`3569`).
- :cpp:any:`pj::AudioMediaAiPort`, which connects to a real-time AI service, since 2.17
  (:pr:`4870`).
- :cpp:any:`pj::ExtraAudioDevice`, a second sound device as a port of the bridge, since
  2.8.

The application creates and deletes the players, recorders, tone generators and ports.
Delete them before :cpp:any:`pj::Endpoint::libDestroy()`: an audio media object deleted
after the library has been destroyed may crash the application. The objects returned by
:cpp:any:`pj::Call::getAudioMedia()`, :cpp:any:`pj::Endpoint::mediaEnumPorts2()` and the
sound device methods are copies that only refer to a port, and can be used and dropped
freely.


Playing a WAV file
------------------

:cpp:any:`pj::AudioMediaPlayer::createPlayer()` opens a WAV file, 16-bit PCM, A-law or
µ-law, at any clock rate, and adds the player to the bridge. The file must be mono, or
have the bridge's channel count, :cpp:any:`pj::MediaConfig::channelCount` (1 by
default). The player plays while it is connected to a port:

.. code-block:: c++

   AudioMediaPlayer player;
   AudioMedia &speaker = Endpoint::instance().audDevManager().getPlaybackDevMedia();

   player.createPlayer("hello.wav", PJMEDIA_FILE_NO_LOOP);
   player.startTransmit(speaker);

- The file plays in a loop, unless ``PJMEDIA_FILE_NO_LOOP`` is given; then the player
  gives silence after the end.
- :cpp:any:`pj::AudioMediaPlayer::onEof2()`, in a subclass, is called at each end of the
  file. To stop there, stop the player's connections; delete the player only once they
  are stopped.
- Stopping the connections pauses the player, and connecting it again resumes it.
  :cpp:any:`pj::AudioMediaPlayer::getPos()` and :cpp:any:`pj::AudioMediaPlayer::setPos()`
  give and set the position, in samples, and :cpp:any:`pj::AudioMediaPlayer::getInfo()`
  the length and format of the file.
- :cpp:any:`pj::AudioMediaPlayer::createPlaylist()` plays several files in turn; they
  must have the same clock rate, channel count and sample size.


Recording to a WAV file
-----------------------

:cpp:any:`pj::AudioMediaRecorder::createRecorder()` creates a WAV file, 16-bit PCM by
default, or A-law or µ-law with ``PJMEDIA_FILE_WRITE_ALAW`` or
``PJMEDIA_FILE_WRITE_ULAW`` in its options, and adds the recorder to the bridge. It
records what the ports connected to it send:

.. code-block:: c++

   AudioMediaRecorder *recorder = new AudioMediaRecorder;
   AudioMedia &mic = Endpoint::instance().audDevManager().getCaptureDevMedia();

   recorder->createRecorder("recording.wav");
   mic.startTransmit(*recorder);

Stopping the connections pauses the recording. The file is complete only once the
recorder is deleted, and then only once the bridge has removed it: the bridge closes the
file after it reports the removal in :cpp:any:`pj::Endpoint::onAudioMediaOpCompleted()`,
before it carries out the next operation. The program below waits for that before it
plays the file.


Playing tones
-------------

A :cpp:any:`pj::ToneGenerator` plays tones of one or two frequencies, such as a ringback
tone, or DTMF digits, while it is connected to a port:

- :cpp:any:`pj::ToneGenerator::play()` plays a list of :cpp:any:`pj::ToneDesc`: the
  frequencies ``freq1`` and ``freq2`` in Hz (``freq2`` may be 0), the durations
  ``on_msec`` and ``off_msec``, and the ``volume``, 0 for the default.
- :cpp:any:`pj::ToneGenerator::playDigits()` plays a list of :cpp:any:`pj::ToneDigit`,
  each a digit with its durations, using the DTMF digit map unless
  :cpp:any:`pj::ToneGenerator::setDigitMap()` gave another.
- With ``loop`` set, the tones repeat until :cpp:any:`pj::ToneGenerator::stop()`.
  :cpp:any:`pj::ToneGenerator::isBusy()` tells whether tones are still playing.

For example, a ringback tone, 440 and 480 Hz for 2 seconds, then 4 seconds of silence,
repeated:

.. code-block:: c++

   AudioMedia &speaker = Endpoint::instance().audDevManager().getPlaybackDevMedia();
   ToneGenerator ringback;
   ringback.createToneGenerator();

   ToneDesc tone;
   tone.freq1 = 440;
   tone.freq2 = 480;
   tone.on_msec = 2000;
   tone.off_msec = 4000;
   ToneDescVector tones;
   tones.push_back(tone);
   ringback.play(tones, true);
   ringback.startTransmit(speaker);

Connected to a call's audio, a tone generator sends DTMF as tones in the audio, for
peers that do not take RFC 2833 events; see :doc:`/guides/sip/dtmf`.


A port of the application's own
-------------------------------

An :cpp:any:`pj::AudioMediaPort` gives the application the audio frames of a port,
since 2.14 (:pr:`3569`). Subclass it and override:

- :cpp:any:`pj::AudioMediaPort::onFrameRequested()`, to give the bridge a frame, when the
  port sends audio: fill ``frame.buf`` and set ``frame.type``;
- :cpp:any:`pj::AudioMediaPort::onFrameReceived()`, to take a frame from the bridge, when
  the port receives audio.

:cpp:any:`pj::AudioMediaPort::createPort()` adds the port to the bridge, with its format,
a :cpp:any:`pj::MediaFormatAudio`: for example 16-bit PCM, 16 kHz, mono, 20 ms frames.
The callbacks run in the bridge's thread, every frame time, so keep them short.

Before the object is deleted, call :cpp:any:`pj::AudioMediaPort::detachCallbacks()`,
since 2.18 (:pr:`5307`), so that no callback runs while the object is being destroyed:
in a C++ subclass, first thing in its destructor, as the program below does; in Java,
Kotlin, C# and Python, before ``delete()`` or ``Dispose()``.

To change the audio of a call's stream itself, before it reaches the bridge, see
:doc:`/guides/audio/custom-audio-stream-port`.


Connecting to an AI service
---------------------------

An :cpp:any:`pj::AudioMediaAiPort` connects the bridge to a real-time AI service over
WebSocket, since 2.17 (:pr:`4870`), with a backend for the OpenAI Realtime API. The
feature is experimental. Connected to a call's audio, ``call_audio``, both ways, it lets
the AI service talk with the caller; ``api_key`` holds the key of the service:

.. code-block:: c++

   class MyAiPort : public AudioMediaAiPort
   {
   public:
       void onEvent(const AiMediaEvent &event) override
       {
           if (event.type == PJMEDIA_AI_EVENT_TRANSCRIPT)
               std::cout << "Transcript: " << event.text << std::endl;
       }
   };

   MyAiPort ai;
   ai.createPort();
   ai.connect("wss://api.openai.com/v1/realtime?model=gpt-4o-mini-realtime-preview",
              api_key);
   call_audio.startTransmit(ai);
   ai.startTransmit(call_audio);

In pjproject ``master`` after 2.18 (:commit:`ff5e4209a`) the port verifies the service's
TLS certificate; with
OpenSSL or Mbed TLS, give the trusted CA list in
:cpp:any:`pj::AiMediaPortParam::CaListFile`. See :doc:`/guides/media/ai-connectivity`.


A program
---------

This program plays DTMF digits from a tone generator to a WAV recorder and to a port of
its own, which measures the peak level of the audio. It then plays the file once on the
speaker. It needs no call, and waits for the bridge's operations with
:cpp:any:`pj::Endpoint::onAudioMediaOpCompleted()`:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <cstdlib>
   #include <iostream>

   using namespace pj;

   /* A port of the application's own, which measures the peak level of the
    * audio sent to it
    */
   class LevelMeter : public AudioMediaPort
   {
   public:
       std::atomic<int> peak{0};

       ~LevelMeter()
       {
           /* Stop the callbacks before the members are destroyed */
           detachCallbacks();
       }

       void onFrameReceived(MediaFrame &frame) override
       {
           const pj_int16_t *samples = (const pj_int16_t*)frame.buf.data();

           for (unsigned i = 0; i < frame.size / 2; ++i) {
               int level = std::abs(samples[i]);
               if (level > peak)
                   peak = level;
           }
       }
   };

   /* Reports the conference bridge operations when they are done */
   class MyEndpoint : public Endpoint
   {
   public:
       std::atomic<int> connected{0};
       std::atomic<int> disconnected{0};

       void onAudioMediaOpCompleted(OnAudioMediaOpCompletedParam &prm) override
       {
           if (prm.opType == PJMEDIA_CONF_OP_CONNECT_PORTS) {
               std::cout << "Connected port "
                         << prm.opParam.connectInfo.mediaId << " to port "
                         << prm.opParam.connectInfo.targetMediaId << std::endl;
               ++connected;
           } else if (prm.opType == PJMEDIA_CONF_OP_DISCONNECT_PORTS) {
               std::cout << "Disconnected port "
                         << prm.opParam.disconnectInfo.mediaId << " from port "
                         << prm.opParam.disconnectInfo.targetMediaId
                         << std::endl;
               ++disconnected;
           }
       }
   };

   /* Wait up to 5 seconds for a condition that a callback makes true */
   template <class Cond>
   static bool wait_until(Cond cond)
   {
       for (int i = 0; i < 500 && !cond(); ++i)
           pj_thread_sleep(10);
       return cond();
   }

   /* A WAV player that reports the end of the file */
   class MyPlayer : public AudioMediaPlayer
   {
   public:
       std::atomic<bool> ended{false};

       void onEof2() override
       {
           std::cout << "End of file" << std::endl;
           ended = true;
       }
   };

   /* Tones to a WAV file, then the file to the speaker. The media objects are
    * destroyed when this function returns, before the library.
    */
   static void demo(MyEndpoint &ep)
   {
       /* DTMF tones 1, 2 and 3, to a WAV file and to the level meter */
       ToneGenerator tones;
       tones.createToneGenerator();

       AudioMediaRecorder *recorder = new AudioMediaRecorder;
       recorder->createRecorder("tones.wav");

       LevelMeter meter;
       MediaFormatAudio fmt;
       fmt.init(PJMEDIA_FORMAT_PCM, 16000, 1, 20000, 16);
       meter.createPort("level meter", fmt);

       /* The connections are made asynchronously, by the bridge */
       tones.startTransmit(*recorder);
       tones.startTransmit(meter);
       wait_until([&ep] { return ep.connected == 2; });

       ToneDigitVector digits;
       for (char c : {'1', '2', '3'}) {
           ToneDigit digit;
           digit.digit = c;
           digit.on_msec = 200;
           digit.off_msec = 100;
           digits.push_back(digit);
       }
       tones.playDigits(digits);

       /* The ports of the conference bridge, and where each transmits */
       for (AudioMedia &med : ep.mediaEnumPorts2()) {
           ConfPortInfo info = med.getPortInfo();
           std::cout << "Port " << info.portId << ": " << info.name;
           for (int listener : info.listeners)
               std::cout << " -> " << listener;
           std::cout << std::endl;
       }

       while (tones.isBusy())
           pj_thread_sleep(10);
       std::cout << "Peak level: " << meter.peak << std::endl;

       /* Deleting the recorder removes it from the bridge, which closes
        * the file before it carries out the next operation
        */
       delete recorder;
       tones.stopTransmit(meter);
       wait_until([&ep] { return ep.disconnected == 1; });

       /* Play the file to the speaker, once */
       MyPlayer player;
       player.createPlayer("tones.wav", PJMEDIA_FILE_NO_LOOP);
       std::cout << "tones.wav: " << player.getInfo().sizeSamples / 16
                 << " ms" << std::endl;

       AudioMedia &speaker = ep.audDevManager().getPlaybackDevMedia();
       player.startTransmit(speaker);
       wait_until([&player] { return player.ended.load(); });
       player.stopTransmit(speaker);
   }

   int main()
   {
       MyEndpoint ep;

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

Its output:

.. code-block:: text

   08:10:07.219         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   08:10:07.220         sip_endpoint.c  .Creating endpoint instance...
   08:10:07.220                  pjlib  .select() I/O Queue created (0x6034a94dd218)
   08:10:07.220         sip_endpoint.c  .Module "mod-msg-print" registered
   08:10:07.221        sip_transport.c  .Transport manager created.
   08:10:07.221           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Connected port 1 to port 2
   Connected port 1 to port 3
   Port 0: pipewire
   Port 1: tonegen -> 2 -> 3
   Port 2: tones.wav
   Port 3: level meter
   Peak level: 12594
   Disconnected port 1 from port 3
   tones.wav: 900 ms
   Connected port 2 to port 0
   End of file
   Disconnected port 2 from port 0

- Port 0 is the sound device, named after it; the other ports are numbered in the order
  they were added. The tone generator, port 1, sends to ports 2 and 3, as the connections
  reported before the list show.
- The peak level, 12594 of 32767, is that of the DTMF tones at the default volume.
- The file is 900 ms long: three digits of 200 ms, each followed by 100 ms of silence.
- After the recorder is removed, the player takes its port number, 2.


Calls and conferences
---------------------

The audio of a call is connected like any other port. To talk in a call, ``call``,
connect the microphone to the call, and the call to the speaker:

.. code-block:: c++

   AudDevManager &mgr = Endpoint::instance().audDevManager();
   AudioMedia &mic = mgr.getCaptureDevMedia();
   AudioMedia &speaker = mgr.getPlaybackDevMedia();
   AudioMedia call_audio = call->getAudioMedia(-1);
   mic.startTransmit(call_audio);
   call_audio.startTransmit(speaker);

With -1, :cpp:any:`pj::Call::getAudioMedia()` returns the call's first active audio
stream. Do this in :cpp:any:`pj::Call::onCallMediaState()`, when the audio is active
(see :doc:`call`).

- **Two calls**: connect the second call in the same way, and the user talks with both,
  but they do not hear each other.
- **A conference**: connect the two calls to each other as well, both ways, with
  ``call2_audio`` the audio of the second call:

  .. code-block:: c++

     call_audio.startTransmit(call2_audio);
     call2_audio.startTransmit(call_audio);

- **Recording the conference**: connect the microphone and both calls to a recorder.
- **Testing the sound device**: connect the microphone to the speaker, to hear oneself.

Next, :doc:`audio-devices` explains how to choose and manage the sound device.
