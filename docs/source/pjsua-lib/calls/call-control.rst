PJSUA-LIB Call Control: Hold, Transfer and DTMF
===============================================

This page explains how a PJSUA-LIB application controls a call while it runs: putting it
on hold and resuming it, sending and receiving DTMF, transferring it, following
redirection, and sending re-INVITE, UPDATE and other requests, in C. It is part of the
:doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, builds on
:doc:`making-and-receiving-calls`, and applies to the current PJSIP release; a feature
added recently says which release added it.

.. contents:: Table of Contents
    :depth: 2


Putting a call on hold
----------------------

:cpp:any:`pjsua_call_set_hold2()` puts a call on hold with a re-INVITE whose SDP marks
the streams ``sendonly``, or ``inactive`` if this side was not sending:

.. code-block:: c

   pjsua_call_set_hold2(call_id, 0, NULL);

Its only option is ``PJSUA_CALL_UPDATE_CONTACT``. When the other side answers,
:cpp:any:`pjsua_callback::on_call_media_state` reports the audio as
``PJSUA_CALL_MEDIA_LOCAL_HOLD`` on this side, and ``PJSUA_CALL_MEDIA_REMOTE_HOLD`` on the
other. The call stays on hold, through later re-INVITEs and UPDATEs from either side,
until it is resumed with a re-INVITE or UPDATE that has the ``PJSUA_CALL_UNHOLD`` flag:

.. code-block:: c

   pjsua_call_info ci;
   pjsua_call_setting opt;

   pjsua_call_get_info(call_id, &ci);
   opt = ci.setting;
   opt.flag |= PJSUA_CALL_UNHOLD;
   pjsua_call_reinvite2(call_id, &opt, NULL);

Start from the call's current setting, :cpp:any:`pjsua_call_info::setting`, as above. A
setting given to :cpp:any:`pjsua_call_reinvite2()` is applied as it is: one from
:cpp:any:`pjsua_call_setting_default()` would bring back the default streams, such as a
text stream that the call was made without. A NULL setting keeps the call's setting,
but cannot carry the flag.

The account's ``call_hold_type`` says how the hold is offered; see
:doc:`making-and-receiving-calls`.


Sending and receiving DTMF
--------------------------

:cpp:any:`pjsua_call_dial_dtmf()` sends DTMF digits as RFC 2833 events in the audio
stream, the method that most peers expect:

.. code-block:: c

   pj_str_t digits = pj_str("1234#");

   pjsua_call_dial_dtmf(call_id, &digits);

It fails if the call has no audio, or if the other side did not accept the
``telephone-event`` payload in its SDP. :cpp:any:`pjsua_call_send_dtmf()` chooses the
method and the duration of each digit, in a :cpp:any:`pjsua_call_send_dtmf_param`
filled by :cpp:any:`pjsua_call_send_dtmf_param_default()`:

- ``method``: ``PJSUA_DTMF_METHOD_RFC2833`` (the default), or
  ``PJSUA_DTMF_METHOD_SIP_INFO``, one INFO request per digit with an
  ``application/dtmf-relay`` body, since 2.8.
- ``duration``: the length of each digit, 160 ms by default
  (``PJSUA_CALL_SEND_DTMF_DURATION_DEFAULT``).
- ``digits``: the digits.

Digits received are reported in one of three callbacks. PJSUA-LIB calls only the first
of them that the application sets, in this order:

- :cpp:any:`pjsua_callback::on_dtmf_event`: the start of a digit, updates while it lasts,
  and its end, with the duration so far, since 2.11 (:pr:`2447`). Its ``flags`` has
  ``PJMEDIA_STREAM_DTMF_IS_UPDATE`` for an update, and ``PJMEDIA_STREAM_DTMF_IS_END`` at
  the end, which may be lost with the packets that carry it. A digit in an INFO request
  is reported once, as ended, with the duration in the request.
- :cpp:any:`pjsua_callback::on_dtmf_digit2`: once per digit, with the digit and the
  method, in a :cpp:any:`pjsua_dtmf_info`. The duration of a digit in RTP is
  ``PJSUA_UNKNOWN_DTMF_DURATION``, since the digit is reported when it starts.
- :cpp:any:`pjsua_callback::on_dtmf_digit`: once per digit, with the digit only, and
  only for digits in RTP: digits in INFO requests are not reported to it.

For example, set in :cpp:any:`pjsua_config::cb` before :cpp:any:`pjsua_init()`:

