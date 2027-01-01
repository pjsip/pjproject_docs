.. Converted from pjproject README_Zephyr.md, section "3. Build and run the sample
   on native_sim", except its "pjsua-lib: simple_pjsua" part. The README is the
   master copy: change it first, then port the change here. Mapping:
   sync/upstream-docs.toml.

Running the PJSIP Sample on Zephyr native_sim
=============================================

.. include:: availability.txt

This page builds the embedded_ua sample for native_sim and calls it from the host. It
is part of the :doc:`PJSIP on Zephyr RTOS <index>` guide, and assumes the workspace
and ``config_site.h`` of :doc:`setup`.

.. contents:: Table of Contents
    :depth: 2

`native_sim <https://docs.zephyrproject.org/latest/boards/native/native_sim/doc/index.html>`__
is a Zephyr board that is a Linux executable. It runs the real Zephyr kernel, network
stack and POSIX layer, talks to the host through a TAP interface, and can be debugged
with gdb. It is the fastest way to see the port working.


Create the TAP interface
------------------------

The emulated board needs a network link to the host. Create it once (it disappears on
reboot):

.. code-block:: shell

   sudo ip tuntap add dev zeth mode tap user $USER
   sudo ip addr add 192.0.2.2/24 dev zeth
   sudo ip link set zeth mtu 1400 up

The host is 192.0.2.2 and the Zephyr side is 192.0.2.1; both addresses are in the
sample's :sourcedir:`boards/ <zephyr/samples/embedded_ua/boards/>` files for the two
emulated boards, since there is no DHCP server on this link. ``prj.conf`` itself asks
for DHCP, as a real board would. The MTU of 1400 is a workaround for a QEMU driver bug
described under :ref:`zephyr_known_limitations`; it does no harm to native_sim.
Zephyr's own ``tools/net-tools/net-setup.sh`` creates the same interface, if you prefer
it.


Build
-----

If :doc:`setup` left you with a configured ``build-native``, build it from inside; the
board, the source directory and the settings saved there are reused:

.. code-block:: shell

   cd ~/zephyrproject/mypjproject/build-native
   west build

Otherwise, or to start over from ``prj.conf``, give the board and the source
directory:

.. code-block:: shell

   cd ~/zephyrproject/mypjproject
   west build -p always -b native_sim/native/64 -d build-native $PJ_DIR/zephyr/samples/embedded_ua
   cd build-native

``-p always`` empties the build directory first, so the board and source directory
have to come with it; ``-b`` is the board, ``-d`` the build directory. ``-d`` is only
needed while the directory does not exist: run inside an existing build directory,
``west build`` uses it.

The rest of this page runs inside ``build-native``. The first build compiles all of
pjproject and takes a few minutes; later builds are incremental.

The sample is set up to register with a SIP server at 192.0.2.2, the host side of the
TAP interface. For a first run without any server, build it without registration
instead:

.. code-block:: shell

   west build -- -DCONFIG_EMBUA_USE_REGISTRATION=0

Everything after ``--`` goes to CMake; this is how any Kconfig option is set from the
command line. A setting given this way stays in the build directory for later builds,
until a pristine build.


Run
---

.. code-block:: shell

   zephyr/zephyr.exe

You will see Zephyr boot, the network interface come up, and pjsip start its UDP
transport on 192.0.2.1:55060. Leave it running; Ctrl-C stops it. The "not safe entropy
source" warning at the top is expected: native_sim's entropy source is a test
generator, which the ``pjproject-target`` snippet (:doc:`port-internals`) seeds from
the host at every start so that no two runs repeat a Call-ID.

.. _zephyr_make_a_call:

Make a call to it
-----------------

