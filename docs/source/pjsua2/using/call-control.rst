PJSUA2 Call Control: Hold, Transfer and DTMF
============================================

This page explains how a PJSUA2 application controls a call while it runs: putting it on
hold and resuming it, sending and receiving DTMF, transferring it, following redirection,
and sending re-INVITE, UPDATE and other requests, in C++; the other languages use the
same classes (see :doc:`/pjsua2/getting-started/index`). It builds on
:doc:`call`, and applies to the current PJSIP release; a feature added recently says
which release added it.

.. contents:: Table of Contents
    :depth: 2


Putting a call on hold
----------------------

:cpp:any:`pj::Call::setHold()` puts a call on hold with a re-INVITE whose SDP marks the
streams ``sendonly``, or ``inactive`` if this side was not sending:

.. code-block:: c++

   call->setHold(CallOpParam());

When the other side answers, :cpp:any:`pj::Call::onCallMediaState()` reports the audio
as ``PJSUA_CALL_MEDIA_LOCAL_HOLD`` on this side, and ``PJSUA_CALL_MEDIA_REMOTE_HOLD`` on
the other. The call stays on hold, through later re-INVITEs and UPDATEs from either side,
until it is resumed with a re-INVITE or UPDATE that has the ``PJSUA_CALL_UNHOLD`` flag:

.. code-block:: c++

   CallOpParam prm;
   prm.opt = call->getInfo().setting;
   prm.opt.flag |= PJSUA_CALL_UNHOLD;
   call->reinvite(prm);

Start from the call's current setting, :cpp:any:`pj::CallInfo::setting`, as above. A
call setting that is not empty is applied as it is, so one that has only the flag would
have no audio stream, and ``CallOpParam(true)`` would bring back the default streams,
such as a text stream that the call was made without.

The account's ``holdType`` says how the hold is offered; see :doc:`call`.


Sending and receiving DTMF
--------------------------

:cpp:any:`pj::Call::dialDtmf()` sends DTMF digits as RFC 2833 events in the audio stream,
the method that most peers expect:

.. code-block:: c++

   call->dialDtmf("1234#");

It throws if the call has no audio, or if the other side did not accept the
``telephone-event`` payload in its SDP. :cpp:any:`pj::Call::sendDtmf()` chooses the
method and the duration of each digit, in a :cpp:any:`pj::CallSendDtmfParam`:

- ``method``: ``PJSUA_DTMF_METHOD_RFC2833`` (the default), or
  ``PJSUA_DTMF_METHOD_SIP_INFO``, one INFO request per digit with an
  ``application/dtmf-relay`` body, since 2.8.
- ``duration``: the length of each digit, 160 ms by default
  (``PJSUA_CALL_SEND_DTMF_DURATION_DEFAULT``).
- ``digits``: the digits.

Digits received in RTP or in INFO requests are reported in two callbacks:

- :cpp:any:`pj::Call::onDtmfDigit()`: once per digit, with the digit and the method. Its
  duration is always ``PJSUA_UNKNOWN_DTMF_DURATION``, since the digit is reported when
  it starts.
- :cpp:any:`pj::Call::onDtmfEvent()`: the start of a digit, updates while it lasts, and
  its end, with the duration so far, since 2.11 (:pr:`2447`). ``flags`` has
  ``PJMEDIA_STREAM_DTMF_IS_UPDATE`` for an update, and ``PJMEDIA_STREAM_DTMF_IS_END`` at
  the end, which may be lost with the packets that carry it. A digit in an INFO request
  is reported once, as ended, with the duration in the request.

Both callbacks run after the event, from the library's queue of pending jobs, so the
call may have ended by then. :doc:`/guides/sip/dtmf` explains the methods in detail,
including tuning RFC 2833 and sending and detecting DTMF as tones in the audio.


Transferring a call
-------------------

**Blind transfer.** :cpp:any:`pj::Call::xfer()` asks the other side, with a REFER
request, to call another address:

.. code-block:: c++

   call->xfer("sip:carol@example.com", CallOpParam());

:cpp:any:`pj::Call::onCallTransferStatus()` then reports the progress of the new call:
first 100 Accepted when the other side accepts the REFER, then the status codes of the
new call, which the other side sends in NOTIFY requests. ``finalNotify`` marks the last
report. The library does not end the call; the application normally hangs it up when
the transfer succeeds, as the program below does.

