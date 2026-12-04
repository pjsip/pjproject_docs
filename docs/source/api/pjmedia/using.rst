Using PJMEDIA in an Application
===============================

PJMEDIA is PJSIP's media stack, built on PJLIB, PJLIB-UTIL and PJNATH. This page explains
how to build with it, shows a complete program, and gives the rules for using it. It
applies to applications written directly against PJMEDIA; an application on PJSUA-LIB or
PJSUA2 gets the media endpoint, the conference bridge and the streams created by them,
and uses PJMEDIA directly mainly to write its own media ports (see
:doc:`/guides/audio/custom-audio-stream-port`).

PJMEDIA is built with the rest of PJSIP; follow the steps for your target platform in the
Get Started section, starting from :doc:`/get-started/guidelines-platform`. With the GNU
build, the libraries are ``libpjmedia-codec-<target>.a``,
``libpjmedia-videodev-<target>.a``, ``libpjmedia-audiodev-<target>.a`` and
``libpjmedia-<target>.a`` in ``pjmedia/lib``, linked in this order, before PJNATH and
PJLIB-UTIL, then the third-party libraries in ``third_party/lib`` (such as Speex, GSM and
libsrtp), then PJLIB. pkg-config (``libpjproject``) gives the flags for all of PJSIP.


A minimal PJMEDIA program
-------------------------

This program generates the DTMF tones 1, 2, 3 and 4 with a tone generator port, encodes
and decodes them with G.711 PCMU in 20 ms frames, the most common packet time, and writes
the result to a WAV file. It needs no sound device and no network, so it creates the
endpoint with :cpp:any:`pjmedia_endpt_create2()`, which does not initialize the audio
device subsystem. The two ports are passive: the loop in the program is the clock that
moves the frames.

