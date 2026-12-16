Making and Receiving Calls with PJSUA2
======================================

A call, :cpp:any:`pj::Call`, is one SIP INVITE session of a PJSUA2 application, with its
audio, video and text streams. This page explains how to make and answer calls, follow
their states, hang them up, and connect their audio, in C++; the other languages use the
same classes (see :doc:`/pjsua2/getting-started/index`). It applies to the current PJSIP
release; a feature added recently says which release added it.

.. contents:: Table of Contents
    :depth: 2


Subclassing the Call class
--------------------------

Every call belongs to an account (see :doc:`account`). An application subclasses
:cpp:any:`pj::Call` to receive the call's events, and overrides the callbacks it needs.
Nearly every application overrides these two:

.. code-block:: c++

   class MyCall : public Call
   {
   public:
       MyCall(Account &acc, int call_id = PJSUA_INVALID_ID)
       : Call(acc, call_id)
       {}

       /* The call's state has changed */
       void onCallState(OnCallStateParam &prm) override;

       /* The call's media has changed */
       void onCallMediaState(OnCallMediaStateParam &prm) override;
   };

The constructor takes the account, and the call ID of an incoming call; an outgoing call
gets its ID when it is made. The other callbacks are covered where they are used:

- DTMF, transfer, redirection, and the offers and answers of re-INVITE and UPDATE:
  :doc:`call-control`.
- The streams of a call, :cpp:any:`pj::Call::onStreamPreCreate()`,
  :cpp:any:`pj::Call::onStreamCreated()` and :cpp:any:`pj::Call::onStreamDestroyed()`:
  :doc:`media_audio`.
- Video events, :cpp:any:`pj::Call::onCallMediaEvent()`: :doc:`media_video`.
- Real-time text, :cpp:any:`pj::Call::onCallRxText()`:
  :doc:`/guides/media/real-time-text`.
- Instant messages and typing indications inside a call,
  :cpp:any:`pj::Call::onInstantMessage()` and :cpp:any:`pj::Call::onTypingIndication()`:
  :doc:`presence`, which covers messages inside and outside calls.
- The media transport of a call, :cpp:any:`pj::Call::onCreateMediaTransport()`:
  :doc:`/guides/media/media-transport-adapter`.

The callbacks run in the library's threads, the worker thread by default (see
:doc:`/pjsua2/concepts/programming-guidelines`).


Making a call
-------------

To make a call, create a call object with the account that makes it, here ``acc``, the
application's :cpp:any:`pj::Account` object (see :doc:`account`), and call
:cpp:any:`pj::Call::makeCall()` with the destination URI:

.. code-block:: c++

   MyCall *call = new MyCall(acc);
   CallOpParam prm(true);
   try {
       call->makeCall("sip:bob@example.com", prm);
   } catch (Error &err) {
       std::cout << "Error: " << err.info() << std::endl;
       delete call;
   }

The destination may be a SIP or SIPS URI, or a name-addr such as
``"Bob <sip:bob@example.com;transport=tcp>"``. The account's settings decide the rest:
the From URI, the proxies, the credentials and the transport (see :doc:`account`).

The call setting, :cpp:any:`pj::CallOpParam::opt`, a :cpp:any:`pj::CallSetting`, says
which media the call offers. ``CallOpParam(true)`` starts from the default setting:

- ``audioCount``: 1 audio stream.
- ``videoCount``: 1 video stream when PJSIP is built with video, otherwise 0 (see
  :doc:`media_video`).
- ``textCount``: 1 real-time text stream, since 2.16 (:pr:`4344`).

Set a count to 0 to leave that media out: ``prm.opt.videoCount = 0`` and
``prm.opt.textCount = 0`` make an audio-only call. Other parts of
:cpp:any:`pj::CallOpParam`:

- ``txOption``, a :cpp:any:`pj::SipTxOption`: headers and a body to add to the INVITE.
  For example, in the ``prm`` above:

  .. code-block:: c++

     SipHeader hdr;
     hdr.hName = "X-Ticket";
     hdr.hValue = "4512";
     prm.txOption.headers.push_back(hdr);

