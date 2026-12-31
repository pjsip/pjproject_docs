Getting Started with PJSUA2 in Python
=====================================

PJSUA2's Python module, ``pjsua2``, is generated with SWIG from the C++ API, so a Python
application uses the same classes, methods and fields as the C++ one. This page builds the
module, and shows a first PJSUA2 program in Python, how to register with a SIP server,
and what is specific to Python.

.. contents:: Table of Contents
    :depth: 2


Building the Python module
--------------------------

This section builds the ``pjsua2`` module with SWIG, with GNU make or CMake, on Linux,
macOS, or Windows with MinGW-w64. The module has two parts: ``pjsua2.py``, which SWIG
generates from the C++ API, and the extension module ``_pjsua2`` that it imports, which
holds PJSIP.


Requirements
~~~~~~~~~~~~

- SWIG and the Python development files. On Debian and Ubuntu:

  .. code-block:: shell

     sudo apt-get install swig python3-dev

  On macOS, with `Homebrew <https://brew.sh/>`__ (Python's own installer and Homebrew's
  Python both include the development files):

  .. code-block:: shell

     brew install swig

  On Windows, in MinGW-w64 with MSYS2, in the UCRT64 environment that
  :doc:`/get-started/windows/mingw` uses:

  .. code-block:: shell

     pacman -S mingw-w64-ucrt-x86_64-swig mingw-w64-ucrt-x86_64-python \
               mingw-w64-ucrt-x86_64-python-setuptools

  .. note::
     ``pacman -S swig python python-setuptools`` does not work: without the prefix,
     pacman installs the packages of the MSYS environment, whose Python is built for the
     MSYS run-time (a POSIX layer, like Cygwin), not as a native Windows program. PJSIP
     and the module are built with MinGW-w64 as native Windows code, which only the
     UCRT64 Python can load.

     Build and use the module with the UCRT64 Python, ``python3`` in the UCRT64 shell,
     and not with a Python from python.org either: a module built with MinGW-w64 does
     not load in it.

  For other platforms, see https://www.swig.org/download.html.

- With GNU make and Python 3.12 or later, the ``setuptools`` package, since Python no
  longer includes ``distutils``; without it, ``make`` stops with "No module named
  'distutils'". Install it in a virtualenv, as shown below. The CMake build does not need
  it.

- PJSIP built for the platform (see :doc:`/get-started/guidelines-platform`). With GNU
  make, build it with ``-fPIC``: ``./configure CFLAGS=-fPIC``, or
  ``export CFLAGS += -fPIC`` in ``user.mak``; after changing it, rebuild from clean
  (``make clean``, then ``make``). CMake builds position-independent
  code by itself when a binding is enabled. On Windows, use MinGW-w64 (see
  :doc:`/get-started/windows/mingw`).

The GNU make and CMake builds were tested on Linux (Ubuntu 24.04) with SWIG 4.2 and
Python 3.12, without ``make install``, on an Intel Mac (macOS 26) with SWIG 4.5 and
Python 3.15, and on Windows 10 with MSYS2 UCRT64, SWIG 4.5 and Python 3.14.


With GNU make
~~~~~~~~~~~~~

.. code-block:: shell

   cd pjsip-apps/src/swig/python
   make
   make install

This installs the module in the user's ``site-packages`` directory. In a
**virtualenv**, run ``python setup.py install`` instead of ``make install``:

.. code-block:: shell

   python3 -m venv ~/pjsua2-venv
   . ~/pjsua2-venv/bin/activate
   pip install setuptools
   cd pjsip-apps/src/swig/python
   make
   python setup.py install


With CMake
~~~~~~~~~~

Turn on ``PJ_BUILD_SWIG_PYTHON`` when configuring PJSIP (see
:doc:`/get-started/build-systems/cmake/build_instructions` and :doc:`/get-started/build-systems/cmake/options`); it
is not available for Android and iOS:

.. code-block:: shell

   cmake -S . -B cmake-build -DPJ_BUILD_SWIG_PYTHON=ON
   cmake --build cmake-build

