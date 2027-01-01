Checking that PJSIP Sends Audio to the Right Address
====================================================

Use pjsua's ``dq`` (dump quality) command to see the RTP packets transmitted and where
RTP comes from:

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

The **first important** check is the number of packets transmitted (by us):

::

       TX pt=96, ptime=20, last update:00h:00m:00.842s ago
          total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.9Kbps/43.8Kbps

The above output shows that we've transmitted 299 packets for a total of
20.9KB. Check both the number of packets and the total size (it is possible
that many packets are transmitted, but they are all silence packets).

If the number of packets transmitted is low, possible causes include:

- call is not connected to the microphone
- microphone level is too low and transmission is cut by VAD

The **next important** part is the address the RTP packets are sent to. The
``peer=`` field of this line:

::

    #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4002

is not that address: since 1.0-rc3 (:issue:`631`) it shows where the received RTP
packets came *from* (``-`` if none has arrived). RTP is sent to the address in the
remote SDP, the ``c=`` address and the port of the ``m=audio`` line, which the log shows
with SIP message logging at level 4, unless symmetric RTP has switched it to the source
of the received packets; the log then says "Remote RTP address switched to ...".

Symmetric RTP switches after :c:macro:`PJMEDIA_RTP_NAT_PROBATION_CNT` (10) packets in a
row from the new source. In pjproject ``master`` after 2.18 (:commit:`b10501c3a`), once
RTP has come from the
remote address, it switches to a source on another IP address whose packets carry
another SSRC only when no packet has come from the remote address for
:c:macro:`PJMEDIA_RTP_NAT_IDLE_MSEC` (10 seconds), and drops that source's packets until
then. This keeps a third party from taking over the call's media (security advisory
`GHSA-5p4f-f3qx-364h <https://github.com/pjsip/pjproject/security/advisories/GHSA-5p4f-f3qx-364h>`__);
only SRTP prevents it fully (see :doc:`/guides/security/srtp`).

Verify that this is indeed the correct address where remote is expecting incoming RTP packets.
Especially when remote party is on the other side of Internet, make sure the
address is not private as above.
