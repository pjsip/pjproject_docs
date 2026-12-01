.. Converted from pjproject README_Zephyr.md, section "6. Run on real hardware". The
   README is the master copy: change it first, then port the change here. Mapping:
   sync/upstream-docs.toml.

Running PJSIP on Zephyr Hardware: NUCLEO-H563ZI
===============================================

.. include:: availability.txt

This page runs the embedded_ua sample on a real board, the NUCLEO-H563ZI, says what to
adjust for another board, and gives the results measured on the NUCLEO-H563ZI. It is
part of the :doc:`PJSIP on Zephyr RTOS <index>` guide.

.. contents:: Table of Contents
    :depth: 2

The steps below are for the NUCLEO-H563ZI, the board the port was developed on; another
board takes its own name in the build command and the adjustments listed after the
steps.

#. Connect the board: Ethernet to a network with a DHCP server from which the SIP
   server is reachable, and the ST-LINK USB port (CN1) to the host. The ST-LINK is the
   programmer and the serial console in one.

#. Build as for QEMU in :doc:`qemu-cortex-m33`, with the board's name and a build
   directory of its own. SIP over UDP, single threaded:

   .. code-block:: shell

      cd ~/zephyrproject/mypjproject
      west build -p always -b nucleo_h563zi/stm32h563xx -d build-h563 $PJ_DIR/zephyr/samples/embedded_ua -- -DCONFIG_EMBUA_SIP_SERVER_IP=\"$SIP_SERVER\"

   The overlays of :doc:`native-sim` apply the same way. SIP over TLS with the media on
   its own thread:

   .. code-block:: shell

      west build -p always -b nucleo_h563zi/stm32h563xx -d build-h563 $PJ_DIR/zephyr/samples/embedded_ua -- -DCONFIG_EMBUA_SIP_SERVER_IP=\"$SIP_SERVER\" -DEXTRA_CONF_FILE="overlay-threads.conf;overlay-tls.conf"

#. Flash, giving the same build directory. The board's default runner is
   STM32CubeProgrammer; without it, use pyocd, which Zephyr's Python requirements
   install, after ``pyocd pack install stm32h5`` once for the STM32H5 family:

   .. code-block:: shell

      west flash -d build-h563 -r pyocd

   The board resets and runs the image when flashing ends.

#. Watch the console on the ST-LINK's serial port, ``/dev/ttyACM0`` on Linux, at 115200
   baud, with any terminal program (``screen /dev/ttyACM0 115200``,
   ``tio /dev/ttyACM0``). Open it before flashing to see the boot. The log shows the
   DHCP lease with the board's address, the REGISTER, the 401 challenge and the 200 OK.

#. Call it as in :doc:`native-sim`, through the server, since the board's address comes
   from DHCP: in pjsua, ``m sip:bob@$SIP_SERVER``. The sample answers after one ring and
   loops the audio back.

The sample is written for real hardware and the emulated boards are the exception:

- ``prj.conf`` asks for an address from DHCP and waits for the lease; the emulated
  boards' static TAP address is in the sample's ``boards/`` files, which Zephyr merges
  after ``prj.conf``.
- Random numbers come from the board's hardware generator through
  ``CONFIG_ENTROPY_GENERATOR``: ``pj_rand()``, which SIP Call-IDs and tags come from,
  and ``pj_csrand_bytes()``, which SRTP keys come from, both draw from it. The emulated
  boards get a software one from the ``pjproject-target`` snippet
  (:doc:`port-internals`).
- Zephyr's board files give the NUCLEO-H563ZI only 256 KB of its 640 KB; the snippet
  carries the devicetree overlay that gives it the rest, so nothing has to be added for
  it.


Adjusting for another board
---------------------------

Things to adjust for another board, in a ``boards/<your board>.conf`` file in the sample
directory or in your own copy of ``prj.conf``:

- Addressing. For a fixed address instead of DHCP, set ``CONFIG_NET_DHCPV4=n`` and the
  ``CONFIG_NET_CONFIG_MY_IPV4_*`` lines, as the sample's ``boards/`` files do for the
  emulated boards.
