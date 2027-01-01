.. Converted from pjproject README_Zephyr.md, section "4. Run on a Cortex-M33 under
   QEMU". The README is the master copy: change it first, then port the change here.
   Mapping: sync/upstream-docs.toml.

Running PJSIP on a Cortex-M33 under QEMU
========================================

.. include:: availability.txt

This page builds the embedded_ua sample for the MPS2 AN521, a Cortex-M33 board that
QEMU emulates, and runs it. It is part of the :doc:`PJSIP on Zephyr RTOS <index>`
guide, and assumes the setup of :doc:`setup` and the TAP interface of
:doc:`native-sim`.

The MPS2 AN521 is an Arm development board that QEMU emulates, with a Cortex-M33 and a
LAN9118 Ethernet controller. The ``pjproject-target`` snippet (:doc:`port-internals`)
limits it to 640 KB of RAM, the size of the STM32H563, so that an image that would not
fit the real part fails to link here, and sets the clock to what QEMU's model runs.

Build, giving the address of your SIP server as in :doc:`native-sim`; without it the
sample registers to 192.0.2.2, the host side of the TAP, where nothing answers:

.. code-block:: shell

   cd ~/zephyrproject/mypjproject
   west build -p always -b mps2/an521/cpu0 -d build-an521 $PJ_DIR/zephyr/samples/embedded_ua -- -DCONFIG_EMBUA_SIP_SERVER_IP=\"$SIP_SERVER\"

For a run without any server give ``-DCONFIG_EMBUA_USE_REGISTRATION=0`` instead. The
end of the build prints the memory use:

.. code-block:: text

   Memory region         Used Size  Region Size  %age Used
              FLASH:      350260 B         4 MB      8.35%
                RAM:      379600 B       640 KB     57.92%

That is the whole image, Zephyr and its network stack included; 236 KB of the RAM is
the heap arena pjlib's pools are carved from. :doc:`memory-footprint` has the four
builds side by side.

The overlays apply as in :doc:`native-sim`. For the largest variant, SIP over TLS with
the media on its own thread:

.. code-block:: shell

   west build -p always -b mps2/an521/cpu0 -d build-an521 $PJ_DIR/zephyr/samples/embedded_ua -- -DCONFIG_EMBUA_SIP_SERVER_IP=\"$SIP_SERVER\" -DEXTRA_CONF_FILE="overlay-threads.conf;overlay-tls.conf"

It registers over TLS to port 5061 of the server and is run and called exactly like the
UDP build below. The build prints a CMake warning from Zephyr's Mbed TLS module about
``CONFIG_MBEDTLS_HAVE_TIME_DATE``; it concerns certificate expiry checks, which the
sample does not make, and can be ignored.

Run it with the launcher that comes with the sample, giving it the build directory:

.. code-block:: shell

   $PJ_DIR/zephyr/samples/embedded_ua/run-qemu.sh build-an521

The usual way to run a Zephyr image in QEMU, ``west build -t run``, does not work for
the MPS2 boards: their Ethernet controller is part of the machine, Zephyr nevertheless
adds it as a pluggable ``-device lan9118``, and QEMU refuses. Hence the script.

The script finds QEMU in the SDK, attaches the board's Ethernet to the TAP interface
named in ``CONFIG_EMBUA_HOST_TAP_IFACE`` (``zeth`` by default) and boots the image.
Extra arguments are passed to QEMU. From the host's point of view the board is at
192.0.2.1 exactly like native_sim, so the calls in :doc:`native-sim` work unchanged.

To stop QEMU press Ctrl-A, release it, then X. The terminal is the board's serial
console, so Ctrl-C goes to the guest and does nothing. If the sequence does not reach
QEMU, ``pkill qemu-system-arm`` from another terminal ends it.
