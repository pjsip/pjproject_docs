Video Stops After Backgrounding on Mobile in PJSIP
==================================================

On iOS especially, when the app goes to the background the system
suspends the camera, the renderer surface, and the audio session.
Returning to the foreground does not always restore the video
pipeline by itself; the user typically sees a frozen or black
remote view (and may also lose local preview) until the call is
torn down.

.. note::

   In 2.18 the remote view on iOS can freeze for the rest of the stream: the
   OpenGL ES renderer after a frame arrives while the app is in the background,
   the Metal renderer when no drawable is available for a frame. The renderer
   then ignores every later frame, and none of the steps below helps. In
   pjproject ``master`` after 2.18 (:pr:`5510`, :pr:`5513`), both renderers skip
   the frames that arrive in the background and draw again on return.

Recovery on returning to the foreground:

#. **Re-attach the capture device** to the active call. Call
   :cpp:any:`pjsua_call_set_vid_strm()` with
   :cpp:any:`PJSUA_CALL_VID_STRM_CHANGE_CAP_DEV <pjsua_call_vid_strm_op::PJSUA_CALL_VID_STRM_CHANGE_CAP_DEV>`
   to re-bind the camera. This is a local-only operation; no SDP
   renegotiation is needed. As of 2.18, giving the device already in
   use does nothing, so this re-binds the camera only when switching
   to another device.

#. **Request a keyframe from the peer.** When the decoder pipeline
   has been suspended and resumed, the previous decoder context is
   typically invalid; the peer needs to send a fresh IDR. The
   library will request one automatically, by SIP INFO, or RTCP PLI if
   the peer supports it, when the decoder
   reports a missing keyframe (subject to
   :cpp:any:`pjsua_call_setting::req_keyframe_method`). You can also
   force the peer's response by toggling the stream direction or
   sending a re-INVITE with the same call settings.

#. **Force a fresh outgoing keyframe** so the peer's decoder
   recovers quickly:
   :cpp:any:`pjsua_call_set_vid_strm()` with
   :cpp:any:`PJSUA_CALL_VID_STRM_SEND_KEYFRAME <pjsua_call_vid_strm_op::PJSUA_CALL_VID_STRM_SEND_KEYFRAME>`.

#. **Verify the iOS audio session and background modes.**
   Configure the ``audio`` and ``voip`` background modes in
   ``Info.plist``, as pjproject's iOS samples do. With these set, audio survives
   backgrounding even when video is suspended; without them, audio
   stops too.

#. **Check Android camera service preemption.** Other apps (e.g.
   the Camera app) can preempt the camera service mid-call. Watch
   ``logcat`` for the ``PjCamera2`` (or ``PjCamera``) tag: PJSIP's
   capture stops on such an error and logs it, but as of 2.18 publishes
   no media event for it
   (:cpp:any:`PJMEDIA_EVENT_VID_DEV_ERROR <pjmedia_event_type::PJMEDIA_EVENT_VID_DEV_ERROR>`
   comes on Android only from a failed format change); prompt the user to grant
   the camera back to your app. On iOS, in pjproject ``master`` after 2.18
   (:pr:`5475`), the capture device publishes that event when its capture session
   reports a runtime error or stops unexpectedly; an interruption, e.g. while the
   app is in the background, is only logged.

For mid-call capture-device changes (foreground recovery), see the
*Changing the video of a call* section of
:any:`/pjsua2/using/media_video`.
