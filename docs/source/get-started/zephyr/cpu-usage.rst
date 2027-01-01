.. Converted from pjproject README_Zephyr.md, section "Processing cost". The README is
   the master copy: change it first, then port the change here. Mapping:
   sync/upstream-docs.toml.

PJSIP CPU Usage on a Cortex-M33
===============================

.. include:: availability.txt

This page gives what PJSIP's media components and SIP stack cost in CPU on Zephyr,
measured on the NUCLEO-H563ZI (a Cortex-M33 at 240 MHz) with the pjmedia-test and
pjsip-test benchmarks. It is part of the :doc:`PJSIP on Zephyr RTOS <index>` guide; the
memory footprint is in :doc:`memory-footprint`.

.. contents:: Table of Contents
    :depth: 2


Media
-----

What the media components cost on the NUCLEO-H563ZI, a Cortex-M33 at 240 MHz, measured
with pjmedia-test's ``mips_test`` (:doc:`test-suites`): the share of the core that one
instance of each takes per second of audio. Both optimisation levels, where measured:

.. list-table::
   :header-rows: 1

   * - Component
     - ``-O2``
     - ``-Os``
   * - G.711 encode and decode
     - 0.37%
     - 0.49%
   * - G.711 stream, plain RTP
     - 0.48%
     - 0.72%
   * - G.711 stream, SRTP AES-CM-128 with 80-bit HMAC-SHA1
     - 1.94%
     - 2.12%
   * - G.722 encode and decode
     - 11.9%
     - 16.9%
   * - G.722 stream, plain RTP
     - 12.0%
     -
   * - Jitter buffer WSOLA at 16 kHz, no loss / 5% loss
     - 0.07% / 0.22%
     - 0.29% / 0.48%
   * - Resampling 8 to 16 kHz and back, linear
     - 0.31%
     -
   * - Resampling 8 to 16 kHz and back, libresample small filter
     - 4.9%
     -
   * - Resampling 8 to 16 kHz and back, libresample large filter
     - 29%
     -
   * - Resampling 16 to 32 kHz and back, libresample small filter
     - 9.8%
     -
   * - Conference bridge, 16 ports at 16 kHz
     - 5.4%
     - 10.5%
   * - Echo suppressor, 100 ms tail, 16 kHz
     - 0.47%
     - 0.96%
   * - Tone generator, two frequencies, 8 kHz
     - 1.3%
     - 1.56%

Note: a stream row already includes its codec, the RTP framing and, where named, the
SRTP, so the cost of one call is the figure in the matching stream row, with nothing to
add.

What this means for a call:

- A G.711 call with SRTP costs about 2% of the core; a G.722 call about 13% at ``-O2``
  and 19% at ``-Os``. G.722 is the ITU reference-style integer code with a function call
  per sample, which is where ``-O2`` gains.
- SRTP is a flat 1.4 points per call: libsrtp's AES and SHA-1 are table driven.
- Four concurrent calls on the sample, by the thread analyzer, came to 12% of the core
  for G.711 with SRTP and 57% for G.722 at ``-O2``; 15% and 80% at ``-Os``
  (:doc:`nucleo-h563zi`).
- The resampler is the component to keep out of the path: libresample's large filter
  alone takes a third of the core, where linear interpolation costs under 1%. The preset
  builds none, and the sample runs everything at the codec's rate.

The whole table, for reference. The MIPS column is the CPU column times the
1.5 DMIPS/MHz of a Cortex-M33, so the CPU column is the one to read. The "echo
canceller" rows equal the "echo suppressor" rows because the preset builds no acoustic
echo canceller, so both fall back to the suppressor, whose cost does not depend on the
tail length.

