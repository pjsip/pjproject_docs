Getting Started with PJSUA2 in C++
==================================

PJSUA2 is a C++ library, and C++ is the language its API is written in: the other
languages use the same classes through bindings. This page shows a first PJSUA2 program
in C++, how to register with a SIP server, how to build an application, and what is
specific to C++. To build PJSIP, which includes the PJSUA2 library, see
:doc:`/get-started/building` for your platform.

.. contents:: Table of Contents
    :depth: 2


A first program
---------------

This program creates the library, a UDP transport on port 50060 and an account, calls its
own address, ``sip:127.0.0.1:50060``, answers the call, talks for one second and hangs
up. It uses the default sound device and needs no SIP server. Port 50060 is used instead
of SIP's standard port, 5060, which another SIP application on the machine may be using. The call is audio only: by default a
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
           /* Short output for the sample; the default, 4, aids troubleshooting */
           ep_cfg.logConfig.consoleLevel = 2;
           ep.libInit(ep_cfg);

           /* A UDP transport on port 50060 */
           TransportConfig tp_cfg;
           tp_cfg.port = 50060;
           ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           ep.libStart();

           /* A local account, with no registration */
           MyAccount acc;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:127.0.0.1:50060";
           acc.create(acc_cfg);

           /* Call our own address, audio only, talk for a second, hang up */
           MyCall *call = new MyCall(acc);
           CallOpParam prm(true);
           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           try {
               call->makeCall("sip:127.0.0.1:50060", prm);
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

The output, with the library's console log at level 2:

.. code-block:: text

   07:30:15.060         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   07:30:15.060         sip_endpoint.c  .Creating endpoint instance...
   07:30:15.060                  pjlib  .select() I/O Queue created (0x5fe7cec24218)
   07:30:15.060         sip_endpoint.c  .Module "mod-msg-print" registered
   07:30:15.060        sip_transport.c  .Transport manager created.
   07:30:15.060           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0 (outgoing): CALLING
   Call 1 (incoming): INCOMING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   Call 0 (outgoing): DISCONNECTED
   Call 1 (incoming): DISCONNECTED

The library's lines at the top are logged by :cpp:any:`pj::Endpoint::libCreate()`,
before :cpp:any:`pj::Endpoint::libInit()` applies the log level; the rest are the
program's own. The first two of these can come in either order: the outgoing call's
``CALLING`` is reported in the thread that calls ``makeCall()``, here the main thread, and
the incoming call's ``INCOMING`` in the library's worker thread, which can receive the
INVITE first. At the default log level, 4, PJSUA-LIB also logs every SIP message and a
report of each call when the call ends: the codec of each stream, and the packets, loss,
jitter and round-trip time in each direction. These help in troubleshooting; see
:doc:`/pjsua2/using/logging` and :doc:`/pjsua2/using/call-quality`.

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
program that does this; it is built with PJSIP, in ``pjsip-apps/bin/samples/<target>/``
(with CMake, in ``<build-dir>/pjsip-apps/bin/samples/``). See
:doc:`/pjsua2/using/account` for the account settings.


Building and linking
--------------------

PJSUA2 requires C++11 or later, both to build the library and to compile an application
that uses it. Current compilers default to a later standard; with one that defaults to
an older standard, add ``-std=c++11`` (or a later one) to the compiler flags.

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
  ``Pj::pjsua2`` target; see :doc:`/get-started/build-systems/cmake/using`.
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
