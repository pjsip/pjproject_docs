PJSUA-LIB API Groups
====================

This page lists the API of PJSUA-LIB, PJSIP's high-level C API, by topic. The whole API
is in one header, ``<pjsua-lib/pjsua.h>``, in seven groups under :doc:`PJSUA API - High
Level Softphone API </api/generated/pjsip/group/group__PJSUA__LIB>`. Each group is large,
so this page also lists its main structures and functions; each link leads to the
generated reference. For the concepts behind the API, see
:doc:`/pjsua-lib/concepts/overview` in the PJSUA-LIB Guide.

.. contents:: Table of Contents
    :depth: 2


Basic API
---------

:doc:`PJSUA-API Basic API </api/generated/pjsip/group/group__PJSUA__LIB__BASE>`:
creating, initializing, starting and destroying the library, its settings and callbacks,
and the library-wide functions.

- Lifecycle: :cpp:any:`pjsua_create()`, :cpp:any:`pjsua_init()`,
  :cpp:any:`pjsua_start()`, :cpp:any:`pjsua_destroy()` and
  :cpp:any:`pjsua_destroy2()`, :cpp:any:`pjsua_get_state()`.
- Settings: :cpp:any:`pjsua_config`, with the callbacks in :cpp:any:`pjsua_callback`,
  and :cpp:any:`pjsua_logging_config`; :cpp:any:`pjsua_call_setting`, the settings of
  each call, is also in this group.
- Polling and threads: :cpp:any:`pjsua_handle_events()`,
  :cpp:any:`pjsua_stop_worker_threads()`.
- Timers: :cpp:any:`pjsua_schedule_timer2()`, :cpp:any:`pjsua_cancel_timer()`.
- Network: :cpp:any:`pjsua_handle_ip_change()`, :cpp:any:`pjsua_detect_nat_type()`,
  :cpp:any:`pjsua_update_stun_servers()`, :cpp:any:`pjsua_update_nameservers()`.
- The lower layers: :cpp:any:`pjsua_get_pjsip_endpt()`,
  :cpp:any:`pjsua_get_pjmedia_endpt()`, :cpp:any:`pjsua_get_pool_factory()`,
  :cpp:any:`pjsua_pool_create()`.
- Utilities: :cpp:any:`pjsua_verify_sip_url()`, :cpp:any:`pjsua_perror()`,
  :cpp:any:`pjsua_dump()`, and :cpp:any:`pjsua_msg_data` for the headers and body added
  to outgoing requests.


Signaling transports
--------------------

:doc:`PJSUA-API Signaling Transport </api/generated/pjsip/group/group__PJSUA__LIB__TRANSPORT>`:
the SIP transports.

- :cpp:any:`pjsua_transport_create()` with a :cpp:any:`pjsua_transport_config`, for UDP,
  TCP and TLS over IPv4 and IPv6; :cpp:any:`pjsua_transport_register()` for a transport
  created with PJSIP.
- :cpp:any:`pjsua_enum_transports()`, :cpp:any:`pjsua_transport_get_info()`,
  :cpp:any:`pjsua_transport_close()`, :cpp:any:`pjsua_transport_lis_start()`.


Accounts
--------

:doc:`PJSUA-API Accounts Management </api/generated/pjsip/group/group__PJSUA__LIB__ACC>`:
the identities used in requests, with their registration.

- :cpp:any:`pjsua_acc_add()` with a :cpp:any:`pjsua_acc_config`, which also holds the
  account's media, NAT (:cpp:any:`pjsua_ice_config`, :cpp:any:`pjsua_turn_config`) and
  SRTP settings; :cpp:any:`pjsua_acc_add_local()`; :cpp:any:`pjsua_acc_modify()`;
  :cpp:any:`pjsua_acc_del()`.
- :cpp:any:`pjsua_acc_set_registration()`, :cpp:any:`pjsua_acc_get_info()`,
  :cpp:any:`pjsua_acc_set_default()`, :cpp:any:`pjsua_acc_set_online_status()`.
- Finding the account for a request: :cpp:any:`pjsua_acc_find_for_outgoing()`,
  :cpp:any:`pjsua_acc_find_for_incoming()`.
- Requests outside calls: :cpp:any:`pjsua_acc_send_request()`,
  :cpp:any:`pjsua_acc_send_response()`.


Calls
-----

:doc:`PJSUA-API Calls Management </api/generated/pjsip/group/group__PJSUA__LIB__CALL>`:
making, answering and controlling calls.

- :cpp:any:`pjsua_call_make_call()`, :cpp:any:`pjsua_call_answer2()`,
  :cpp:any:`pjsua_call_hangup()`, :cpp:any:`pjsua_call_hangup_all()`.
- Information: :cpp:any:`pjsua_call_get_info()` (:cpp:any:`pjsua_call_info`, with
  :cpp:any:`pjsua_call_media_info` for each stream), :cpp:any:`pjsua_call_get_stream_info()`,
  :cpp:any:`pjsua_call_get_stream_stat()`, :cpp:any:`pjsua_call_dump()`.
