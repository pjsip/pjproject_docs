Working with Video Media in PJSUA-LIB
=====================================

A PJSUA-LIB application makes video calls with the same calls as audio ones, with a
video stream added. This page explains the video devices, the account's video settings,
video calls, the preview of the camera, video windows and video events, in C. It is part
of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, and applies to the current PJSIP
release; a feature added recently says which release added it.

Video needs a PJSIP built with it: ``#define PJMEDIA_HAS_VIDEO 1`` in ``config_site.h``,
with a video codec such as OpenH264, and capture and render devices for the platform;
see the build instructions for your platform in :doc:`/get-started/getting` and
:doc:`/guides/video/video-components`. The PJSUA2 page,
:doc:`/pjsua2/using/media_video`, has a complete program that makes a video call.

.. contents:: Table of Contents
    :depth: 2


The video conference bridge
---------------------------

Video flows through a video conference bridge, between ports identified by a
:cpp:any:`pjsua_conf_port_id`, as audio does in the audio bridge (see
:doc:`audio-media`): :cpp:any:`pjsua_vid_conf_connect()` sends the video of one port to
another, and :cpp:any:`pjsua_vid_conf_disconnect()` stops it. The bridge combines the
video of several ports sent to one into tiles, and copies the video of a port sent to
several. Unlike in audio, port 0 is not special.

The bridge changes its connections asynchronously, and since 2.16 (:pr:`4446`)
:cpp:any:`pjsua_callback::on_vid_conf_op_completed` reports each operation when it is
done. Unlike for audio, the library connects the video of a call by itself: the capture
device to the call's outgoing video, and the call's incoming video to a window. See
:doc:`/guides/video/video-conference`.


Video devices
-------------

:cpp:any:`pjsua_vid_enum_devs()` lists the capture and render devices, each a
:cpp:any:`pjmedia_vid_dev_info`: its ``id``, ``name``, ``driver``, direction ``dir``
(``PJMEDIA_DIR_CAPTURE`` or ``PJMEDIA_DIR_RENDER``), capabilities ``caps``, and
supported formats ``fmt``. :cpp:any:`pjmedia_vid_dev_lookup()` finds a device's ID from
its driver and name. Besides the cameras and the screen, PJSIP has devices for tests: the
colorbar generator, a capture device that sends a test pattern, and since 2.18
(:pr:`4994`) the null devices, which capture and render nothing.

:cpp:any:`pjsua_vid_dev_set_setting()` changes a setting of a device, a
:cpp:any:`pjmedia_vid_dev_cap`:

- ``PJMEDIA_VID_DEV_CAP_FORMAT``: the size and frame rate of a capture device, from the
  formats in its ``fmt``.
- ``PJMEDIA_VID_DEV_CAP_SWITCH``: switch a running capture to another device, for
  example from the front camera to the back one.
- ``PJMEDIA_VID_DEV_CAP_ORIENTATION``: the orientation of the captured video; see
  :doc:`/guides/video/video-orientation`.

:cpp:any:`pjmedia_vid_dev_refresh()` lists the devices again.


The account's video settings
----------------------------

:cpp:any:`pjsua_acc_config` sets how the account's calls use video:

- :cpp:any:`pjsua_acc_config::vid_out_auto_transmit`: start sending video as soon as a
  call's video starts, for incoming and outgoing calls and for re-INVITEs and UPDATEs;
  ``PJ_FALSE`` by default, so the application starts it with
  :cpp:any:`pjsua_call_set_vid_strm()`. If the capture device cannot be set up when the
  stream is created or recreated, the call keeps receiving video and sending stays
  paused, until the application retries with ``PJSUA_CALL_VID_STRM_START_TRANSMIT``
  (in pjproject ``master`` after 2.18, :pr:`5443`; in 2.18 the call's video fails).
- :cpp:any:`pjsua_acc_config::vid_in_auto_show`: show the window of the incoming video;
  ``PJ_FALSE`` by default.
- :cpp:any:`pjsua_acc_config::vid_cap_dev` and :cpp:any:`pjsua_acc_config::vid_rend_dev`:
  the devices of the calls, the system's defaults (``PJMEDIA_VID_DEFAULT_CAPTURE_DEV``
  and ``PJMEDIA_VID_DEFAULT_RENDER_DEV``) unless set.
- :cpp:any:`pjsua_acc_config::vid_wnd_flags`: flags of the windows created for incoming
  video, from ``pjmedia_vid_dev_wnd_flag``.
