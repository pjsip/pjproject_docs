Building PJSIP for iOS
======================

There are three ways to get PJSIP for iOS:

.. toctree::
   :maxdepth: 1
   :hidden:

   GNU build <build_gnu>
   CMake <build_cmake>
   framework

* :doc:`build_gnu` uses ``./configure-iphone`` and ``make``. It is the established way, and what
  the rest of this guide was written with. See :doc:`/get-started/build-systems/gnu`.
* :doc:`build_cmake` uses CMake, since release 2.18. See
  :doc:`/get-started/build-systems/cmake/index`.
* :doc:`framework` is PJSIP prebuilt as ``PJSIP.xcframework``, for Xcode applications, with no
  PJSIP build of their own.

The first two build the same libraries from source; pick one. Both link them into the sample
applications in :source:`pjsip-apps/src/pjsua/ios`, :source:`pjsip-apps/src/pjsua/ios-swift` and
:source:`pjsip-apps/src/pjsua2/ios-swift-pjsua2`, so the samples use whichever ran last.

TLS and video, below, apply to both builds. The page of each build says how to turn them on
with it.

.. contents:: Table of Contents
    :depth: 2
    :local:


.. _ios_openssl:

TLS
---

Native TLS backend for iOS and MacOS, i.e: using Network framework, is supported,
please check :pr:`2482` for more info. Note that currently this backend is still in experimental phase.
With the GNU build, ``./configure-iphone --enable-apple-ssl`` selects it, in pjproject
``master`` after 2.18 (:pr:`5476`); see :ref:`tls_backend_apple`.

Alternatively, using OpenSSL backend is also supported. To enable TLS transport by using
OpenSSL:

#. Build and install OpenSSL-1.1.x, please check this
   `OpenSSL wiki <https://wiki.openssl.org/index.php/Compilation_and_Installation#iOS>`__.
   For example, to build for arm64 architecture:

   .. code-block:: shell

      export CROSS_TOP=/Applications/XCode.app/Contents/Developer/Platforms/iPhoneOS.platform/Developer/
      export CROSS_SDK=iPhoneOS11.3.sdk
      export CC="/Applications/XCode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang -arch arm64"
      ./Configure iphoneos-cross --prefix=/Users/teluu/openssl-1.1.0f-iphone64/arm64
      make
      make install

#. Build PJSIP with it: with the GNU build, see :ref:`ios_gnu_tls`; with CMake, see
   :ref:`ios_cmake_tls`.

#. In XCode project setting of your application (for example, ipjsua),
   add **libssl.a** and **libcrypto.a** from OpenSSL ARM directory to the
   project's Libraries:

   #. In ``Group & Files`` pane, expand ``ipjsua``, then right click ``Libraries``,
      and select ``Add -> Existing Files...``.
   #. Find ``libssl.a`` and ``libcrypto.a`` from OpenSSL ARM directory
      (for example, ``${HOME}/openssl/openssl_arm``) and add them to the project.

#. Build the app


.. _ios_video:

Video
-----

Features
^^^^^^^^
Some of the highlighted features include:

* :ref:`native capture <avfoundation>`
* :ref:`native preview <avfoundation>`
* :ref:`native OpenGL ES renderer <opengl>`
* :ref:`native H.264 <videotoolbox>` or via :ref:`openh264` (see below)

Requirements
^^^^^^^^^^^^

.. important::

   With the GNU build, no video codec is enabled by default on iOS. A video build that
   defines only ``PJMEDIA_HAS_VIDEO 1`` will compile but **no video call
   can be negotiated**, because the SDP carries no offered codec. You
   must enable at least one of the codec backends below — H.264 via
   VideoToolbox or OpenH264, and/or VP8/VP9 via libvpx. With CMake, video and the
   VideoToolbox H.264 codec are on by default.

Both builds build libyuv from pjproject's ``third_party`` directory and enable it by default.

.. _videotoolbox:

H.264 — VideoToolbox or OpenH264
````````````````````````````````

H.264 is the de facto SIP video codec. Pick one of:

* **VideoToolbox** (Apple hardware codec, supported since PJSIP 2.7).
  With the GNU build, define this in your ``config_site.h``:

  .. code-block:: c

     #define PJMEDIA_HAS_VID_TOOLBOX_CODEC 1

  With CMake it is on by default.

* **OpenH264** (software codec from Cisco). See :ref:`openh264`.

libvpx — VP8 / VP9
``````````````````

For VP8 or VP9, see :ref:`libvpx`.

Video capture orientation support
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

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
