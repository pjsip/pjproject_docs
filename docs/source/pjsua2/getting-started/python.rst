Getting Started with PJSUA2 in Python
=====================================

PJSUA2's Python module, ``pjsua2``, is generated with SWIG from the C++ API, so a Python
application uses the same classes, methods and fields as the C++ one. This page links to
the instructions for building the module, and shows a first PJSUA2 program in Python, how
to register with a SIP server, and what is specific to Python.

.. contents:: Table of Contents
    :depth: 2


Building the Python module
--------------------------

To build and install the ``pjsua2`` module, see :doc:`/get-started/pjsua2-bindings/python`.


A first program
---------------

This is the PJSUA2 program in Python: it creates the library, a UDP transport and an
account with the transport's address, calls that address, answers the call, talks for one
second and hangs up. It uses the default sound device and needs no SIP server. Unlike the
C++ version, it has no worker thread: the library's events, and the callbacks, run in the
main thread, in ``poll()``.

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
       ep_cfg.logConfig.consoleLevel = 3       # the default, 4, is very detailed
       ep.libInit(ep_cfg)

       # A UDP transport on a port chosen by the system
       tp_cfg = pj.TransportConfig()
       tp_cfg.port = 0
       tp_id = ep.transportCreate(pj.PJSIP_TRANSPORT_UDP, tp_cfg)

       ep.libStart()

       # An account with no registration, whose URI is the transport's address
       tp_info = ep.transportGetInfo(tp_id)
       acc = MyAccount()
       acc_cfg = pj.AccountConfig()
       acc_cfg.idUri = "sip:" + tp_info.localName
       acc.create(acc_cfg)

       # Call our own address, audio only, talk for a second, hang up
       call = MyCall(acc)
       calls.append(call)
       prm = pj.CallOpParam(True)
       prm.opt.videoCount = 0
       prm.opt.textCount = 0
       call.makeCall(acc_cfg.idUri, prm)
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

The output, with the library's console log at level 3:

.. code-block:: text

   18:05:14.040         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   18:05:14.041         sip_endpoint.c  .Creating endpoint instance...
   18:05:14.041                  pjlib  .select() I/O Queue created (0x5da404431c38)
   18:05:14.041         sip_endpoint.c  .Module "mod-msg-print" registered
   18:05:14.041        sip_transport.c  .Transport manager created.
   18:05:14.041           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   18:05:14.202           pjsua_core.c  .pjsua version 2.18-dev for Linux-7.0.0.44/x86_64/glibc-2.39 initialized
   Call 0 (outgoing): CALLING
   Call 1 (incoming): INCOMING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   18:05:15.267          pjsua_media.c  ...  [CONFIRMED] To: sip:192.168.1.19;tag=77faacff-1f3d-4e10-9ecf-dd8df4ea4f7d
       Call time: 00h:00m:01s, 1st res in 4 ms, conn in 5ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4002
          SRTP status: Not active Crypto-suite: 
          RX pt=96, last update:00h:00m:00.748s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.3Kbps/27.5Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.125   0.312   0.312   0.101
          TX pt=96, ptime=20, last update:00h:00m:00.749s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.3Kbps/27.5Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev 
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.000   0.000   0.000   0.000
          RTT msec      :   0.000   0.000   0.000   0.000   0.000
   Call 0 (outgoing): DISCONNECTED
   18:05:15.267          pjsua_media.c  ...  [CONFIRMED] To: <sip:192.168.1.19>;tag=b3127b6f-c3c7-4b3d-8ef2-99ab89a3915a
       Call time: 00h:00m:01s, 1st res in 2 ms, conn in 3ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4000
          SRTP status: Not active Crypto-suite: 
          RX pt=96, last update:00h:00m:00.749s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.3Kbps/27.5Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.094   0.187   0.187   0.059
          TX pt=96, ptime=20, last update:00h:00m:00.000s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.3Kbps/27.5Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev 
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.125   0.312   0.312   0.152
          RTT msec      :   0.076   0.117   0.198   0.076   0.057
   Call 1 (incoming): DISCONNECTED
   18:05:16.289                timer.c  .Dumping timer heap:
   18:05:16.289                timer.c  .  Cur size: 0 entries, max: 3070

As in the C++ version, PJSUA-LIB logs its start and a report of each call when the call
ends.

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