.. code-block:: c

   static void on_dtmf_digit2(pjsua_call_id call_id, const pjsua_dtmf_info *info)
   {
       printf("Call %d: DTMF digit %c (%s)\n", call_id, info->digit,
              info->method == PJSUA_DTMF_METHOD_SIP_INFO ?
                  "SIP INFO" : "RFC 2833");
   }

:doc:`/guides/sip/dtmf` explains the methods in detail, including tuning RFC 2833 and
sending and detecting DTMF as tones in the audio.


Transferring a call
-------------------

**Blind transfer.** :cpp:any:`pjsua_call_xfer()` asks the other side, with a REFER
request, to call another address:

.. code-block:: c

   pj_str_t target = pj_str("sip:carol@example.com");

   pjsua_call_xfer(call_id, &target, NULL);

:cpp:any:`pjsua_callback::on_call_transfer_status` then reports the progress of the new
call: first 100 Accepted when the other side accepts the REFER, then the status codes of
the new call, which the other side sends in NOTIFY requests. ``final`` marks the last
report, and setting ``*p_cont`` to ``PJ_FALSE`` stops the reports. The library does not
end the call; the application normally hangs it up when the transfer succeeds. Without
this callback, the progress is not reported.

.. code-block:: c

   static void on_call_transfer_status(pjsua_call_id call_id, int st_code,
                                       const pj_str_t *st_text,
                                       pj_bool_t final, pj_bool_t *p_cont)
   {
       printf("Call %d: transfer status %d %.*s\n", call_id, st_code,
              (int)st_text->slen, st_text->ptr);
       if (final && st_code / 100 == 2) {
           /* Transferred: end this call */
           *p_cont = PJ_FALSE;
           pjsua_call_hangup(call_id, 0, NULL, NULL);
       }
   }

**Receiving a transfer request.** When the other side sends a REFER, PJSUA-LIB accepts
it with 202 Accepted and makes the new call itself, from the same account, to the
address in the request. :cpp:any:`pjsua_callback::on_call_transfer_request2` is called
first, with the address, ``dst``. The application may set ``*code`` to a 3xx to 6xx
code, such as 603 Decline, to reject the request, and may change ``opt``, the setting of
the new call, which starts as the current call's. The new call gets the current call's
user data, and is reported in :cpp:any:`pjsua_callback::on_call_state` like any other
outgoing call.

**Attended transfer.** The application first calls the transfer target, then asks the
other side to call the target in place of that second call, with
:cpp:any:`pjsua_call_xfer_replaces()`:

.. code-block:: c

   /* call_id is with the person to transfer, target_call_id with the target */
   pjsua_call_xfer_replaces(call_id, target_call_id, 0, NULL);

The target receives an INVITE with a Replaces header.
:cpp:any:`pjsua_callback::on_call_replace_request2` is called with the ID of the call
that it replaces, where the application may reject it with a status code, or change the
setting of the new call. If it does not, PJSUA-LIB answers the new call itself, without
calling :cpp:any:`pjsua_callback::on_incoming_call`, reports the two call IDs in
:cpp:any:`pjsua_callback::on_call_replaced`, and ends the replaced call. The library
does not check that the sender may replace the call (RFC 3891 section 3); an application
that needs this checks it in :cpp:any:`pjsua_callback::on_call_replace_request2`.
``PJSUA_XFER_NO_REQUIRE_REPLACES`` in the options of
:cpp:any:`pjsua_call_xfer_replaces()` leaves out "Require: replaces" from the INVITE that
the REFER asks for.


Redirection
-----------

When an outgoing call receives a 3xx response, with the addresses to try,
:cpp:any:`pjsua_callback::on_call_redirected` is called for each target. Without this
callback the call does not follow the redirection: it ends, as with
``PJSIP_REDIRECT_STOP``. To follow it, return:

- ``PJSIP_REDIRECT_ACCEPT``: send the INVITE to this target;
- ``PJSIP_REDIRECT_ACCEPT_REPLACE``: the same, and put the target in the To header;
- ``PJSIP_REDIRECT_REJECT``: skip this target and try the next one, if any;
- ``PJSIP_REDIRECT_PENDING``: decide later, for example after asking the user, with
  :cpp:any:`pjsua_call_process_redirect()`.

.. code-block:: c

   static pjsip_redirect_op on_call_redirected(pjsua_call_id call_id,
                                               const pjsip_uri *target,
                                               const pjsip_event *e)
   {
       char uri[PJSIP_MAX_URL_SIZE];
       int len;

       PJ_UNUSED_ARG(e);
       len = pjsip_uri_print(PJSIP_URI_IN_FROMTO_HDR, target, uri,
                             sizeof(uri) - 1);
       uri[len < 0 ? 0 : len] = '\0';
       printf("Call %d redirected to %s\n", call_id, uri);
       return PJSIP_REDIRECT_ACCEPT_REPLACE;
   }