mips_test on the NUCLEO-H563ZI at -O2
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   MIPS test, with CPU=240Mhz,  360.0 MIPS
   Clock  Item                                                        Time       CPU    MIPS
    Rate                                                             (usec)      (%)
   -----------------------------------------------------------------------------------------
    8KHz get from memplayer                                             160    0.016    0.06
    8KHz conference bridge with 1 port                                 2940    0.294    1.06
    8KHz conference bridge with 2 ports                                5040    0.504    1.81
    8KHz conference bridge with 4 ports                                8460    0.846    3.05
    8KHz conference bridge with 8 ports                               15280    1.528    5.50
    8KHz conference bridge with 16 ports                              28970    2.897   10.43
    8KHz upsample+downsample - linear                                  3120    0.312    1.12
    8KHz upsample+downsample - small filter                           49180    4.918   17.70
    8KHz upsample+downsample - large filter                          291410   29.141  104.91
    8KHz WSOLA PLC - 0% loss                                            580    0.058    0.21
    8KHz WSOLA PLC - 2% loss                                            770    0.077    0.28
    8KHz WSOLA PLC - 5% loss                                           1270    0.127    0.46
    8KHz WSOLA PLC - 10% loss                                          1590    0.159    0.57
    8KHz WSOLA PLC - 20% loss                                          2610    0.261    0.94
    8KHz WSOLA PLC - 50% loss                                          5010    0.501    1.80
    8KHz WSOLA discard 2% excess                                        460    0.046    0.17
    8KHz WSOLA discard 5% excess                                        640    0.064    0.23
    8KHz WSOLA discard 10% excess                                      1100    0.110    0.40
    8KHz WSOLA discard 20% excess                                      1650    0.165    0.59
    8KHz WSOLA discard 50% excess                                      3460    0.346    1.25
    8KHz Delay buffer                                                   500    0.050    0.18
    8KHz Delay buffer - drift -2%                                       950    0.095    0.34
    8KHz Delay buffer - drift -5%                                      1040    0.104    0.37
    8KHz Delay buffer - drift -10%                                     1380    0.138    0.50
    8KHz Delay buffer - drift -20%                                     2340    0.234    0.84
    8KHz Delay buffer - drift +2%                                       810    0.081    0.29
    8KHz Delay buffer - drift +5%                                       980    0.098    0.35
    8KHz Delay buffer - drift +10%                                     1300    0.130    0.47
    8KHz Delay buffer - drift +20%                                     2000    0.200    0.72
    8KHz echo canceller 100ms tail len                                 4280    0.428    1.54
    8KHz echo canceller 128ms tail len                                 4560    0.456    1.64
    8KHz echo canceller 200ms tail len                                 6240    0.624    2.25
    8KHz echo canceller 256ms tail len                                 6940    0.694    2.50
    8KHz echo canceller 400ms tail len                                 2720    0.272    0.98
    8KHz echo canceller 500ms tail len                                 4040    0.404    1.45
    8KHz echo canceller 512ms tail len                                 4220    0.422    1.52
    8KHz echo canceller 600ms tail len                                 5720    0.572    2.06
    8KHz echo canceller 800ms tail len                                 3060    0.306    1.10
    8KHz echo suppressor 100ms tail len                                4280    0.428    1.54
    8KHz echo suppressor 128ms tail len                                4560    0.456    1.64
    8KHz echo suppressor 200ms tail len                                6240    0.624    2.25
    8KHz echo suppressor 256ms tail len                                6940    0.694    2.50
    8KHz echo suppressor 400ms tail len                                2720    0.272    0.98
    8KHz echo suppressor 500ms tail len                                4040    0.404    1.45
    8KHz echo suppressor 512ms tail len                                4220    0.422    1.52
    8KHz echo suppressor 600ms tail len                                5720    0.572    2.06
    8KHz echo suppressor 800ms tail len                                3060    0.306    1.10
    8KHz tone generator with single freq                               6380    0.638    2.30
    8KHz tone generator with dual freq                                12980    1.298    4.67
    8KHz codec encode/decode - G.711                                   3660    0.366    1.32
    8KHz stream TX/RX - G.711                                          4800    0.480    1.73
    8KHz stream TX/RX - G.711 SRTP 32bit                              13170    1.317    4.74
    8KHz stream TX/RX - G.711 SRTP 32bit +auth                        19370    1.937    6.97
    8KHz stream TX/RX - G.711 SRTP 80bit                              13150    1.315    4.73
    8KHz stream TX/RX - G.711 SRTP 80bit +auth                        19360    1.936    6.97
   16KHz get from memplayer                                             240    0.024    0.09
   16KHz conference bridge with 1 port                                 5360    0.536    1.93
   16KHz conference bridge with 2 ports                                9330    0.933    3.36
   16KHz conference bridge with 4 ports                               15680    1.568    5.64
   16KHz conference bridge with 8 ports                               28380    2.838   10.22
   16KHz conference bridge with 16 ports                              53780    5.378   19.36
   16KHz upsample+downsample - linear                                  5820    0.582    2.10
   16KHz upsample+downsample - small filter                           97680    9.768   35.16
   16KHz upsample+downsample - large filter                          582070   58.207  209.55
   16KHz WSOLA PLC - 0% loss                                            740    0.074    0.27
   16KHz WSOLA PLC - 2% loss                                           1220    0.122    0.44
   16KHz WSOLA PLC - 5% loss                                           2170    0.217    0.78
   16KHz WSOLA PLC - 10% loss                                          3400    0.340    1.22
   16KHz WSOLA PLC - 20% loss                                          6720    0.672    2.42
   16KHz WSOLA PLC - 50% loss                                         13920    1.392    5.01
   16KHz WSOLA discard 2% excess                                        450    0.045    0.16
   16KHz WSOLA discard 5% excess                                       1480    0.148    0.53
   16KHz WSOLA discard 10% excess                                      2020    0.202    0.73
   16KHz WSOLA discard 20% excess                                      3820    0.382    1.38
   16KHz WSOLA discard 50% excess                                     10310    1.031    3.71
   16KHz Delay buffer                                                   800    0.080    0.29
   16KHz Delay buffer - drift -2%                                      1440    0.144    0.52
   16KHz Delay buffer - drift -5%                                      1690    0.169    0.61
   16KHz Delay buffer - drift -10%                                     2600    0.260    0.94
   16KHz Delay buffer - drift -20%                                     4490    0.449    1.62
   16KHz Delay buffer - drift +2%                                      1240    0.124    0.45
   16KHz Delay buffer - drift +5%                                      1850    0.185    0.67
   16KHz Delay buffer - drift +10%                                     2660    0.266    0.96
   16KHz Delay buffer - drift +20%                                     3870    0.387    1.39
   16KHz echo canceller 100ms tail len                                 4700    0.470    1.69
   16KHz echo canceller 128ms tail len                                 5100    0.510    1.84
   16KHz echo canceller 200ms tail len                                 3520    0.352    1.27
   16KHz echo canceller 256ms tail len                                 3640    0.364    1.31
   16KHz echo canceller 400ms tail len                                 3840    0.384    1.38
   16KHz echo canceller 500ms tail len                                 4240    0.424    1.53
   16KHz echo canceller 512ms tail len                                 3880    0.388    1.40
   16KHz echo canceller 600ms tail len                                 3680    0.368    1.32
   16KHz echo canceller 800ms tail len                                 3460    0.346    1.25
   16KHz echo suppressor 100ms tail len                                4700    0.470    1.69
   16KHz echo suppressor 128ms tail len                                5100    0.510    1.84
   16KHz echo suppressor 200ms tail len                                3520    0.352    1.27
   16KHz echo suppressor 256ms tail len                                3640    0.364    1.31
   16KHz echo suppressor 400ms tail len                                3840    0.384    1.38
   16KHz echo suppressor 500ms tail len                                4240    0.424    1.53
   16KHz echo suppressor 512ms tail len                                3880    0.388    1.40
   16KHz echo suppressor 600ms tail len                                3680    0.368    1.32
   16KHz echo suppressor 800ms tail len                                3460    0.346    1.25
   16KHz tone generator with single freq                              12680    1.268    4.56
   16KHz tone generator with dual freq                                25860    2.586    9.31
   16KHz codec encode/decode - G.722                                 118820   11.882   42.78
   16KHz stream TX/RX - G.722                                        119880   11.988   43.16


