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
please check :pr:`2482` (2.11) for more info. It is the recommended backend on iOS 13+.
With the GNU build, ``./configure-iphone --enable-apple-ssl`` selects it, in pjproject
``master`` after 2.18 (:pr:`5476`); see :ref:`tls_backend_apple` and :ref:`tls_building`.

Alternatively, using OpenSSL backend is also supported. To enable TLS transport by using
OpenSSL:

#. Build and install OpenSSL (tested with 3.5.10), please check this
   `OpenSSL wiki <https://wiki.openssl.org/index.php/Compilation_and_Installation#iOS>`__.
   For example, to build for arm64 architecture:

   .. code-block:: shell

      ./Configure ios64-xcrun no-shared no-tests no-apps -mios-version-min=15.0 --prefix=$HOME/openssl-ios/arm64
      make
      make install_sw

   For the simulator, use ``iossimulator-arm64-xcrun``, or ``iossimulator-x86_64-xcrun`` on an
   Intel Mac, with ``-mios-simulator-version-min=15.0`` and another prefix.

#. Build PJSIP with it: with the GNU build, see :ref:`ios_gnu_tls`; with CMake, see
   :ref:`ios_cmake_tls`.

#. In XCode project setting of your application (for example, ipjsua),
   add **libssl.a** and **libcrypto.a** from OpenSSL ARM directory to the
   project's Libraries:

   #. In the target's *General* tab, under *Frameworks, Libraries, and Embedded Content*,
      click **+**, then **Add Other...** and **Add Files...**.
   #. Find ``libssl.a`` and ``libcrypto.a`` from OpenSSL ARM directory
      (for example, ``${HOME}/openssl-ios/arm64/lib``) and add them to the project.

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

See :ref:`ios_video_orientation`.
