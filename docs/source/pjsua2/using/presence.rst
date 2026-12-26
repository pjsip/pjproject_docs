Presence and Instant Messaging in PJSUA2
========================================

A PJSUA2 application keeps a list of buddies, the people or SIP endpoints whose presence
it watches, tells its own presence to those who watch it, and exchanges instant messages.
This page explains these in C++; the other languages use the same classes (see :ref:`each
language's page <by_language>`). It applies to the current PJSIP release; a feature added
recently says which release added it.

.. contents:: Table of Contents
    :depth: 2


Buddies
-------

A buddy is a :cpp:any:`pj::Buddy` that the application creates for an account. Subclass
it to receive its callbacks:

.. code-block:: c++

   class MyBuddy : public Buddy
   {
   public:
       void onBuddyState() override;
   };

:cpp:any:`pj::Buddy::create()` adds the buddy to an account, with a
:cpp:any:`pj::BuddyConfig`: ``uri``, the buddy's address, and ``subscribe``, true to
subscribe to its presence at once, false by default. The library has up to 256 buddies, for all accounts together
(``PJSUA_MAX_BUDDIES``).

The application owns its buddy objects. Deleting the object that called ``create()``
removes the buddy, ending its subscription, and every buddy of an account must be deleted
before the account. :cpp:any:`pj::Account::enumBuddies2()` and
:cpp:any:`pj::Account::findBuddy2()` return copies, which work like the original but
remove nothing when they are deleted; ``findBuddy2()`` throws ``PJ_ENOTFOUND`` when no
buddy has the address.


Watching a buddy's presence
---------------------------

:cpp:any:`pj::Buddy::subscribePresence()` starts or stops the subscription: a SUBSCRIBE
request for the presence event (:rfc:`3856`), which asks for 600 seconds by default
(``PJSIP_PRES_DEFAULT_EXPIRES``) and is refreshed by the library. The buddy answers with
NOTIFY requests, carrying its status (PIDF, :rfc:`3863`, with the RPID extension,
:rfc:`4480`), now and every time it changes.

If the buddy answers the SUBSCRIBE with 423 (Interval Too Brief) and a ``Min-Expires``
header larger than the interval asked for, the library sends the SUBSCRIBE again with
that interval, and uses it for the refreshes; it does this for at most three 423
responses in a row. This is in pjproject ``master`` after 2.18 (:pr:`5566`), for every
event subscription; up to 2.18, a 423 ends the subscription.

:cpp:any:`pj::Buddy::onBuddyState()` is called when the subscription or the status
changes. :cpp:any:`pj::Buddy::getInfo()` returns a :cpp:any:`pj::BuddyInfo`:

- ``subState`` and ``subStateName``: the state of the subscription, such as
  ``PJSIP_EVSUB_STATE_ACTIVE``; when it ends, ``subTermCode`` and ``subTermReason`` say
  why;
- ``presStatus``, a :cpp:any:`pj::PresenceStatus`: ``status``,
  ``PJSUA_BUDDY_STATUS_ONLINE``, ``PJSUA_BUDDY_STATUS_OFFLINE``, or
  ``PJSUA_BUDDY_STATUS_UNKNOWN`` until a NOTIFY with a status arrives; ``activity``, such
  as ``PJRPID_ACTIVITY_BUSY`` or ``PJRPID_ACTIVITY_AWAY``; ``note``, the buddy's text;
  and ``statusText``, the note, or "Online", "Offline" or "?" when there is none;
- ``contact``: the buddy's Contact, once the subscription is established.

When a subscription fails, or the buddy ends it, the library subscribes again after 300
seconds (``PJSUA_PRES_TIMER``), unless the buddy asked for another time.
:cpp:any:`pj::Buddy::updatePresence()` subscribes again at once.
:cpp:any:`pj::Buddy::onBuddyEvSubState()` reports each change of the subscription with
the SIP event that caused it, for an application that needs the messages.

A buddy can watch calls instead of presence: the dialog event package (:rfc:`4235`),
used for Busy Lamp Field, with :cpp:any:`pj::Buddy::subscribeDlgEvent()` and the
callback :cpp:any:`pj::Buddy::onBuddyDlgEventState()`, in PJSUA2 since 2.16
(:pr:`4328`). Only one of the two subscriptions can be active at a time, and PJSUA2 does
not yet give the dialog information to the application; see
:doc:`/guides/sip/blf-dialog-event`.


