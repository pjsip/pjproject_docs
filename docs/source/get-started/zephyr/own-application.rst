.. Converted from pjproject README_Zephyr.md, section "7. Use pjproject in your own
   application". The README is the master copy: change it first, then port the change
   here. Mapping: sync/upstream-docs.toml.

Using PJSIP in Your Own Zephyr Application
==========================================

.. include:: availability.txt

This page adds pjproject to a Zephyr application of your own: the CMake and Kconfig
lines it needs, and what to take from the sample. It is part of the
:doc:`PJSIP on Zephyr RTOS <index>` guide.

A Zephyr application is a directory with ``CMakeLists.txt``, ``prj.conf`` and sources.
To use pjproject in it:

``CMakeLists.txt``:

.. code-block:: cmake

   cmake_minimum_required(VERSION 3.20.0)

   list(APPEND ZEPHYR_EXTRA_MODULES /path/to/pjproject)
   find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
   project(my_sip_app)

   target_sources(app PRIVATE src/main.c)
   target_link_libraries(app PRIVATE pjproject)

The ``pjproject`` target carries every library, pjsua-lib included, and the include
paths; the libraries are static archives, so an application links only what it calls,
and includes ``<pjsip.h>``, ``<pjmedia.h>``, ``<pjlib.h>`` and so on as usual.
``ZEPHYR_EXTRA_MODULES`` tells Zephyr to treat the pjproject tree as a module and must
be set before ``find_package(Zephyr)``. It can equally be given on the command line
(``-DZEPHYR_EXTRA_MODULES=/path/to/pjproject``) or, to make pjproject a permanent part
of a west workspace, listed as a project in the west manifest, after which the line is
not needed at all; a workspace created from pjproject's own ``west.yml``
(:doc:`setup`) has it already.

``prj.conf`` needs, besides whatever the application needs itself:

.. code-block:: text

   CONFIG_POSIX_API=y
   CONFIG_PJPROJECT=y

   CONFIG_NETWORKING=y
   CONFIG_NET_IPV4=y
   CONFIG_NET_UDP=y
   CONFIG_NET_SOCKETS=y
   CONFIG_NET_IPV4_FRAGMENT=y

   CONFIG_MAIN_STACK_SIZE=16384
   CONFIG_COMMON_LIBC_MALLOC_ARENA_SIZE=241664
   CONFIG_ENTROPY_GENERATOR=y

The sample's ``zephyr/samples/embedded_ua/prj.conf`` is a complete, commented example
and the best starting point; copy it and remove what you do not need.

To build your application for the NUCLEO-H563ZI, or for QEMU's AN521 or native_sim as
its stand-ins, add the ``pjproject-target`` snippet of :doc:`port-internals` with
``set(SNIPPET pjproject-target)`` before ``find_package(Zephyr)``, as the sample does,
or with ``-S pjproject-target`` on the command line. It holds what each of those
targets needs beyond Zephyr's board files, with the reason for each setting in its
files, and does nothing on other boards.

The pjproject tree needs the ``config_site.h`` of :doc:`setup`. The module is compiled
with that one file's settings, so two applications in a workspace that want different
pjproject settings use two pjproject checkouts, as they would on any other platform.

For SIP over TLS add the options of the sample's ``overlay-tls.conf``:
``CONFIG_PJPROJECT_TLS``, TCP, and Mbed TLS with at least one ciphersuite, certificate
parsing and record buffers; then start a TLS transport with
``pjsip_tls_transport_start2()`` as the sample does. A threaded application also needs
the sample's ``psa_user_config.h``, or its own, as
``CONFIG_TF_PSA_CRYPTO_USER_CONFIG_FILE``.

The application code is ordinary pjsip code. ``embedded_ua.c`` in
``pjsip-apps/src/samples`` is a complete example: it initialises pjlib, creates the
endpoint, transport, dialog and invite layers, registers, handles calls and media, all
from a single thread that polls the SIP endpoint and the media clock. It is portable C
that also builds on Linux, Windows and macOS, which is how to develop and debug
application logic before moving it to the board.