CMake builds the module for the first Python 3 it finds, which needs its development
files; to choose another one, add ``-DPython3_EXECUTABLE=/path/to/python3``. Give it
when first configuring the build directory, or with ``--fresh``: changing it in an
existing one fails. On Windows, CMake prefers a Python installed from python.org to the
one in the ``PATH``; in the UCRT64 shell, add ``-DPython3_EXECUTABLE=$(which python3)``
so that the module is built for MSYS2's Python. The module
is in ``cmake-build/pjsip-apps/src/swig/python``: ``pjsua2.py`` and the extension, such as
``_pjsua2.cpython-312-x86_64-linux-gnu.so``. It is used from there, without installing
it:

.. code-block:: shell

   PYTHONPATH=cmake-build/pjsip-apps/src/swig/python python3 myapp.py


Checking that the module loads
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: shell

   $ python3 -c "import pjsua2"

No output means that the module loads. A ``ModuleNotFoundError`` means that Python
does not find it: install it, or add its directory to ``PYTHONPATH``.


A first program
---------------

This is the PJSUA2 program in Python: it creates the library, a UDP transport on port
50060 and an account, calls its own address, ``sip:127.0.0.1:50060``, answers the call,
talks for one second and hangs up. It uses the default sound device and needs no SIP
server. Unlike the C++ version, it has no worker thread: the library's events, and the
callbacks, run in the main thread, in ``poll()``.

.. code-block:: python

   import sys
   import time
   import pjsua2 as pj

   # Python keeps a call object alive only while something refers to it
   calls = []
   disconnected = 0


   class MyCall(pj.Call):
       def onCallState(self, prm):
           global disconnected
           ci = self.getInfo()
           role = "outgoing" if ci.role == pj.PJSIP_ROLE_UAC else "incoming"
           print(f"Call {ci.id} ({role}): {ci.stateText}")
           if ci.state == pj.PJSIP_INV_STATE_DISCONNECTED:
               # The call is no longer valid once this callback returns
               disconnected += 1
               calls.remove(self)

       # Connect the call's audio to the sound device when media is active
       def onCallMediaState(self, prm):
           ci = self.getInfo()
           mgr = pj.Endpoint.instance().audDevManager()
           for i, mi in enumerate(ci.media):
               if (mi.type == pj.PJMEDIA_TYPE_AUDIO and
                       mi.status == pj.PJSUA_CALL_MEDIA_ACTIVE):
                   aud_med = self.getAudioMedia(i)
                   aud_med.startTransmit(mgr.getPlaybackDevMedia())
                   mgr.getCaptureDevMedia().startTransmit(aud_med)


   class MyAccount(pj.Account):
       # Answer every incoming call
       def onIncomingCall(self, iprm):
           call = MyCall(self, iprm.callId)
           calls.append(call)
           prm = pj.CallOpParam()
           prm.statusCode = pj.PJSIP_SC_OK
           call.answer(prm)


   def poll(ep, seconds, until=lambda: False):
       """Run the library's events for some time, or until a condition holds"""
       end = time.time() + seconds
       while time.time() < end and not until():
           ep.libHandleEvents(10)


   def main():
       ep = pj.Endpoint()
       ep.libCreate()

       # No worker thread: the callbacks run in poll(), in this thread
       ep_cfg = pj.EpConfig()
       ep_cfg.uaConfig.threadCnt = 0
       ep_cfg.uaConfig.mainThreadOnly = True
       # Short output for the sample; the default, 4, aids troubleshooting
       ep_cfg.logConfig.consoleLevel = 2
       ep.libInit(ep_cfg)

       # A UDP transport on port 50060
       tp_cfg = pj.TransportConfig()
       tp_cfg.port = 50060
       ep.transportCreate(pj.PJSIP_TRANSPORT_UDP, tp_cfg)

       ep.libStart()

       # A local account, with no registration
       acc = MyAccount()
       acc_cfg = pj.AccountConfig()
       acc_cfg.idUri = "sip:127.0.0.1:50060"
       acc.create(acc_cfg)

       # Call our own address, audio only, talk for a second, hang up
       call = MyCall(acc)
       calls.append(call)
       prm = pj.CallOpParam(True)
       prm.opt.videoCount = 0
       prm.opt.textCount = 0
       call.makeCall("sip:127.0.0.1:50060", prm)
       del call

       poll(ep, 5, until=lambda: len(calls) == 2 and
            all(c.getInfo().state == pj.PJSIP_INV_STATE_CONFIRMED
                for c in calls))
       poll(ep, 1)
       ep.hangupAllCalls()
       poll(ep, 5, until=lambda: disconnected == 2)

       # Destroy the library first: it ends what is left of the calls and the
       # account. Then the objects can go.
       ep.libDestroy()
       del acc


   if __name__ == "__main__":
       try:
           main()
       except pj.Error as err:
           print("Error:", err.info())
           sys.exit(1)

