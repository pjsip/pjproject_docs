PJSUA-LIB Presence and Instant Messaging
========================================

A PJSUA-LIB application keeps a list of buddies, the people or SIP endpoints whose
presence it watches, tells its own presence to those who watch it, and exchanges instant
messages. This page explains these in C. It is part of the :doc:`PJSUA-LIB Guide
</pjsua-lib/intro>`, applies to the current PJSIP release, and gives the release that
added a recent feature. Its snippets go into an application built as in
:doc:`/get-started/c`; each says where in :ref:`the life cycle <pjsua_lib_life_cycle>`
it belongs.

.. contents:: Table of Contents
    :depth: 2


The callbacks
-------------

The events of presence and messaging come through callbacks in
:cpp:any:`pjsua_callback`. They run in the library's worker thread:

- :cpp:any:`pjsua_callback::on_buddy_state`: a buddy's subscription or status changed
  (see `Watching a buddy's presence`_).
- :cpp:any:`pjsua_callback::on_incoming_subscribe`: someone asks to subscribe to an
  account's presence (see `Answering subscriptions`_).
- :cpp:any:`pjsua_callback::on_pager2`, :cpp:any:`pjsua_callback::on_pager_status2` and
  :cpp:any:`pjsua_callback::on_typing2`: an instant message received, the result of one
  sent, and a typing indication (see `Instant messages`_).

Set them in the :cpp:any:`pjsua_config`, ``cfg``, before :cpp:any:`pjsua_init()`, along
with the call callbacks. For the two callbacks shown below:

.. code-block:: c

   cfg.cb.on_buddy_state = &on_buddy_state;
   cfg.cb.on_pager2 = &on_pager2;

The older :cpp:any:`pjsua_callback::on_pager`, :cpp:any:`pjsua_callback::on_pager_status`
and :cpp:any:`pjsua_callback::on_typing` give the same events without the SIP message and
the account.

Buddies, subscriptions and messages use an account, so the application adds them after
:cpp:any:`pjsua_start()` and the account (see :doc:`accounts`). :cpp:any:`pjsua_destroy()`
ends the subscriptions.


Buddies
-------

A buddy is identified by a :cpp:any:`pjsua_buddy_id`. To add one, fill a
:cpp:any:`pjsua_buddy_config` with :cpp:any:`pjsua_buddy_config_default()` and call
:cpp:any:`pjsua_buddy_add()`:

- ``uri``: the buddy's address, such as ``sip:bob@example.com``.
- ``subscribe``: true to subscribe to its presence at once; false by default.
- ``acc_id``: the account whose route set and credentials the subscription uses. The
  default, ``PJSUA_INVALID_ID``, lets the library choose the account that best matches
  the buddy's address (:cpp:any:`pjsua_acc_find_for_outgoing()`) each time it subscribes.
  An account set here must stay valid as long as the buddy exists.
- ``user_data``: the application's own data, which
  :cpp:any:`pjsua_buddy_get_user_data()` returns.

Here ``acc_id`` is the ID of an account, from :cpp:any:`pjsua_acc_add()`:

.. code-block:: c

   pjsua_buddy_config buddy_cfg;
   pjsua_buddy_id buddy_id;
   pj_status_t status;

   pjsua_buddy_config_default(&buddy_cfg);
   buddy_cfg.uri = pj_str("sip:bob@example.com");
   buddy_cfg.subscribe = PJ_TRUE;
   buddy_cfg.acc_id = acc_id;
   status = pjsua_buddy_add(&buddy_cfg, &buddy_id);

The library has up to :c:macro:`PJSUA_MAX_BUDDIES` buddies, 256 by default, for all
accounts together. :cpp:any:`pjsua_buddy_del()` removes a buddy, ending its subscription.
:cpp:any:`pjsua_enum_buddies()` lists the buddies, :cpp:any:`pjsua_get_buddy_count()`
gives their number, and :cpp:any:`pjsua_buddy_find()` finds the buddy with an address,
or returns ``PJSUA_INVALID_ID``.


Watching a buddy's presence
---------------------------

:cpp:any:`pjsua_buddy_subscribe_pres()` starts or stops the subscription: a SUBSCRIBE
request for the presence event (:rfc:`3856`), which asks for 600 seconds by default
(:c:macro:`PJSIP_PRES_DEFAULT_EXPIRES`) and is refreshed by the library. The buddy
answers with NOTIFY requests, carrying its status (PIDF, :rfc:`3863`, with the RPID
extension, :rfc:`4480`), now and every time it changes.

