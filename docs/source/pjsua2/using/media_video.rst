Working with Video Media in PJSUA2
==================================

A PJSUA2 application makes video calls with the same calls as audio ones, with a video
stream added. This page explains the video devices, the account's video settings, video
calls, the preview of the camera, video windows and video events, in C++; the other
languages use the same classes (see :ref:`each language's page <by_language>`). It applies
to the current PJSIP release; a feature added recently says which release added it.

Video needs a PJSIP built with it: ``#define PJMEDIA_HAS_VIDEO 1`` in ``config_site.h``,
with a video codec such as OpenH264, and capture and render devices for the platform;
see the build instructions for your platform in :doc:`/get-started/getting` and
:doc:`/guides/video/video-components`.

.. contents:: Table of Contents
    :depth: 2


The video conference bridge
---------------------------

Video flows through a video conference bridge, between :cpp:any:`pj::VideoMedia` ports,
as audio does in the audio bridge (see :doc:`media_audio`): a port sends video to
another with :cpp:any:`pj::VideoMedia::startTransmit()`, whose second argument, a
:cpp:any:`pj::VideoMediaTransmitParam`, has no fields yet; the bridge combines the video
of several ports sent to one into tiles, and copies the video of a port sent to
several. Unlike in audio, port 0 is not special.

The bridge changes its connections asynchronously, and since 2.16 (:pr:`4446`)
:cpp:any:`pj::Endpoint::onVideoMediaOpCompleted()` reports each operation when it is
done. Unlike for audio, the library connects the video of a call by itself: the capture
device to the call's outgoing video, and the call's incoming video to a window. See
:doc:`/guides/video/video-conference`.


Video devices
-------------

:cpp:any:`pj::Endpoint::vidDevManager()` returns the video device manager,
:cpp:any:`pj::VidDevManager`. :cpp:any:`pj::VidDevManager::enumDev2()` lists the
capture and render devices, each a :cpp:any:`pj::VideoDevInfo`: its ``id``, ``name``,
``driver``, direction ``dir`` (``PJMEDIA_DIR_CAPTURE`` or ``PJMEDIA_DIR_RENDER``),
capabilities ``caps``, and supported formats ``fmt``.
:cpp:any:`pj::VidDevManager::lookupDev()` finds a device's ID from its driver and name.

Besides the cameras and the screen, PJSIP has devices for tests: the colorbar generator,
a capture device that sends a test pattern, and since 2.18 (:pr:`4994`) the null
devices, which capture and render nothing.

- :cpp:any:`pj::VidDevManager::setFormat()` sets the size and frame rate of a capture
  device, from the formats in its ``fmt``.
- :cpp:any:`pj::VidDevManager::switchDev()` switches a running capture to another
  device, for example from the front camera to the back one.
- :cpp:any:`pj::VidDevManager::setCaptureOrient()` sets the orientation of the captured
  video; see :doc:`/guides/video/video-orientation`.
- :cpp:any:`pj::VidDevManager::refreshDevs()` lists the devices again.


The account's video settings
----------------------------

:cpp:any:`pj::AccountConfig::videoConfig`, a :cpp:any:`pj::AccountVideoConfig`, sets how
the account's calls use video:

- ``autoTransmitOutgoing``: start sending video as soon as a call's video starts, for
  incoming and outgoing calls and for re-INVITEs and UPDATEs; false by default, so the
  application starts it with :cpp:any:`pj::Call::vidSetStream()`. If the capture device
  cannot be set up when the stream is created or recreated, the call keeps receiving
  video and sending stays paused, until the application retries with
  ``PJSUA_CALL_VID_STRM_START_TRANSMIT`` (in pjproject ``master`` after 2.18,
  :pr:`5443`; in 2.18 the call's video fails).
- ``autoShowIncoming``: show the window of the incoming video; false by default.
- ``defaultCaptureDevice`` and ``defaultRenderDevice``: the devices of the calls, the
  system's defaults (``PJMEDIA_VID_DEFAULT_CAPTURE_DEV`` and
  ``PJMEDIA_VID_DEFAULT_RENDER_DEV``) unless set.
- ``windowFlags``: flags of the windows created for incoming video, from
  ``pjmedia_vid_dev_wnd_flag``.
- ``rateControlMethod`` and ``rateControlBandwidth``: how the outgoing video keeps to
  the bandwidth, by default that of the codec; and ``startKeyframeCount`` and
  ``startKeyframeInterval``, the keyframes sent when the video starts (see
  :doc:`/guides/video/video-keyframes`).


