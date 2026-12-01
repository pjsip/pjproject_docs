.. Converted from pjproject README_Zephyr.md: the introduction, "What the port
   provides" and "Current status". The README is the master copy: change it
   first, then port the change here. Mapping: sync/upstream-docs.toml.

.. _zephyr_toc:

PJSIP on Zephyr RTOS
====================

.. include:: availability.txt

This guide takes you from a clean machine to a SIP call running on
`Zephyr RTOS <https://www.zephyrproject.org/>`__: first on
`native_sim <https://docs.zephyrproject.org/latest/boards/native/native_sim/doc/index.html>`__,
which runs Zephyr as an ordinary Linux process, then on a
`Cortex-M33 <https://developer.arm.com/Processors/Cortex-M33>`__ emulated by QEMU,
then on the `NUCLEO-H563ZI <https://www.st.com/en/evaluation-tools/nucleo-h563zi.html>`__
board, and from there to your own application and board. These pages are converted
from :source:`README_Zephyr.md` in pjproject, the reference for the Zephyr port.

.. toctree::
   :maxdepth: 1

   Setup <setup>
   Run on native_sim <native-sim>
   pjsua-lib (simple_pjsua) <simple-pjsua>
   Run under QEMU <qemu-cortex-m33>
   Run on hardware <nucleo-h563zi>
   Your own application <own-application>
   Configuration <configuration>
   Memory footprint <memory-footprint>
   CPU usage <cpu-usage>
   Test suites <test-suites>
   Port internals <port-internals>
   Known issues <known-issues>


What the port provides
----------------------

- pjproject is a `Zephyr module <https://docs.zephyrproject.org/latest/develop/modules.html>`__.
  Add this source tree to a Zephyr application and PJLIB, PJLIB-UTIL, PJNATH, PJMEDIA,
  PJSIP and pjsua-lib are built with the application, configured through Kconfig like
  any other part of Zephyr.
- The port runs on Zephyr's POSIX layer: BSD sockets, ``select()``, ``clock_gettime()``
  and, optionally, pthreads.
- :source:`embedded_ua.c <pjsip-apps/src/samples/embedded_ua.c>` as a Zephyr sample,
  based on pjsip and pjmedia without pjsua-lib. It supports four concurrent calls,
  registration, TLS via `Mbed TLS <https://www.trustedfirmware.org/projects/mbed-tls/>`__,
  audio loopback, and SDES-SRTP.
- :source:`simple_pjsua.c <pjsip-apps/src/samples/simple_pjsua.c>`, the pjsua-lib
  sample. It registers, answers calls on the null sound device and makes one when told
  to, sized for one call at a time.
- Tested targets:

  - ``native_sim/native/64``, Zephyr as a Linux process
  - ``mps2/an521/cpu0``, a Cortex-M33 under QEMU, limited to 640 KB of RAM to stand in
    for the STM32H563
  - ``nucleo_h563zi/stm32h563xx``, the NUCLEO-H563ZI board (STM32H563ZI, Cortex-M33 at
    250 MHz, 640 KB of RAM, 2 MB of flash)

- The five test suites, pjlib-test, pjlib-util-test, pjnath-test, pjmedia-test and
  pjsip-test, build as Zephyr test applications with twister entries. All five pass on
  the three targets, single threaded and with threads, with one exception: the threaded
  pjsip-test does not fit 640 KB (:doc:`test-suites`).
- A CI workflow builds every suite and sample for native_sim and the AN521 and runs
  pjlib-test on every pull request (:doc:`test-suites`).

Current status
~~~~~~~~~~~~~~

- Registration and four concurrent calls
- SIP transport: UDP or TLS
- Audio codec: G.711 or G.722
- SDES-SRTP
- Single threaded or one worker thread for media

The standard pjsip and pjmedia feature set are working: RFC 3261, registration
refresh, digest authentication (RFC 2617), rport (RFC 3581), SDP offer/answer
(RFC 3264) with the RTCP (RFC 3605), re-INVITE and UPDATE (RFC 3311), PRACK
(RFC 3262), call hold and resume, mid-call codec change, SIP MESSAGE (RFC 3428), RTCP
reports and quality statistics, DTMF (RFC 4733), adaptive jitter buffer (200 ms by
default, ``CONFIG_EMBUA_JB_SIZE``), packet loss concealment, VAD with silence
suppression, symmetric RTP and ptime negotiation.

The rest of the libraries compiles too, among them SUBSCRIBE/NOTIFY and PUBLISH,
session timers, REFER, the conference bridge and the WAV ports, but *has not been
exercised on Zephyr* beyond what the test suites of :doc:`test-suites` cover (they
run STUN, TURN, ICE and the conference bridge over loopback on native_sim), and there
is no Zephyr sound device backend.

The preset builds G.711 only; G.722 and the resampler are a ``config_site.h`` setting
away.