Answering subscriptions
-----------------------

Others subscribe to the account's presence in the same way. By default the library
accepts every subscription and sends the account's status. To decide,
implement :cpp:any:`pj::Account::onIncomingSubscribe()`, which gets the subscriber's
address in ``fromUri`` and the request in ``rdata``, and set ``code``:

- 200, the default, accepts the subscription; the library sends the first NOTIFY when
  the callback returns.
- A code of 300 or more rejects it.
- 202 decides later, for example after asking the user. The callback must return at
  once; after it returns, send a NOTIFY with the state
  ``PJSIP_EVSUB_STATE_PENDING`` with :cpp:any:`pj::Account::presNotify()`, and later
  one with ``PJSIP_EVSUB_STATE_ACTIVE`` to accept or ``PJSIP_EVSUB_STATE_TERMINATED`` to
  reject. ``srvPres`` identifies the subscription in these calls.

For the later decision, the account keeps ``srvPres`` in a member of its own,
``pendingSub`` (a ``void *``), and ``acc`` is the account:

.. code-block:: c++

   void MyAccount::onIncomingSubscribe(OnIncomingSubscribeParam &prm)
   {
       prm.code = PJSIP_SC_ACCEPTED;
       pendingSub = prm.srvPres;    /* then ask the user, without waiting */
   }

   /* After the callback has returned */
   PresNotifyParam notify;
   notify.srvPres = pendingSub;
   notify.state = PJSIP_EVSUB_STATE_PENDING;
   notify.withBody = true;          /* PresNotifyParam has no constructor */
   acc.presNotify(notify);

   /* When the user has accepted */
   notify.state = PJSIP_EVSUB_STATE_ACTIVE;
   acc.presNotify(notify);


Telling the account's presence
------------------------------

:cpp:any:`pj::Account::setOnlineStatus()` sets the account's status, a
:cpp:any:`pj::PresenceStatus`: ``status``, online or not, and optionally ``activity``,
``note`` and ``rpidId``. The library sends it in a NOTIFY to every subscriber. Until
the application calls it, the account says it is offline. Here ``acc`` is the account:

.. code-block:: c++

   PresenceStatus ps;
   ps.status = PJSUA_BUDDY_STATUS_ONLINE;
   ps.activity = PJRPID_ACTIVITY_BUSY;
   ps.note = "In a meeting";
   acc.setOnlineStatus(ps);

With a presence server, which collects the status of its users and answers the
subscriptions for them, set ``publishEnabled`` in the account's
:cpp:any:`pj::AccountPresConfig` (``AccountConfig::presConfig``), false by default: the
library then also sends the status to the server in PUBLISH requests (:rfc:`3903`).


Instant messages
----------------

:cpp:any:`pj::Buddy::sendInstantMessage()` sends a message in a SIP MESSAGE request
(:rfc:`3428`), with a :cpp:any:`pj::SendInstantMessageParam`: ``content``, and
``contentType``, "text/plain" by default. A buddy sends messages without a subscription;
create one with ``subscribe`` false to message an address. Its account's route set and
credentials apply. :cpp:any:`pj::Account::onInstantMessageStatus()` reports the result,
with the SIP status code in ``code`` and the ``userData`` given when sending.

:cpp:any:`pj::Buddy::sendTypingIndication()` tells the buddy that the user is typing, or
has stopped, with an "is composing" MESSAGE (:rfc:`3994`); no status is reported for it.

:cpp:any:`pj::Account::onInstantMessage()` and :cpp:any:`pj::Account::onTypingIndication()`
report the messages and typing indications received outside calls, with the sender in
``fromUri``. :cpp:any:`pj::Account::findBuddy2()` finds the buddy of the sender, if it
is one.

Messages can also be sent inside a call, with :cpp:any:`pj::Call::sendInstantMessage()`
and :cpp:any:`pj::Call::sendTypingIndication()`; the status of an outgoing message is
reported in :cpp:any:`pj::Call::onInstantMessageStatus()`. Messages and typing
indications received inside a call are reported in :cpp:any:`pj::Call::onInstantMessage()`
and :cpp:any:`pj::Call::onTypingIndication()`. Sending messages outside calls is usually
more appropriate, but handle the messages received inside calls as well.

SIP MESSAGE carries separate messages, as in a chat. For text sent as it is typed,
character by character within a call (:rfc:`4103`, for accessibility), use real-time
text instead; see :ref:`guide_realtime_text`.


