Checking that RTP Packets Are Received in PJSIP
===============================================

Use pjsua’s **dq** (dump quality of current call) command from
pjsua’s menu to check that RTP packets are indeed received by pjsua. Use
this command after the media is established, of course.

Also make sure that current call selected is the call that you want. You
can change current call with **]** and **[** command.

Once correct call is selected and media is established, you can invoke
**dq** command like below:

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

Pay attention to this part of the report:

::

       RX pt=96, last update:00h:00m:01.082s ago
          total 299pkt 20.9KB (32.8KB +IP hdr) @avg=27.9Kbps/43.8Kbps

as it shows the number of RTP packets received since the media is
established.

Make sure that the number makes sense for the duration of the call
(without VAD, normally we’ll have about 50 packets received per second).

If the number is zero, then we’re not receiving any RTP packets. There
could be problems with the network, or NAT, or firewall, or something
else, which is not related to the sound device.

If the number is too low, it’s possible that remote is transmitting
silence frames, which of course will be rendered as silence in the
speaker.

What to do if no RTP packet is received
-------------------------------------------

If no RTP packet is received, first thing to check is the log file, see
if there are any warnings or errors, especially related to media transport
and SDP negotiation.

Another very common problem is NAT and/or firewall. The
:any:`/guides/network/getting-around-nat` page describes some
solutions to make the application works behind NAT.
