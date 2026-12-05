Using PJSUA2 in C++
===================

This page shows a first PJSUA2 program in C++. To build PJSIP, which includes the PJSUA2
C++ library, see :doc:`Get Started </get-started/getting>` for your platform.

.. PLACEHOLDER: partly written

.. note::

   **To be written.** This page will also cover compiling and linking a C++ application
   with PJSUA2 with CMake and Visual Studio.

Hello World
-----------
Below is a sample application that initializes the library, creates an account, 
registers to our pjsip.org SIP server, and quit.

.. code-block:: c++
    
  #include <pjsua2.hpp>
  #include <iostream>
  
  using namespace pj;
  
  // Subclass to extend the Account and get notifications etc.
  class MyAccount : public Account {
  public:
      virtual void onRegState(OnRegStateParam &prm) {
          AccountInfo ai = getInfo();
          std::cout << (ai.regIsActive? "*** Register:" : "*** Unregister:")
                    << " code=" << prm.code << std::endl;
      }
  };

  int main()
  {
      Endpoint ep;
      
      ep.libCreate();
      
      // Initialize endpoint
      EpConfig ep_cfg;
      ep.libInit( ep_cfg );
      
      // Create SIP transport. Error handling sample is shown
      TransportConfig tcfg;
      tcfg.port = 5060;
      try {
          ep.transportCreate(PJSIP_TRANSPORT_UDP, tcfg);
      } catch (Error &err) {
          std::cout << err.info() << std::endl;
          return 1;
      }
      
      // Start the library (worker threads etc)
      ep.libStart();
      std::cout << "*** PJSUA2 STARTED ***" << std::endl;
      
      // Configure an AccountConfig
      AccountConfig acfg;
      acfg.idUri = "sip:test@sip.pjsip.org";
      acfg.regConfig.registrarUri = "sip:sip.pjsip.org";
      AuthCredInfo cred("digest", "*", "test", 0, "secret");
      acfg.sipConfig.authCreds.push_back( cred );
      
      // Create the account
      MyAccount *acc = new MyAccount;
      acc->create(acfg);
      
      // Here we don't have anything else to do..
      pj_thread_sleep(10000);
      
      // Delete the account. This will unregister from server
      delete acc;
      
      // This will implicitly shutdown the library
      return 0;
  }

.. tip::

  View this file: :source:`pjsip-apps/src/samples/pjsua2_hello_reg.cpp`

The C++ sample app above is built along with standard build, you can run the executable
from ``pjsip-apps/bin/samples/..`` directory.


Building and linking
--------------------

PJSUA2 is built with the rest of PJSIP; follow the steps for your target platform in the
Get Started section, starting from :doc:`/get-started/guidelines-platform`. With the GNU
build, the library is ``libpjsua2-<target>.a`` in ``pjsip/lib``, linked before
PJSUA-LIB and the rest of PJSIP's libraries, and with the C++ standard library.
pkg-config (``libpjproject``) gives the flags; with the GNU build, an application's
Makefile can also include ``build.mak`` from the top of the source tree and use its
``PJ_CXXFLAGS``, ``PJ_LDXXFLAGS`` and ``PJ_LDXXLIBS``.


A complete call
---------------

This program does what the :doc:`PJSUA-LIB example </api/pjsua-lib/using>` does, with
the C++ API: it creates a UDP transport on 127.0.0.1 and an account for it, calls its
own address, answers the call, talks for one second and hangs up. It uses the null
sound device, so it needs no sound card, no SIP server and no network beyond the
loopback interface. The call is audio only.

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
           ep_cfg.logConfig.consoleLevel = 2;      /* warnings and errors */
           ep.libInit(ep_cfg);

           /* A UDP transport on 127.0.0.1, on a port chosen by the system */
           TransportConfig tp_cfg;
           tp_cfg.port = 0;
           tp_cfg.boundAddress = "127.0.0.1";
           TransportId tp_id = ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           /* No sound device is used: the null device provides the clock */
           ep.audDevManager().setNullDev();
           ep.libStart();

           /* An account on the transport, with no registration */
           MyAccount acc;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:127.0.0.1";
           acc_cfg.sipConfig.transportId = tp_id;
           acc.create(acc_cfg);

           /* Call our own address, audio only, talk for a second, hang up */
           TransportInfo tp_info = ep.transportGetInfo(tp_id);
           MyCall *call = new MyCall(acc);
           CallOpParam prm(true);
           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           try {
               call->makeCall("sip:" + tp_info.localName, prm);
           } catch (Error &) {
               delete call;
               throw;
           }

           if (wait_for(PJSIP_INV_STATE_CONFIRMED)) {
               pj_thread_sleep(1000);
               ep.hangupAllCalls();
           }

           /* PJSUA-LIB frees a call after its onCallState() returns: wait for
            * both ends of the call to be freed before the account is deleted
            */
           for (int i = 0; i < 500 && pjsua_call_get_count() > 0; ++i)
               pj_thread_sleep(10);
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

The output, with the library's console log set to warnings and errors after
:cpp:any:`pj::Endpoint::libInit()`:

.. code-block:: text

   08:15:20.206         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   08:15:20.206         sip_endpoint.c  .Creating endpoint instance...
   08:15:20.207                  pjlib  .select() I/O Queue created (0x562f36356f28)
   08:15:20.207         sip_endpoint.c  .Module "mod-msg-print" registered
   08:15:20.207        sip_transport.c  .Transport manager created.
   08:15:20.207           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0 (outgoing): CALLING
   Call 1 (incoming): INCOMING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   Call 0 (outgoing): DISCONNECTED
   Call 1 (incoming): DISCONNECTED

Calls 0 and 1 are the two ends of the same call. ``MyAccount::onIncomingCall()`` creates
the object of the incoming call, and each call deletes itself when it is disconnected.
PJSUA-LIB frees a call only after its :cpp:any:`pj::Call::onCallState()` returns, so
``main()`` waits for the call count to drop to zero before the account goes out of
scope. Used here: :cpp:any:`pj::Endpoint::libCreate()`,
:cpp:any:`pj::Endpoint::libInit()`, :cpp:any:`pj::Endpoint::transportCreate()`,
:cpp:any:`pj::AudDevManager::setNullDev()`, :cpp:any:`pj::Endpoint::libStart()`,
:cpp:any:`pj::Account::create()`, :cpp:any:`pj::Call::makeCall()`,
:cpp:any:`pj::Call::answer()`, :cpp:any:`pj::AudioMedia::startTransmit()` and
:cpp:any:`pj::Endpoint::hangupAllCalls()`. For a fuller C++ sample, see
``pjsua2_demo.cpp`` in :doc:`/api/pjsua2/samples`.