- Memory. ``CONFIG_COMMON_LIBC_MALLOC_ARENA_SIZE`` is the heap pjlib allocates its pools
  from. The sample's Kconfig sets it per feature set to the measured peak of four
  concurrent calls plus 5% (:doc:`memory-footprint`); an application that needs fewer
  calls, or wants more headroom, sets its own, at about 46 KB a call.
  ``CONFIG_MAIN_STACK_SIZE`` of 16 KB covers pjsip's message parsing on the main
  thread; the deepest use seen was 12.4 KB.
- The network interface. The board needs an Ethernet or other IP-capable interface with
  a Zephyr driver, and ``CONFIG_NET_L2_ETHERNET=y`` (or the matching L2) for it.
- The receive pool. ``prj.conf`` sizes it for QEMU, whose Ethernet model stops
  delivering once a buffer runs out (:ref:`zephyr_known_limitations`); a real controller
  drops the frame and carries on. On the NUCLEO-H563ZI the four-INVITE burst below
  passed with ``CONFIG_NET_PKT_RX_COUNT=40`` and ``CONFIG_NET_BUF_RX_COUNT=80`` too,
  51 KB less RAM than the shipped pool.

A board with less than 640 KB of RAM needs a smaller arena and fewer network buffers; a
1 MB part such as the STM32H753 has room to spare.


Results on the NUCLEO-H563ZI
----------------------------

Measured on a NUCLEO-H563ZI on a wired link to the host that runs Kamailio and pjsua,
with each of the four builds of the sample. In every build the board took its address
from DHCP, registered within a few seconds of the lease, and answered four INVITEs sent
within 100 ms of each other at once: four G.711 calls with SDES-SRTP both ways, zero
packets lost or discarded in either direction, round trips of 0.5 to 2 ms, no jitter
buffer messages, and clean hangups. The image sizes and the heap peaks are in
:doc:`memory-footprint`; the other things worth knowing before trusting a board:

- Clock. The board runs tickless and its clock keeps time: over three two-minute calls
  the interval between call setup and hangup by the board's clock was within 1 to 6 ms
  of the host's, under 50 ppm, which is the crystals' tolerance, with jitter under
  0.5 ms. None of the "Frame lost, recovered!" messages of the QEMU guest.
- CPU. Four G.711 calls with SRTP take about 12% of the core at ``-O2`` and 15% at
  ``-Os``; four G.722 calls about 57% at ``-O2`` and 80% at ``-Os``, by the thread
  analyzer's cycle counts per 10 s interval during the calls
  (``CONFIG_THREAD_ANALYZER=y`` with ``CONFIG_THREAD_ANALYZER_AUTO=y``; the percentages
  it prints itself are cumulative since boot). Where it goes, component by component,
  is in :doc:`cpu-usage`.
- Stacks, from the same analyzer in the threaded builds: the media thread peaked at
  7.6 KB of the 16 KB ``CONFIG_DYNAMIC_THREAD_STACK_SIZE`` in the threads overlay and the
  main thread at 4.7 KB of its 16 KB; Zephyr's network RX and TX threads and the system
  work queue, which the sample leaves at Zephyr's defaults, stayed under 80% of theirs.
  In the single-threaded builds the main thread parses SIP and runs the media too; the
  12.4 KB above is its deepest use seen.
- Memory. The heap peaks of the four-call bursts are those of the emulator to within a
  few hundred bytes (:doc:`memory-footprint`); nothing on the board allocates
  differently.
- pjsua-lib. simple_pjsua on the board (:doc:`simple-pjsua`) took its address from
  DHCP, registered 12 s after reset and answered a G.711 call from pjsua: no packet lost
  or discarded either way, round trips under 1 ms, a clean hangup, and heap readings
  identical to the AN521's to the byte at every stage (:doc:`simple-pjsua`).
- Reset and re-registration. A board reset while registered leaves the old binding in
  the registrar until it expires, which with Kamailio means an INVITE forks to the old
  Contact too; it does no harm over UDP, but see :ref:`zephyr_troubleshooting` for what
  it does when the old and the new image use different transports. Send ``quit`` before
  reflashing when the registrar matters.