- ``opt.customCallId``: a Call-ID chosen by the application instead of a random one,
  since 2.15 (:pr:`4052`). The application must keep it unique.

:cpp:any:`pj::Call::makeCall()` returns once the INVITE is sent; the progress of the call
is then reported in :cpp:any:`pj::Call::onCallState()`. It throws :cpp:any:`pj::Error`
if the call cannot be made: for example if the URI is invalid, or with ``PJ_ETOOMANY``
if the application already has the maximum number of calls,
:cpp:any:`pj::UaConfig::maxCalls`, 4 by default (see :doc:`endpoint`). When it throws,
the call object is not used and the application deletes it.


Receiving a call
----------------

An incoming call is reported to the account that it is for, in
:cpp:any:`pj::Account::onIncomingCall()` (see :doc:`account` for how the account is
chosen). The application creates the call object there, with the call ID it is given,
and answers the call with :cpp:any:`pj::Call::answer()`:

.. code-block:: c++

   void MyAccount::onIncomingCall(OnIncomingCallParam &iprm)
   {
       MyCall *call = new MyCall(*this, iprm.callId);
       CallOpParam prm;

       prm.statusCode = PJSIP_SC_RINGING;
       call->answer(prm);
   }

``iprm.rdata`` holds the INVITE: its whole text in ``wholeMsg``, and the address it came
from in ``srcAddress``. :cpp:any:`pj::Call::getInfo()` gives the caller's URI,
``remoteUri``, and the other details of the call.

PJSUA-LIB has already answered the INVITE with 100 Trying. The status code given to
:cpp:any:`pj::Call::answer()` decides what follows:

- **180 Ringing** (``PJSIP_SC_RINGING``): the call rings, and the application answers it
  later, when the user accepts it, with another :cpp:any:`pj::Call::answer()`.
- **183 Session Progress** (``PJSIP_SC_PROGRESS``): the answer carries SDP, so the media
  starts before the call is answered: early media, such as a ringback tone or an
  announcement.
- **200 OK**: the call is answered.
- **A 3xx to 6xx code**: the call is rejected, for example with 486 Busy Here or 603
  Decline.

A call setting is applied only once: the first one given with a 1xx or 2xx answer. An
empty ``CallOpParam`` gives none, while ``CallOpParam(true)`` gives the default one. So
ring with an empty ``CallOpParam``, as above, and give the setting with the 200 OK; a
setting given with the 180 would apply to the 200 as well. A 183 or 200 without a setting
uses the default one.

If the account does not create a call object in
:cpp:any:`pj::Account::onIncomingCall()`, PJSUA2 rejects the call with 500 Internal
Server Error. If the application
already has the maximum number of calls, PJSUA-LIB rejects a new one with 486 Busy Here,
without calling :cpp:any:`pj::Account::onIncomingCall()`.

.. note::

   In Python, Java, Kotlin and C#, keep a reference to the call object, for example in a
   list, until the call is disconnected. A call object that is garbage-collected hangs
   up its call. See :doc:`/pjsua2/concepts/programming-guidelines`.


Call states
-----------

:cpp:any:`pj::Call::onCallState()` reports each change of the call's state,
:cpp:any:`pj::CallInfo::state`:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - State
     - Meaning
   * - ``PJSIP_INV_STATE_CALLING``
     - Outgoing call: the INVITE has been sent.
   * - ``PJSIP_INV_STATE_INCOMING``
     - Incoming call: the INVITE has been received and not answered yet.
   * - ``PJSIP_INV_STATE_EARLY``
     - A provisional response with a tag, such as 180 Ringing or 183 Session Progress,
       has been sent or received.
   * - ``PJSIP_INV_STATE_CONNECTING``
     - The 200 OK has been sent or received, and the ACK has not been received or sent
       yet.
   * - ``PJSIP_INV_STATE_CONFIRMED``
     - The call is established.
   * - ``PJSIP_INV_STATE_DISCONNECTED``
     - The call has ended, or was never established.