.. code-block:: c

   #include <pjlib.h>
   #include <pjmedia.h>
   #include <pjmedia-codec.h>

   #define THIS_FILE           "pjmedia_demo.c"
   #define SAMPLES_PER_FRAME   160     /* 20 ms at 8 kHz */

   /* Log the error and clean up if a call fails */
   #define CHECK(expr) \
       do { \
           status = (expr); \
           if (status != PJ_SUCCESS) { \
               PJ_PERROR(1, (THIS_FILE, status, "%.80s", #expr)); \
               goto on_return; \
           } \
       } while (0)

   int main(void)
   {
       pj_caching_pool cp;
       pjmedia_endpt *endpt = NULL;
       pj_pool_t *pool = NULL;
       pjmedia_codec_mgr *mgr = NULL;
       const pjmedia_codec_info *ci;
       pjmedia_codec_param param;
       pjmedia_codec *codec = NULL;
       pj_bool_t codec_opened = PJ_FALSE;
       pjmedia_port *tonegen = NULL, *writer = NULL;
       pj_status_t status;
       pj_str_t codec_id = pj_str("PCMU");
       pjmedia_tone_digit digits[4] = {
           { '1', 200, 50, 0 }, { '2', 200, 50, 0 },
           { '3', 200, 50, 0 }, { '4', 200, 50, 0 }
       };
       unsigned count = 1, i, j, encoded = 0;

       if (pj_init() != PJ_SUCCESS)
           return 1;
       pj_caching_pool_init(&cp, NULL, 0);

       /* No sound device is used, so the audio subsystem is not needed */
       CHECK( pjmedia_endpt_create2(&cp.factory, NULL, 1, &endpt) );
       CHECK( pjmedia_codec_g711_init(endpt) );
       pool = pjmedia_endpt_create_pool(endpt, "demo", 4000, 4000);

       /* Find the codec and its default parameters */
       mgr = pjmedia_endpt_get_codec_mgr(endpt);
       CHECK( pjmedia_codec_mgr_find_codecs_by_id(mgr, &codec_id, &count,
                                                  &ci, NULL) );
       CHECK( pjmedia_codec_mgr_get_default_param(mgr, ci, &param) );
       param.setting.vad = 0;

       CHECK( pjmedia_codec_mgr_alloc_codec(mgr, ci, &codec) );
       CHECK( pjmedia_codec_init(codec, pool) );
       CHECK( pjmedia_codec_open(codec, &param) );
       codec_opened = PJ_TRUE;

       /* Two media ports with the same clock rate and frame size */
       CHECK( pjmedia_tonegen_create(pool, param.info.clock_rate, 1,
                                     SAMPLES_PER_FRAME, 16, 0, &tonegen) );
       CHECK( pjmedia_tonegen_play_digits(tonegen, 4, digits, 0) );
       CHECK( pjmedia_wav_writer_port_create(pool, "dtmf.wav",
                                             param.info.clock_rate, 1,
                                             SAMPLES_PER_FRAME, 16, 0, 0,
                                             &writer) );

       /* Ports are passive: this loop is the clock, 1 second of 20 ms frames */
       for (i = 0; i < 50; ++i) {
           pj_int16_t pcm[SAMPLES_PER_FRAME];
           pj_uint8_t bits[SAMPLES_PER_FRAME];     /* G.711: 1 byte per sample */
           pjmedia_frame in, enc, frames[2], out, dec;
           unsigned cnt = PJ_ARRAY_SIZE(frames);
           pj_timestamp ts;

           in.buf = pcm;
           in.size = sizeof(pcm);
           CHECK( pjmedia_port_get_frame(tonegen, &in) );
           if (in.type != PJMEDIA_FRAME_TYPE_AUDIO)
               pj_bzero(pcm, sizeof(pcm));

           in.type = PJMEDIA_FRAME_TYPE_AUDIO;
           in.size = sizeof(pcm);
           enc.buf = bits;
           enc.size = sizeof(bits);
           CHECK( pjmedia_codec_encode(codec, &in, sizeof(bits), &enc) );
           encoded += (unsigned)enc.size;

           /* G.711 decodes 10 ms frames: split the payload, as a stream does */
           ts.u64 = i * SAMPLES_PER_FRAME;
           CHECK( pjmedia_codec_parse(codec, bits, enc.size, &ts, &cnt,
                                      frames) );
           out.type = PJMEDIA_FRAME_TYPE_AUDIO;
           out.buf = pcm;
           out.size = 0;
           for (j = 0; j < cnt; ++j) {
               dec.buf = (char*)pcm + out.size;
               CHECK( pjmedia_codec_decode(codec, &frames[j],
                                           (unsigned)(sizeof(pcm) - out.size),
                                           &dec) );
               out.size += dec.size;
           }
           CHECK( pjmedia_port_put_frame(writer, &out) );
       }
       PJ_LOG(3, (THIS_FILE, "Encoded %u frames with %.*s into %u bytes",
                  i, (int)ci->encoding_name.slen, ci->encoding_name.ptr,
                  encoded));

   on_return:
       if (writer)
           pjmedia_port_destroy(writer);
       if (tonegen)
           pjmedia_port_destroy(tonegen);
       if (codec) {
           if (codec_opened)
               pjmedia_codec_close(codec);
           pjmedia_codec_mgr_dealloc_codec(mgr, codec);
       }
       if (pool)
           pj_pool_release(pool);
       if (endpt)
           pjmedia_endpt_destroy2(endpt);
       pj_caching_pool_destroy(&cp);
       pj_shutdown();
       return (status == PJ_SUCCESS) ? 0 : 1;
   }

The output, after PJLIB's own log lines:

.. code-block:: text

   05:44:35.180           wav_writer.c  File writer 'dtmf.wav' created: samp.rate=8000, bufsize=4KB
   05:44:35.180         pjmedia_demo.c  Encoded 50 frames with PCMU into 8000 bytes

``dtmf.wav`` holds one second of audio, 50 frames of 20 ms. A codec may encode a longer
frame than it decodes: PJMEDIA's G.711 decoder takes 10 ms frames only, so the program
splits each 20 ms payload with :cpp:any:`pjmedia_codec_parse()`, as a stream does with the
payload of each RTP packet. If a call fails, ``CHECK`` logs the error and jumps to
``on_return``, which destroys only the objects created so far. Used here:
:cpp:any:`pjmedia_endpt_create2()`, :cpp:any:`pjmedia_codec_g711_init()`,
:cpp:any:`pjmedia_codec_mgr_find_codecs_by_id()`,
:cpp:any:`pjmedia_codec_mgr_get_default_param()`,
:cpp:any:`pjmedia_codec_mgr_alloc_codec()`, :cpp:any:`pjmedia_codec_encode()`,
:cpp:any:`pjmedia_codec_parse()`, :cpp:any:`pjmedia_codec_decode()`,
:cpp:any:`pjmedia_tonegen_create()`, :cpp:any:`pjmedia_tonegen_play_digits()`,
:cpp:any:`pjmedia_wav_writer_port_create()`, :cpp:any:`pjmedia_port_get_frame()` and
:cpp:any:`pjmedia_port_put_frame()`. For programs that use a sound device, streams and the
network, see :doc:`samples`, such as ``playfile.c`` and ``streamutil.c``.


Guidelines for using PJMEDIA
----------------------------

- **Create one media endpoint,** after PJLIB, PJLIB-UTIL and PJNATH are initialized.
  :cpp:any:`pjmedia_endpt_create()` also initializes the audio device subsystem; use
  :cpp:any:`pjmedia_endpt_create2()` without sound devices. Give it worker threads to
  poll the sockets of the media transports, or none and poll its I/O queue
  (:cpp:any:`pjmedia_endpt_get_ioqueue()`) yourself.
- **Register the codecs** before creating streams:
  :cpp:any:`pjmedia_codec_register_audio_codecs()` registers all the audio codecs in the
  build. For video, also create the video format manager, the converter manager, the
  video codec manager and the event manager, initialize the video device subsystem, and
  register the video codecs, as PJSUA-LIB does in ``pjsua_vid.c``.
- **Match the formats of connected ports.** Ports connected to each other must have the
  same clock rate, channel count and frame size; use the resample and stereo ports
  between them, or the conference bridge, which converts the clock rate and the frame
  size.
- **Give every chain of ports a clock:** a sound device port, a master port, or a loop
  of your own as above. Without one, no frame moves.
- **Keep ``get_frame()`` and ``put_frame()`` short.** With a sound device or a master
  port, they run in the clock's thread, every frame time; do not block in them.
- **Use the conference bridge to mix and route audio** among many ports, rather than
  connecting ports in fixed pairs.
- **Destroy in the reverse order of creation:** streams before their transports, ports
  and codecs before the pool they were created from, and the endpoint last.
- **On PJSUA-LIB or PJSUA2, use their API** for calls, devices and the conference bridge
  (``pjsua_conf_*``, PJSUA2's ``AudioMedia``), and add your own ports to the bridge
  with :cpp:any:`pjsua_conf_add_port()`.