- :cpp:any:`pjsua_acc_config::vid_stream_rc_cfg`: how the outgoing video keeps to the
  bandwidth, by default that of the codec; and
  :cpp:any:`pjsua_acc_config::vid_stream_sk_cfg`, the keyframes sent when the video
  starts (see :doc:`/guides/video/video-keyframes`).

For example, to send a test pattern instead of the camera, and render the incoming video
nowhere, so that no window opens:

.. code-block:: c

   pjsua_acc_config acc_cfg;

   pjsua_acc_config_default(&acc_cfg);
   acc_cfg.id = pj_str("sip:alice@example.com");
   acc_cfg.vid_out_auto_transmit = PJ_TRUE;
   acc_cfg.vid_in_auto_show = PJ_TRUE;
   pjmedia_vid_dev_lookup("Colorbar", "Colorbar generator", &acc_cfg.vid_cap_dev);
   pjmedia_vid_dev_lookup("Null", "Null renderer", &acc_cfg.vid_rend_dev);


Video calls
-----------

A call offers one video stream by default when PJSIP is built with video
(:cpp:any:`pjsua_call_setting::vid_cnt`, see
:doc:`/pjsua-lib/calls/making-and-receiving-calls`); set it to 0 for an audio-only call.
:cpp:any:`pjsua_call_info::media` lists the video stream with the audio, each a
:cpp:any:`pjsua_call_media_info` whose ``stream.vid`` has the window of the incoming
video, ``win_in``, the capture device of the outgoing video, ``cap_dev``, and the
bridge ports of the incoming and outgoing video, ``dec_slot`` and ``enc_slot``.
:cpp:any:`pjsua_call_get_vid_win()` and :cpp:any:`pjsua_call_get_vid_conf_port()` give
these for the call's first video stream.

The outgoing and incoming video of a call are two ports, since their sizes and frame
rates may differ. The capture device also sends to the preview window, hidden by
default, and a capture device shared by several calls sends to all of them.


Changing the video of a call
----------------------------

:cpp:any:`pjsua_call_set_vid_strm()` changes a call's video while it runs, with one of
these operations and a :cpp:any:`pjsua_call_vid_strm_op_param`, filled by
:cpp:any:`pjsua_call_vid_strm_op_param_default()`:

- ``PJSUA_CALL_VID_STRM_ADD``, ``PJSUA_CALL_VID_STRM_REMOVE``: add or remove a video
  stream, with a re-INVITE or UPDATE.
- ``PJSUA_CALL_VID_STRM_CHANGE_DIR``: change the direction of the stream, with a
  re-INVITE or UPDATE; for example ``PJMEDIA_DIR_DECODING`` to stop sending video.
- ``PJSUA_CALL_VID_STRM_START_TRANSMIT``, ``PJSUA_CALL_VID_STRM_STOP_TRANSMIT``: start or
  pause sending, without a re-INVITE or UPDATE. The pause lasts only until the stream is
  recreated, e.g. by a re-INVITE or UPDATE, if
  :cpp:any:`pjsua_acc_config::vid_out_auto_transmit` is set: sending then starts again.
- ``PJSUA_CALL_VID_STRM_CHANGE_CAP_DEV``: change the capture device, without a
  re-INVITE or UPDATE.
- ``PJSUA_CALL_VID_STRM_SEND_KEYFRAME``: send a keyframe as soon as possible.

For example, to switch the call ``call_id`` to another camera, whose ID,
``back_camera_id``, comes from :cpp:any:`pjsua_vid_enum_devs()` or
:cpp:any:`pjmedia_vid_dev_lookup()`:

.. code-block:: c

   pjsua_call_vid_strm_op_param param;

   pjsua_call_vid_strm_op_param_default(&param);
   param.cap_dev = back_camera_id;
   status = pjsua_call_set_vid_strm(call_id, PJSUA_CALL_VID_STRM_CHANGE_CAP_DEV,
                                    &param);

``param.med_idx`` is -1 by default, the call's first video stream.


Previewing the camera
---------------------

:cpp:any:`pjsua_vid_preview_start()` shows a capture device in a window, without a call,
with a :cpp:any:`pjsua_vid_preview_param` filled by
:cpp:any:`pjsua_vid_preview_param_default()`. Here ``cap_dev_id`` is the ID of a capture
device (see `Video devices`_):

.. code-block:: c

   pjsua_vid_preview_param prm;

   pjsua_vid_preview_param_default(&prm);
   status = pjsua_vid_preview_start(cap_dev_id, &prm);

