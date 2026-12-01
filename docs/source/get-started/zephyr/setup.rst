.. Converted from pjproject README_Zephyr.md, sections "1. Install Zephyr and get
   pjproject" and "2. Configure". The README is the master copy: change it first,
   then port the change here. Mapping: sync/upstream-docs.toml.

Installing Zephyr and Configuring PJSIP for Zephyr
==================================================

.. include:: availability.txt

This page sets up a Zephyr workspace and SDK, gets pjproject, and configures it for
a first build. It is part of the :doc:`PJSIP on Zephyr RTOS <index>` guide.

.. contents:: Table of Contents
    :depth: 2


Install Zephyr and get pjproject
--------------------------------

If you already have a working Zephyr workspace and SDK, skip to
:ref:`zephyr_get_pjproject` at the end of this section. Otherwise follow the
`Zephyr Getting Started Guide <https://docs.zephyrproject.org/latest/develop/getting_started/index.html>`__;
the steps below are its Ubuntu version, condensed, with one addition: the workspace
can be created from pjproject's own manifest instead of Zephyr's.

Host tools
~~~~~~~~~~

Install the host tools (Ubuntu 24.04 or later):

.. code-block:: shell

   sudo apt install --no-install-recommends git cmake ninja-build gperf \
     ccache dfu-util device-tree-compiler wget python3-dev python3-venv python3-tk \
     xz-utils file make gcc gcc-multilib g++-multilib libsdl2-dev libmagic1

Zephyr needs CMake 3.28 or later and Python 3.12. Check with ``cmake --version`` and
``python3 --version``.

Create the workspace
~~~~~~~~~~~~~~~~~~~~

The workspace holds Zephyr, its modules and ``west``, Zephyr's tool, which lives in a
Python virtual environment. This guide uses ``~/zephyrproject``; substitute your own
path. Create the environment first:

.. code-block:: shell

   python3 -m venv ~/zephyrproject/.venv
   source ~/zephyrproject/.venv/bin/activate
   pip install west

Then fill the workspace in one of two ways. Pick one:

- A standard Zephyr workspace, as in Zephyr's guide: Zephyr at the release you choose,
  with all its modules, and pjproject cloned separately under
  :ref:`zephyr_get_pjproject` below. The choice when the workspace serves other
  applications too.
- A workspace from pjproject's manifest: Zephyr pinned to 4.5.0 with only the six
  modules the port's targets need, and pjproject inside the workspace as its manifest
  repository. Smaller, and what CI builds from.

A standard Zephyr workspace
```````````````````````````

.. code-block:: shell

   west init -m https://github.com/zephyrproject-rtos/zephyr ~/zephyrproject
   cd ~/zephyrproject
   west update
   west packages pip --install
   west zephyr-export

``west update`` downloads Zephyr's modules and takes a while. Which Zephyr release:

- Zephyr 4.5 is the release the port is tested on, in CI on every change
  (:doc:`test-suites`). To check it out, add ``--mr v4.5.0`` to the ``west init``
  command.
- Zephyr 4.4.2 was checked by hand: everything builds and pjlib-test passes, except the
  TLS overlay, which sizes Mbed TLS's record buffers with
  ``CONFIG_MBEDTLS_SSL_IN_CONTENT_LEN`` and ``_OUT_CONTENT_LEN``, names 4.4 does not
  have. There set ``CONFIG_MBEDTLS_SSL_MAX_CONTENT_LEN=16384`` instead, at 12 KB more
  RAM.
- Zephyr 4.3 and older ship Mbed TLS 3.6 rather than 4.x. pjproject's TLS backend works
  with both, so they may well work, but they are not tested.

A workspace from pjproject's manifest
`````````````````````````````````````

The manifest is :source:`west.yml` at the root of pjproject. ``west init`` clones
pjproject to ``~/zephyrproject/pjproject`` and ``west update`` fetches Zephyr 4.5.0 and
the six modules next to it:

.. code-block:: shell

   west init -m https://github.com/pjsip/pjproject ~/zephyrproject
   cd ~/zephyrproject
   west update
   west packages pip --install
   west zephyr-export

With this workspace there is nothing to clone under :ref:`zephyr_get_pjproject`; only
set ``PJ_DIR`` there to ``~/zephyrproject/pjproject``.

Install the Zephyr SDK
~~~~~~~~~~~~~~~~~~~~~~

The SDK has the cross compilers and a QEMU that knows the MPS2 boards:

.. code-block:: shell

   cd ~/zephyrproject/zephyr
   west sdk install

Add ``-t arm-zephyr-eabi`` to install only the Arm toolchain. The SDK is installed
under your home directory (for example ``~/zephyr-sdk-1.0.1``) and registers itself
with CMake, so no environment variable is needed.

