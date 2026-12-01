.. Converted from pjproject README_Zephyr.md: the "pjsua-lib: simple_pjsua" part of
   section "3. Build and run the sample on native_sim", and the "pjsua-lib" part of
   "Footprint". The README is the master copy: change it first, then port the change
   here. Mapping: sync/upstream-docs.toml.

Using pjsua-lib on Zephyr: simple_pjsua
=======================================

.. include:: availability.txt

This page builds pjsua-lib's sample, simple_pjsua, for Zephyr, and gives its
footprint. It is part of the :doc:`PJSIP on Zephyr RTOS <index>` guide, and assumes
the setup of :doc:`setup` and the TAP interface of :doc:`native-sim`.

.. contents:: Table of Contents
    :depth: 2


Building and running simple_pjsua
---------------------------------

:source:`simple_pjsua.c <pjsip-apps/src/samples/simple_pjsua.c>`, pjsua-lib's minimal
user agent, builds as the Zephyr sample in
:sourcedir:`zephyr/samples/simple_pjsua <zephyr/samples/simple_pjsua/>`:

- Its settings follow embedded_ua's pattern: ``CONFIG_SIMPLE_PJSUA_*`` options in the
  sample's "simple_pjsua" menu (domain, user name, password, port, calls at once, log
  level, the null sound device, and a URL to call at start since there is no command
  line), read by the sample on every platform.
- It builds with threads: pjsua-lib runs its SIP endpoint from a worker thread and its
  media from the sound device's clock.
- It runs on pjsua's null sound device, as the port has no sound device driver. The
  device clocks the conference bridge so that a call's audio flows: in, decoded into
  the bridge, and out as silence.
- RTP stays on pjsua's worker thread rather than a media thread of its own, so three
  threads come out of the kernel heap: the worker, pjmedia's event thread and, while a
  call is up, the clock; the main thread only sleeps and logs the heap, on its own
  static stack. The worker takes an INVITE from the socket to the answered call in one
  nest of calls and uses 17.4 KB of stack at its deepest, which sizes the stacks; the
  ``boards/`` files turn on ``CONFIG_HW_STACK_PROTECTION``, so an overflow faults
  instead of corrupting memory.

.. code-block:: shell

   cd ~/zephyrproject/mypjproject
   west build -p always -b native_sim/native/64 -d build-pjsua $PJ_DIR/zephyr/samples/simple_pjsua -- -DCONFIG_SIMPLE_PJSUA_SIP_DOMAIN=\"$SIP_SERVER\"
   build-pjsua/zephyr/zephyr.exe

It registers as ``bob``/``secret`` to the server, and pjsua on the host
(:ref:`zephyr_make_a_call`, without the SRTP options) can call ``sip:bob@$SIP_SERVER``
or the sample directly at ``sip:bob@192.0.2.1:5060``. Verified on native_sim, on the
AN521 under QEMU and on the NUCLEO-H563ZI against Kamailio: registration, a G.711 call
from pjsua with no packet loss either way, and the hangup. For the board build as
embedded_ua does (:doc:`nucleo-h563zi`), with ``-b nucleo_h563zi/stm32h563xx`` and the
same ``-DCONFIG_SIMPLE_PJSUA_SIP_DOMAIN``.

.. _zephyr_pjsua_lib_needs:

What pjsua-lib needed
~~~~~~~~~~~~~~~~~~~~~

What pjsua-lib needed, beyond what an application on pjsip needs:

- ``PJSIP_MAX_MODULE`` 32, set by the sample's CMakeLists for its build: pjsua-lib
  registers 20 modules where the preset allows 16, enough for an application on pjsip,
  the recommended way on a small target.
- In the preset, ``PJMEDIA_CONF_THREADS`` 1, as the parallel conference bridge would
  start three more threads on a single core, and ``PJSUA_DEFAULT_CLOCK_RATE`` 8000, as
  the bridge runs at G.711's rate since the preset builds no resampler (16000 for
  G.722).
- The preset's limits on pjsua-lib's static state, one object with an array per limit:
  at the desktop defaults (8 accounts, 256 buddies, 32 players and recorders) it is
  195 KB on a Cortex-M; with the preset's 1 account, 2 buddies, 2 players and 2
  recorders it is 9 KB. The echo canceller is off, as the preset builds none and the
  null sound device has nothing to cancel.
- Heaps sized from measurements with one G.711 call, as embedded_ua's: a 176 KB arena
  and a 64 KB kernel heap for the three stacks. What they hold at each stage of a call,
  and the image sizes, are in :ref:`zephyr_pjsua_lib_footprint`. Built with
  ``CONFIG_SYS_HEAP_RUNTIME_STATS=y``, the sample logs both heaps' use and peak every
  ten seconds.


.. _zephyr_pjsua_lib_footprint:

Footprint of pjsua-lib
----------------------

pjsua-lib is supported, with
:source:`simple_pjsua <pjsip-apps/src/samples/simple_pjsua.c>` as its sample (above): a
user agent on pjsua-lib's null sound device, with threads, sized and tested for one
call at a time, call after call through a proxy. The build can take the same features
as embedded_ua's, TLS, SRTP and G.722 among them, through the same Kconfig and
``config_site.h`` settings (:doc:`configuration`); the figures here are the baseline
with G.711 over UDP and no SRTP. Its images as they ship, and embedded_ua's over UDP
with threads on the same targets, the nearest build above:

.. list-table::
   :header-rows: 1

   * - Image
     - Flash
     - RAM
   * - simple_pjsua, AN521
     - 621 KB
     - 389 KB
   * - simple_pjsua, NUCLEO-H563ZI
     - 638 KB
     - 400 KB
   * - embedded_ua over UDP with threads, AN521
     - 356 KB
     - 411 KB
   * - embedded_ua over UDP with threads, NUCLEO-H563ZI
     - 373 KB
     - 422 KB

The extra flash is pjsua-lib itself: presence, REFER, instant messaging, the conference
bridge, the players and recorders and the rest of its API. About 65 KB of it is pjnath,
the ICE, STUN and TURN library, which pjsua-lib links in and embedded_ua does not use
at all. The image has less RAM only because it is sized for one call where
embedded_ua's is sized for four: a 176 KB heap arena, which covers the 157 KB peak of a
second call set up through a proxy while the first still holds 23 KB, a 64 KB kernel
heap for three 20 KB thread stacks, and 9 KB of static pjsua-lib state with the
preset's limits (:ref:`zephyr_pjsua_lib_needs`). Where the RAM goes at run time, from
the heap statistics the sample logs every ten seconds when built with
``CONFIG_SYS_HEAP_RUNTIME_STATS=y``, the same bytes on the AN521 and on the board:

.. list-table::
   :header-rows: 1

   * - State
     - Heap arena in use
     - Arena peak so far
     - Kernel heap in use
   * - Registered, idle
     - 54 KB
     - 66 KB, during start-up and registration
     - 41 KB
   * - One call up
     - 119 KB
     - 135 KB, while the call was set up
     - 61 KB
   * - After the hangup
     - 68 KB, 10 s later
     - 138 KB, at the call's teardown
     - 41 KB

So a call takes 65 KB of the arena, against embedded_ua's 46 KB: pjsua-lib's call and
media state, the conference bridge port and the null sound device's master port come
on top of the dialog, INVITE session, stream and transport that both have. The kernel
heap holds the stacks of pjsua's worker thread and pjmedia's event thread while idle,
and the null sound device's clock thread while a call is up. A second concurrent call
needs the arena grown by that 65 KB plus the 5% margin, and has not been tested.

The footprint of the embedded_ua sample is in :doc:`memory-footprint`.