**Receiving a transfer request.** When the other side sends a REFER,
:cpp:any:`pj::Call::onCallTransferRequest()` is called with the address to call,
``dstUri``. The request is accepted with 202 unless the application changes
``statusCode``, for example to 603 Decline. To accept it, create a new call object for
the new call, with the same account and no call ID, and return it in ``newCall``. If
``newCall`` is left empty, PJSUA2 reuses the current call object for the new call, which
then receives the events of both calls; avoid that.

**Attended transfer.** The application first calls the transfer target, then asks the
other side to call the target in place of that second call, with
:cpp:any:`pj::Call::xferReplaces()`:

.. code-block:: c++

   /* call is with the person to transfer, target_call with the target */
   call->xferReplaces(*target_call, CallOpParam());

The target receives an INVITE with a Replaces header.
:cpp:any:`pj::Call::onCallReplaceRequest()` is called on the call that it replaces, where
the application may reject it with a status code, and should create the new call
object, returned in ``newCall``; :cpp:any:`pj::Call::onCallReplaced()` reports the new
call ID once it is accepted. The library does not check that the sender may replace the
call (RFC 3891 section 3); an application that needs this checks it in
:cpp:any:`pj::Call::onCallReplaceRequest()`. ``PJSUA_XFER_NO_REQUIRE_REPLACES`` in
:cpp:any:`pj::CallOpParam::options` leaves out "Require: replaces" from the INVITE that
the REFER asks for.


A program
---------

