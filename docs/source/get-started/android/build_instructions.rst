Building PJSIP for Android
==========================

In this section, we will build PJSIP as a native library for Android, and the
:doc:`PJSUA2 API </api/pjsua2/index>` Java/JNI interface that can be used by Android Java and
Kotlin applications. Install the tools and libraries in :doc:`requirements` first. There are
three ways to build it:

.. toctree::
   :maxdepth: 1
   :hidden:

   GNU build <build_gnu>
   CMake <build_cmake>
   aar

* :doc:`build_gnu` uses ``./configure-android`` and ``make``. It is the established way, and
  what the rest of this guide was written with. See :doc:`/get-started/build-systems/gnu`.
* :doc:`build_cmake` uses CMake and the NDK's CMake toolchain file, since release 2.18. See
  :doc:`/get-started/build-systems/cmake/index`.
* :doc:`aar` (experimental) builds PJSUA2 into an Android Archive (AAR): one file that an
  application adds as a dependency. Its script is provided for reference purposes only, and
  builds one fixed configuration without all the customization options; for a customized build,
  use one of the first two.

The first two produce the same thing, ``libpjsua2.so`` and the ``org.pjsip.pjsua2`` Java
classes, in the same place, ``pjsip-apps/src/swig/java/android/pjsua2/src/main``, ready for the
sample applications in Android Studio. Pick one of them; the sample applications use whichever
ran last. After either, copy the third party libraries as described below.


.. _android_copy_3rd_party_libs:

Copy third party native libraries
-----------------------------------------------------
Both builds put ``libpjsua2.so`` and ``libc++_shared.so`` in ``jniLibs/<ARCH>`` of the sample
applications' ``pjsua2`` module. The third party libraries that PJSIP uses as shared libraries
must be copied there too, so that they are packaged with the application. With the setup in
:doc:`requirements`, that is Oboe only: OpenSSL was built as static libraries, which are linked
into ``libpjsua2.so``. Follow the steps below.

1. Go to the directory of your Android application (the directory that has
   ``build.gradle`` file and that needs the native libs), for example :source:`pjsip-apps/src/swig/java/android/pjsua2/`.
2. Set the arch which you want to copy.

   .. code-block:: shell

      # Replace ARCH with arm64-v8a, x86_64, or whatever arch
      $ export ARCH=arm64-v8a
      $ cd src/main/jniLibs/$ARCH

3. Copy Oboe libs:

   .. code-block:: shell

      $ cp -v $OBOE_DIR/prefab/modules/oboe/libs/android.$ARCH/*.so .
      '/path/to/oboe-1.9.3/prefab/modules/oboe/libs/android.arm64-v8a/liboboe.so' -> './liboboe.so'

4. Check the libraries to be packaged:

   .. code-block:: shell

      $ ls
      libc++_shared.so  liboboe.so  libpjsua2.so

A third party library built as a shared library, such as OpenSSL's ``libssl.so`` and
``libcrypto.so``, is copied the same way. To check what ``libpjsua2.so`` needs, run the NDK's
``llvm-readelf``; every library listed that is not part of Android has to be in
``jniLibs/<ARCH>``:

.. code-block:: shell

   $ $ANDROID_NDK_ROOT/toolchains/llvm/prebuilt/*/bin/llvm-readelf -d libpjsua2.so | grep NEEDED
