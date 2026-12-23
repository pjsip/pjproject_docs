Handling Network Changes in PJSUA2
==================================

When the device moves to another network, as a phone does between Wi-Fi and cellular, its
IP address changes, and the registrations, connections and calls of a PJSUA2 application
stop working until the library is told. This page explains how, in C++; the other
languages use the same classes (see :ref:`each language's page <by_language>`). It applies
to the current PJSIP release; a feature added recently says which release added it. For
the details, mobile tuning and how each platform reports a change, see
:doc:`/guides/network/ip-address-change`.

.. contents:: Table of Contents
    :depth: 2


Reporting a change
------------------

PJSIP does not watch the network. The application learns of a change from the system,
and then calls :cpp:any:`pj::Endpoint::handleIpChange()` on the endpoint, ``ep``, once the
new network is up:

.. code-block:: c++

   IpChangeParam prm;
   ep.handleIpChange(prm);

The library then works through these steps, each set by an :cpp:any:`pj::IpChangeParam`
field or by the accounts' settings:

1. With ``shutdownTransport``, true by default since 2.15 (:pr:`3781`), it closes every
   TCP and TLS connection, which would otherwise wait on the old address.
2. With ``restartListener``, true by default, it restarts the transports' listeners;
   a restart that fails is tried again after ``restartLisDelay`` milliseconds, 10 by
   default (``PJSUA_TRANSPORT_RESTART_DELAY_TIME``). A listener bound to an address is
   bound to any address afterwards.
3. For each registered account on TCP or TLS whose ``shutdownTp`` is true, the default,
   it closes the account's connection.
4. Each account with a registrar registers again, with the new address in its Contact,
   when its ``contactRewriteUse`` is on, the default (see :doc:`nat-traversal`). An
   account that the application unregistered with
   :cpp:any:`pj::Account::setRegistration()` stays unregistered.
5. It updates the calls of each account: it hangs them up when ``hangupCalls`` is true,
   false by default, and otherwise sends each a re-INVITE with ``reinviteFlags``,
   ``PJSUA_CALL_REINIT_MEDIA``, ``PJSUA_CALL_UPDATE_CONTACT`` and
   ``PJSUA_CALL_UPDATE_VIA`` by default, after the registration, if any; 0 sends none.

The account settings are in its :cpp:any:`pj::AccountIpChangeConfig`
(``AccountConfig::ipChangeConfig``). ``reinvUseUpdate``, false by default, sends UPDATE
instead of re-INVITE when the other side allows it, since 2.13 (:pr:`3146`).

:cpp:any:`pj::Endpoint::onIpChangeProgress()` reports each step, with ``op``, such as
``PJSUA_IP_CHANGE_OP_RESTART_LIS`` or ``PJSUA_IP_CHANGE_OP_ACC_REINVITE_CALLS``, its
``status``, and the transport, account or call it applied to; the last one is
``PJSUA_IP_CHANGE_OP_COMPLETED``.


Other settings that depend on the network
-----------------------------------------

- DNS servers: if the application sets ``UaConfig::nameserver`` from the network's
  settings, :cpp:any:`pj::Endpoint::updateNameservers()` replaces them and discards the
  cached answers, since 2.18 (:pr:`5290`).
- STUN servers: :cpp:any:`pj::Endpoint::natUpdateStunServers()` replaces them, for
  example with servers of the new network.
- Changing an account with :cpp:any:`pj::Account::modify()` during a change registers at
  once, over the old connection. Set ``disableRegOnModify`` in the account's
  :cpp:any:`pj::AccountRegConfig` (since 2.15, :pr:`3910`), and let
  ``handleIpChange()`` register.


A program
---------