SIP
---

What the SIP stack costs on the same board at ``-O2``, measured with pjsip-test's URI,
message and transmit-buffer benchmarks (:doc:`test-suites`) over the suite's 41 URIs,
35 bytes long on average, and its 8 messages, 560 bytes on average. The suite logs rates
normalised to 80-byte URIs and 800-byte messages; the table divides the elapsed times by
the number of operations instead.

.. list-table::
   :header-rows: 1

   * - Operation
     - Time
     - Rate
   * - Parse a URI (``pjsip_parse_uri``)
     - 11 µs
     - 91,000 URIs/s
   * - Print a URI (``pjsip_uri_print``)
     - 4.3 µs
     - 230,000 URIs/s
   * - Compare two URIs (``pjsip_uri_cmp``)
     - 4.7 µs
     - 211,000 pairs/s
   * - Find a message's end in a buffer (``pjsip_find_msg``)
     - 31 µs
     - 32,000 msg/s
   * - Parse a message (``pjsip_parse_msg``)
     - 115 µs
     - 8,700 msg/s
   * - Print a message (``pjsip_msg_print``)
     - 41 µs
     - 25,000 msg/s
   * - Create a request (``pjsip_endpt_create_request``)
     - 183 µs
     - 5,500 msg/s
   * - Create a response (``pjsip_endpt_create_response``)
     - 43 µs
     - 23,000 msg/s

So a message arriving from the network costs the parser about 150 µs before the
transaction layer sees it, and building a request about 180 µs, with the URI parser
accounting for most of it: a message holds a dozen URIs. For scale, the desktop build of
the same suite on an x86-64 host parses a URI in 0.2 µs and a message in 2.6 µs.