Any SIP client on the host can call the sample. The easiest is pjsua from a normal
Linux build of pjproject (``./configure && make`` in the same checkout; the
``#ifdef __ZEPHYR__`` in ``config_site.h`` keeps the Zephyr preset out of it). The
sample insists on SRTP, so SRTP has to be allowed over plain UDP:

.. code-block:: shell

   cd $PJ_DIR/pjsip-apps/bin
   ./pjsua-x86_64-pc-linux-gnu --no-tcp --local-port 5062 --use-srtp=2 --srtp-secure=0 --play-file ../../tests/pjsua/wavs/input.16.wav --auto-play --add-buddy sip:bob@192.0.2.1:55060

At the pjsua prompt:

- Enter ``m 1`` to initiate call to the sample: the sample answers after one ring.
  pjsua streams the WAV into the call as soon as it connects, and the sample loops
  whatever it receives straight back.
- ``cl`` lists the conference ports
- ``cc`` with the call's port as source and ``0``, the sound device, as destination
  (e.g. ``cc 4 0``), to play the loopback on your speaker, after a round trip through
  the Zephyr guest.
- ``dq`` prints the call quality
- ``h`` hangs up.

With ``CONFIG_EMBUA_LOG_LEVEL=4`` (:doc:`configuration`; the default 3 keeps the
console quiet enough not to disturb the media) the Zephyr side logs every SIP message,
so you can watch the INVITE, the SDP negotiation and the SRTP setup go by.


With a SIP server
-----------------

With registration enabled (the default), the sample registers as ``bob`` with password
``secret`` to the server in ``CONFIG_EMBUA_SIP_SERVER_IP``. These are Kconfig options in
the sample's "embedded_ua" menu, so they can be set with menuconfig (:doc:`setup`) or
from the command line. Point it at your server, and turn registration back on if the
build directory still has the no-registration setting from above:

.. code-block:: shell

   west build -- -DCONFIG_EMBUA_SIP_SERVER_IP=\"$SIP_SERVER\" -DCONFIG_EMBUA_USE_REGISTRATION=1

The server can be anywhere the host can reach: the host forwards packets from the TAP
interface as it does for any other network, and a server on the host itself answers
directly. The port was developed against Kamailio; any registrar that does digest
authentication will do. Create an account ``bob``/``secret`` on it, or change
``CONFIG_EMBUA_USERNAME`` and ``CONFIG_EMBUA_PASSWORD``. The log shows the REGISTER,
the 401 challenge, the authenticated REGISTER and the 200 OK; after that the sample is
reachable by calling ``bob`` through the server.


With the media on its own thread
--------------------------------

So far the sample has run single threaded: one loop polls the SIP endpoint and paces
the media, and no pthread function is linked. Build with the threads overlay and pjsip
keeps the main thread while the media clock and RTP move to a pthread of their own, so
that neither waits for SIP work:

.. code-block:: shell

   west build -- -DEXTRA_CONF_FILE=overlay-threads.conf

The server address stays from the previous step. The
:source:`overlay-threads.conf <zephyr/samples/embedded_ua/overlay-threads.conf>`
overlay sets ``CONFIG_PJPROJECT_THREADS``, which builds pjlib with threads, and the
sample's ``CONFIG_EMBUA_USE_MEDIA_THREAD`` then defaults to 1.


Over TLS
--------

Build with the :source:`overlay-tls.conf <zephyr/samples/embedded_ua/overlay-tls.conf>`
overlay and the sample registers over TLS instead, to port 5061 of the server, and
listens for TLS on 55061. The server address is needed here too unless the build
directory already has it from the previous step; the default is the TAP address, where
if nothing listens on 5061, the REGISTER will fail with "Connection refused":

.. code-block:: shell

   west build -- -DCONFIG_EMBUA_SIP_SERVER_IP=\"$SIP_SERVER\" -DEXTRA_CONF_FILE=overlay-tls.conf

For TLS with the media thread give both overlays, as new ``-DEXTRA_CONF_FILE``
replaces the list the build directory had rather than adding to it:

.. code-block:: shell

   west build -- -DCONFIG_EMBUA_SIP_SERVER_IP=\"$SIP_SERVER\" -DEXTRA_CONF_FILE="overlay-threads.conf;overlay-tls.conf"

Like a ``-DCONFIG_...`` value, the overlay list stays with the build directory, so to
go back to UDP build pristine with ``-p always``, giving the board and source directory
again (inside the directory, ``-d`` is still not needed).

What :source:`overlay-tls.conf <zephyr/samples/embedded_ua/overlay-tls.conf>` sets, and
why, is commented in the file itself. The server certificate is not verified, as in the
sample everywhere else.

The sample has no certificate of its own, so it cannot accept TLS connections: the
server has to send requests back down the connection the sample opened to register,
which SIP servers do for TLS clients behind NAT. Kamailio does it with
``set_contact_alias()`` on the REGISTER and ``handle_ruri_alias()`` plus
``set_forward_no_connect()`` before relaying, and its ``tls.cfg`` needs
``method = TLSv1.2+``. The caller can stay on UDP; the server bridges the two.

.. _zephyr_sip_message_commands:

Driving it with SIP MESSAGE
---------------------------

embedded_ua has no console input. Send it a SIP MESSAGE (in pjsua: use ``i``) with one
of these bodies:

- **call <uri>** makes it place a call,
- **mem** logs its pool usage and the C heap (from ``CONFIG_SYS_HEAP_RUNTIME_STATS=y``,
  which the sample's ``prj.conf`` sets),
- **quit** ends every call, unregisters and exits.

The commands are not authenticated: anyone who can send a MESSAGE to the sample's SIP
port can end it or make it place calls, as embedded_ua.c lists among its limitations.

Built with ``-DEXTRA_CFLAGS=-DEMBUA_SELF_CALLS=2`` and the
:source:`overlay-self-calls.conf <zephyr/samples/embedded_ua/overlay-self-calls.conf>`
overlay, the sample instead places two calls to itself at start-up, from a second UDP
port, hangs them up five seconds later and logs the heap's peak followed by "Self calls
done" and how many of the four legs ran media. That is the footprint check CI runs on
the AN521 (:doc:`test-suites`), and a quick way to see a build's heap peak on any target
without a PBX: ``run-qemu.sh <build dir> -nic none`` needs no TAP for it. UDP builds
only.

The pjsua-lib sample, simple_pjsua, is on its own page: :doc:`simple-pjsua`.
