Getting Started with PJSUA2 in C++
==================================

PJSUA2 is a C++ library, and C++ is the language its API is written in: the other
languages use the same classes through bindings. This page shows a first PJSUA2 program
in C++, how to register with a SIP server, how to build an application, and what is
specific to C++. To build PJSIP, which includes the PJSUA2 library, see :doc:`Get Started
</get-started/getting>` for your platform.

.. contents:: Table of Contents
    :depth: 2


A first program
---------------

This program creates the library, a UDP transport and an account with the transport's
address, calls that address, answers the call, talks for one second and hangs up. It uses
the default sound device and needs no SIP server. The call is audio only: by default a
call also offers a video stream, when video is enabled in the build, and a real-time text
stream.

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <iostream>

   using namespace pj;

   /* State of the outgoing call, set by its onCallState() */
   static volatile pjsip_inv_state out_state = PJSIP_INV_STATE_NULL;

   class MyCall : public Call
   {
   public:
       MyCall(Account &acc, int call_id = PJSUA_INVALID_ID)
       : Call(acc, call_id)
       {}

       void onCallState(OnCallStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();
           bool outgoing = (ci.role == PJSIP_ROLE_UAC);

           std::cout << "Call " << ci.id << " ("
                     << (outgoing ? "outgoing" : "incoming") << "): "
                     << ci.stateText << std::endl;
           if (outgoing)
               out_state = ci.state;

           /* The call is no longer valid once this callback returns */
           if (ci.state == PJSIP_INV_STATE_DISCONNECTED)
               delete this;
       }

       /* Connect the call's audio to the sound device when media is active */
       void onCallMediaState(OnCallMediaStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();
           AudDevManager &mgr = Endpoint::instance().audDevManager();

           for (unsigned i = 0; i < ci.media.size(); ++i) {
               if (ci.media[i].type == PJMEDIA_TYPE_AUDIO &&
                   ci.media[i].status == PJSUA_CALL_MEDIA_ACTIVE)
               {
                   AudioMedia aud_med = getAudioMedia(i);
                   aud_med.startTransmit(mgr.getPlaybackDevMedia());
                   mgr.getCaptureDevMedia().startTransmit(aud_med);
               }
           }
       }
   };

   class MyAccount : public Account
   {
   public:
       /* Answer every incoming call */
       void onIncomingCall(OnIncomingCallParam &iprm) override
       {
           MyCall *call = new MyCall(*this, iprm.callId);
           CallOpParam prm;

           prm.statusCode = PJSIP_SC_OK;
           call->answer(prm);
       }
   };

   /* Wait until the outgoing call reaches the state, for up to 5 seconds */
   static bool wait_for(pjsip_inv_state state)
   {
       for (int i = 0; i < 500 && out_state < state; ++i)
           pj_thread_sleep(10);
       return out_state >= state;
   }

   int main()
   {
       Endpoint ep;

       try {
           ep.libCreate();

           EpConfig ep_cfg;
           /* The default log level, 4, is very detailed */
           ep_cfg.logConfig.consoleLevel = 3;
           ep.libInit(ep_cfg);

           /* A UDP transport on a port chosen by the system */
           TransportConfig tp_cfg;
           tp_cfg.port = 0;
           TransportId tp_id = ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           ep.libStart();

           /* An account with no registration, whose URI is the transport's
            * address
            */
           TransportInfo tp_info = ep.transportGetInfo(tp_id);
           MyAccount acc;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:" + tp_info.localName;
           acc.create(acc_cfg);

           /* Call our own address, audio only, talk for a second, hang up */
           MyCall *call = new MyCall(acc);
           CallOpParam prm(true);
           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           try {
               call->makeCall(acc_cfg.idUri, prm);
           } catch (Error &) {
               delete call;
               throw;
           }

           if (wait_for(PJSIP_INV_STATE_CONFIRMED)) {
               pj_thread_sleep(1000);
               ep.hangupAllCalls();
               wait_for(PJSIP_INV_STATE_DISCONNECTED);
           }

           /* Destroy the library before the account object goes out of
            * scope: it ends what is left of the calls and the account
            */
           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

The output, with the library's console log at level 3:

.. code-block:: text

   13:41:59.350         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   13:41:59.350         sip_endpoint.c  .Creating endpoint instance...
   13:41:59.351                  pjlib  .select() I/O Queue created (0x615e55e09218)
   13:41:59.351         sip_endpoint.c  .Module "mod-msg-print" registered
   13:41:59.351        sip_transport.c  .Transport manager created.
   13:41:59.351           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   13:41:59.515           pjsua_core.c  .pjsua version 2.18-dev for Linux-7.0.0.44/x86_64/glibc-2.39 initialized
   Call 0 (outgoing): CALLING
   Call 1 (incoming): INCOMING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   13:42:00.573          pjsua_media.c  ...  [CONFIRMED] To: sip:192.168.1.19;tag=52538fae-d69e-4a00-8f98-be0877b79b78
       Call time: 00h:00m:01s, 1st res in 4 ms, conn in 4ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4002
          SRTP status: Not active Crypto-suite: 
          RX pt=96, last update:00h:00m:00.752s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.3Kbps/27.4Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.000   0.000   0.000   0.000
          TX pt=96, ptime=20, last update:00h:00m:00.752s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.3Kbps/27.4Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev 
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.000   0.000   0.000   0.000
          RTT msec      :   0.000   0.000   0.000   0.000   0.000
   Call 0 (outgoing): DISCONNECTED
   13:42:00.574          pjsua_media.c  ...  [CONFIRMED] To: <sip:192.168.1.19>;tag=56307d34-6727-4c6d-8900-00391a75f5c0
       Call time: 00h:00m:01s, 1st res in 1 ms, conn in 2ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4000
          SRTP status: Not active Crypto-suite: 
          RX pt=96, last update:00h:00m:00.753s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.2Kbps/27.4Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.000   0.000   0.000   0.000
          TX pt=96, ptime=20, last update:00h:00m:00.001s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.2Kbps/27.4Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev 
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.000   0.000   0.000   0.000
          RTT msec      :   0.274   0.297   0.320   0.274   0.023
   Call 1 (incoming): DISCONNECTED
   13:42:01.592                timer.c  .Dumping timer heap:
   13:42:01.592                timer.c  .  Cur size: 0 entries, max: 3070

Besides the program's own lines, PJSUA-LIB logs its start, and a report of each call when
the call ends: the codec of each stream, and the packets, loss, jitter and round-trip
time in each direction (see :doc:`/pjsua2/using/call-quality`). The default log level,
4, also logs every SIP message and much more; see :doc:`/pjsua2/using/logging`.

How it works:

- :cpp:any:`pj::Endpoint` is the library. :cpp:any:`pj::Endpoint::libCreate()` creates
  it, :cpp:any:`pj::Endpoint::libInit()` applies the settings in
  :cpp:any:`pj::EpConfig`, the transports are created, and
  :cpp:any:`pj::Endpoint::libStart()` starts it. See :doc:`/pjsua2/using/endpoint`.
- ``MyAccount`` and ``MyCall`` subclass :cpp:any:`pj::Account` and :cpp:any:`pj::Call`
  to receive their events: an incoming call in
  :cpp:any:`pj::Account::onIncomingCall()`, state changes in
  :cpp:any:`pj::Call::onCallState()`, and the start of the media in
  :cpp:any:`pj::Call::onCallMediaState()`. Calls 0 and 1 are the two ends of the same
  call.
- The audio of a call goes nowhere until the application connects it, here to the
  default sound device: the microphone to the call, and the call to the speaker. Both
  ends of this call use the same device, so for a second the microphone is heard in the
  speaker. See :doc:`/pjsua2/using/media_audio`. On a machine with no sound device, call
  :cpp:any:`pj::AudDevManager::setNullDev()` before
  :cpp:any:`pj::Endpoint::libStart()`.
- The callbacks run in the library's worker thread, while ``main()`` waits. Each call
  object deletes itself when the call is disconnected: the object is no longer valid
  after that callback.
- :cpp:any:`pj::Endpoint::libDestroy()` is called before the account object goes out of
  scope. It ends what is left of the calls, whose BYE transactions may still be running,
  and the account. The endpoint's destructor would also call it, but only after the
  account had been deleted.

Errors are reported as :cpp:any:`pj::Error` exceptions; for example, an invalid URI makes
:cpp:any:`pj::Call::makeCall()` throw, and the program prints the error and returns 1.


Registering with a SIP server
-----------------------------

To register with a SIP server, give the account its SIP URI, the registrar and the
credentials, instead of the local account of the first program, and override
:cpp:any:`pj::Account::onRegState()` to learn the result:

.. code-block:: c++

   class MyAccount : public Account
   {
   public:
       void onRegState(OnRegStateParam &prm) override
       {
           AccountInfo ai = getInfo();
           std::cout << (ai.regIsActive ? "Registered: " : "Unregistered: ")
                     << prm.code << " " << prm.reason << std::endl;
       }
   };

   AccountConfig acc_cfg;
   acc_cfg.idUri = "sip:alice@example.com";
   acc_cfg.regConfig.registrarUri = "sip:example.com";
   acc_cfg.sipConfig.authCreds.push_back(
       AuthCredInfo("digest", "*", "alice", 0, "secret"));
   acc.create(acc_cfg);

The account registers when it is created, refreshes the registration, and unregisters
when it is deleted. :source:`pjsip-apps/src/samples/pjsua2_hello_reg.cpp` is a complete
program that does this; it is built with PJSIP, in ``pjsip-apps/bin/samples/``. See
:doc:`/pjsua2/using/account` for the account settings.


Building and linking
--------------------

An application includes ``<pjsua2.hpp>`` and links with the PJSUA2 library, which comes
before PJSUA-LIB and the rest of PJSIP's libraries, and with the C++ standard library:

- **GNU build** (Linux, macOS, MinGW): the library is ``libpjsua2-<target>.a`` in
  ``pjsip/lib``. pkg-config (``libpjproject``) gives the flags; an application's Makefile
  can also include ``build.mak`` from the top of the source tree and use its
  ``PJ_CXXFLAGS``, ``PJ_LDXXFLAGS`` and ``PJ_LDXXLIBS``. The program above was built
  with this Makefile, where ``PJDIR`` is the top of the PJSIP source tree and the
  command line starts with a tab:

  .. code-block:: make

     include $(PJDIR)/build.mak

     pjsua2_demo: pjsua2_demo.cpp
     	$(PJ_CXX) -o $@ $< $(PJ_CXXFLAGS) $(PJ_LDXXFLAGS) $(PJ_LDXXLIBS)

- **CMake**: after ``cmake --install``, use ``find_package(Pj)`` and link the
  ``Pj::pjsua2`` target; see :doc:`/get-started/cmake/using`.
- **Visual Studio**: add PJSIP's include directories and its library directory to the
  project; see :doc:`/get-started/windows/using`.


What is specific to C++
-----------------------

- **Errors are exceptions.** Most methods throw :cpp:any:`pj::Error` when they fail;
  :cpp:any:`pj::Error::info()` describes the error. Catch it around the calls that may
  fail, and in callbacks, which must not let it escape.
- **The application owns the objects.** It creates the endpoint, accounts, calls and
  buddies, and deletes them. Delete a call when :cpp:any:`pj::Call::onCallState()`
  reports it disconnected.
- **At exit, destroy the library before deleting the accounts.** A call that was just
  hung up is reported disconnected at once, but PJSUA-LIB keeps it until the BYE request
  is answered; an account deleted in that moment still has the call, and PJSUA-LIB
  deletes it by force, with a warning. :cpp:any:`pj::Endpoint::libDestroy()` ends the
  remaining calls and waits for them, so call it first, as the program above does. See
  :doc:`/pjsua2/concepts/programming-guidelines`.
- **Callbacks run in the library's threads**, the worker thread by default. Keep them
  short, and protect the application's own data that they share with other threads.
  Threads that the application creates must be registered with
  :cpp:any:`pj::Endpoint::libRegisterThread()` before they call PJSUA2.

Next, :doc:`/pjsua2/concepts/index` explains the classes and rules that this program
relies on.
