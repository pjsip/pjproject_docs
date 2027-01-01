Recording Audio with pjsua for Troubleshooting
==============================================
Follow this guide to record any audio coming into the conference bridge to a WAV file.

#. Run pjsua with additional ``--rec-file`` argument:

   .. code-block:: shell

       $ ./pjsua --rec-file OUTPUT.WAV

   .. note::

      Make sure *pjsua* quits properly before reading the WAV file,
      otherwise the WAV file may be detected as corrupt because
      the header does not contain the correct information.

#. See that the file has been registered to the conference
   bridge with ``cl`` command:

   ::

      >>> cl
      Conference ports:
      Port #00[16KHz/20ms/1]         Master/sound  transmitting to:
      Port #01[16KHz/20ms/1]           OUTPUT.WAV  transmitting to:
      Port #02[16KHz/20ms/1]             ringback  transmitting to:
      Port #03[16KHz/20ms/1]                 ring  transmitting to:

   Port 0 is the sound device. The outputs on this page come from pjsua run with
   ``--null-audio``, which names it "Master/sound"; with a sound device, it carries the
   device's name. Ports 2 and 3 are pjsua's ringback and ring tones, which
   ``--no-tones`` leaves out.

#. Make a call and establish media as usual.
#. When the call is established, normally it is
   "connected" to the sound device in the bridge. This can be confirmed
   with the ``cl`` command below:

   ::

      >>> cl
      Conference ports:
      Port #00[16KHz/20ms/1]         Master/sound  transmitting to: #4
      Port #01[16KHz/20ms/1]           OUTPUT.WAV  transmitting to:
      Port #02[16KHz/20ms/1]             ringback  transmitting to:
      Port #03[16KHz/20ms/1]                 ring  transmitting to:
      Port #04[16KHz/20ms/1]   sip:127.0.0.1:5080  transmitting to: #0

#. Now connect whatever port(s) to record to
   the OUTPUT.WAV port. For example, this command would record the audio
   from remote call to the WAV:

   ::

      >>> cc 4 1
      16:39:18.033            pjsua_aud.c !Conf connect: 4 --> 1
      16:39:18.033          conf_thread.c  ..Connect ports 4->1 queued
      Success
      16:39:18.047          conf_thread.c !.Port 4 (sip:127.0.0.1:5080) transmitting to port 1 (OUTPUT.WAV)

   The connection is queued and made by the conference bridge a moment later (with
   ``--app-log-level 4``, the log shows both steps).

#. You can also, for example, record the audio from the microphone to
   the WAV file at the same time:

   ::

      >>> cc 0 1
      16:39:19.036            pjsua_aud.c !Conf connect: 0 --> 1
      16:39:19.036          conf_thread.c  ..Connect ports 0->1 queued
      Success
      16:39:19.046          conf_thread.c !.Port 0 (Master/sound) transmitting to port 1 (OUTPUT.WAV)

   In this case, the audio from both the call and the microphone will be
   first mixed in the conference bridge before it is recorded to the WAV
   file. 
   
#. Now both the audio from the remote call and the audio from the
   microphone will be recorded to the WAV file, as can be seen with
   ``cl`` command:

   ::

      >>> cl
      Conference ports:
      Port #00[16KHz/20ms/1]         Master/sound  transmitting to: #4 #1
      Port #01[16KHz/20ms/1]           OUTPUT.WAV  transmitting to:
      Port #02[16KHz/20ms/1]             ringback  transmitting to:
      Port #03[16KHz/20ms/1]                 ring  transmitting to:
      Port #04[16KHz/20ms/1]   sip:127.0.0.1:5080  transmitting to: #0 #1

   As can be seen from above output, both the sound device (port 0) and the
   call (port 4) are both transmitting to the WAV file, thus output from
   both will be mixed and recorded to the WAV file.

#. Note that when debugging audio problem, it's probably best **not** to mix the audio
   from the problematic source with other sources so that we can be clear
   about the source of the problem.
