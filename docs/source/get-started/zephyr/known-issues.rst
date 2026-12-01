.. Converted from pjproject README_Zephyr.md, sections "10. Known limitations" and
   "11. Troubleshooting". The README is the master copy: change it first, then port the
   change here. Mapping: sync/upstream-docs.toml.

Zephyr Port Known Issues and Troubleshooting
============================================

.. include:: availability.txt

This page lists the known limitations of PJSIP on Zephyr, most of them in QEMU's board
models rather than in the port, and the fixes for problems seen while building and
running it. It is part of the :doc:`PJSIP on Zephyr RTOS <index>` guide.

.. contents:: Table of Contents
    :depth: 2

.. _zephyr_known_limitations:

Known limitations
-----------------

- IPv6 is disabled on Zephyr.
- QEMU's MPS2 boards drop full-size Ethernet frames: Zephyr's ``smsc911x`` driver rounds
  the frame length up before subtracting the checksum, asks for a buffer two bytes larger
  than the network stack allows for a 1514-byte frame, and the frame is lost. The first
  fragment of a SIP INVITE is such a frame. Until the driver is fixed, keep the host side
  of the TAP at MTU 1400 so that every frame is smaller; the ``pjproject-target`` snippet
  caps the guest's own IPv4 MTU at 1400 as well, so that nothing it sends is larger
  either, while ``prj.conf`` keeps 1500 for real hardware. Real hardware and native_sim
  are not affected.
- QEMU's LAN9118 model stops delivering usable frames once the driver has skipped one:
  when Zephyr's ``smsc911x`` driver cannot get a receive buffer it tells the controller
  to skip the frame, and the model's FIFO accounting does not follow (the ``RX_DP_CTRL``
  handler in QEMU's ``hw/net/lan9118.c`` leaves the packet size and the used count
  stale). On QEMU the receive pools must therefore never run dry, and several INVITEs
  arriving within a second can drain them, each waiting in the pool, whole, while the
  main thread sets up the call before it. The sample's pool takes four at once with the
  help of ``CONFIG_NET_IPV4_FRAGMENT_MAX_COUNT=2``, which serialises the burst two calls
  at a time. Logging every SIP message makes it worse. Real hardware drops the frame and
  carries on, and a pool of 40 packets and 80 buffers took the same burst on the
  NUCLEO-H563ZI (:doc:`nucleo-h563zi`).
- The QEMU boards have no entropy device, so the sample uses Zephyr's test random
  generator, seeded from the timer so that each boot differs, and ``pj_csrand_bytes()``
  draws from the same generator through ``CONFIG_TEST_CSPRNG_GENERATOR``. Neither is a
  secure source; a real board must use its hardware RNG. With the test generator
  ``pj_csrand_bytes()`` says so in the log the first time it is used.
- .. _zephyr_systick:

  QEMU's AN521 model clocks SysTick at 20 MHz, while Zephyr's board files declare the
  real board's 25 MHz. Left alone, the guest's clock runs at 80% of real time: the sample
  sends 40 RTP packets a second instead of 50, the audio from it breaks up, and pjsua
  reports RTTs of half a second. The ``pjproject-target`` snippet therefore sets
  ``CONFIG_SYS_CLOCK_HW_CYCLES_PER_SEC=20000000`` for that board; an application of your
  own gets it from the snippet, and must not have it on the hardware. The AN385 model
  and native_sim are not affected.
- Even with the SysTick rate corrected, the AN521 guest's clock runs slightly slow under
  QEMU and the guest logs "Frame lost, recovered!" about once a second during a call,
  with an occasional "Internal RTCP NTP clock skew detected". Nothing is lost: pjsua
  reports zero loss and the jitter buffer's summary shows ``discard=0``. The guest reads
  frames a little slower than they arrive, so the jitter buffer discards one now and then
  and conceals the gap, which is what the message reports. The cause is QEMU's timer
  model losing time when the host deschedules the emulator; it goes away with periodic
  kernel ticks (``CONFIG_TICKLESS_KERNEL=n`` and ``CONFIG_SYS_CLOCK_TICKS_PER_SEC=1000``),
  which the sample does not set because real hardware runs tickless.
- Logging at a ``PJ_LOG_MAX_LEVEL`` below 5 produces a few unused-variable warnings in
  pjproject's own code. They are harmless.
- The sample's TLS transport has no certificate, so it cannot take inbound TLS
  connections; requests to it must arrive on the connection it registered over
  (:doc:`native-sim`). That is the sample's choice, not the port's: with a certificate
  and key in ``pjsip_tls_setting`` the listener works as on any platform. The listener
  is nevertheless created: built with ``PJSIP_TLS_TRANSPORT_DONT_CREATE_LISTENER`` the
  sample registers, but Kamailio then opens a new connection to the Contact for every
  request instead of reusing the registration's, and that connection fails; with the
  listener present the requests arrive over the registration's connection.