This program calls its own address, puts the call on hold and resumes it, sends DTMF
digits in RTP and in an INFO request, and then transfers the call: the caller asks the
other end to call the same address again. It extends the classes of :doc:`call`:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>

   using namespace pj;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> call_count(0);
   static std::atomic<int> confirmed_count(0);
   static std::atomic<int> digit_count(0);
   static std::atomic<int> audio_status[2];    /* [0] caller, [1] callee */

   static const char *status_name[] = {
       "none", "active", "on hold (local)", "on hold (remote)", "error"
   };

   class MyCall : public Call
   {
   public:
       MyCall(Account &acc, int call_id = PJSUA_INVALID_ID)
       : Call(acc, call_id), myAcc(acc)
       {
           ++call_count;
       }

       ~MyCall()
       {
           --call_count;
       }

       void onCallState(OnCallStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();

           std::cout << "Call " << ci.id << ": " << ci.stateText << std::endl;
           if (ci.state == PJSIP_INV_STATE_CONFIRMED)
               ++confirmed_count;

           /* The call is no longer valid once this callback returns */
           if (ci.state == PJSIP_INV_STATE_DISCONNECTED)
               delete this;
       }

       /* Report the audio status, and connect the audio when it is active */
       void onCallMediaState(OnCallMediaStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();
           AudDevManager &mgr = Endpoint::instance().audDevManager();

           for (unsigned i = 0; i < ci.media.size(); ++i) {
               if (ci.media[i].type != PJMEDIA_TYPE_AUDIO)
                   continue;

               std::cout << "Call " << ci.id << ": audio "
                         << status_name[ci.media[i].status] << std::endl;
               audio_status[ci.role == PJSIP_ROLE_UAC ? 0 : 1] =
                   ci.media[i].status;

               if (ci.media[i].status == PJSUA_CALL_MEDIA_ACTIVE) {
                   AudioMedia aud_med = getAudioMedia(i);
                   aud_med.startTransmit(mgr.getPlaybackDevMedia());
                   mgr.getCaptureDevMedia().startTransmit(aud_med);
               }
           }
       }

       void onDtmfDigit(OnDtmfDigitParam &prm) override
       {
           std::cout << "Call " << getId() << ": DTMF digit " << prm.digit
                     << (prm.method == PJSUA_DTMF_METHOD_SIP_INFO ?
                         " (SIP INFO)" : " (RFC 2833)") << std::endl;
           ++digit_count;
       }

       /* The remote party asks this call to call another address */
       void onCallTransferRequest(OnCallTransferRequestParam &prm) override
       {
           std::cout << "Call " << getId() << ": transfer to " << prm.dstUri
                     << std::endl;
           prm.newCall = new MyCall(myAcc);
       }

       /* Progress of the transfer that this call asked for */
       void onCallTransferStatus(OnCallTransferStatusParam &prm) override
       {
           std::cout << "Call " << getId() << ": transfer status "
                     << prm.statusCode << " " << prm.reason << std::endl;
           if (prm.finalNotify && prm.statusCode / 100 == 2) {
               /* Transferred: end this call. It may be deleted in hangup() */
               prm.cont = false;
               hangup(CallOpParam());
           }
       }

   private:
       Account &myAcc;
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
       Endpoint ep;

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

           MyAccount acc;
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:127.0.0.1:50060";
           acc.create(acc_cfg);

           /* An audio-only call to our own address */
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
           wait_until([] {
               return audio_status[0] == PJSUA_CALL_MEDIA_ACTIVE &&
                      audio_status[1] == PJSUA_CALL_MEDIA_ACTIVE; });

           /* Put the call on hold, then resume it */
           std::cout << "-- Hold" << std::endl;
           call->setHold(CallOpParam());
           wait_until([] {
               return audio_status[0] == PJSUA_CALL_MEDIA_LOCAL_HOLD &&
                      audio_status[1] == PJSUA_CALL_MEDIA_REMOTE_HOLD; });

           std::cout << "-- Resume" << std::endl;
           CallOpParam unhold;
           unhold.opt = call->getInfo().setting;
           unhold.opt.flag |= PJSUA_CALL_UNHOLD;
           call->reinvite(unhold);
           wait_until([] {
               return audio_status[0] == PJSUA_CALL_MEDIA_ACTIVE &&
                      audio_status[1] == PJSUA_CALL_MEDIA_ACTIVE; });

           /* Send DTMF digits, in RTP and in SIP INFO */
           std::cout << "-- DTMF" << std::endl;
           call->dialDtmf("12");
           wait_until([] { return digit_count == 2; });
           CallSendDtmfParam dtmf;
           dtmf.method = PJSUA_DTMF_METHOD_SIP_INFO;
           dtmf.digits = "3";
           call->sendDtmf(dtmf);
           wait_until([] { return digit_count == 3; });

           /* Ask the other end to call our address instead */
           std::cout << "-- Transfer" << std::endl;
           call->xfer("sip:127.0.0.1:50060", CallOpParam());
           wait_until([] {
               return call_count == 2 && confirmed_count == 4; });

           pj_thread_sleep(500);
           std::cout << "-- Hang up" << std::endl;
           ep.hangupAllCalls();
           wait_until([] { return call_count == 0; });

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output:

.. code-block:: text

   07:45:22.230         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   07:45:22.230         sip_endpoint.c  .Creating endpoint instance...
   07:45:22.231                  pjlib  .select() I/O Queue created (0x557fccdf3218)
   07:45:22.231         sip_endpoint.c  .Module "mod-msg-print" registered
   07:45:22.231        sip_transport.c  .Transport manager created.
   07:45:22.231           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0: CALLING
   Call 1: INCOMING
   Call 1: audio active
   Call 1: CONNECTING
   Call 0: CONNECTING
   Call 0: audio active
   Call 0: CONFIRMED
   Call 1: CONFIRMED
   -- Hold
   Call 1: audio on hold (remote)
   Call 0: audio on hold (local)
   -- Resume
   Call 1: audio active
   Call 0: audio active
   -- DTMF
   Call 1: DTMF digit 1 (RFC 2833)
   Call 1: DTMF digit 2 (RFC 2833)
   Call 1: DTMF digit 3 (SIP INFO)
   -- Transfer
   Call 1: transfer to sip:127.0.0.1:50060
   Call 2: CALLING
   Call 0: transfer status 100 Accepted
   Call 0: transfer status 100 Trying
   Call 3: INCOMING
   Call 3: audio active
   Call 3: CONNECTING
   Call 2: CONNECTING
   Call 2: audio active
   Call 2: CONFIRMED
   Call 0: transfer status 200 OK
   Call 0: DISCONNECTED
   Call 3: CONFIRMED
   Call 1: DISCONNECTED
   -- Hang up
   Call 2: DISCONNECTED
   Call 3: DISCONNECTED

- On hold, call 0, which put the call on hold, has its audio on hold locally, and call 1
  remotely. Resuming makes both active again.
- The DTMF digits arrive on call 1, the other end: two in RTP, one in an INFO request.
- In the transfer, call 1 receives the REFER and makes call 2, which arrives as call 3.
  Call 0 hears the progress of call 2, and hangs up when it reaches 200 OK, which ends
  call 1 too. Calls 2 and 3 remain, until ``main()`` hangs them up.


Redirection
-----------

When an outgoing call receives a 3xx response, with the addresses to try,
:cpp:any:`pj::Call::onCallRedirected()` is called for each target. By default the call
does not follow the redirection: the default implementation returns
``PJSIP_REDIRECT_STOP``, which ends the call. To follow it, return:

- ``PJSIP_REDIRECT_ACCEPT``: send the INVITE to this target;
- ``PJSIP_REDIRECT_ACCEPT_REPLACE``: the same, and put the target in the To header;
- ``PJSIP_REDIRECT_REJECT``: skip this target and try the next one, if any;
- ``PJSIP_REDIRECT_PENDING``: decide later, for example after asking the user, with
  :cpp:any:`pj::Call::processRedirect()`.

.. code-block:: c++

   pjsip_redirect_op MyCall::onCallRedirected(OnCallRedirectedParam &prm)
   {
       std::cout << "Redirected to " << prm.targetUri << std::endl;
       return PJSIP_REDIRECT_ACCEPT_REPLACE;
   }

See :doc:`/guides/sip/redirection`.


Re-INVITE and UPDATE
--------------------

:cpp:any:`pj::Call::reinvite()` and :cpp:any:`pj::Call::update()` send a re-INVITE or an
UPDATE with a new SDP offer. With an empty call setting, the call keeps its setting;
otherwise the new setting is applied, for example to add or remove streams. The flags of
:cpp:any:`pj::CallSetting::flag` include:

- ``PJSUA_CALL_UNHOLD``: resume a call that is on hold.
- ``PJSUA_CALL_UPDATE_CONTACT``, ``PJSUA_CALL_UPDATE_VIA``: put the account's current
  Contact or Via address in the request, for example after the IP address has changed
  (see :doc:`network-changes`).
- ``PJSUA_CALL_REINIT_MEDIA``: recreate the media and its transport.
- ``PJSUA_CALL_NO_SDP_OFFER``: send the request without SDP.
- ``PJSUA_CALL_SET_MEDIA_DIR``: set the direction of the streams (see :doc:`call`).

The result is reported in :cpp:any:`pj::Call::onCallMediaState()`.

A re-INVITE or UPDATE from the other side is answered by the library, with the call's
current setting. Callbacks let the application take part:

- :cpp:any:`pj::Call::onCallRxOffer()`: a new offer has arrived. Change ``opt`` to answer
  with another setting, or set ``statusCode`` to 488 Not Acceptable Here to reject it.
- :cpp:any:`pj::Call::onCallRxReinvite()`: a re-INVITE has arrived. Set ``isAsync`` to
  answer it later with :cpp:any:`pj::Call::answer()`, for example with an SDP of the
  application's own. Since 2.18 (:pr:`5265`), it is also called for a re-INVITE without
  SDP when :cpp:any:`pj::UaConfig::notifyOfferlessReinvite` is set.
- :cpp:any:`pj::Call::onCallTxOffer()`: a re-INVITE without SDP has arrived, so this
  side makes the offer; change ``opt`` to make a different one.
- :cpp:any:`pj::Call::onCallSdpCreated()`: the library has created a local SDP, offer or
  answer, which the application may modify before it is sent.
- :cpp:any:`pj::Call::onCallSendAck()`: a 2xx response to an INVITE needs an ACK, for
  example one that carries a late SDP offer, which the application answers in the ACK
  with :cpp:any:`pj::Call::sendAck()`. Since 2.18 (:pr:`5265`), when
  :cpp:any:`pj::UaConfig::enableCallSendAckCallback` is set.


Other requests in a call
------------------------

:cpp:any:`pj::Call::sendRequest()` sends another request inside the call, such as INFO,
with headers and a body:

.. code-block:: c++

   CallSendRequestParam prm;
   prm.method = "INFO";
   prm.txOption.contentType = "application/json";
   prm.txOption.msgBody = "{\"button\": 3}";
   call->sendRequest(prm);

Do not use it for requests that change the call itself, such as re-INVITE, UPDATE,
PRACK or BYE; use the methods above. :cpp:any:`pj::Call::onCallTsxState()` reports the
transactions of the call, such as the response to the request.

If such a request fails with 408 Request Timeout, a transaction timeout or 481
Call/Transaction Does Not Exist, RFC 3261 says to end the call, and the library does.
Since 2.18 (:pr:`5000`), :cpp:any:`pj::Call::onCallTsxTerminateSession()` is called
first, and the application may set ``suppressTermination`` to keep the call, for
example when only an INFO failed. This callback runs while the library holds the
dialog's lock: it must not call the methods of :cpp:any:`pj::Call` or
:cpp:any:`pj::Endpoint` that take the library's lock; defer that work instead.

:cpp:any:`pj::Call::remoteHasCap()` tells whether the other side declared a method or
an extension in its Allow, Accept or Supported header, for example whether it allows
INFO before sending one.

Next, :doc:`call-quality` explains how to measure the media quality of a call.
