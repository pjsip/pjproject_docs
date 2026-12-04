PJMEDIA Samples
---------------

The samples of PJMEDIA, PJSIP's media stack, in :sourcedir:`pjsip-apps/src/samples`. Each
runs from a terminal, and the source has more information. For a sample that uses PJMEDIA
with SIP, see ``siprtp.c`` in :doc:`/api/pjsip/samples`.

.. list-table::
   :header-rows: 1

   * - Sample
     - Library(s)
     - Description
   * - :source:`level.c <pjsip-apps/src/samples/level.c>`
     - PJMEDIA
     - Reads frames from a :doc:`WAV file player
       </api/generated/pjmedia/group/group__PJMEDIA__FILE__PLAY>` and prints their level.
       A good place to start: it shows that media ports are passive objects with
       ``get_frame()`` and ``put_frame()``, which someone has to call.
   * - :source:`playfile.c <pjsip-apps/src/samples/playfile.c>`
     - PJMEDIA, Audiodev
     - Plays a WAV file to the sound device. The :doc:`sound device port
       </api/generated/pjmedia/group/group__PJMED__SND__PORT>` provides the clock, so the
       media flows by itself.
   * - :source:`recfile.c <pjsip-apps/src/samples/recfile.c>`
     - PJMEDIA, Audiodev
     - Captures audio from the sound device to a WAV file.
   * - :source:`playsine.c <pjsip-apps/src/samples/playsine.c>`
     - PJMEDIA, Audiodev
     - Creates a custom media port, a sine wave generator, and plays it to the sound
       device.
   * - :source:`tonegen.c <pjsip-apps/src/samples/tonegen.c>`
     - PJMEDIA
     - Generates a tone with the :doc:`tone generator
       </api/generated/pjmedia/group/group__PJMEDIA__MF__DTMF__TONE__GENERATOR>` and writes
       the samples to a raw PCM file, to analyze the quality of the generated tones.
   * - :source:`resampleplay.c <pjsip-apps/src/samples/resampleplay.c>`
     - PJMEDIA, Audiodev
     - Plays a WAV file at another clock rate through the :doc:`resample port
       </api/generated/pjmedia/group/group__PJMEDIA__RESAMPLE__PORT>`.
   * - :source:`stereotest.c <pjsip-apps/src/samples/stereotest.c>`
     - PJMEDIA, Audiodev
     - Plays a WAV file to the sound device, or records one from it, with another
       channel count, through the :doc:`stereo port
       </api/generated/pjmedia/group/group__PJMEDIA__STEREO>`.
   * - :source:`mix.c <pjsip-apps/src/samples/mix.c>`
     - PJMEDIA
     - Mixes WAV files, which may have different clock rates, into one WAV file.
   * - :source:`confsample.c <pjsip-apps/src/samples/confsample.c>`
     - PJMEDIA, Audiodev
     - Interactive demo of the :doc:`conference bridge
       </api/generated/pjmedia/group/group__PJMEDIA__CONF>`: mixes WAV files and plays
       them to the sound device, with level setting and level meters.
   * - :source:`confbench.c <pjsip-apps/src/samples/confbench.c>`
     - PJMEDIA, Audiodev
     - Benchmarks the conference bridge and the resampler.
   * - :source:`encdec.c <pjsip-apps/src/samples/encdec.c>`
     - PJMEDIA, Codec
     - Encodes and decodes a WAV file with a codec, to show how to use the :doc:`codec
       framework </api/generated/pjmedia/group/group__PJMEDIA__CODEC>`.
   * - :source:`streamutil.c <pjsip-apps/src/samples/streamutil.c>`
     - PJMEDIA, Codec, Audiodev
     - Streams audio from the sound device or a WAV file to a remote peer over RTP, and
       plays or records what it receives, with a :doc:`stream
       </api/generated/pjmedia/group/group__PJMED__STRM>` and a UDP transport, optionally
       with SRTP (SDES keys or DTLS-SRTP) or multicast.
   * - :source:`vid_streamutil.c <pjsip-apps/src/samples/vid_streamutil.c>`
     - PJMEDIA, Codec, Videodev
     - Streams video from a video device or a file to a remote peer over RTP, and renders
       what it receives, with a :doc:`video stream
       </api/generated/pjmedia/group/group__PJMED__VID__STRM>`, optionally with SRTP.
   * - :source:`vid_codec_test.c <pjsip-apps/src/samples/vid_codec_test.c>`
     - PJMEDIA, Codec, Videodev
     - Tests a video codec by encoding and decoding video.
   * - :source:`aviplay.c <pjsip-apps/src/samples/aviplay.c>`
     - PJMEDIA, Codec, Audiodev, Videodev
     - Plays an AVI file to the video and sound devices.
   * - :source:`auddemo.c <pjsip-apps/src/samples/auddemo.c>`
     - PJMEDIA, Audiodev
     - Interactive demo of the :doc:`audio device API
       </api/generated/pjmedia/group/group__PJMEDIA__AUDIODEV__API>`: lists the devices,
       records and plays, gets and sets latencies, and tests a device's timing.
   * - :source:`aectest.c <pjsip-apps/src/samples/aectest.c>`
     - PJMEDIA
     - Tests the :doc:`echo canceller
       </api/generated/pjmedia/group/group__PJMEDIA__Echo__Cancel>` with a playback WAV
       file and a captured WAV file, and writes the result to another WAV file.
   * - :source:`latency.c <pjsip-apps/src/samples/latency.c>`
     - PJMEDIA
     - Measures the sound device latency from a WAV recording, as the time between each
       signal and its echo.
   * - :source:`jbsim.c <pjsip-apps/src/samples/jbsim.c>`
     - PJMEDIA, Codec
     - Simulates network impairments and application settings on a WAV file, to test the
       :doc:`jitter buffer </api/generated/pjmedia/group/group__PJMED__JBUF>`, and writes
       the result to a WAV file and a detailed CSV log.
   * - :source:`vaddemo.c <pjsip-apps/src/samples/vaddemo.c>`
     - PJMEDIA, Audiodev
     - Diagnostic tool for the :doc:`silence detector
       </api/generated/pjmedia/group/group__PJMEDIA__SILENCEDET>`: captures the microphone
       and logs the level and the detector's decision for each frame.
   * - :source:`aidemo.c <pjsip-apps/src/samples/aidemo.c>`
     - PJMEDIA, Audiodev
     - Connects the sound device to an AI service through the :doc:`AI media port
       </api/generated/pjmedia/group/group__PJMEDIA__AI__PORT>` (experimental). Needs an
       OpenAI API key.
