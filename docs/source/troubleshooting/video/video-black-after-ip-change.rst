Video Black After a Network Change in PJSIP
===========================================

When the host's IP address changes (Wi-Fi ↔ cellular, VPN
connect, docking, …), media transports bound to the old address
need to be moved to the new one. Audio usually recovers cleanly
via PJSIP's IP-change handler, but video sometimes ends up black
on one or both sides — typically because the remote decoder lost
its decoder state when the link broke.

Recovery flow:

#. **Trigger PJSIP's IP-change handling** with
   :cpp:any:`pjsua_handle_ip_change()`, configured via
   :cpp:any:`pjsua_ip_change_param` (use
   :cpp:any:`pjsua_ip_change_param_default()` to populate
   defaults). This restarts the listener (if requested) and
   shuttles existing calls onto the new address through
   re-INVITE/UPDATE.

#. **If video still doesn't auto-recover after the IP change
   completes**, send an explicit re-INVITE with
   :cpp:any:`PJSUA_CALL_REINIT_MEDIA <pjsua_call_flag::PJSUA_CALL_REINIT_MEDIA>`
   in the call setting's flags (with
   :cpp:any:`pjsua_call_reinvite2()` /
   :cpp:any:`pjsua_call_update2()`). This recreates the media transports
   and forces a fresh SDP negotiation that includes the new transport
   addresses; the flag is not kept for later re-INVITEs.

#. **Once the stream is live again, force a keyframe**. The
   peer's previous decoder context is invalid after the break.
   Either:

   - request a keyframe from the peer (the library does this
     automatically, by SIP INFO, or RTCP PLI if the peer supports it,
     when the decoder reports missing keyframes), or
   - force our outgoing keyframe so the peer can re-anchor:
     :cpp:any:`pjsua_call_set_vid_strm()` with
     :cpp:any:`PJSUA_CALL_VID_STRM_SEND_KEYFRAME <pjsua_call_vid_strm_op::PJSUA_CALL_VID_STRM_SEND_KEYFRAME>`.

#. **Verify the new RTP path actually delivers packets.** If a
   firewall or NAT on the new network blocks the negotiated UDP
   port, you'll see no RTP at all on the new path. Apply the same
   checks as for the audio side:
   :doc:`/troubleshooting/audio/checks/rtp-received`.

For mid-call stream changes after a network event, see
*Changing the video of a call* in
:any:`/pjsua2/using/media_video`.

Related: :doc:`/troubleshooting/video/video-stops-after-backgrounding`.
