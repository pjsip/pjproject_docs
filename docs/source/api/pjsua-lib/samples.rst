PJSUA-LIB Samples
-----------------

The applications built on PJSUA-LIB, in :sourcedir:`pjsip-apps/src`. For the samples on
the lower layers, see :doc:`/api/pjsip/samples` and :doc:`/api/pjmedia/samples`.

.. list-table::
   :header-rows: 1

   * - Sample
     - Library(s)
     - Description
   * - :source:`simple_pjsua.c <pjsip-apps/src/samples/simple_pjsua.c>`
     - PJSUA-LIB
     - A small but complete SIP user agent, in about 300 lines: it registers, makes a
       call to the URL given on the command line, answers incoming calls, and connects
       the audio to the sound device. Edit the account settings in the source to
       register. The best place to start, to see the pattern of a PJSUA-LIB
       application; it also runs on Zephyr RTOS (see :doc:`/get-started/zephyr/index`).
   * - :doc:`pjsua </samples/pjsua>` (:sourcedir:`pjsip-apps/src/pjsua`)
     - PJSUA-LIB
     - The reference application of PJSIP: a console user agent that uses nearly every
       feature of PJSUA-LIB, with a command line interface. Used for testing and for
       real calls.
   * - :sourcedir:`pjsystest <pjsip-apps/src/pjsystest>`
     - PJSUA-LIB
     - Tests the system for audio problems and measures its performance: playback and
       recording, sound device latency, bursts and clock drift, and the echo
       canceller, and shows the audio system's information. See
       :doc:`/troubleshooting/audio/checks/pjsystest`. :sourcedir:`ipjsystest
       <pjsip-apps/src/ipjsystest>` is its iOS app.
   * - :sourcedir:`vidgui <pjsip-apps/src/vidgui>`
     - PJSUA-LIB
     - A user agent with a graphical interface and video, written with the Qt toolkit.
   * - :sourcedir:`3rdparty_media_sample <pjsip-apps/src/3rdparty_media_sample>`
     - PJSUA-LIB
     - Builds the pjsua application with PJSUA-LIB's media replaced by another media
       stack (:c:macro:`PJSUA_MEDIA_HAS_PJMEDIA` set to 0): skeletons of the audio,
       video and text media functions to fill in. See
       :doc:`/guides/media/third-party-media-stack`.
   * - :sourcedir:`rust <pjsip-apps/src/rust>`
     - PJSUA-LIB
     - Rust bindings for PJSUA-LIB, generated with bindgen, and a demo application that
       adds an account and answers incoming calls (since 2.14, :pr:`3275`).
