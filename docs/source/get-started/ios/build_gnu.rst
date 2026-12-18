Building PJSIP for iOS with the GNU Build (configure-iphone)
============================================================

This page builds PJSIP for iOS and the iOS simulator with ``./configure-iphone`` and ``make``.
TLS and video, which apply to both builds, are described in :doc:`build_instructions`. See
:doc:`build_cmake` for the CMake alternative, and :doc:`/get-started/build-systems/gnu` for the
GNU build in general.

.. contents:: Table of Contents
    :depth: 3


Requirements
-------------

* iOS SDK, part of Xcode.
* **Command Line Tools** for Xcode: download from `Apple Developer Downloads <https://developer.apple.com/downloads/index.action>`__ 
  then install.

Build Preparation
------------------

#. :doc:`Getting the source code </get-started/getting>` if you haven't already.
#. Set your :ref:`config_site.h` to the following:

   .. code-block:: c

      #define PJ_CONFIG_IPHONE 1
      #include <pj/config_site_sample.h>

  This will activate iPhone specific settings in the :source:`pjlib/include/pj/config_site_sample.h`.

Building PJSIP
---------------

Just run:

.. code-block:: shell

   $ cd /path/to/your/pjsip/dir
   $ ./configure-iphone
   $ make clean && make

Open ``ipjsua.xcodeproj`` using Xcode in :source:`pjsip-apps/src/pjsua/ios`. 
If you enable video and use libyuv/libopenh264, add the libraries into the application. 
Build the project and run. 

You will see telnet instructions on the device's screen. Telnet to this address to 
operate the application. 
See :doc:`CLI Manual </specific-guides/other/cli_cmd>` for commands available.

.. note::

   * The ``./configure-iphone`` is a wrapper that calls the standard ``./configure`` 
     script with settings suitable for iPhone target.
   * The latest iPhone SDK version will be selected by default. You may change 
     this by setting ``IPHONESDK`` environment variable to the desired SDK path. 
     For ipjsua, select Project-Edit Project Settings-Base SDK and Targets-ipjsua-Get 
     Info-Base SDK to change the SDK version.
   * You may pass standard ``./configure`` options to this script too.
   * For more info, run ``./configure-iphone --help``
   * Other customizations are the same as for the GNU build in general; see
     :doc:`/get-started/build-systems/gnu`.

Supporting multiple architectures (e.g. armv7, arm64)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

You need to compile separately for each architecture by setting ``ARCH`` environment 
variable to the desired architecture before running ``configure-iphone``.
For example:

.. code-block:: shell

   export ARCH="-arch arm64"

Setting minimum supported iOS version
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

If you want to specify the minimum supported iOS version, you can set ``MIN_IOS`` 
environment variable before running ``configure-iphone``, for example:

.. code-block:: shell

   export MIN_IOS="-miphoneos-version-min=16.0"

The default setting is iOS 15.0. If you don't want to specify this flag, you can 
set ``MIN_IOS`` to a single space instead (``export MIN_IOS=" "``) 

.. note:: 

   If you don't set the minimum iOS version, you may encounter linker warning in 
   your XCode app, which may lead to crashes when running on older iOS versions

.. code-block:: shell

   ld: warning: object file (...) was built for newer 'iOS' version (16.0) than being linked (15.0)

Simulator
^^^^^^^^^

To configure the build system for the iPhone simulator:

.. code-block:: shell

   export DEVPATH=/Applications/Xcode.app/Contents/Developer/Platforms/iPhoneSimulator.platform/Developer
   # arm64 simulator
   ARCH="-arch arm64" CFLAGS="-O2 -m64" LDFLAGS="-O2 -m64" MIN_IOS="-mios-simulator-version-min=15.0" ./configure-iphone
   # x86_64 simulator
   ARCH="-arch x86_64" CFLAGS="-O2 -m64" LDFLAGS="-O2 -m64" MIN_IOS="-mios-simulator-version-min=15.0" ./configure-iphone
   make clean && make

.. note::
   
   The exact paths may vary according to your SDK version.

Configuring video
-----------------

Video needs a codec: see :ref:`the video section <ios_video>` of :doc:`build_instructions`.

Sample invocation of ``./configure-iphone``:

.. code-block:: shell

   $ ./configure-iphone --with-openh264=/Users/me/opt

If you use openh264, make sure it is detected by ``./configure-iphone``:

.. code-block::

   ...
   Using OpenH264 prefix... /Users/me/opt
   checking OpenH264 availability... ok
   ...

Set these in your :ref:`config_site.h`:

.. code-block:: c

   #define PJ_CONFIG_IPHONE 			1
   #define PJMEDIA_HAS_VIDEO			1

   /* Enable at least one video codec.
      VideoToolbox requires PJSIP 2.7+; on older versions enable
      OpenH264 (PJMEDIA_HAS_OPENH264_CODEC) instead. */
   #define PJMEDIA_HAS_VID_TOOLBOX_CODEC	1

   #include <pj/config_site_sample.h>


.. _ios_gnu_tls:

Configuring TLS with OpenSSL
----------------------------

This uses OpenSSL built for iOS, as described in :ref:`ios_openssl`.

Specify OpenSSL location when running ``configure-iphone``, for example: 
(change the openssl path folder)

.. code-block:: shell

   ./configure-iphone --with-ssl=[your_openssl_path]

And check that OpenSSL is detected by the configure script:

.. code-block::

   ...
   checking for OpenSSL installations..
   checking openssl/ssl.h usability... yes
   checking openssl/ssl.h presence... no
   aconfigure: WARNING: openssl/ssl.h: accepted by the compiler, rejected by the preprocessor!
   aconfigure: WARNING: openssl/ssl.h: proceeding with the compiler's result
   checking for openssl/ssl.h... yes
   checking for ERR_load_BIO_strings in -lcrypto... yes
   checking for SSL_library_init in -lssl... yes
   OpenSSL library found, SSL support enabled
   ...

Build the libraries:

.. code-block:: shell

   make
 
Then add ``libssl.a`` and ``libcrypto.a`` to the application, as described in :ref:`ios_openssl`.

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
for example: ``#import <PJSIP/pjsua.h>``. 
You can then directly call any PJSIP C API declared in those headers. 

Please check ``ipjsua-swift.xcodeproj`` located in
:source:`pjsip-apps/src/pjsua/ios-swift` for an example.

If you want to use C++ API such as PJSUA2 however, you need to create your own 
Objective-C wrapper. For a sample pjsua2-Swift app, please check :source:`pjsip-apps/src/pjsua2/ios-swift-pjsua2`.

.. note:: 

   The Swift sample apps require video support.
