Testing and Optimizing the Sound Device with pjsystest
======================================================

.. image:: pjsystest.png

.. contents:: Table of Contents
   :depth: 3

The **pjsystest** (:sourcedir:`pjsip-apps/src/pjsystest`) is an application 
introduced in PJSIP version 1.4 by ticket :issue:`920`. It perform series of tests 
to detect problems and measure the performance of the system, especially the audio 
subsystem, such as:

- playback test, 
- recording test, 
- audio device bursts, latency, and drifts, 
- AEC performance, as well as 
- displaying basic audio system information.

**pjsystest** can be used to fine tune the application settings to get
the most optimal setup for the target device.

Objectives
----------

The objectives are: 

- to eliminate audio device impairments as explained in :any:`/troubleshooting/audio/checks/sound-device-quality`
- to minimize audio latency

Using pjsystest
---------------

Configuring Test Parameters
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Test parameters (such as device IDs, clock rate, number of channels, and
default file paths) are hardcoded in :source:`pjsip-apps/src/pjsystest/systest.h`. 
These parameters may need to be modified for if necessary.


Invoking On Windows
~~~~~~~~~~~~~~~~~~~

Every Windows build builds ``pjsystest`` with the rest of PJSIP. Run it from a console
or from Visual Studio; see `Getting the result`_ for the files it reads and writes in
its current directory. It is built:

- the Visual Studio solution: the ``pjsystest`` project, as
  ``pjsip-apps\bin\pjsystest-x86_64-x64-vc14-Release.exe`` (the name follows the
  platform and the configuration);
- CMake: ``pjsip-apps\bin`` in the build directory, as ``pjsystest-Release.exe`` with
  Visual Studio (one per configuration) and ``pjsystest.exe`` with MinGW-w64;
- the GNU build with MinGW-w64: ``pjsip-apps/bin/pjsystest-x86_64-w64-mingw32.exe``.


Invoking On Linux/macOS
~~~~~~~~~~~~~~~~~~~~~~~

Just build the distribution and run pjsystest from ``pjsip-apps/bin``
directory, where it is named ``pjsystest-<target>``, e.g.
``pjsystest-x86_64-pc-linux-gnu``. With CMake it is
``<build-dir>/pjsip-apps/bin/pjsystest``.


iOS/iPhone Support
~~~~~~~~~~~~~~~~~~~~~~~~~

``pjsystest`` for iPhone is available in :sourcedir:`pjsip-apps/src/ipjsystest` directory.


(Legacy) Invoking On Windows Mobile
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Visual Studio 2005 project that built pjsystest for Windows Mobile was removed in
2.18 (:pr:`5440`). With it:

- build the distribution and pjsystest 
- run pjsystest from the IDE 
- the EXE and the required WAV files will be deployed to the device automatically


Invoking on Embedded Targets
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

-  build the distribution
-  copy ``pjsystest`` executable from ``pjsip-apps/bin`` and deploy to
   target
-  also deploy these two files from :sourcedir:`tests/pjsua/wavs` directory to
   the same directory in the target device as the pjsystest executable:

   -  ``input.8.wav``
   -  ``tock8.wav``

-  run ``pjsystest`` on the target device

Running the application
~~~~~~~~~~~~~~~~~~~~~~~

Once the application is running, just choose **Run test wizard** to run all
the tests, and follow the wizard instruction.

The console application may be a bit awkward to use with all the dialog
box emulation, but it works.

Getting the result
~~~~~~~~~~~~~~~~~~

Results are recorded to ``PJSYSTEST_RESULT.TXT`` file when the program exits through
its **Exit** menu item; it writes no results when it is ended otherwise. Its log goes to
``PJSYSTEST.TXT``. On Windows Mobile, these files are in the root device, on iOS in the
application's Documents directory, while on other targets they are in the directory
where the application is run from. The WAV files are also looked up there, then in
``../../tests/pjsua/wavs``, which from ``pjsip-apps/bin`` is the source tree's
:sourcedir:`tests/pjsua/wavs`. A CMake build directory has no copy of them: run
``pjsystest`` from a directory with ``input.8.wav`` and ``tock8.wav``.

Additional info and instructions are given the application is run.

.. warning::

   **Limitations**: by design, ``pjsystest`` would not be able to test audio latency if audio
   switchboard is used instead of the default conference bridge


Tasks
-----

Several things that could be experimented with using pjsystest:

Testing different audiodev API backends
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Some targets platforms offer more than one audiodev API backends. 
There is no need to recompile the whole library to
experiment with different audiodev API backends, just change REC_DEV_ID
and PLAY_DEV_ID in :source:`pjsip-apps/src/pjsystest/systest.h` (as long as
the backend is enabled during compilation).

Testing different audio buffer size
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Change ``OVERRIDE_AUDDEV_REC_LAT`` and ``OVERRIDE_AUDDEV_PLAY_LAT`` in
:source:`systest.h <pjsip-apps/src/pjsystest/systest.h>` to experiment with different 
audio buffer size (values are
in milliseconds). The objective is to get the minimum latency without
getting audio impairments.

Testing different audio device clock rate
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Choosing higher clock rate in audio device can minimize latency. Change
``DEV_CLOCK_RATE`` in :source:`systest.h <pjsip-apps/src/pjsystest/systest.h>` 
to experiment with different clock
rates.