Video calls
-----------

A call offers one video stream by default when PJSIP is built with video
(:cpp:any:`pj::CallSetting::videoCount`, see :doc:`call`); set it to 0 for an audio-only
call. :cpp:any:`pj::CallInfo::media` lists the video stream with the audio, each a
:cpp:any:`pj::CallMediaInfo` that has, for video, the capture device of the outgoing
video, ``videoCapDev``, and the window of the incoming video,
``videoIncomingWindowId`` and ``videoWindow``.

The outgoing and incoming video of a call are two ports, since their sizes and frame
rates may differ: :cpp:any:`pj::Call::getEncodingVideoMedia()` and
:cpp:any:`pj::Call::getDecodingVideoMedia()`. The capture device also sends to the
preview window, hidden by default, and a capture device shared by several calls sends to
all of them.

This program makes a video call to its own address, with the colorbar generator as the
camera and the null renderer as the screen, so that it opens no window, and prints the
video stream of the call. It uses the classes of :doc:`call`:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <atomic>
   #include <iostream>

   using namespace pj;

   /* Set in the callbacks, read by main() */
   static std::atomic<int> call_count(0);
   static std::atomic<int> video_count(0);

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

           /* The call is no longer valid once this callback returns */
           if (ci.state == PJSIP_INV_STATE_DISCONNECTED)
               delete this;
       }

       /* Connect the audio. The library connects the video by itself. */
       void onCallMediaState(OnCallMediaStateParam &prm) override
       {
           PJ_UNUSED_ARG(prm);
           CallInfo ci = getInfo();
           AudDevManager &mgr = Endpoint::instance().audDevManager();

           for (unsigned i = 0; i < ci.media.size(); ++i) {
               if (ci.media[i].status != PJSUA_CALL_MEDIA_ACTIVE)
                   continue;

               if (ci.media[i].type == PJMEDIA_TYPE_AUDIO) {
                   AudioMedia aud_med = getAudioMedia(i);
                   aud_med.startTransmit(mgr.getPlaybackDevMedia());
                   mgr.getCaptureDevMedia().startTransmit(aud_med);
               } else if (ci.media[i].type == PJMEDIA_TYPE_VIDEO) {
                   ++video_count;
               }
           }
       }

       /* Print the video stream of the call */
       void printVideo()
       {
           CallInfo ci = getInfo();

           for (unsigned i = 0; i < ci.media.size(); ++i) {
               const CallMediaInfo &mi = ci.media[i];
               if (mi.type != PJMEDIA_TYPE_VIDEO ||
                   mi.status != PJSUA_CALL_MEDIA_ACTIVE)
               {
                   continue;
               }

               StreamInfo si = getStreamInfo(i);
               StreamStat ss = getStreamStat(i);
               const MediaFormatVideo &enc = si.vidCodecParam.encFmt;

               std::cout << "Call " << ci.id << ": " << si.codecName << ", "
                         << enc.width << "x" << enc.height << " at "
                         << enc.fpsNum / enc.fpsDenum << " fps, capture device "
                         << mi.videoCapDev << ", window "
                         << mi.videoIncomingWindowId << std::endl
                         << "Call " << ci.id << ": " << ss.rtcp.txStat.pkt
                         << " packets sent, " << ss.rtcp.rxStat.pkt
                         << " received" << std::endl;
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

       /* Answer every incoming call, with audio and video */
       void onIncomingCall(OnIncomingCallParam &iprm) override
       {
           MyCall *call = new MyCall(*this, iprm.callId);
           CallOpParam prm(true);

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

           /* The video devices and codecs */
           VidDevManager &mgr = ep.vidDevManager();
           for (const VideoDevInfo &info : mgr.enumDev2()) {
               std::cout << "Video device " << info.id << ": " << info.name
                         << " (" << info.driver << "), "
                         << (info.dir == PJMEDIA_DIR_CAPTURE ? "capture"
                                                             : "render")
                         << std::endl;
           }
           for (const CodecInfo &info : ep.videoCodecEnum2()) {
               std::cout << (int)info.priority << " " << info.codecId
                         << std::endl;
           }

           /* Send a test pattern instead of the camera, and render the
            * incoming video nowhere, so that no window opens
            */
           AccountConfig acc_cfg;
           acc_cfg.idUri = "sip:127.0.0.1:50060";
           acc_cfg.videoConfig.autoTransmitOutgoing = true;
           acc_cfg.videoConfig.autoShowIncoming = true;
           acc_cfg.videoConfig.defaultCaptureDevice =
               mgr.lookupDev("Colorbar", "Colorbar generator");
           acc_cfg.videoConfig.defaultRenderDevice =
               mgr.lookupDev("Null", "Null renderer");

           MyAccount acc;
           acc.create(acc_cfg);

           /* A call with audio and video to our own address */
           MyCall *call = new MyCall(acc);
           CallOpParam prm(true);
           prm.opt.textCount = 0;
           try {
               call->makeCall("sip:127.0.0.1:50060", prm);
           } catch (Error &) {
               delete call;
               throw;
           }

           if (wait_until([] { return video_count == 2; })) {
               pj_thread_sleep(2000);
               call->printVideo();
           }

           ep.hangupAllCalls();
           wait_until([] { return call_count == 0; });

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }
       return 0;
   }

Its output, on a Linux machine with a camera, PJSIP built with video, OpenH264 and
FFmpeg:

.. code-block:: text

   08:14:10.571         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   08:14:10.572         sip_endpoint.c  .Creating endpoint instance...
   08:14:10.572                  pjlib  .select() I/O Queue created (0x64a1f9fdef98)
   08:14:10.572         sip_endpoint.c  .Module "mod-msg-print" registered
   08:14:10.572        sip_transport.c  .Transport manager created.
   08:14:10.572           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Video device 0: Integrated Camera: Integrated C (v4l2), capture
   Video device 1: SDL renderer (SDL), render
   Video device 2: Colorbar generator (Colorbar), capture
   Video device 3: Colorbar-active (Colorbar), capture
   Video device 4: Null capture (Null), capture
   Video device 5: Null renderer (Null), render
   128 H264/97
   128 VP8/104
   128 VP9/107
   128 H263-1998/96
   Call 0: H264, 720x480 at 15 fps, capture device 2, window 2
   Call 0: 31 packets sent, 31 received

- The camera, device 0, is the default capture device; the program uses the colorbar
  generator instead, by name, so that it does not turn the camera on.
- The call uses H.264, the first of the video codecs that have the same priority. The
  encoded video is 720x480 at 15 frames per second, the defaults of the OpenH264 codec
  on desktops (352x288 on iOS and Android).


Changing the video of a call
----------------------------

:cpp:any:`pj::Call::vidSetStream()` changes a call's video while it runs, with one of
these operations and a :cpp:any:`pj::CallVidSetStreamParam`:

- ``PJSUA_CALL_VID_STRM_ADD``, ``PJSUA_CALL_VID_STRM_REMOVE``: add or remove a video
  stream, with a re-INVITE or UPDATE.
- ``PJSUA_CALL_VID_STRM_CHANGE_DIR``: change the direction of the stream, with a
  re-INVITE or UPDATE; for example ``PJMEDIA_DIR_DECODING`` to stop sending video.
- ``PJSUA_CALL_VID_STRM_START_TRANSMIT``, ``PJSUA_CALL_VID_STRM_STOP_TRANSMIT``: start or
  pause sending, without a re-INVITE or UPDATE. The pause lasts only until the stream is
  recreated, e.g. by a re-INVITE or UPDATE, if ``autoTransmitOutgoing`` is set: sending
  then starts again.
- ``PJSUA_CALL_VID_STRM_CHANGE_CAP_DEV``: change the capture device, without a
  re-INVITE or UPDATE.
- ``PJSUA_CALL_VID_STRM_SEND_KEYFRAME``: send a keyframe as soon as possible.

For example, to switch the call ``call`` to another camera, whose ID,
``back_camera_id``, comes from :cpp:any:`pj::VidDevManager::enumDev2()` or
:cpp:any:`pj::VidDevManager::lookupDev()`:

.. code-block:: c++

   CallVidSetStreamParam param;
   param.capDev = back_camera_id;
   call->vidSetStream(PJSUA_CALL_VID_STRM_CHANGE_CAP_DEV, param);

``param.medIdx`` is -1 by default, the call's first video stream.


Previewing the camera
---------------------

A :cpp:any:`pj::VideoPreview` shows a capture device in a window, without a call. Here
``cap_dev_id`` is the ID of a capture device (see `Video devices`_):

.. code-block:: c++

   VideoPreview preview(cap_dev_id);
   preview.start(VideoPreviewOpParam());

:cpp:any:`pj::VideoPreviewOpParam` sets the render device ``rendId``, whether the window
is shown, ``show`` (true by default), the window flags, the ``format``, and ``window``, a
window of the application's own to render into; without one, the library creates a
window. :cpp:any:`pj::VideoPreview::stop()` stops the
preview, and :cpp:any:`pj::VideoPreview::getVideoWindow()` returns its window.


Video windows
-------------

A :cpp:any:`pj::VideoWindow` is the window of an incoming video or a preview.
:cpp:any:`pj::VideoWindow::getInfo()` returns its state, a :cpp:any:`pj::VideoWindowInfo`,
including its native handle, and :cpp:any:`pj::VideoWindow::Show()`,
:cpp:any:`pj::VideoWindow::setPos()`, :cpp:any:`pj::VideoWindow::setSize()`,
:cpp:any:`pj::VideoWindow::rotate()` and :cpp:any:`pj::VideoWindow::setFullScreen()`
manage it.

On some platforms, such as for the preview on iOS, the window is the platform's own
(``isNative`` in :cpp:any:`pj::VideoWindowInfo`), which the application manages with the
platform's API instead.

:cpp:any:`pj::VideoWindow::setWindow()` makes the video render into a window of the
application's own, with renderers that support it, such as SDL on desktops and the
Android renderer. In Java, Kotlin, C# and Python, this is the usual way to show video in
the application's user interface. For example in C#, as in the C# sample of pjproject, to show a preview, ``preview``, in a
Windows Forms panel, ``panel``:

.. code-block:: c#

   VideoWindowHandle handle = new VideoWindowHandle();
   handle.handle.window = panel.Handle;
   VideoWindow window = preview.getVideoWindow();
   window.setWindow(handle);

On Android, ``handle.handle.setWindow()`` takes the ``Surface`` of a view instead.


Video events
------------

:cpp:any:`pj::Call::onCallMediaEvent()` reports the media events of a call's video, and
:cpp:any:`pj::Endpoint::onMediaEvent()` those of the devices. The most used is
``PJMEDIA_EVENT_FMT_CHANGED``: the size of the incoming video is known only once it is
decoded, and may change during the call. It is reported by the decoder and again by
the renderer, so it may arrive more than once:

.. code-block:: c++

   void MyCall::onCallMediaEvent(OnCallMediaEventParam &prm)
   {
       if (prm.ev.type == PJMEDIA_EVENT_FMT_CHANGED) {
           MediaSize size;
           size.w = prm.ev.data.fmtChanged.newWidth;
           size.h = prm.ev.data.fmtChanged.newHeight;

           CallInfo ci = getInfo();
           VideoWindow window = ci.media[prm.medIdx].videoWindow;
           window.setSize(size);
           window.Show(true);
       }
   }

These callbacks may run in the media threads: keep them short, and do not delete the
call or its media there.


Threads and user interfaces
---------------------------

Some GUI frameworks, such as SDL on Windows, can block when video operations, such as
starting a preview, run in the GUI thread, and PJSUA2 calls may wait for a lock. Run
them in another thread, for example with :cpp:any:`pj::Endpoint::utilTimerSchedule()`,
whose :cpp:any:`pj::Endpoint::onTimer()` runs in the library's worker thread. See
:doc:`/guides/video/video-best-practices`.


Video conferences
-----------------

To let two calls, ``call1`` and ``call2``, see each other, connect the incoming video of
each to the outgoing video of the other:

.. code-block:: c++

   VideoMedia dec1 = call1->getDecodingVideoMedia(-1);
   VideoMedia enc1 = call1->getEncodingVideoMedia(-1);
   VideoMedia dec2 = call2->getDecodingVideoMedia(-1);
   VideoMedia enc2 = call2->getEncodingVideoMedia(-1);

   dec1.startTransmit(enc2, VideoMediaTransmitParam());
   dec2.startTransmit(enc1, VideoMediaTransmitParam());


Video files
-----------

Since 2.16, :cpp:any:`pj::VideoPlayer` plays an AVI file (:pr:`4459`): it becomes a
video capture device, whose ID :cpp:any:`pj::VideoPlayer::getVideoDevId()` returns,
with ports for its audio and video. :cpp:any:`pj::VideoRecorder` records the audio and
video sent to it to an AVI file (since 2.16, :pr:`4443`).

:doc:`/guides/video/video-samples` lists sample applications with video.

Next, :doc:`codecs` explains the audio and video codecs.