The parameters set the render device ``rend_id``, whether the window is shown, ``show``
(``PJ_TRUE`` by default), the window flags ``wnd_flags``, the ``format``, and ``wnd``, a
window of the application's own to render into; without one, the library creates a
window. :cpp:any:`pjsua_vid_preview_stop()` stops the preview, and
:cpp:any:`pjsua_vid_preview_get_win()` returns its window.


Video windows
-------------

A video window, a :cpp:any:`pjsua_vid_win_id`, shows an incoming video or a preview.
:cpp:any:`pjsua_vid_enum_wins()` lists them. :cpp:any:`pjsua_vid_win_get_info()` returns
a window's state, a :cpp:any:`pjsua_vid_win_info`, including its native handle ``hwnd``,
and :cpp:any:`pjsua_vid_win_set_show()`, :cpp:any:`pjsua_vid_win_set_pos()`,
:cpp:any:`pjsua_vid_win_set_size()`, :cpp:any:`pjsua_vid_win_rotate()` and
:cpp:any:`pjsua_vid_win_set_fullscreen()` manage it.

On some platforms, such as for the preview on iOS, the window is the platform's own
(``is_native`` in :cpp:any:`pjsua_vid_win_info`), which the application manages with the
platform's API instead.

:cpp:any:`pjsua_vid_win_set_win()` makes the video render into a window of the
application's own, given as a :cpp:any:`pjmedia_vid_dev_hwnd`, with renderers that
support it, such as SDL on desktops and the Android renderer.


Video events
------------

:cpp:any:`pjsua_callback::on_call_media_event` reports the media events of a call's
video, with the index of the stream, and :cpp:any:`pjsua_callback::on_media_event` those
of the devices. The most used is ``PJMEDIA_EVENT_FMT_CHANGED``: the size of the incoming
video is known only once it is decoded, and may change during the call. It is reported
by the decoder and again by the renderer, so it may arrive more than once:

.. code-block:: c

   static void on_call_media_event(pjsua_call_id call_id, unsigned med_idx,
                                   pjmedia_event *event)
   {
       if (event->type == PJMEDIA_EVENT_FMT_CHANGED) {
           pjsua_call_info ci;
           pjsua_vid_win_id wid;
           pjmedia_rect_size size;

           pjsua_call_get_info(call_id, &ci);
           wid = ci.media[med_idx].stream.vid.win_in;
           size.w = event->data.fmt_changed.new_fmt.det.vid.size.w;
           size.h = event->data.fmt_changed.new_fmt.det.vid.size.h;
           pjsua_vid_win_set_size(wid, &size);
           pjsua_vid_win_set_show(wid, PJ_TRUE);
       }
   }

These callbacks may run in the media threads: keep them short, and do not hang up the
call there.


Threads and user interfaces
---------------------------

Some GUI frameworks, such as SDL on Windows, can block when video operations, such as
starting a preview, run in the GUI thread, and PJSUA-LIB functions may wait for a lock.
Run them in another thread, for example with :cpp:any:`pjsua_schedule_timer2()`, whose
callback runs in the library's worker thread. See
:doc:`/guides/video/video-best-practices`.


Video conferences
-----------------

To let two calls, ``call1`` and ``call2``, see each other, connect the incoming video of
each to the outgoing video of the other:

.. code-block:: c

   pjsua_conf_port_id dec1, enc1, dec2, enc2;

   dec1 = pjsua_call_get_vid_conf_port(call1, PJMEDIA_DIR_DECODING);
   enc1 = pjsua_call_get_vid_conf_port(call1, PJMEDIA_DIR_ENCODING);
   dec2 = pjsua_call_get_vid_conf_port(call2, PJMEDIA_DIR_DECODING);
   enc2 = pjsua_call_get_vid_conf_port(call2, PJMEDIA_DIR_ENCODING);
   pjsua_vid_conf_connect(dec1, enc2, NULL);
   pjsua_vid_conf_connect(dec2, enc1, NULL);


Video files
-----------

Since 2.16, :cpp:any:`pjsua_avi_player_create()` plays an AVI file (:pr:`4459`): it
becomes a video capture device, whose ID :cpp:any:`pjsua_avi_player_get_vid_dev()`
returns, with ports for its audio and video. :cpp:any:`pjsua_avi_recorder_create()`
records the audio and video sent to it to an AVI file (since 2.16, :pr:`4443`).

:doc:`/guides/video/video-samples` lists sample applications with video.

Next, :doc:`codecs` explains the audio and video codecs.
