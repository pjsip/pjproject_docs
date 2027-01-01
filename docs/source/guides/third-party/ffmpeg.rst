.. _guide_ffmpeg:

Adding FFMPEG support
=======================
.. contents:: Table of Contents
   :depth: 3


PJMEDIA can make use of the following FFMPEG **development** components:

- libavutil
- libavformat
- libavcodec
- libavdevice
- libswscale

Installation
-----------------
PJMEDIA by default supports FFMPEG version 2.8 or newer (see :issue:`1897`). Using older version of
FFMPEG is possible, see the ticket for information.


Android
^^^^^^^^^^^^^^^^^
#. Follow the instructions from the web on how to build ffmpeg for android. 
   We followed the instructions provided `here <http://www.roman10.net/how-to-build-ffmpeg-with-ndk-r9/>`__ 
   and successfully built with Android NDK r10.
#. Copy all library .so files into the ``jniLibs/<ARCH>`` directory of your
   Android application project, where the PJSUA2 build puts ``libpjsua2.so``.
   For the sample app, from the pjproject directory, where ``FFMPEG_DIR`` is
   the FFmpeg build for that architecture:

   .. code-block:: shell

      cp $FFMPEG_DIR/lib/*.so pjsip-apps/src/swig/java/android/pjsua2/src/main/jniLibs/armeabi-v7a/

   ``configure`` does not look for FFmpeg when cross-compiling, as for
   Android, unless ``--with-ffmpeg=DIR`` is given.



Debian based distributions
^^^^^^^^^^^^^^^^^^^^^^^^^^^
.. code-block:: shell

   sudo apt-get install libavutil-dev libavformat-dev libavcodec-dev libavdevice-dev libswscale-dev

.. note::
   
   See the list of FFMPEG packages in https://launchpad.net/ubuntu/+source/ffmpeg


Windows
^^^^^^^^^^^^^^^^^^^^^^
See :any:`ffmpeg_windows`


Others
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
* Configure and build:

  .. code-block:: shell

      $ ./configure --enable-shared --disable-static
      $ make && make install

* If H.264 support is needed:

  .. code-block:: shell

     $ ./configure --enable-shared --disable-static --enable-gpl --enable-libx264
     $ make && make install



Building PJPROJECT with FFMPEG support
----------------------------------------

Autoconf build system
^^^^^^^^^^^^^^^^^^^^^^^^^
#. FFMPEG will be detected automatically by ``configure``, or explicitly with
   ``--with-ffmpeg=DIR`` option. Notice the output:

   .. code-block:: shell

      ...
      checking ffmpeg packages...  libavdevice libavformat libavcodec libswscale libavutil
      ...

   Note that support can be explicitly disabled with ``--disable-ffmpeg`` option.

   .. note::

      If FFmpeg's headers are outside the compiler's default directories, as with
      ``--with-ffmpeg=DIR`` for such a directory, add its include directory to
      ``CPPFLAGS``:

      .. code-block:: shell

         ./configure --with-ffmpeg=/opt/ffmpeg CPPFLAGS="-I/opt/ffmpeg/include"

      Otherwise ``configure`` prints ``checking for enum AVPixelFormat... no`` and takes
      FFmpeg for a very old version, and the build fails with errors such as *incomplete
      type 'enum PixelFormat'*. The CMake build does not need this.

#. Add video support and **support of ffmpeg capture device** to :any:`config_site.h`:

   .. code-block:: c

      #define PJMEDIA_HAS_VIDEO             1
      #define PJMEDIA_VIDEO_DEV_HAS_FFMPEG  1

   .. note::

      The FFmpeg capture device does not compile with GCC 14 or later (*incompatible
      pointer type* in ``ffmpeg_dev.c``; seen with MinGW-w64's GCC 16). GCC 13 on Linux
      compiles it with the same problem as a warning. Leave out ``PJMEDIA_VIDEO_DEV_HAS_FFMPEG`` then; FFmpeg's codecs and format
      conversion are still built. The CMake build turns the device on whenever it finds
      ``libavdevice``: add ``-DPJMEDIA_WITH_VIDEODEV_FFMPEG=OFF``.


Visual Studio
^^^^^^^^^^^^^^^^^^^^^^^^^
#. Add the directories of FFmpeg's headers and import libraries to the projects, and put
   its DLLs on ``PATH`` to run the programs; see :ref:`ffmpeg_windows`.
#. Add video and FFMPEG support to :any:`config_site.h`:

   .. code-block:: c

      #define PJMEDIA_HAS_VIDEO   1
      #define PJMEDIA_HAS_FFMPEG  1

   .. note::
      
      The above assumes that all FFMPEG components (libavcodecs, libavformat, etc)
      above are installed. If only partial components are installed, you will need to 
      specify the availability of each components (see ``PJMEDIA_HAS_LIBAVFORMAT`` and
      friends in :source:`pjmedia/include/pjmedia/config.h`)
