Checking Codec Negotiation in PJSIP Calls
=========================================

Normally both parties should agree on same codec to be used for the
session (call), but sometimes one or both party/parties get it wrong and the call
ends up using different codec to encode/decode the packets.

Potential Problems with Codec Negotiation
-----------------------------------------------

Different iLBC mode used by either party
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

iLBC has two framing modes: 20ms or 30ms. Each party specifies which
framing mode it wants to **receive** by specifying the following line in
the SDP:

::

   a=fmtp:117 mode=20

Both sides of a session must use the same mode (RFC 3952). When the
modes the two parties indicate differ, PJMEDIA uses the default mode,
30 ms, for both directions, and logs "Normalized iLBC encoder and
decoder modes to 30" (since 1.4, :issue:`919`). However, some user
agents might not handle a mode mismatch this way.

To verify whether this is or isn’t the case, experiment with
changing the iLBC mode that is used by pjsua with using
``--ilbc-mode=20`` or ``--ilbc-mode=30`` command line argument.
This will change the mode preference that is advertised by PJSIP in the
outgoing SDP.

Wrong codec negotiation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

In a worse case, it is also possible that codec negotiation has gone totally wrong
in either party, and both parties end up with completely different
codec for the call. If PCMA/PCMU codec negotiation mismatches, both may
end up with a noisy audio.

More than one codecs are active in remote
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
While it is okay, according to the standard, to answer an SDP offer with
more than one active codecs in a single media (m=) line, currently PJMEDIA
does not support having two codecs active in the same stream. Thus when
PJSUA-LIB sees such SDP answer, it sends an updated offer (re-INVITE or
UPDATE) with just one codec from the answer. This can be turned off with
:cpp:any:`pjsua_acc_config::lock_codec` (PJSUA2:
:cpp:any:`pj::AccountMediaConfig::lockCodecEnabled`), which is on by default.

While we don't anticipate this to create the noisy problem, just be aware
of this mechanism and keep an eye on potential side effects.

Checking which codec is being used by pjsua
-------------------------------------------

Use pjsua’s ``dq`` (dump quality) command from pjsua menu to check
which codec is being used for the call:

::

   >>> dq
   16:41:17.752     pjsua_app_common.c !
     [CONFIRMED] To: sip:127.0.0.1;tag=c415bda4-97ce-4354-8f41-776e1a9d1bab
       Call time: 00h:00m:05s, 1st res in 6 ms, conn in 6ms
       #0 audio iLBC @8kHz, sendrecv, peer=192.168.1.19:4002
          SRTP status: Not active Crypto-suite:
          RX pt=96, last update:00h:00m:01.124s ago
             total 22pkt 1.1KB (1.9KB +IP hdr) @avg=1.4Kbps/2.6Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :  -0.001   0.000   0.000   0.000   0.000
          TX pt=96, ptime=30, last update:00h:00m:00.640s ago
             total 22pkt 1.1KB (1.9KB +IP hdr) @avg=1.4Kbps/2.6Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.000   0.000   0.000   0.000
          RTT msec      :   0.335   0.335   0.335   0.335   0.000

The important bit of above output is this line:

::

       #0 audio iLBC @8kHz, sendrecv, peer=192.168.1.19:4002

which tells us that iLBC is being used for the call. The mode shows as the
``ptime`` of the TX line, 30 here.

Try to use other codec
----------------------

If you know what codec is likely to be used by remote party, you can
force pjsua to *prefer* certain codec to be used, by using
``--add-codec NAME`` option. The NAME is matched, case-insensitively, against
the beginning of the codec IDs, and every codec that matches is preferred,
such as:

* pcma 
* pcmu 
* speex/8000 
* speex/16000 
* speex/32000 
* ilbc 
* etc.

For iLBC, you can change the RX mode used by pjsua with using
``--ilbc-mode=20`` or ``--ilbc-mode=30`` command line argument.

