.. Converted from pjproject README_Zephyr.md, section "5. Run the test suites". The
   README is the master copy: change it first, then port the change here. Mapping:
   sync/upstream-docs.toml.

Running the PJSIP Test Suites on Zephyr
=======================================

.. include:: availability.txt

This page runs pjproject's five test suites on Zephyr, describes the CI that builds
them, and says what passes where. It is part of the :doc:`PJSIP on Zephyr RTOS <index>`
guide, and assumes the setup of :doc:`setup`.

.. contents:: Table of Contents
    :depth: 2

Each library's own test suite builds as a Zephyr test application under
``zephyr/tests/``: :sourcedir:`pjlib <zephyr/tests/pjlib/>`,
:sourcedir:`pjlib-util <zephyr/tests/pjlib-util/>`,
:sourcedir:`pjnath <zephyr/tests/pjnath/>`,
:sourcedir:`pjmedia <zephyr/tests/pjmedia/>` and
:sourcedir:`pjsip <zephyr/tests/pjsip/>`. The applications share one layout:

- a ``CMakeLists.txt`` that links the suite's sources through an INTERFACE target in
  the library's own ``CMakeLists.txt``, so the desktop and Zephyr builds compile the
  same files
- a ``Kconfig`` with ``CONFIG_<SUITE>_TEST_ARGS``, the test names and options to pass to
  the suite (empty runs every test), and the memory sizes that differ between the thread
  modes
- a ``prj.conf`` sizing the network stack, heap and stacks for the tests, and
  ``boards/`` files for the three targets; the board's leaves the Ethernet driver out, as
  the tests only use loopback
- a ``testcase.yaml`` for twister: the suite runs on native_sim, single threaded and
  with threads, watching the console for its closing line, and builds for the AN521

The tests run one at a time (``-w 0``) in ``--ci-mode``. The threaded build of any suite
adds ``-DEXTRA_CONF_FILE=../overlay-threads.conf``, the overlay all five share. To run
everything twister can:

.. code-block:: shell

   cd ~/zephyrproject/mypjproject
   west twister -T $PJ_DIR/zephyr/tests -p native_sim/native/64 -p mps2/an521/cpu0 -v


Continuous integration
----------------------

The "CI Zephyr" workflow (:source:`.github/workflows/ci-zephyr.yml`) runs on every pull
request that touches the libraries, the samples or the Zephyr files, in the workspace
that ``west.yml`` describes (:doc:`setup`), with the SDK's Arm toolchain cached between
runs. Five jobs in parallel:

- every test suite and sample built for native_sim
- the same built for the AN521, where the link fails when an image outgrows 640 KB of
  RAM
- pjlib-test run on native_sim, single threaded
- pjlib-test run on native_sim, with threads
- the footprint check: embedded_ua's UDP build for the AN521 with the self-call overlay
  (no registration, no DHCP: a few KB smaller than the image in :doc:`memory-footprint`),
  run under QEMU with two calls to itself, and its flash, RAM and heap peak compared with
  the target's entry in :source:`zephyr/ci-footprint-limits.json` by
  :source:`zephyr/scripts/footprint_check.py`; growth beyond 2% fails the job, and a
  change that legitimately grows the image updates the entry with the JSON the check
  prints

The other suites are built but not run: what Zephyr does differently they found once,
and those things are fixed in the tests. What a library change breaks on Zephyr
afterwards is the build, a call into something its libc or POSIX layer lacks, or the
footprint, and the builds catch both in a fraction of the time the suites take.


pjlib-test
----------

pjlib-test, in ``zephyr/tests/pjlib``, exercises the OS abstraction that a port touches
most: pools, threads and thread-local storage, mutexes, timers, sockets over loopback,
select and the ioqueue. A run takes a few minutes per configuration. To build and run
one configuration by hand:

.. code-block:: shell

   west build -p always -b native_sim/native/64 -d build-test $PJ_DIR/zephyr/tests/pjlib -- -DEXTRA_CONF_FILE=../overlay-threads.conf
   build-test/zephyr/zephyr.exe

On the AN521 twister only builds the image, for the reason given in
:doc:`qemu-cortex-m33`: Zephyr puts the board's Ethernet controller on the QEMU command
line in a form QEMU rejects, and that happens for every image with networking enabled.
Run it with the sample's launcher, telling QEMU to attach no network since the tests
only use loopback:

.. code-block:: shell

   west build -p always -b mps2/an521/cpu0 -d build-test-an521 $PJ_DIR/zephyr/tests/pjlib
   $PJ_DIR/zephyr/samples/embedded_ua/run-qemu.sh build-test-an521 -nic none

The test setup is in these places:

- In the :sourcedir:`pjlib/src/pjlib-test <pjlib/src/pjlib-test/>` directory:

  - :source:`main.c <pjlib/src/pjlib-test/main.c>` sets ``--ci-mode`` and ``-w 0``, so
    the tests run one at a time.
  - :source:`test_profile.h <pjlib/src/pjlib-test/test_profile.h>` scales the test sizes
    to the target's RAM, ``PJTEST_TARGET_RAM_KB`` (Zephyr's ``CONFIG_SRAM_SIZE``, 1 GB
    elsewhere): a thread count is one thread per 160 KB, so the ioqueue stress test, the
    parallel receive test and the runner's own scheduling test run 4 each on a 640 KB
    board and 16 on a desktop, and the timer test's size is one unit per 256 KB. It also
    records that native_sim's clock stands still while the CPU is busy, and that a target
    with less than 2 MB has a slow CPU, which sets the benchmarks' loop counts.
  - :source:`test.h <pjlib/src/pjlib-test/test.h>` derives the test sizes and which
    tests are built from that profile, and says why each one is left out.

- In the :sourcedir:`zephyr/tests/pjlib/ <zephyr/tests/pjlib/>` directory:

  - :source:`prj.conf <zephyr/tests/pjlib/prj.conf>`,
    :source:`Kconfig <zephyr/tests/pjlib/Kconfig>` and the
    :sourcedir:`boards/ <zephyr/tests/pjlib/boards/>` files size the network stack, heap
    and stacks for the tests, with the reason for each setting; the kernel heap the
    threaded build takes its stacks from follows the thread counts above.

The AN521 and NUCLEO-H563ZI configurations enable ``CONFIG_HW_STACK_PROTECTION``, so a
stack overflow faults instead of corrupting memory silently. It caught two, worth
knowing when sizing an application, though pjlib itself needs neither:

- the activesock test keeps 100 operation keys on the main thread's stack, so the suite
  needs a 32 KB main stack
- Zephyr's ``poll()`` keeps one event per possible descriptor on the stack, which with
  ``CONFIG_ZVFS_POLL_MAX`` at 88 outgrows the 1200-byte default stack of the socket
  service thread the DNS resolver uses

On the NUCLEO-H563ZI the suite builds as above with ``-b nucleo_h563zi/stm32h563xx`` and
``west flash``. Three things the board's 640 KB turned up are fixed on every platform:
the runner's error path, which destroyed worker threads that were still waiting; the
parallel receive test, which left its threads polling a destroyed ioqueue when one could
not be created; and the thread counts, which used to assume a desktop.


pjmedia-test and the MIPS benchmark
-----------------------------------

pjmedia-test builds the same way in
:sourcedir:`zephyr/tests/pjmedia <zephyr/tests/pjmedia/>`, with G.722 and libresample enabled on top of the preset. Its
Kconfig adds ``CONFIG_PJMEDIA_TEST_BENCHMARK``, which brings in ``mips_test``, the
benchmark ``test_profile.h`` otherwise leaves out of a slow CPU and of native_sim, where
the simulated clock stands still while the CPU is busy. The benchmark pushes five
seconds of audio through each media component as fast as it can and reports the share
of the CPU that component takes per second of audio. Build it for the board with the
options that print the table as it goes, since the test runner shows a passing test's
log only when asked:

.. code-block:: shell

   west build -p always -b nucleo_h563zi/stm32h563xx -d build-mips $PJ_DIR/zephyr/tests/pjmedia -- -DCONFIG_PJMEDIA_TEST_BENCHMARK=y -DCONFIG_PJMEDIA_TEST_ARGS=\"--log-no-cache -l 3 mips_test\"
   west flash

The application's ``prj.conf`` builds at ``-O2`` and sizes the heap for the 16-port
conference bridge at 16 kHz, the benchmark's largest user; the entries that need a
hundred streams are left out below 2 MB of RAM. The figures measured on the
NUCLEO-H563ZI are in :doc:`cpu-usage`. Three tests stay out on Zephyr, in the suite's
``test.h``: the jitter buffer test and the codec test vectors read their data from
files, and the UDP transport test polls its sockets without a pause, which never ends
on native_sim.


pjlib-util-test, pjnath-test and pjsip-test
-------------------------------------------

The three remaining suites build the same way, in
:sourcedir:`zephyr/tests/pjlib-util <zephyr/tests/pjlib-util/>`,
:sourcedir:`zephyr/tests/pjnath <zephyr/tests/pjnath/>` and
:sourcedir:`zephyr/tests/pjsip <zephyr/tests/pjsip/>`:

.. code-block:: shell

   west build -p always -b native_sim/native/64 -d build-pjnath $PJ_DIR/zephyr/tests/pjnath -- -DCONFIG_PJNATH_TEST_ARGS=\"ice_test turn_sock_test\"
   build-pjnath/zephyr/zephyr.exe

Each talks to itself over loopback: pjlib-util-test runs its DNS resolver, HTTP and
WebSocket clients against servers in its sources, pjnath-test runs STUN, TURN and ICE
against its test server, and pjsip-test runs its transports and its own DNS server. What
the applications set beyond the preset, each with the reason in its ``CMakeLists.txt``:

- 64 ioqueue handles (``PJ_IOQUEUE_MAX_HANDLES``), and the sockets and buffers the
  busiest tests open
