PJSUA-LIB Objects, Callbacks and Configuration
==============================================

This page explains the building blocks of a PJSUA-LIB application: the library's
lifecycle, its objects and their IDs, the callbacks, and the layers it builds on. It is
part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`; :doc:`/pjsua-lib/getting-started`
shows them in a complete program, and :doc:`/api/pjsua-lib/api-groups` lists the whole
API.

.. PLACEHOLDER: partly written

.. note::

   **To be written.** The text below comes from the PJSUA-LIB reference. Still to add:
   the configuration structures (:cpp:any:`pjsua_config`,
   :cpp:any:`pjsua_logging_config`, :cpp:any:`pjsua_media_config`,
   :cpp:any:`pjsua_acc_config`) and their default functions, and the callbacks by area.

.. contents:: Table of Contents
    :depth: 2


One instance and its lifecycle
------------------------------

PJSUA-LIB is a single instance per process, with no handle to pass around. Its
:doc:`base API </api/generated/pjsip/group/group__PJSUA__LIB__BASE>` sets it up in a
fixed order:

#. :cpp:any:`pjsua_create()` initializes PJLIB and PJLIB-UTIL and creates the SIP
   endpoint.
#. :cpp:any:`pjsua_init()` applies the settings, in :cpp:any:`pjsua_config` (with the
   callbacks), :cpp:any:`pjsua_logging_config` and :cpp:any:`pjsua_media_config`, and
   creates the media endpoint and the conference bridge.
#. The application creates its transports and accounts.
#. :cpp:any:`pjsua_start()` starts the library.
#. :cpp:any:`pjsua_destroy()` ends the calls, unregisters the accounts and shuts
   everything down.

Each settings structure has a function that fills it with the defaults, such as
:cpp:any:`pjsua_config_default()`; call it first, then change the fields you need.


Objects are IDs
---------------

Calls, accounts, buddies, transports, conference ports, WAV players and recorders are
identified by small integers (:cpp:any:`pjsua_call_id`, :cpp:any:`pjsua_acc_id`, and so
on), not pointers, and :cpp:any:`PJSUA_INVALID_ID` (-1) means none. The library keeps
the objects in fixed arrays: at most :c:macro:`PJSUA_MAX_CALLS` calls (4 by default,
and :cpp:any:`pjsua_config::max_calls` at run time), :c:macro:`PJSUA_MAX_ACC` accounts
(8) and :c:macro:`PJSUA_MAX_BUDDIES` buddies (256); to raise the compile-time limits, set
them in ``config_site.h``. An ID is reused once its object is gone, so an application
must not keep a call ID after the call is disconnected. Information about an object is
copied out with functions such as :cpp:any:`pjsua_call_get_info()`.


Callbacks and threads
---------------------

The application learns about events through the callbacks in :cpp:any:`pjsua_callback`,
set in :cpp:any:`pjsua_config::cb`: :cpp:any:`pjsua_callback::on_incoming_call`,
:cpp:any:`pjsua_callback::on_call_state`,
:cpp:any:`pjsua_callback::on_call_media_state`,
:cpp:any:`pjsua_callback::on_reg_state2`, :cpp:any:`pjsua_callback::on_buddy_state`,
:cpp:any:`pjsua_callback::on_pager2` and many more.

PJSUA-LIB has one worker thread by default (:cpp:any:`pjsua_config::thread_cnt`), which
polls the SIP transports and timers and runs most callbacks, and a media worker thread
for the RTP sockets (:cpp:any:`pjsua_media_config::thread_cnt`). With
:cpp:any:`pjsua_config::thread_cnt` set to 0, the application polls the library itself
with :cpp:any:`pjsua_handle_events()`. The API is thread safe; a thread that the
application creates must be registered with PJLIB, with :cpp:any:`pj_thread_register()`,
before it calls PJSUA-LIB.


Transports and accounts
-----------------------

:doc:`Transports </api/generated/pjsip/group/group__PJSUA__LIB__TRANSPORT>` are created
with :cpp:any:`pjsua_transport_create()`: UDP, TCP and TLS, over IPv4 and IPv6. An
:doc:`account </api/generated/pjsip/group/group__PJSUA__LIB__ACC>` is the identity used
in requests: :cpp:any:`pjsua_acc_add()` adds one from a :cpp:any:`pjsua_acc_config`,
with its SIP URI, registrar, credentials, proxies, and the media and NAT settings of its
calls; :cpp:any:`pjsua_acc_add_local()` adds an account for a transport, with no
registration. One account is the default (:cpp:any:`pjsua_acc_set_default()`), used
when no other account matches an incoming request.


Calls
-----

A :doc:`call </api/generated/pjsip/group/group__PJSUA__LIB__CALL>` is made with
:cpp:any:`pjsua_call_make_call()` and answered with :cpp:any:`pjsua_call_answer()`;
:cpp:any:`pjsua_call_setting` sets the number of audio, video and text streams
(:cpp:any:`pjsua_call_setting::aud_cnt`, ``vid_cnt`` and ``txt_cnt``). A call offers
one text stream for real-time text by default (:rfc:`4103`, since 2.16, :pr:`4344`). Calls
can be held and resumed (:cpp:any:`pjsua_call_set_hold()`,
:cpp:any:`pjsua_call_reinvite()`), transferred (:cpp:any:`pjsua_call_xfer()`,
:cpp:any:`pjsua_call_xfer_replaces()`), send DTMF (:cpp:any:`pjsua_call_send_dtmf()`),
and give their statistics (:cpp:any:`pjsua_call_dump()`).


Media through the conference bridge
-----------------------------------

The audio of PJSUA-LIB goes through PJMEDIA's :doc:`conference bridge
</guides/audio/conference-bridge>` (see the :doc:`media group
</api/generated/pjsip/group/group__PJSUA__LIB__MEDIA>`). Every audio source and sink is a
port of the bridge: slot 0 is the sound device, and each call, WAV player and recorder
gets its own slot. Nothing is connected by default: the application connects ports with
:cpp:any:`pjsua_conf_connect()`, one direction at a time, usually in
:cpp:any:`pjsua_callback::on_call_media_state`. A port connected to several sinks
transmits to all, and a port that receives from several sources gets them mixed. For
example, to play a WAV file to a call:

.. code-block:: c

   /* Play a WAV file to a call, through the conference bridge */
   pj_status_t play_to_call(pjsua_call_id call_id, const char *path)
   {
       pj_str_t file = pj_str((char*)path);
       pjsua_player_id player_id;
       pj_status_t status;

       status = pjsua_player_create(&file, 0, &player_id);
       if (status != PJ_SUCCESS)
           return status;

       return pjsua_conf_connect(pjsua_player_get_conf_port(player_id),
                                 pjsua_call_get_conf_port(call_id));
   }

The sound device is opened when a port is connected to slot 0 and closed when it has
been idle for :cpp:any:`pjsua_media_config::snd_auto_close_time` seconds (1 by
default). :cpp:any:`pjsua_set_null_snd_dev()` replaces it with a null device that gives
the bridge its clock, and :cpp:any:`pjsua_set_no_snd_dev()` lets the application drive
the bridge itself. :doc:`Video </api/generated/pjsip/group/group__PJSUA__LIB__VIDEO>`
has its own windows, previews and video conference bridge.


Presence and messaging
----------------------

The :doc:`buddy API </api/generated/pjsip/group/group__PJSUA__LIB__BUDDY>` keeps a buddy
list: :cpp:any:`pjsua_buddy_add()` and :cpp:any:`pjsua_buddy_subscribe_pres()` subscribe
to a buddy's presence, and :cpp:any:`pjsua_acc_set_online_status()` sets the account's
own status, which PJSUA-LIB sends to its subscribers and can publish with PUBLISH.
:cpp:any:`pjsua_buddy_subscribe_dlg_event()` subscribes to a buddy's dialog event, for
busy lamp fields (see :doc:`/guides/sip/blf-dialog-event`). :cpp:any:`pjsua_im_send()`
sends an instant message with MESSAGE, and :cpp:any:`pjsua_im_typing()` the typing
indication. Message waiting indication is enabled per account with
:cpp:any:`pjsua_acc_config::mwi_enabled`.


NAT traversal and security
--------------------------

PJSUA-LIB uses PJNATH for NAT traversal: STUN servers (:cpp:any:`pjsua_config::stun_srv`)
for the public address of the SIP and media transports, ICE and TURN for media
(:cpp:any:`pjsua_media_config::enable_ice`, and per account), and UPnP
(:cpp:any:`pjsua_config::enable_upnp`). After a network change, the application calls
:cpp:any:`pjsua_handle_ip_change()`. For security, it uses the TLS transport for SIP
and SRTP for media (:cpp:any:`pjsua_acc_config::use_srtp`), with SDES or DTLS-SRTP
keying; see :doc:`/guides/security/srtp`.


What PJSUA-LIB builds on
------------------------

PJSUA-LIB creates and owns the lower layers, and an application can still use them:

- PJSIP: the endpoint (:cpp:any:`pjsua_get_pjsip_endpt()`), to add a module or to send
  custom requests; see :doc:`/api/pjsip/features`.
- PJMEDIA: the media endpoint (:cpp:any:`pjsua_get_pjmedia_endpt()`) and the conference
  bridge, to add custom media ports with :cpp:any:`pjsua_conf_add_port()`; see
  :doc:`/api/pjmedia/features`.
- PJNATH: STUN, ICE and TURN, configured through PJSUA-LIB's settings; see
  :doc:`/api/pjnath/features`.

The sources are in :sourcedir:`pjsip/src/pjsua-lib`, one file per area: ``pjsua_core.c``,
``pjsua_acc.c``, ``pjsua_call.c``, ``pjsua_media.c`` with ``pjsua_aud.c``,
``pjsua_vid.c`` and ``pjsua_txt.c``, ``pjsua_pres.c`` and ``pjsua_im.c``.