If the buddy answers the SUBSCRIBE with 423 (Interval Too Brief) and a ``Min-Expires``
header larger than the interval asked for, the library sends the SUBSCRIBE again with
that interval, and uses it for the refreshes; it does this for at most three 423
responses in a row. This is in pjproject ``master`` after 2.18 (:pr:`5566`), for every
event subscription; up to 2.18, a 423 ends the subscription.

:cpp:any:`pjsua_callback::on_buddy_state` is called when the subscription or the status
changes, with the buddy's ID. :cpp:any:`pjsua_buddy_get_info()` returns a
:cpp:any:`pjsua_buddy_info`:

- ``sub_state`` and ``sub_state_name``: the state of the subscription, such as
  ``PJSIP_EVSUB_STATE_ACTIVE``; when it ends, ``sub_term_code`` and ``sub_term_reason``
  say why.
- ``status``: ``PJSUA_BUDDY_STATUS_ONLINE``, ``PJSUA_BUDDY_STATUS_OFFLINE``, or
  ``PJSUA_BUDDY_STATUS_UNKNOWN`` until a NOTIFY with a status arrives.
- ``rpid``: the RPID information, a :cpp:any:`pjrpid_element`: ``activity``, such as
  ``PJRPID_ACTIVITY_BUSY`` or ``PJRPID_ACTIVITY_AWAY``, and ``note``, the buddy's text.
- ``status_text``: the note, or "Online", "Offline" or "?" when there is none.
- ``contact``: the buddy's Contact, once the subscription is established.
- ``pres_status``: the whole status received, a :cpp:any:`pjsip_pres_status`. Its
  ``tuple_node`` is valid only inside the buddy callbacks. In pjproject ``master`` after
  2.18 (:commit:`175567518`), its strings are copies, and those that do not fit the buddy
  info's buffer are left empty; a long note in ``status_text`` is truncated.

.. code-block:: c

   static void on_buddy_state(pjsua_buddy_id buddy_id)
   {
       pjsua_buddy_info bi;

       if (pjsua_buddy_get_info(buddy_id, &bi) != PJ_SUCCESS)
           return;
       PJ_LOG(3, ("app", "Buddy %.*s: subscription %s, %.*s",
                  (int)bi.uri.slen, bi.uri.ptr, bi.sub_state_name,
                  (int)bi.status_text.slen, bi.status_text.ptr));
   }

A new subscription goes through these states, each reported to this callback:
``SENT`` when the SUBSCRIBE goes out, with the status "?"; ``ACCEPTED`` when the 2xx
response arrives; and ``ACTIVE`` with the first NOTIFY, which carries the status. Later
NOTIFYs report each change of status with ``ACTIVE``, and ``TERMINATED`` comes when the
subscription ends, including at :cpp:any:`pjsua_destroy()`.

When a subscription fails, or the buddy ends it, the library subscribes again after
about 300 seconds (:c:macro:`PJSUA_PRES_TIMER`), unless the buddy asked for another time.
:cpp:any:`pjsua_buddy_update_pres()` subscribes again at once.
:cpp:any:`pjsua_callback::on_buddy_evsub_state` reports each change of the subscription
with the SIP event that caused it, for an application that needs the messages.

A buddy can watch calls instead of presence: the dialog event package (:rfc:`4235`), used
for Busy Lamp Field, since 2.15 (:pr:`3754`). Set ``subscribe_dlg_event`` instead of
``subscribe``, or call :cpp:any:`pjsua_buddy_subscribe_dlg_event()`;
:cpp:any:`pjsua_callback::on_buddy_dlg_event_state` reports the changes, and
:cpp:any:`pjsua_buddy_get_dlg_event_info()` returns the dialog's state. Only one of the two
subscriptions can be active at a time. See :doc:`/guides/sip/blf-dialog-event`.


Answering subscriptions
-----------------------

Others subscribe to an account's presence in the same way. Without
:cpp:any:`pjsua_callback::on_incoming_subscribe`, the library accepts every subscription
and sends the account's status. The callback gets the account, the subscriber's address
in ``from``, the buddy with that address if there is one, and the request, and decides
with ``code``:

- 200, the default, accepts the subscription; the library sends the first NOTIFY when
  the callback returns.
- A code of 300 or more rejects it, with ``reason`` as the reason phrase.
- 202 decides later, for example after asking the user. The callback must return at
  once; after it returns, send a NOTIFY with the state ``PJSIP_EVSUB_STATE_PENDING`` with
  :cpp:any:`pjsua_pres_notify()`, and later one with ``PJSIP_EVSUB_STATE_ACTIVE`` to
  accept or ``PJSIP_EVSUB_STATE_TERMINATED`` to reject. ``srv_pres`` identifies the
  subscription in these calls.

For the later decision, keep the account and ``srv_pres``:

.. code-block:: c

   static pjsua_acc_id pending_acc;
   static pjsua_srv_pres *pending_sub;

   static void on_incoming_subscribe(pjsua_acc_id acc_id,
                                     pjsua_srv_pres *srv_pres,
                                     pjsua_buddy_id buddy_id,
                                     const pj_str_t *from,
                                     pjsip_rx_data *rdata,
                                     pjsip_status_code *code,
                                     pj_str_t *reason,
                                     pjsua_msg_data *msg_data)
   {
       *code = PJSIP_SC_ACCEPTED;
       pending_acc = acc_id;
       pending_sub = srv_pres;     /* then ask the user, without waiting */
   }

   /* After the callback has returned */
   pjsua_pres_notify(pending_acc, pending_sub, PJSIP_EVSUB_STATE_PENDING,
                     NULL, NULL, PJ_TRUE, NULL);

   /* When the user has accepted */
   pjsua_pres_notify(pending_acc, pending_sub, PJSIP_EVSUB_STATE_ACTIVE,
                     NULL, NULL, PJ_TRUE, NULL);

:cpp:any:`pjsua_callback::on_srv_subscribe_state` reports the changes of these
subscriptions; once one is ``PJSIP_EVSUB_STATE_TERMINATED``, its ``srv_pres`` is no
longer valid.


Telling the account's presence
------------------------------

:cpp:any:`pjsua_acc_set_online_status()` sets whether the account is online, and
:cpp:any:`pjsua_acc_set_online_status2()` adds a :cpp:any:`pjrpid_element` with the
activity and a note. The library sends the status in a NOTIFY to every subscriber. Until
the application sets it, the account says it is offline, so its subscribers see
"Offline". Here ``acc_id`` is the account:

.. code-block:: c

   pjrpid_element rpid;
   pj_status_t status;

   pj_bzero(&rpid, sizeof(rpid));
   rpid.type = PJRPID_ELEMENT_TYPE_PERSON;
   rpid.activity = PJRPID_ACTIVITY_BUSY;
   rpid.note = pj_str("In a meeting");
   status = pjsua_acc_set_online_status2(acc_id, PJ_TRUE, &rpid);

With a presence server, which collects the status of its users and answers the
subscriptions for them, set :cpp:any:`pjsua_acc_config::publish_enabled`, false by
default: the library then also sends the status to the server in PUBLISH requests
(:rfc:`3903`).


Instant messages
----------------

:cpp:any:`pjsua_im_send()` sends a message in a SIP MESSAGE request (:rfc:`3428`), to any
address, with the route set and credentials of the account given; no buddy is needed.
Its MIME type is "text/plain" when the ``mime_type`` argument is NULL. Here ``acc_id`` is
the account:

.. code-block:: c

   pj_str_t to = pj_str("sip:bob@example.com");
   pj_str_t text = pj_str("Hello");
   pj_status_t status;

   status = pjsua_im_send(acc_id, &to, NULL, &text, NULL, NULL);

:cpp:any:`pjsua_callback::on_pager_status2` reports the result, with the SIP status code
and the ``user_data`` given to :cpp:any:`pjsua_im_send()`.
:cpp:any:`pjsua_im_typing()` tells the other side that the user is typing, or has
stopped, with an "is composing" MESSAGE (:rfc:`3994`); no status is reported for it.

:cpp:any:`pjsua_callback::on_pager2` and :cpp:any:`pjsua_callback::on_typing2` report the
messages and typing indications received, with the sender in ``from`` and the account
most suitable for the message:

.. code-block:: c

   static void on_pager2(pjsua_call_id call_id, const pj_str_t *from,
                         const pj_str_t *to, const pj_str_t *contact,
                         const pj_str_t *mime_type, const pj_str_t *body,
                         pjsip_rx_data *rdata, pjsua_acc_id acc_id)
   {
       PJ_LOG(3, ("app", "Message from %.*s: %.*s",
                  (int)from->slen, from->ptr, (int)body->slen, body->ptr));
   }

Messages can also be sent inside a call, with :cpp:any:`pjsua_call_send_im()` and
:cpp:any:`pjsua_call_send_typing_ind()`. The same callbacks report them, with the call's
ID in ``call_id``, which is ``PJSUA_INVALID_ID`` for messages outside calls. Sending
messages outside calls is usually more appropriate, but handle the messages received
inside calls as well.

SIP MESSAGE carries separate messages, as in a chat. For text sent as it is typed,
character by character within a call (:rfc:`4103`, for accessibility), use real-time
text instead; see :ref:`guide_realtime_text`.

Next, :doc:`network-security/index` explains NAT traversal, TLS and SRTP, and network
changes.