- for pjsip-test, 32 modules (``PJSIP_MAX_MODULE``; the preset's 16 is for an
  application) and 6 resolved addresses per destination
  (``PJSIP_MAX_RESOLVED_ADDRESSES``; the SRV failover test resolves to three servers,
  with a TCP copy of each)

pjsip-test's Kconfig also has ``CONFIG_PJSIP_TEST_BENCHMARK``, the counterpart of
pjmedia-test's, which brings in the URI and message parsing benchmarks that
``test_profile.h`` leaves out of a slow CPU and of native_sim. On a board they run 2,000
rounds over the suite's URIs and messages, ten seconds in all. The figures measured on
the NUCLEO-H563ZI are in :doc:`cpu-usage`; to reproduce them, with the options that
print the figures as they come:

.. code-block:: shell

   west build -p always -b nucleo_h563zi/stm32h563xx -d build-bench $PJ_DIR/zephyr/tests/pjsip -- -DCONFIG_PJSIP_TEST_BENCHMARK=y -DCONFIG_PJSIP_TEST_ARGS=\"--log-no-cache -l 3 uri_test msg_test txdata_test\" -DCONFIG_SPEED_OPTIMIZATIONS=y
   west flash

What passes where, with the time a run takes:

.. list-table::
   :header-rows: 1

   * - Suite
     - native_sim
     - AN521 under QEMU
     - NUCLEO-H563ZI
   * - pjlib-test
     - 20 tests, 8 min; threads 24 + self-test
     - 21; threads 26
     - 21 in 3 min; threads 26 in 6 min
   * - pjlib-util-test
     - 6 in 1 s; threads 9 in 5 min
     - 6; threads 9
     - 6 in 2 s; threads 9 in 5 min
   * - pjmedia-test
     - 5 in 1 s; threads 6
     - 5; threads 6
     - 5 in 1 s; threads 6
   * - pjnath-test
     - 21 in 9 min; threads 23 in 10 min
     - 19 in 9 min; threads 21 in 10 min
     - 19 in 9 min; threads 21 in 10 min
   * - pjsip-test
     - 12 in 1 min; threads 31 in 28 min
     - 12 in 1 min
     - 12 in 1 min

The counts differ by design, and each suite's ``test.h`` says why a test is out:

- Without threads a suite leaves out what needs a worker thread: pjlib-util-test's HTTP
  client and WebSocket tests, whose servers are threads, and it runs the resolver test in
  its single-threaded form; pjnath-test's concurrency and session authentication tests;
  and pjsip-test's loop transport, which runs on a worker thread, and with it the
  transaction, invite and registration tests (``PJSIP_TEST_HAS_LOOP``).
- The pjsua tests stay out of the Zephyr build of pjsip-test, since pjsua is not part of
  the port; leaving their sources out of the test target also keeps pjsua's 195 KB of
  static state out of the image.
- Below 1 MB of RAM pjnath-test leaves out its trickle ICE test, which needs 448 KB of
  heap where the other ICE tests run in 320, and the valid-list-full test, which keeps
  some two hundred STUN transactions alive at once (``PJTEST_TARGET_RAM_KB`` in
  ``test_profile.h``).
- On Zephyr pjnath-test leaves out the fifty rounds of its concurrency stress: eight
  threads polling one select ioqueue make Zephyr's ``select()`` return at once.
- The threaded pjsip-test does not fit a 640 KB board: it needs the 384 KB heap of the
  single-threaded suite plus some 90 KB for its threads and their locks.

The suites found a few things a loopback-only host does differently from a desktop, each
fixed in the test rather than in the library:

- Zephyr drops a datagram whose source and destination endpoints are the same, so
  pjsip-test's UDP round trips, transaction tests and registration test send from one
  UDP transport to another.
- A host with only loopback refuses a connection to any outside address at once, so
  pjsip-test's TCP selector test connects to one of its own listeners, and the
  transaction-destroy cases that need a connection still in progress run only where
  ``PJTEST_HAS_OUTSIDE_ROUTE`` says there is one.
- The ICE test enabled loopback host candidates only on the legacy STUN setting, not on
  the per-server one that takes effect once a STUN server is configured, which left its
  server-reflexive candidates without a base.
- The TURN test server kept reading a connection the client had closed: on a real OS a
  busy wait that still ends, on native_sim, where the simulated clock stands still while
  the CPU is busy, one that never did. pjsip-test's multithreaded round-trip benchmark
  stops there for the same reason and runs only where ``PJTEST_TIME_PASSES_WHEN_BUSY``.
- The rest is memory sized for a desktop: a million-byte SHA1 block, an 8 MB HTTP body,
  64 KB of WebSocket receive buffers and 24 KB of echo-server buffers on an 8 KB thread
  stack, eight hundred DNS queries kept in one pool, a hundred messages alive at once in
  a benchmark, a 128 KB block meant only to defeat the pool cache, and a STUN
  authentication test that released neither its client pools nor the timers its sessions
  still held. Each now fits a few hundred KB.