The output, with the library's console log at level 2:

.. code-block:: text

   07:30:29.501         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   07:30:29.502         sip_endpoint.c  .Creating endpoint instance...
   07:30:29.502                  pjlib  .select() I/O Queue created (0x63f0920da838)
   07:30:29.502         sip_endpoint.c  .Module "mod-msg-print" registered
   07:30:29.502        sip_transport.c  .Transport manager created.
   07:30:29.502           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0 (outgoing): CALLING
   Call 1 (incoming): INCOMING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   Call 0 (outgoing): DISCONNECTED
   Call 1 (incoming): DISCONNECTED

As in the C++ version, the library's lines are logged by
:cpp:any:`pj::Endpoint::libCreate()`, before the log level is applied, and the program's
first two lines, ``CALLING`` and ``INCOMING``, can come in either order.

How it works:

- The classes are those of the C++ API, in the ``pjsua2`` module: ``pj.Endpoint``,
  ``pj.Account``, ``pj.Call``, and the settings classes, whose fields are attributes.
  Constants such as ``pj.PJSIP_INV_STATE_DISCONNECTED`` are module attributes.
- ``MyAccount`` and ``MyCall`` subclass ``pj.Account`` and ``pj.Call`` and override their
  callbacks, as in C++.
- :cpp:any:`pj::UaConfig::threadCnt` is 0, so the library has no worker thread and
  ``poll()`` runs its events with :cpp:any:`pj::Endpoint::libHandleEvents()`;
  :cpp:any:`pj::UaConfig::mainThreadOnly` sends the callbacks from the media threads to
  the main thread too.
- The ``calls`` list keeps the call objects alive: Python would delete an object that
  nothing refers to, and with it the call. A call removes itself from the list when it is
  disconnected.
- :cpp:any:`pj::Endpoint::libDestroy()` is called before the account object is deleted,
  to end what is left of the calls, whose BYE transactions may still be running.

Errors are raised as ``pj.Error`` exceptions, with the fields of :cpp:any:`pj::Error`
(``status``, ``title``, ``reason``) and its ``info()`` method.


Registering with a SIP server
-----------------------------

To register with a SIP server, give the account its SIP URI, the registrar and the
credentials, and override ``onRegState()`` to learn the result:

.. code-block:: python

   class MyAccount(pj.Account):
       def onRegState(self, prm):
           ai = self.getInfo()
           print("Registered:" if ai.regIsActive else "Unregistered:",
                 prm.code, prm.reason)

   acc_cfg = pj.AccountConfig()
   acc_cfg.idUri = "sip:alice@example.com"
   acc_cfg.regConfig.registrarUri = "sip:example.com"
   acc_cfg.sipConfig.authCreds.append(
       pj.AuthCredInfo("digest", "*", "alice", 0, "secret"))
   acc.create(acc_cfg)

The account registers when it is created, refreshes the registration, and unregisters
when it is deleted. See :doc:`/pjsua2/using/account` for the account settings.


What is specific to Python
--------------------------

- **Run the library from the main thread.** Python does not like being called from
  threads it did not create, so set :cpp:any:`pj::UaConfig::threadCnt` to 0 and
  :cpp:any:`pj::UaConfig::mainThreadOnly` to ``True``, and call
  :cpp:any:`pj::Endpoint::libHandleEvents()` regularly, from the application's main loop
  or a timer of its GUI toolkit. The callbacks then run in that thread.
- **Keep references to the objects.** Python deletes an object when nothing refers to
  it, and deleting a PJSUA2 object deletes what it stands for: an account, a call, a
  player. Keep the objects in variables or containers for as long as they are needed,
  and drop the reference to a call when it is disconnected.
- **Destroy the library explicitly** with :cpp:any:`pj::Endpoint::libDestroy()`, before
  the objects it uses are deleted.
- **Errors are exceptions**: catch ``pj.Error``.

The module's sample applications, a test program and a GUI user agent with Tkinter, are
listed in :doc:`/api/pjsua2/samples`. Next, :doc:`/pjsua2/concepts/index` explains the
classes and rules that this program relies on.