A program
---------

This program adds its own address as a buddy, so that the account answers its own
subscription and messages, then changes the account's status, and sends a typing
indication and a message. It uses the classes of :doc:`account`, with presence and
message callbacks:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>

   using namespace pj;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> notify_count(0);
   static std::atomic<int> message_count(0);    /* delivery reports */

   class MyBuddy : public Buddy
   {
   public:
       void onBuddyState() override
       {
           BuddyInfo bi = getInfo();

           std::cout << "Buddy " << bi.uri << ": subscription "
                     << bi.subStateName << ", " << bi.presStatus.statusText
                     << std::endl;
           if (bi.subState == PJSIP_EVSUB_STATE_ACTIVE)
               ++notify_count;
       }
   };

   class MyAccount : public Account
   {
   public:
       ~MyAccount()
       {
           shutdown();
       }

       /* Accept every subscription; set prm.code to reject or to decide later */
       void onIncomingSubscribe(OnIncomingSubscribeParam &prm) override
       {
           std::cout << "Subscription from " << prm.fromUri << std::endl;
       }

       void onInstantMessage(OnInstantMessageParam &prm) override
       {
           std::cout << "Message from " << prm.fromUri << " (" << prm.contentType
                     << "): " << prm.msgBody << std::endl;
       }

       void onInstantMessageStatus(OnInstantMessageStatusParam &prm) override
       {
           std::cout << "Message to " << prm.toUri << ": " << prm.code << " "
                     << prm.reason << std::endl;
           ++message_count;
       }

       void onTypingIndication(OnTypingIndicationParam &prm) override
       {
           std::cout << prm.fromUri << (prm.isTyping ? " is typing" :
                     " stopped typing") << std::endl;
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

   /* The buddy is deleted when this function returns, before the account */
   static void demo(MyAccount &acc)
   {
       /* Our own address as a buddy, so the account answers its own requests */
       MyBuddy buddy;
       BuddyConfig cfg;
       cfg.uri = "sip:127.0.0.1:50060";
       cfg.subscribe = true;
       buddy.create(acc, cfg);
       wait_until([] { return notify_count == 1; });

       /* Change the account's status: subscribers get a NOTIFY */
       std::cout << "-- Busy" << std::endl;
       PresenceStatus ps;
       ps.status = PJSUA_BUDDY_STATUS_ONLINE;
       ps.activity = PJRPID_ACTIVITY_BUSY;
       ps.note = "In a meeting";
       acc.setOnlineStatus(ps);
       wait_until([] { return notify_count == 2; });

       /* A typing indication, then a message */
       std::cout << "-- Message" << std::endl;
       SendTypingIndicationParam typing;
       typing.isTyping = true;
       buddy.sendTypingIndication(typing);

       SendInstantMessageParam im;
       im.content = "Hello";
       buddy.sendInstantMessage(im);
       wait_until([] { return message_count == 1; });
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

           demo(acc);

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output:

.. code-block:: text

   13:54:32.084         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   13:54:32.084         sip_endpoint.c  .Creating endpoint instance...
   13:54:32.084                  pjlib  .select() I/O Queue created (0x5cf2bea3b218)
   13:54:32.084         sip_endpoint.c  .Module "mod-msg-print" registered
   13:54:32.084        sip_transport.c  .Transport manager created.
   13:54:32.084           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Buddy sip:127.0.0.1:50060: subscription SENT, ?
   Subscription from <sip:127.0.0.1>
   Buddy sip:127.0.0.1:50060: subscription ACCEPTED, ?
   Buddy sip:127.0.0.1:50060: subscription ACTIVE, Offline
   -- Busy
   Buddy sip:127.0.0.1:50060: subscription ACTIVE, In a meeting
   -- Message
   <sip:127.0.0.1> is typing
   Message from <sip:127.0.0.1> (text/plain): Hello
   Message to sip:127.0.0.1:50060: 200 OK

The subscription goes from SENT to ACCEPTED, when the 200 response arrives, and to
ACTIVE with the first NOTIFY, which says "Offline": the account has not set its status
yet. After ``setOnlineStatus()``, the next NOTIFY carries the note. The typing indication
and the message arrive in ``onTypingIndication()`` and ``onInstantMessage()``, and only
the message's delivery is reported.

Next, :doc:`network-security` explains NAT traversal, TLS and SRTP, and network changes.
