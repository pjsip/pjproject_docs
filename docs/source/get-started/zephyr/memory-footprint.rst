.. Converted from pjproject README_Zephyr.md, section "Footprint" with its
   "Optimisation level" part, except the "pjsua-lib" part. The README is the master
   copy: change it first, then port the change here. Mapping: sync/upstream-docs.toml.

PJSIP Memory Footprint on Zephyr
================================

.. include:: availability.txt

This page gives the flash and RAM that PJSIP takes on Zephyr, measured with the
embedded_ua sample on a Cortex-M33 (the AN521 under QEMU and the NUCLEO-H563ZI), and
how the optimisation level changes them. It is part of the
:doc:`PJSIP on Zephyr RTOS <index>` guide. pjsua-lib's footprint is in
:ref:`zephyr_pjsua_lib_footprint`, and the CPU cost in :doc:`cpu-usage`.

.. contents:: Table of Contents
    :depth: 2

The sizes of the whole embedded_ua image on the AN521, Zephyr and its network stack
included, for the four ways the sample builds, G.711 with SDES-SRTP, at ``-Os``,
Zephyr's default optimisation level (:ref:`zephyr_optimisation_level` below).

**A call in these figures carries its media end to end.** What arrives is decrypted
from SRTP, put through the jitter buffer and decoded to PCM, and PCM is encoded,
packetised and encrypted as SRTP on the way out. Only the sound device is absent: the
sample loops the decoded PCM back to the encoder.

How to read them:

- The figures are the FLASH and RAM lines that ``west build`` prints at the end of the
  link, rounded to KB.
- RAM is the static allocation: data and BSS, including the heap arena, the kernel heap
  and the thread stacks. pjproject's pools come out of the arena, so they are inside
  this number, not on top of it.
- The four-call column is the sample as it ships: the heap arena at the measured peak of
  four calls arriving at once plus 5% for the heap's own bookkeeping, and a receive pool
  that holds four INVITEs at once.
- The one-call column is the same build sized for a single call, the arena at the
  one-call peak plus 5% and the receive pool at 40 packets and 80 buffers; each was
  verified with a call on the emulator.

.. list-table::
   :header-rows: 1

   * - Build
     - Flash
     - RAM, one call
     - RAM, four calls
   * - SIP over UDP, single thread
     - 347 KB
     - 177 KB
     - 379 KB
   * - SIP over UDP, threads
     - 356 KB
     - 207 KB
     - 411 KB
   * - SIP over TLS, single thread
     - 456 KB
     - 299 KB
     - 498 KB
   * - SIP over TLS, threads
     - 465 KB
     - 329 KB
     - 531 KB

Most of the RAM is what the configuration sets aside rather than pjproject's own data:
the heap arena for pjlib's pools, the kernel heap the media thread's stack comes from in
the threaded build, and about 80 KB of network buffers, most of it the receive pool for
four INVITEs at once (the LAN9118 note under :ref:`zephyr_known_limitations`). The image
is the same size however many calls are active, since calls draw on the arena at run
time.


Heap use at run time
--------------------

What the arena holds, measured on the AN521 in the single-threaded UDP build with the
sample's ``mem`` command (:ref:`zephyr_sip_message_commands`) and
``CONFIG_SYS_HEAP_RUNTIME_STATS=y``:

.. list-table::
   :header-rows: 1

   * - State
     - Heap in use
   * - Registered, idle
     - 39 KB
   * - Each established call
     - about 48 KB
   * - Four concurrent calls
     - 219 KB, peak 224 KB while they were set up

On the NUCLEO-H563ZI the heap behaves as on the emulator: the same pools from the same
arena, and the four-call peak is the same number of bytes in the UDP builds and within
400 bytes in the TLS builds. The images are larger by Zephyr's drivers for the board and
the DHCP client. The board's four images as they ship, each with the heap's peak while
**four** INVITEs arrived at once and the **four** calls ran, the AN521's peak in the
same test, and the arena it has to fit in:

.. list-table::
   :header-rows: 1

   * - Build
     - Flash
     - RAM
     - Heap peak, four calls
     - Same on AN521
     - Arena
   * - SIP over UDP, single thread
     - 364 KB
     - 390 KB
     - 224 KB
     - 224 KB
     - 244 KB
   * - SIP over UDP, threads
     - 373 KB
     - 422 KB
     - 236 KB
     - 236 KB
     - 257 KB
   * - SIP over TLS, single thread
     - 470 KB
     - 509 KB
     - 284 KB
     - 284 KB
     - 299 KB
   * - SIP over TLS, threads
     - 479 KB
     - 542 KB
     - 297 KB
     - 297 KB
     - 312 KB

So the arena has 15 to 21 KB to spare at the four-call peak; an application with less
margin than the sample should measure on its own board, with ``mem``, before trimming
it. In the threaded builds the kernel heap holds the media thread's stack and 1 KB is
left, as intended: nothing else is allocated from it after start-up.

.. note::

   **G.722 needs a larger arena.** These arenas are sized for G.711. With G.722
   (:doc:`configuration`) each call's jitter buffer and frames are for 16 kHz, and the
   same four-call burst on the board peaked at 240 KB, and at 243 KB when a call had
   ended a few seconds before (its pools linger until the transaction timers run out),
   past the UDP arena: with it the sample aborted on "No memory" at the fourth call. For
   G.722 set ``CONFIG_COMMON_LIBC_MALLOC_ARENA_SIZE`` to 256 KB over UDP without threads,
   verified, and add the same 16 KB to the other three.

Each reading includes a few KB for the SIP transactions still timing out, among them the
MESSAGE that asked for it, so the steady idle figure is about 20 KB: the SIP endpoint,
the transport, the media endpoint and the registration. What a call is made of, nearly
all of it pool memory:

- the media stream with its jitter buffer, 8 KB
- the dialog and INVITE session, 12 KB
- the 200 OK kept for retransmission, 7 KB
- the UDP media transport, 6 KB, and SRTP, 4 KB, plus libsrtp's own allocations, 3.5 KB
- the call's own pool, codec, locks and INVITE transaction, 5 KB

These figures are with the preset's sizing (:doc:`configuration`): with pjproject's
stock pool sizes, packet buffers and SDP limits a call took 82 KB and four calls peaked
at 436 KB.

.. _zephyr_optimisation_level:

Optimisation level
------------------

The footprint figures above are at ``-Os``, Zephyr's default
(``CONFIG_SIZE_OPTIMIZATIONS``); the CPU benchmarks in :doc:`cpu-usage` are at ``-O2``
(``CONFIG_SPEED_OPTIMIZATIONS=y``), which is what an application that runs G.722 or
resamples should use. What changes between the two, measured on the board:

.. list-table::
   :header-rows: 1

   * -
     - ``-Os``
     - ``-O2``
   * - Flash, pjsip-test benchmark image
     - 327 KB
     - 373 KB, 14% more
   * - Flash, pjmedia-test benchmark image
     -
     - 57 KB more
   * - RAM
     - 610,032 B
     - 610,056 B
   * - G.722 encode and decode
     - 16.9% of the core
     - 11.9%, a third less

- RAM is the static allocation, which the optimiser does not touch; the 24 bytes are
  alignment.
- Stack depth changes with inlining, so a stack sized tightly at one level deserves a
  look with the thread analyzer at the other.
- Heap use is the same bytes either way.