- ``exit()`` on Zephyr does not end the program; after ``quit``, the sample's final log
  line is followed by an idle loop. Stop the emulator by hand.
- Zephyr drops a datagram whose source and destination addresses and ports are the same,
  so a socket cannot send to itself; the test suites send between two sockets instead
  (:doc:`test-suites`). An application never needs to.
- pjmedia's text stream (``pjmedia_txt_stream``) paces its RTP with a clock thread, so it
  needs the threads build; its test runs only there.
- The threaded pjsip-test needs about 690 KB of RAM and does not fit the 640 KB boards;
  pjnath-test's trickle ICE test is out below 1 MB and its concurrency stress on Zephyr
  (:doc:`test-suites`).

.. _zephyr_troubleshooting:

Troubleshooting
---------------

- "no Zephyr build in ..." from ``run-qemu.sh``: give it the build directory you passed
  to ``west build -d``.
- The guest never gets a response: check ``ip addr show zeth`` shows 192.0.2.2 and the
  interface is UP, and that no firewall drops traffic on it. On QEMU, check the MTU is
  1400.
- A registrar answers the second REGISTER with 400 or "invalid CSeq": the random numbers
  repeat from one run to the next. The ``pjproject-target`` snippet is not applied: it
  gives native_sim ``CONFIG_NATIVE_EXTRA_CMDLINE_ARGS="-seed-random"`` and both emulated
  boards ``CONFIG_TEST_RANDOM_GENERATOR``.
- Audio from the QEMU guest breaks up, pjsua shows RTTs of hundreds of milliseconds and
  the guest logs "Frame lost, recovered!" throughout a call: the guest's clock is slow;
  see the :ref:`SysTick entry <zephyr_systick>` under :ref:`zephyr_known_limitations`.
  One "Frame lost, recovered!" a second with good audio and zero loss in pjsua is the
  harmless case described there.
- The build stops with "config_site.h is missing or does not select the Zephyr preset":
  create ``pjlib/include/pj/config_site.h`` in the pjproject tree as in :doc:`setup`.
- The build stops with ``PJ_IOQUEUE_MAX_HANDLES_must_not_exceed_FD_SETSIZE``:
  ``FD_SETSIZE`` on Zephyr is ``CONFIG_ZVFS_OPEN_MAX``; raise it to at least
  ``PJ_IOQUEUE_MAX_HANDLES`` (16 in the preset).
- The image does not fit: in ``config_site.h`` lower ``PJ_LOG_MAX_LEVEL``; in
  ``prj.conf`` shrink ``CONFIG_COMMON_LIBC_MALLOC_ARENA_SIZE``.
- A test suite prints "!!!FATAL: unhandled exception PJLIB/No memory!" and then nothing:
  a test ran out of heap, and its log, which the runner holds back until the test ends,
  went with it. Add ``--log-no-cache`` to the suite's ``CONFIG_<SUITE>_TEST_ARGS`` to see
  the test's output as it happens, and raise ``CONFIG_COMMON_LIBC_MALLOC_ARENA_SIZE`` in
  the test application's ``prj.conf``.
- A SIP INVITE arrives in the host log but never in the guest:
  ``CONFIG_NET_IPV4_FRAGMENT`` is off, or the fragment buffers
  (``CONFIG_NET_IPV4_FRAGMENT_MAX_PKT``, ``CONFIG_NET_BUF_RX_COUNT``) are too few.
- Over TLS, the first REGISTER after boot gets a 503 with "Failed to
  mbedtls_ssl_handshake, ret -0x7780" and Kamailio logs "no shared cipher", then a retry
  ten seconds later registers: seen with Kamailio 5.7 on the first TLS connection a fresh
  worker process accepts, and not on later ones. After a restart of Kamailio every worker
  is fresh, so with its default ``children=4`` the sample can see four such failures and
  register on the fifth attempt, some 50 seconds after boot. A server-side matter; the
  sample's retries cover it.
- Over TLS, calls and MESSAGEs to the sample time out with 408 and it logs "Handshake
  failed on ...:55061 in accepting": the server is opening a new connection to the
  sample's listener, which has no certificate (:ref:`zephyr_known_limitations`), instead
  of reusing the registration's. One cause is a binding left by a previous run with a
  different transport, for instance a board reflashed from the UDP build without
  ``quit``: Kamailio forks the request to both Contacts, and ``handle_ruri_alias()``
  rewrites only the Request-URI, so the TLS branch is sent to the Contact's listener
  port. Wait for the old binding to expire (five minutes with the sample's settings), or
  restart the registrar.
