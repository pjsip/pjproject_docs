Checking Audio by Playing a WAV File in PJSIP
=============================================

Play WAV file with pjsua
----------------------------------------

An easy way to check if speaker is functioning properly is by using
**pjsua** to play a WAV file to the speaker, with these easy steps:

#. Find any WAV file with the following specification:

   -  any clock rate that gives a whole number of samples in the bridge's 20 ms frame
      (since 2.16, :pr:`4482`, a file at e.g. 11.025 kHz is rejected)
   -  **mono** (not stereo)
   -  16bit, PCM sample
#. Run pjsua with the file:

   .. code-block:: shell

       $ ./pjsua --play-file THEFILE.WAV

#. Check that the file is registered to the bridge:

   ::

     >>> cl
     Conference ports:
     Port #00[16KHz/20ms/1]         Master/sound  transmitting to:
     Port #01[16KHz/20ms/1]          THEFILE.WAV  transmitting to:
     Port #02[16KHz/20ms/1]             ringback  transmitting to:
     Port #03[16KHz/20ms/1]                 ring  transmitting to:

   (Port 0 is the sound device, here pjsua's ``--null-audio`` one; ports 2 and 3 are
   pjsua's ringback and ring tones.)

#. Play the file to the speaker:

   ::

     >>> cc 1 0
     Success
     
#. Done. You should hear the file played to the speaker.

If you couldn’t hear the file played properly to the speaker, then
follow the next step.

If first check fails, try playing the WAV file with playfile sample
-------------------------------------------------------------------

If the file is **not** playing properly with pjsua, then try playing the
file with :source:`pjsip-apps/src/samples/playfile.c` sample. The *playfile* sample binary should
be put in ``pjsip-apps/bin/samples/<target>`` directory after the samples project
is successfully built.

To play a WAV file with *playfile* sample:

.. code-block:: shell

    $ ./playfile THEFILE.WAV

The difference between pjsua and playfile program is the lack of
conference bridge in playfile.

If no audio is heard with both pjsua and playfile
-----------------------------------------------------

Chances are other apps are unable to play to that sound device either. Please follow
general sound device troubleshooting for your operating system. Some of the
problems may include:

- the speaker is not working properly
- the level is set too low
- the WAV file contains blank recording