- Control: :cpp:any:`pjsua_call_set_hold2()`, :cpp:any:`pjsua_call_reinvite2()`,
  :cpp:any:`pjsua_call_update2()`, :cpp:any:`pjsua_call_xfer()`,
  :cpp:any:`pjsua_call_xfer_replaces()`, :cpp:any:`pjsua_call_process_redirect()`.
- DTMF and text: :cpp:any:`pjsua_call_send_dtmf()`, :cpp:any:`pjsua_call_send_text()`
  for real-time text, :cpp:any:`pjsua_call_send_im()`.
- Media of the call: :cpp:any:`pjsua_call_get_conf_port()`,
  :cpp:any:`pjsua_call_set_vid_strm()`, :cpp:any:`pjsua_call_get_vid_win()`.


Buddies, presence and instant messaging
---------------------------------------

:doc:`PJSUA-API Buddy, Presence, and Instant Messaging
</api/generated/pjsip/group/group__PJSUA__LIB__BUDDY>`:

- :cpp:any:`pjsua_buddy_add()` with a :cpp:any:`pjsua_buddy_config`,
  :cpp:any:`pjsua_buddy_del()`, :cpp:any:`pjsua_buddy_get_info()`.
- Presence: :cpp:any:`pjsua_buddy_subscribe_pres()`, :cpp:any:`pjsua_buddy_update_pres()`,
  :cpp:any:`pjsua_pres_notify()`.
- Dialog event, for busy lamp fields: :cpp:any:`pjsua_buddy_subscribe_dlg_event()`,
  :cpp:any:`pjsua_buddy_get_dlg_event_info()`.
- Instant messaging: :cpp:any:`pjsua_im_send()`, :cpp:any:`pjsua_im_typing()`.


Media
-----

:doc:`PJSUA-API Media Manipulation </api/generated/pjsip/group/group__PJSUA__LIB__MEDIA>`:
the audio media, built around the conference bridge.

- Settings: :cpp:any:`pjsua_media_config`.
- The conference bridge: :cpp:any:`pjsua_conf_connect()`,
  :cpp:any:`pjsua_conf_connect2()`, :cpp:any:`pjsua_conf_disconnect()`,
  :cpp:any:`pjsua_conf_add_port()`, :cpp:any:`pjsua_conf_get_port_info()`,
  :cpp:any:`pjsua_conf_adjust_rx_level()`, :cpp:any:`pjsua_conf_adjust_tx_level()`.
- Files: :cpp:any:`pjsua_player_create()`, :cpp:any:`pjsua_playlist_create()`,
  :cpp:any:`pjsua_recorder_create()`, and the AVI player and recorder
  (:cpp:any:`pjsua_avi_player_create()`, :cpp:any:`pjsua_avi_recorder_create()`).
- Sound devices: :cpp:any:`pjsua_enum_aud_devs()`, :cpp:any:`pjsua_set_snd_dev2()`,
  :cpp:any:`pjsua_set_null_snd_dev()`, :cpp:any:`pjsua_set_no_snd_dev()`,
  :cpp:any:`pjsua_snd_set_setting()`, extra sound devices
  (:cpp:any:`pjsua_ext_snd_dev_create()`), and the echo canceller
  (:cpp:any:`pjsua_set_ec()`).
- Codecs: :cpp:any:`pjsua_enum_codecs()`, :cpp:any:`pjsua_codec_set_priority()`,
  :cpp:any:`pjsua_codec_set_param()`.
- Tone detection: :cpp:any:`pjsua_tone_detector_create()`.


Video
-----

:doc:`PJSUA-API Video </api/generated/pjsip/group/group__PJSUA__LIB__VIDEO>`: video
devices, windows and the video conference bridge, when video is enabled in the build
(see :doc:`/api/pjmedia/pjmedia-videodev`).

- Devices: :cpp:any:`pjsua_vid_enum_devs()`, :cpp:any:`pjsua_vid_dev_get_info()`,
  :cpp:any:`pjsua_vid_dev_set_setting()`.
- Preview: :cpp:any:`pjsua_vid_preview_start()`, :cpp:any:`pjsua_vid_preview_stop()`.
- Windows: :cpp:any:`pjsua_vid_enum_wins()`, :cpp:any:`pjsua_vid_win_get_info()`,
  :cpp:any:`pjsua_vid_win_set_show()`, :cpp:any:`pjsua_vid_win_set_size()`.
- Codecs: :cpp:any:`pjsua_vid_enum_codecs()`, :cpp:any:`pjsua_vid_codec_set_priority()`,
  :cpp:any:`pjsua_vid_codec_set_param()`.
- The video conference bridge: :cpp:any:`pjsua_vid_conf_connect()`,
  :cpp:any:`pjsua_vid_conf_add_port()`.