:cpp:any:`pj::CallInfo` also holds the last status code of the call,
``lastStatusCode``, and its reason phrase, ``lastReason``; in the DISCONNECTED state
they say why the call ended, such as 486 Busy Here, or 408 Request Timeout when the
INVITE got no response. Other fields: ``role`` (``PJSIP_ROLE_UAC`` for the caller),
``localUri`` and ``remoteUri``, ``localContact`` and ``remoteContact``,
``callIdString``, ``connectDuration`` and ``totalDuration``, and the media,
``media``.

This program calls its own address twice. The first call rings for a second before the
other end answers it; the caller hangs up a second later. The second call is rejected
as busy. The account answers 180 Ringing in :cpp:any:`pj::Account::onIncomingCall()`,
and ``main()`` answers 200 OK a second later:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>

   using namespace pj;

   class MyCall;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> call_count(0);
   static std::atomic<int> out_state(PJSIP_INV_STATE_NULL);
   static std::atomic<MyCall*> ringing_call(nullptr);
   static std::atomic<bool> busy(false);

   class MyCall : public Call
   {
   public:
       MyCall(Account &acc, int call_id = PJSUA_INVALID_ID)
       : Call(acc, call_id)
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
           bool outgoing = (ci.role == PJSIP_ROLE_UAC);

           std::cout << "Call " << ci.id << " ("
                     << (outgoing ? "outgoing" : "incoming") << "): "
                     << ci.stateText;
           if (ci.lastStatusCode != 0)
               std::cout << ", last status " << ci.lastStatusCode << " "
                         << ci.lastReason;
           std::cout << std::endl;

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
       ~MyAccount()
       {
           shutdown();
       }

       /* Ring, and let main() answer; or reject the call as busy */
       void onIncomingCall(OnIncomingCallParam &iprm) override
       {
           MyCall *call = new MyCall(*this, iprm.callId);
           CallInfo ci = call->getInfo();
           CallOpParam prm;

           std::cout << "Incoming call from " << ci.remoteUri << std::endl;
           if (busy) {
               prm.statusCode = PJSIP_SC_BUSY_HERE;
               call->answer(prm);
           } else {
               prm.statusCode = PJSIP_SC_RINGING;
               call->answer(prm);
               ringing_call = call;
           }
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

   /* Make an audio-only call to our own address */
   static MyCall *make_call(MyAccount &acc)
   {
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
       return call;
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

           /* The first call rings for a second, is answered, and the caller
            * hangs up a second later
            */
           MyCall *call = make_call(acc);
           if (wait_until([] { return ringing_call != nullptr; })) {
               pj_thread_sleep(1000);

               CallOpParam prm(true);
               prm.opt.videoCount = 0;
               prm.opt.textCount = 0;
               prm.statusCode = PJSIP_SC_OK;
               ringing_call.load()->answer(prm);
           }
           if (wait_until([] {
                   return out_state == PJSIP_INV_STATE_CONFIRMED; }))
           {
               pj_thread_sleep(1000);
               call->hangup(CallOpParam());
           }
           wait_until([] { return call_count == 0; });

           /* The second call is rejected as busy */
           busy = true;
           make_call(acc);
           wait_until([] { return call_count == 0; });

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

It is built like the program in :doc:`/pjsua2/getting-started/cpp`, and uses port 50060
for the same reason. Its output:

.. code-block:: text

   07:43:42.009         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   07:43:42.009         sip_endpoint.c  .Creating endpoint instance...
   07:43:42.009                  pjlib  .select() I/O Queue created (0x5c81d76df218)
   07:43:42.009         sip_endpoint.c  .Module "mod-msg-print" registered
   07:43:42.009        sip_transport.c  .Transport manager created.
   07:43:42.009           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0 (outgoing): CALLING
   Incoming call from <sip:127.0.0.1>
   Call 1 (incoming): INCOMING, last status 100 Trying
   Call 1 (incoming): EARLY, last status 180 Ringing
   Call 0 (outgoing): EARLY, last status 180 Ringing
   Call 1 (incoming): CONNECTING, last status 200 OK
   Call 0 (outgoing): CONNECTING, last status 200 OK
   Call 0 (outgoing): CONFIRMED, last status 200 OK
   Call 1 (incoming): CONFIRMED, last status 200 OK
   Call 0 (outgoing): DISCONNECTED, last status 200 OK
   Call 1 (incoming): DISCONNECTED, last status 200 Normal call clearing
   Call 2 (outgoing): CALLING
   Incoming call from <sip:127.0.0.1>
   Call 3 (incoming): INCOMING, last status 100 Trying
   Call 3 (incoming): DISCONNECTED, last status 486 Busy Here
   Call 2 (outgoing): DISCONNECTED, last status 486 Busy Here

The library's lines at the top are logged by :cpp:any:`pj::Endpoint::libCreate()`,
before the log level is applied. In the rest:

- Calls 0 and 1 are the two ends of the first call, and calls 2 and 3 of the second.
- The incoming call is INCOMING with 100 Trying, which PJSUA-LIB sent, and both ends are
  EARLY once the 180 Ringing is sent and received.
- The caller hangs up with a BYE: its last status is the 200 OK answering the BYE, while
  the other end received the BYE, "Normal call clearing".
- The rejected call goes from INCOMING straight to DISCONNECTED, with 486 Busy Here on
  both ends.
- The caller's URI has no port: PJSIP leaves the port out of the URIs in the From and To
  headers, as RFC 3261 says.
- ``main()`` uses the objects of the caller and of the ringing call only before they
  are disconnected, so they are not deleted while it uses them.


.. _pjsua2_call_disconnection:

Hanging up and deleting the call
--------------------------------

:cpp:any:`pj::Call::hangup()` ends a call in the way that fits its state:

- an outgoing call not answered yet is cancelled (CANCEL);
- an incoming call not answered yet is rejected, with
  :cpp:any:`pj::CallOpParam::statusCode`, or 603 Decline when it is 0;
- an established call is ended with a BYE.

:cpp:any:`pj::Endpoint::hangupAllCalls()` hangs up every call, and
:cpp:any:`pj::Endpoint::libDestroy()` hangs up the calls that are left.

However it ends, the call is reported DISCONNECTED in
:cpp:any:`pj::Call::onCallState()`. The call object is no longer valid once that
callback returns: its methods throw, and its call ID may be given to a new call. So
delete it in that callback, as the program above does; in Java, Kotlin, C# and Python,
call its ``delete()`` or ``Dispose()`` and drop the reference there (see
:doc:`/pjsua2/concepts/programming-guidelines`).

Deleting a call object that still has its call hangs up the call.


The call's media
----------------

:cpp:any:`pj::Call::onCallMediaState()` reports each change of the call's media: when
the media starts, when the call is put on hold or resumed, and when a re-INVITE or
UPDATE changes the media. :cpp:any:`pj::CallInfo::media` lists the call's streams, each
a :cpp:any:`pj::CallMediaInfo` with its type, direction and status:

- ``PJSUA_CALL_MEDIA_NONE``: the stream is not used.
- ``PJSUA_CALL_MEDIA_ACTIVE``: the stream is running.
- ``PJSUA_CALL_MEDIA_LOCAL_HOLD``: this side has put the call on hold.
- ``PJSUA_CALL_MEDIA_REMOTE_HOLD``: the other side has put the call on hold.
- ``PJSUA_CALL_MEDIA_ERROR``: the stream failed, for example when ICE negotiation
  failed.

The audio of a call goes nowhere until the application connects it. When an audio
stream is active, :cpp:any:`pj::Call::getAudioMedia()` gives it as an
:cpp:any:`pj::AudioMedia`, which the application connects to the sound device, a file
player or recorder, or other calls, as the program above does with the sound device.
Media can be active before the call is established, with early media (183 Session
Progress), and an established call can have no active media.

When the media stops, for example on hold, its connections are removed with it, so the
application does not disconnect them. When it is active again,
:cpp:any:`pj::Call::onCallMediaState()` is called again, and the application connects
it again. See :doc:`media_audio` for connecting audio, and :doc:`media_video` for video
calls.


Setting the media direction
---------------------------

Each stream is negotiated as ``sendrecv`` by default. To offer or answer another
direction, set ``PJSUA_CALL_SET_MEDIA_DIR`` in :cpp:any:`pj::CallSetting::flag` and give
the direction of each stream in :cpp:any:`pj::CallSetting::mediaDir`, since 2.12
(:pr:`2705`). It works wherever a call setting is given: in
:cpp:any:`pj::Call::makeCall()`, :cpp:any:`pj::Call::answer()`,
:cpp:any:`pj::Call::reinvite()` and :cpp:any:`pj::Call::update()`, and in the
:cpp:any:`pj::Call::onCallRxOffer()` and :cpp:any:`pj::Call::onCallRxReinvite()`
callbacks. For example, a receive-only call:

.. code-block:: c++

   MyCall *call = new MyCall(acc);
   CallOpParam prm(true);
   prm.opt.flag |= PJSUA_CALL_SET_MEDIA_DIR;
   prm.opt.mediaDir.push_back(PJMEDIA_DIR_DECODING);   /* audio: recvonly */
   call->makeCall("sip:bob@example.com", prm);

- The direction applies to the later offers and answers of the call, and can only be
  narrowed: a stream set to ``PJMEDIA_DIR_ENCODING`` (sendonly) can become inactive, but
  not ``sendrecv`` again.
- Each entry of ``mediaDir`` is for the stream at the same index in
  :cpp:any:`pj::CallInfo::provMedia`. In an offer that adds streams, such as the first
  one, the new audio streams come first, then the video ones: for two audio streams and
  one video stream, ``mediaDir[0]`` and ``mediaDir[1]`` are for the audio and
  ``mediaDir[2]`` for the video.
- An inactive stream (``PJMEDIA_DIR_NONE``, ``a=inactive``) stays negotiated, and RTCP
  still flows. A stream left out with a count of 0 is disabled instead: its m-line has
  port 0, and it has no RTP or RTCP.
- To put a call on hold, use :cpp:any:`pj::Call::setHold()` (see :doc:`call-control`)
  rather than ``mediaDir``. To change the direction of a video stream without a
  re-INVITE, see :cpp:any:`pj::Call::vidSetStream()` in :doc:`media_video`.

PJSUA-LIB applications use the same flag with the
:cpp:any:`pjsua_call_setting::media_dir` array.


The account's call settings
---------------------------

:cpp:any:`pj::AccountConfig::callConfig`, a :cpp:any:`pj::AccountCallConfig`, holds the
settings of the account's calls:

- ``holdType``: how the call is put on hold, with ``a=sendonly`` as RFC 3264 says
  (``PJSUA_CALL_HOLD_TYPE_RFC3264``, the default), or with ``c=0.0.0.0`` for old peers
  (``PJSUA_CALL_HOLD_TYPE_RFC2543``).
- ``prackUse``: reliable provisional responses (100rel and PRACK, RFC 3262); not used by
  default.
- ``timerUse``, ``timerMinSESec`` and ``timerSessExpiresSec``: session timers (RFC 4028),
  which refresh the call to detect a peer that has gone; optional by default, with an
  interval of 1800 seconds and a minimum of 90.
- ``siprecUse``: accepting SIPREC recording sessions (RFC 7866), since 2.16 (:pr:`4132`);
  inactive by default.
- ``mediaAppManaged``: the application builds and handles the SDP of the account's calls
  itself, for example in a back-to-back user agent, since 2.18 (:pr:`5255`).

Next, :doc:`call-control` explains how to hold, transfer and send DTMF in a call.
