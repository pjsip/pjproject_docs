Checking Incoming RTP for Network Impairments
=============================================

.. contents:: Table of Contents
    :depth: 2

The pjsua's ``dq`` (dump quality of current call) command from
pjsua's menu provides excellent tool for troubleshooting network
impairments of incoming RTP packets.

::

   >>> dq
   16:36:03.929     pjsua_app_common.c !
     [CONFIRMED] To: sip:127.0.0.1;tag=5ac56e0d-00c8-450c-9fa9-413dabc68367
       Call time: 00h:00m:06s, 1st res in 4 ms, conn in 4ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4002
          SRTP status: Not active Crypto-suite:
          RX pt=96, last update:00h:00m:01.082s ago
             total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.9Kbps/43.8Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.416   0.500   0.437   0.080
          TX pt=96, ptime=20, last update:00h:00m:00.842s ago
             total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.9Kbps/43.8Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.109   0.437   0.437   0.189
          RTT msec      :   0.106   0.183   0.259   0.259   0.076

The following information is provided by the above output.

Call Identification
-------------------

The following line provides identification of the call:

::

     [CONFIRMED] To: sip:127.0.0.1;tag=5ac56e0d-00c8-450c-9fa9-413dabc68367

SIP Signaling Statistic
-----------------------

::

       Call time: 00h:00m:06s, 1st res in 4 ms, conn in 4ms

The line above tells us the duration of the call, the delay before the
first non-100 response is received, and the delay before the call is
confirmed.

Stream Identification
---------------------

::

       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4002

The line above identifies the first stream in the session (a session
may have more than one stream, e.g. one audio stream and one video
stream, each with its own lines), its media type, the codec being used,
the direction of the stream, and the address the received RTP packets
came from (``-`` if none has arrived; this is not necessarily where RTP is
sent, see :doc:`rtp-transmit-address`).

RX Statistics
-------------

::

          RX pt=96, last update:00h:00m:01.082s ago

The line above shows the expected RTP payload to be received from remote
(96) and the time when the last RTCP SR/RR packet is **sent**.

::

             total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.9Kbps/43.8Kbps

The line above shows the total number of RTP packets and total number of
RTP payload size that has been received since the media is established,
and the average bitrate without and with the IP headers.

::

             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)

The line above shows total number of packet loss, packets discarded (by the
jitter buffer), duplicate packets, and out-of-order packets respectively,
along with their percentage against the packets received plus those lost.

::

                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000

The line above shows the minimum, average, maximum, last and standard
deviation of the duration of the loss packet, to see the maximum duration of a packet loss burst.

::

             jitter     :   0.000   0.416   0.500   0.437   0.080

The line above shows the minimum, average, maximum, last and standard
deviation of the jitter of incoming RTP packets.

TX Statistics
-------------

The TX packet and byte totals are counted locally, for every RTP packet
sent. The TX loss, loss period and jitter are calculated from the RTCP
SR/RR packet received from remote, so if remote doesn't support RTCP,
those values will be all zero.

The following line shows whether incoming RTCP SR/RR packet has been
received from remote:

::

          TX pt=96, ptime=20, last update:00h:00m:00.842s ago

The last update time above shows when the last time RTCP SR/RR was
received from remote.

RTT Estimates
-------------

The RTT estimates is calculated from the RTCP RR received from remote.
If no RTCP RR is received, the RTT would be displayed as zero.