Every time you open a new terminal to work with Zephyr, activate the virtual
environment again:

.. code-block:: shell

   source ~/zephyrproject/.venv/bin/activate

.. _zephyr_get_pjproject:

Get pjproject
~~~~~~~~~~~~~

With a standard Zephyr workspace, clone pjproject anywhere; it does not need to be
inside the workspace:

.. code-block:: shell

   git clone https://github.com/pjsip/pjproject.git ~/pjproject
   export PJ_DIR=~/pjproject

With a workspace from pjproject's manifest, pjproject is already there:
``export PJ_DIR=~/zephyrproject/pjproject``.

The rest of this guide refers to that location as ``$PJ_DIR``; set the variable in
every shell you run the commands from. No ``./configure`` or ``make`` is needed: the
Zephyr build compiles pjproject from source as part of the application.


Configure
---------

Two kinds of settings shape a build. pjproject's own compile-time settings, which
codecs, how much logging, pool and queue sizes, are in ``config_site.h`` as on every
other platform. Zephyr, the sample and the few things the build has to know about
pjproject (threads, TLS, floating point) are
`Kconfig <https://docs.zephyrproject.org/latest/build/kconfig/index.html>`__ options.
:doc:`configuration` is the reference for both; this section is what you need before
the first build.

config_site.h
~~~~~~~~~~~~~

pjproject's compile-time settings are in ``pjlib/include/pj/config_site.h`` in the
pjproject tree, the same file every pjproject build reads. The file is not part of the
repository: create it, and for Zephyr it must select the Zephyr preset:

.. code-block:: shell

   cat > $PJ_DIR/pjlib/include/pj/config_site.h <<'EOF'
   #ifdef __ZEPHYR__
   #   define PJ_CONFIG_ZEPHYR 1
   #   include <pj/config_site_sample.h>
   #endif
   EOF

This is enough for the sample. The ``#ifdef`` keeps the preset out of a host build of
the same tree, which :doc:`native-sim` needs for the pjsua that calls the sample: the
Zephyr toolchain defines ``__ZEPHYR__``, the host compiler does not. The preset in
:source:`config_site_sample.h <pjlib/include/pj/config_site_sample.h>` sizes pjproject
for a small endpoint and says why for each setting; :doc:`configuration` says how to
change any of it in the same file. The build stops with a message if
``config_site.h`` is missing or does not define ``PJ_CONFIG_ZEPHYR``.

Kconfig
~~~~~~~

`Kconfig <https://docs.zephyrproject.org/latest/build/kconfig/index.html>`__
configures Zephyr, the sample and the pjproject module, like any Zephyr application.
The sample's :source:`prj.conf <zephyr/samples/embedded_ua/prj.conf>` is a complete,
commented configuration that works as is; the overlays
:source:`overlay-threads.conf <zephyr/samples/embedded_ua/overlay-threads.conf>` and
:source:`overlay-tls.conf <zephyr/samples/embedded_ua/overlay-tls.conf>` in the same
directory add threads and TLS, applied with ``-DEXTRA_CONF_FILE=``. Any option can also
be given on the ``west build`` command line after ``--``, as the examples in
:doc:`native-sim` do; everything after ``--`` goes to CMake.

The examples that register with a SIP server take its address from a shell variable.
Set it once, to the address of your server:

.. code-block:: shell

   export SIP_SERVER=192.168.1.19

The interactive menu needs a build directory. The first ``west build`` creates one from
the sample's source directory and the board; the directory remembers both, and
``west build`` run inside it reuses them together with whatever the menu saved. Keep
the build directories in a folder of their own inside the workspace, apart from
Zephyr's; ``west`` works from any directory under the workspace:

.. code-block:: shell

   mkdir -p ~/zephyrproject/mypjproject
   cd ~/zephyrproject/mypjproject
   west build -b native_sim/native/64 -d build-native $PJ_DIR/zephyr/samples/embedded_ua -t menuconfig

This configures the ``build-native`` build directory and opens the whole config tree as
a menu (``-t guiconfig`` opens a window instead).

Once the directory exists, work from inside it (or use ``-d`` to work from outside it),
and the same command serve every build directory in this guide:

.. code-block:: shell

   cd build-native
   west build -t menuconfig

pjproject's options are under "Modules" then "pjproject". The sample's own options are
in the "embedded_ua" menu at the top level. Zephyr's networking, stack and heap sizes
are in their usual places. What menuconfig saves goes into the build directory's
``.config`` only, and a pristine build (``-p always``) starts from ``prj.conf`` again;
to keep a setting, put it in ``prj.conf`` or give it after ``--``.