See :doc:`/guides/sip/redirection`.


Re-INVITE and UPDATE
--------------------

:cpp:any:`pjsua_call_reinvite2()` and :cpp:any:`pjsua_call_update2()` send a re-INVITE
or an UPDATE with a new SDP offer. With a NULL setting, the call keeps its setting;
otherwise the new setting is applied, for example to add or remove streams. The flags of
:cpp:any:`pjsua_call_setting::flag` include:

- ``PJSUA_CALL_UNHOLD``: resume a call that is on hold.
- ``PJSUA_CALL_UPDATE_CONTACT``, ``PJSUA_CALL_UPDATE_VIA``: put the account's current
  Contact or Via address in the request, for example after the IP address has changed
  (see :doc:`/pjsua-lib/network-security/network-changes`).
- ``PJSUA_CALL_REINIT_MEDIA``: recreate the media and its transport.
- ``PJSUA_CALL_NO_SDP_OFFER``: send the request without SDP.
- ``PJSUA_CALL_SET_MEDIA_DIR``: set the direction of the streams (see
  :doc:`making-and-receiving-calls`).

The result is reported in :cpp:any:`pjsua_callback::on_call_media_state`.

A re-INVITE or UPDATE from the other side is answered by the library, with the call's
current setting. Callbacks let the application take part:

- :cpp:any:`pjsua_callback::on_call_rx_offer`: a new offer has arrived. Change ``opt`` to
  answer with another setting, or set ``*code`` to 488 Not Acceptable Here to reject it.
- :cpp:any:`pjsua_callback::on_call_rx_reinvite`: a re-INVITE has arrived. Set
  ``*async`` to answer it later with :cpp:any:`pjsua_call_answer_with_sdp()`, for
  example with an SDP of the application's own. Since 2.18 (:pr:`5265`), it is also
  called for a re-INVITE without SDP, with a NULL offer, when
  :cpp:any:`pjsua_config::notify_offerless_reinvite` is set.
- :cpp:any:`pjsua_callback::on_call_tx_offer`: a re-INVITE without SDP has arrived, so
  this side makes the offer; change ``opt`` to make a different one.
- :cpp:any:`pjsua_callback::on_call_sdp_created`: the library has created a local SDP,
  offer or answer, which the application may modify before it is sent.
- :cpp:any:`pjsua_callback::on_call_send_ack`: a 2xx response to an INVITE needs an ACK,
  for example one that carries a late SDP offer. When the callback returns ``PJ_TRUE``,
  the application sends the ACK itself with :cpp:any:`pjsua_call_send_ack()`, with the
  SDP answer. Since 2.18 (:pr:`5265`).


Other requests in a call
------------------------

:cpp:any:`pjsua_call_send_request()` sends another request inside the call, such as
INFO, with headers and a body in a :cpp:any:`pjsua_msg_data`:

.. code-block:: c

   pj_str_t method = pj_str("INFO");
   pjsua_msg_data msg_data;

   pjsua_msg_data_init(&msg_data);
   msg_data.content_type = pj_str("application/json");
   msg_data.msg_body = pj_str("{\"button\": 3}");
   pjsua_call_send_request(call_id, &method, &msg_data);

Do not use it for requests that change the call itself, such as re-INVITE, UPDATE,
PRACK or BYE; use the functions above. :cpp:any:`pjsua_callback::on_call_tsx_state`
reports the transactions of the call, such as the response to the request, and can
answer requests that the library does not handle.

If such a request fails with 408 Request Timeout, a transaction timeout or 481
Call/Transaction Does Not Exist, RFC 3261 says to end the call, and the library does.
Since 2.18 (:pr:`5000`), :cpp:any:`pjsua_callback::on_call_tsx_terminate_session` is
called first, and the application may return ``PJ_TRUE`` to keep the call, for example
when only an INFO failed. Set it before :cpp:any:`pjsua_init()`; set later, it has no
effect. It runs while the library holds the dialog's lock: it must not call PJSUA-LIB
functions that take the library's lock; defer that work, for example with
:cpp:any:`pjsua_schedule_timer2()`.

:cpp:any:`pjsua_call_remote_has_cap()` tells whether the other side declared a method or
an extension in its Allow, Accept or Supported header, for example whether it allows
INFO before sending one.

Next, :doc:`call-quality` explains how to measure the media quality of a call.