This program sets up a call, then calls ``handleIpChange()`` as an application would
when the system reports a new network, and prints each step. A real change happens on
one device; here both ends are in one program, so the callee's account, which stands
for the other device, has ``reinviteFlags`` set to 0, so that only the caller sends a
re-INVITE. It uses the classes of :doc:`call`:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>

   using namespace pj;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> media_count(0);

   static const char *op_name[] = {
       "null", "shut down transports", "restart listener",
       "shut down account transport", "update contact", "hang up calls",
       "re-INVITE calls", "completed"
   };

   class MyEndpoint : public Endpoint
   {
   public:
       /* Each step of handleIpChange(), with what it applies to */
       void onIpChangeProgress(OnIpChangeProgressParam &prm) override
       {
           std::cout << "IP change: " << op_name[prm.op];
           if (prm.op == PJSUA_IP_CHANGE_OP_RESTART_LIS)
               std::cout << ", transport " << prm.transportId;
           else if (prm.op == PJSUA_IP_CHANGE_OP_ACC_REINVITE_CALLS)
               std::cout << ", call " << prm.callId;
           else if (prm.op >= PJSUA_IP_CHANGE_OP_ACC_SHUTDOWN_TP &&
                    prm.op <= PJSUA_IP_CHANGE_OP_ACC_HANGUP_CALLS)
               std::cout << ", account " << prm.accId;
           if (prm.status != PJ_SUCCESS)
               std::cout << ", status " << prm.status;
           std::cout << std::endl;
       }
   };

   class MyCall : public Call
   {
   public:
       MyCall(Account &acc, int call_id = PJSUA_INVALID_ID)
       : Call(acc, call_id)
       { }

       void onCallState(OnCallStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();

           std::cout << "Call " << ci.id << ": " << ci.stateText << std::endl;

           /* The call is no longer valid once this callback returns */
           if (ci.state == PJSIP_INV_STATE_DISCONNECTED)
               delete this;
       }

       void onCallMediaState(OnCallMediaStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();
           AudDevManager &mgr = Endpoint::instance().audDevManager();

           for (unsigned i = 0; i < ci.media.size(); ++i) {
               if (ci.media[i].type == PJMEDIA_TYPE_AUDIO &&
                   ci.media[i].status == PJSUA_CALL_MEDIA_ACTIVE)
               {
                   std::cout << "Call " << ci.id << ": audio active" << std::endl;
                   AudioMedia aud_med = getAudioMedia(i);
                   aud_med.startTransmit(mgr.getPlaybackDevMedia());
                   mgr.getCaptureDevMedia().startTransmit(aud_med);
               }
           }
           ++media_count;
       }
   };

   class MyAccount : public Account
   {
   public:
       ~MyAccount()
       {
           shutdown();
       }

       /* Answer every incoming call */
       void onIncomingCall(OnIncomingCallParam &iprm) override
       {
           MyCall *call = new MyCall(*this, iprm.callId);
           CallOpParam prm(true);

           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           prm.statusCode = PJSIP_SC_OK;
           call->answer(prm);
       }
   };

   /* Wait up to 5 seconds for a condition that the callbacks make true */
   template <class Cond>
   static bool wait_until(Cond cond)
   {
       for (int i = 0; i < 500 && !cond(); ++i)
           pj_thread_sleep(10);
       return cond();
   }

   int main()
   {
       MyEndpoint ep;

       try {
           ep.libCreate();

           EpConfig ep_cfg;
           /* Short output for the sample; the default, 4, aids troubleshooting */
           ep_cfg.logConfig.consoleLevel = 2;
           ep.libInit(ep_cfg);

           TransportConfig tp_cfg;
           tp_cfg.port = 50060;
           ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           ep.libStart();

           /* The caller's account, which handles the network change */
           MyAccount alice;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:alice@127.0.0.1:50060";
           alice.create(acc_cfg);

           /* The callee's account: it stands for another device, whose network
            * did not change, so it sends no re-INVITE of its own
            */
           MyAccount bob;
           acc_cfg.idUri = "sip:bob@127.0.0.1:50060";
           acc_cfg.ipChangeConfig.reinviteFlags = 0;
           /* Each account takes RTP ports from 4000: start Bob's elsewhere */
           acc_cfg.mediaConfig.transportConfig.port = 4100;
           bob.create(acc_cfg);

           /* An audio-only call from Alice to Bob */
           MyCall *call = new MyCall(alice);
           CallOpParam prm(true);
           prm.opt.videoCount = 0;
           prm.opt.textCount = 0;
           try {
               call->makeCall("sip:bob@127.0.0.1:50060", prm);
           } catch (Error &) {
               delete call;
               throw;
           }

           wait_until([] { return media_count == 2; });

           /* The application learned from the system that the network changed */
           std::cout << "-- Network change" << std::endl;
           ep.handleIpChange(IpChangeParam());
           wait_until([] { return media_count == 4; });

           ep.hangupAllCalls();
           pj_thread_sleep(500);

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output:

.. code-block:: text

   14:07:13.280         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   14:07:13.281         sip_endpoint.c  .Creating endpoint instance...
   14:07:13.281                  pjlib  .select() I/O Queue created (0x62da84436218)
   14:07:13.281         sip_endpoint.c  .Module "mod-msg-print" registered
   14:07:13.281        sip_transport.c  .Transport manager created.
   14:07:13.281           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0: CALLING
   Call 1: INCOMING
   Call 1: audio active
   Call 1: CONNECTING
   Call 0: CONNECTING
   Call 0: audio active
   Call 0: CONFIRMED
   Call 1: CONFIRMED
   -- Network change
   IP change: shut down transports
   IP change: restart listener, transport 0
   IP change: re-INVITE calls, call 0
   IP change: completed
   Call 1: audio active
   Call 0: audio active
   Call 0: DISCONNECTED
   Call 1: DISCONNECTED

The accounts do not register, so there is no account step: after the transports and
the listener, the library sends the caller's call a re-INVITE, and both ends report
their audio active again with the new media transports. With a registered account, the
progress would also show the account's transport being closed, for TCP and TLS, and the
registration being updated.

Next, :doc:`logging` explains the library's log and how to use it.
