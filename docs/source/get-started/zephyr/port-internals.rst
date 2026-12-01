.. Converted from pjproject README_Zephyr.md, section "9. How the port is put
   together". The README is the master copy: change it first, then port the change
   here. Mapping: sync/upstream-docs.toml.

How the PJSIP Zephyr Port Works
===============================

.. include:: availability.txt

This page lists the Zephyr-specific files of pjproject and what each does, including
the ``pjproject-target`` snippet, and how the port handles random numbers and socket
addresses. It is part of the :doc:`PJSIP on Zephyr RTOS <index>` guide.

The Zephyr-specific parts are few, and this is where to look when something needs
changing:

- ``zephyr/module.yml``: tells Zephyr this tree is a module and where its Kconfig and
  CMake are, and that it is configured after Zephyr's Mbed TLS module, whose targets the
  TLS backend links (a module listed before it, as the manifest repository of a
  workspace is, would otherwise be configured first).
- ``zephyr/Kconfig``: the ``CONFIG_PJPROJECT_*`` options of :doc:`configuration`.
- ``zephyr/CMakeLists.txt``: when ``CONFIG_PJPROJECT`` is set, checks that
  ``config_site.h`` selects the Zephyr preset, drives pjproject's own per-library
  ``CMakeLists.txt`` files with options derived from Kconfig, gives every library
  Zephyr's include paths and flags, and defines the ``pjproject`` link target.
- ``zephyr/cmake/MbedTLSConfig.cmake``: lets pjlib's Mbed TLS backend find Zephyr's
  Mbed TLS.
- ``pjlib/include/pj/compat/os_zephyr.h``: the platform description (which headers and
  socket functions exist, threads, TCP and TLS from Kconfig, no IPv6). ``pj/config.h``
  selects it when ``__ZEPHYR__`` is defined. One of its settings,
  ``PJ_THREAD_LOCAL_USE_COMPILER_TLS``, makes pjlib's thread-local storage use the
  compiler's ``__thread`` rather than pthread keys, which Zephyr does not provide to its
  main thread.
- ``pjlib/src/pj/ip_helper_zephyr.c``: network interface and route enumeration through
  Zephyr's ``net_if`` API, since Zephyr has no ``getifaddrs()``. This is how pjsip
  learns the address to put in Via and Contact headers.
- The ``PJ_CONFIG_ZEPHYR`` preset in ``pjlib/include/pj/config_site_sample.h``, which
  sizes pjsip and pjmedia for a small endpoint; ``config_site.h`` selects it.
- ``zephyr/tests/<lib>`` and ``zephyr/tests/overlay-threads.conf``: the five test
  applications of :doc:`test-suites`, each with the ``testcase.yaml`` that twister runs
  and, in ``boards/``, the heap and stack sizes its tests need on each board. Their
  sources are the libraries' own, in ``<lib>/src/<lib>-test`` (``pjmedia/src/test``,
  ``pjsip/src/test``).
- ``zephyr/snippets/pjproject-target``: a
  `snippet <https://docs.zephyrproject.org/latest/build/snippets/index.html>`__ with
  what pjproject's applications need on each target beyond Zephyr's board files: the
  NUCLEO-H563ZI, and QEMU's AN521 and native_sim as its stand-ins. Each file under its
  ``boards/`` says what it sets and why. The sample and the test select it in their
  ``CMakeLists.txt``; a ``-S`` on the command line replaces that selection, so give
  ``-S pjproject-target`` too when adding another snippet. It is registered through
  ``snippet_root`` in ``module.yml`` and so available to any application that uses the
  module.
- ``zephyr/samples/embedded_ua``: the sample's ``CMakeLists.txt``, ``Kconfig``,
  ``prj.conf``, the three overlays, ``run-qemu.sh`` and, in ``boards/``, the static TAP
  address of the two emulated boards. The source is
  ``pjsip-apps/src/samples/embedded_ua.c``, the same file that builds on Linux, Windows
  and macOS; on Zephyr it reads its settings from the ``CONFIG_EMBUA_*`` options.
- ``zephyr/ci-footprint-limits.json`` and ``zephyr/scripts/footprint_check.py``: the
  per-target limits and the check of CI's footprint job (:doc:`test-suites`).

Random numbers come from Zephyr's ``sys_rand32_get()`` rather than the C library's
``rand()``, which is unseeded on Zephyr, and ``pj_csrand_bytes()`` from
``sys_csrand_get()``, Zephyr's cryptographically secure generator, where the
configuration has one (``CONFIG_HARDWARE_DEVICE_CS_GENERATOR``, which an entropy driver
enables by default). Zephyr's ``sockaddr_in`` is 8 bytes rather than 16, which pjlib
accommodates. Zephyr's ``sockaddr_in6`` differs from the BSD layout in ways pjlib does
not yet accommodate, which is why IPv6 is off.
