Using PJSIP in an iOS Application
=================================

This page is about using PJSIP in your own iOS application, and about the sample applications.
It assumes that PJSIP is built from source, see :doc:`build_instructions`. With
``PJSIP.xcframework``, see :ref:`ios_framework_use` for the project's settings instead.

.. contents:: Table of Contents
    :depth: 2


Using PJSIP in your application
-------------------------------

To use PJSIP in your application, you need to:

* Add the required libraries and frameworks. One way to do this is by drag-and-dropping
  the libraries and frameworks from our sample app.
  Then add the library and header search paths in "Build Settings".
* Add the required permissions for camera (if you need video calls) and
  microphone usages.
* Define ``PJ_AUTOCONF=1`` in your Xcode's project config.

PJSIP in Swift application
^^^^^^^^^^^^^^^^^^^^^^^^^^

For Swift app, you need to create a bridging header (click File-New-Objective-C
File, and click Yes when asked to create a bridging header).
In the bridging header file, add all the C headers that you need,
for example: ``#import <pjsua.h>``.
You can then directly call any PJSIP C API declared in those headers.

Please check ``ipjsua-swift.xcodeproj`` located in
:source:`pjsip-apps/src/pjsua/ios-swift` for an example.

If you want to use C++ API such as PJSUA2 however, you need to create your own
Objective-C wrapper. For a sample pjsua2-Swift app, please check :source:`pjsip-apps/src/pjsua2/ios-swift-pjsua2`.

.. note::

   The Swift sample apps require video support.


Notes on the sample applications
--------------------------------

- The samples register with a test account, ``test@sip.pjsip.org``, when they start. To use your
  own, change ``SIP_DOMAIN``, ``SIP_USER`` and ``SIP_PASSWD`` in
  :source:`ipjsuaAppDelegate.m <pjsip-apps/src/pjsua/ios/ipjsua/ipjsuaAppDelegate.m>`, or the
  account in :source:`ipjsua_swiftApp.swift <pjsip-apps/src/pjsua/ios-swift/ipjsua-swift/ipjsua_swiftApp.swift>`.
  *ios-swift-pjsua2* has fields for it on its first screen.
- On an Intel Mac, Xcode lists no simulator for *ipjsua*, as its project builds for arm64 only.
  Change ``VALID_ARCHS`` in the target's *Build Settings* from ``arm64`` to ``arm64 x86_64``.


.. _ios_video_orientation:

Video capture orientation support
---------------------------------

To send video in the proper orientation (i.e. head always up regardless of the
device orientation), application needs to do the following:

#. Setup the device to get orientation change notification
   (by calling the API ``UIDevice.beginGeneratingDeviceOrientationNotifications``
   and add a callback to receive ``UIDeviceOrientationDidChangeNotification``).
#. Inside the callback, call PJSUA API

.. code-block:: c

   pjsua_vid_dev_set_setting(dev_id, PJMEDIA_VID_DEV_CAP_ORIENTATION, &new_orientation, PJ_TRUE)

to set the video device to the correct orientation.

For sample usage, please refer to :source:`ipjsuaAppDelegate.m <pjsip-apps/src/pjsua/ios/ipjsua/ipjsuaAppDelegate.m>`.
Ticket :issue:`1861` explains this feature in detail.
