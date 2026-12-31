.. _guide_opencore_amr:

OpenCore AMR codecs integration
=========================================

.. contents:: Table of Contents
    :depth: 3


This page describes how to add OpenCORE AMR-NB and AMR-WB support into PJSIP.

Building and Installing OpenCORE AMR Library
---------------------------------------------------

This instruction applies for **all platforms** that OpenCORE supports, **including Windows**. For Windows, build the OpenCORE library with MinGW-w64 (see :ref:`below <opencore_amr_windows>`).

We tested building the OpenCORE libraries for Linux, macOS, Windows (MinGW), and BlackBerry 10 (BB10).

Installing OpenCore binaries
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
You may install from the binaries packages if they are available for your platform.

**Debian/Ubuntu:**

.. code-block:: shell

   $ sudo apt-get install libopencore-amrnb-dev libopencore-amrwb-dev libvo-amrwbenc-dev


Building and installing from source
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
If binaries are not available or preferred, you must build and install OpenCore libraries
from the source:

 #. Download the latest `opencore-amr <http://sourceforge.net/projects/opencore-amr/files/opencore-amr/>`__ tarball. Tested with version 0.1.6.
 #. Unpack the tarballs to a directory:
 
    .. code-block:: shell
        
        $ cd my_build_directory
        $ tar xzf opencore-amr-0.1.6.tar.gz
        $
 
 #. Run configure. Add ``--prefix`` to install the library to an alternate directory (such as your home folder) instead of to the system wide ``/usr`` directory:
 
    .. code-block:: shell
     
        $ ./configure --prefix=/home/foo
 
 #. **Obsolete:** Or if you're building for BB10, then download ``generic-configure-bb10`` script (an attachment of the former trac page, not kept here), copy it to the opencore-amr directory, and use it instead. Make sure BB10 environment variables have been set as per BB10 instructions.
 
     .. code-block:: shell
    
        $ chmod +x generic-configure-bb10
        $ ./generic-configure-bb10 --prefix=/home/foo
 
 #. Build and install:
 
    .. code-block:: shell
    
       make && make install
 

Adding AMR-WB Support
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
The OpenCORE AMR tarball contains AMR-NB encoder and decoder, but only AMR-WB decoder. We have to install AMR-WB encoder separately:

#. Download the latest `vo-amrwbenc <http://sourceforge.net/projects/opencore-amr/files/vo-amrwbenc/>`__ tarball. We tested with version 0.1.3
#. Unpack the tarballs to a directory:

   .. code-block:: shell

      $ cd my_build_directory
      $ tar xzf vo-amrwbenc-0.1.3.tar.gz
      $
 
#. Run configure. If you use ``--prefix``, use the same prefix as the one you used when configuring opencore-amr library, or give PJSIP's ``configure`` this prefix with ``--with-opencore-amrwbenc=DIR`` (see below):

   .. code-block:: shell

      $ ./configure --prefix=/home/foo
 
#. **Obsolete**: Again if you're building for BB10, then download ``generic-configure-bb10`` script (an attachment of the former trac page, not kept here), copy it to the opencore-amr directory, and use it instead:

   .. code-block:: shell
   
      $ chmod +x generic-configure-bb10
      $ ./generic-configure-bb10 --prefix=/home/foo
 
#. Build and install:

   .. code-block:: shell
   
      $ make && make install


Testing The Installation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
To verify, make sure **include** directory in the installation directory contains these files. Suppose you use ``--prefix=/home/foo``, then:

   .. code-block:: shell
   
      $ ls /home/foo/include
        opencore-amrnb  opencore-amrwb  vo-amrwbenc


Adding AMR Support in PJSIP
----------------------------------
Make Build System (macOS, Linux, BB10, etc.)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
#. In the pjproject directory, run ``configure`` script, optionally specifying the installation
   directory of OpenCORE codec with ``--with-opencore-amr`` option (and, if
   vo-amrwbenc was installed with another prefix, its directory with
   ``--with-opencore-amrwbenc``, since 2.1, :issue:`1608`):

   .. code-block:: shell

      $ ./configure --with-opencore-amr=/home/foo

#. **Obsolete**: Or if you're building for BB10, then use ``configure-bb10`` instead (removed from pjproject in 2.14, :pr:`3337`):

   .. code-block:: shell

      $ ./configure-bb10 --with-opencore-amr=/home/foo

#. Check the output of ``configure`` command, make sure that the codecs are detected:

   .. code-block:: shell

      checking for OpenCORE AMR installations..
      Using OpenCORE AMR prefix... /home/foo
      ...
      ...
      OpenCORE AMR-NB library found, AMR-NB support enabled
      ...
      ...
      OpenCORE AMR-WB library found, AMR-WB support enabled

#. If the codecs are not enabled, that means the ``configure`` script were unable to find some files in the specified directory. Check the screen output again to see what were missing, and rebuild or reinstall the OpenCORE libraries if necessary.
#. Build PJSIP:

   .. code-block:: shell

      $ make clean && make

#. If the OpenCORE libraries were installed outside the system's library directories,
   e.g. with ``--prefix=/home/foo``, the programs do not find them at run time
   (``error while loading shared libraries: libopencore-amrwb.so.0``): add the
   directory to ``LD_LIBRARY_PATH`` (``export LD_LIBRARY_PATH=/home/foo/lib``), or build
   OpenCORE with ``--disable-shared`` so that PJSIP links it statically.

#. PJSIP is now built with OpenCORE AMR support


.. _opencore_amr_windows:

Windows
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Build the OpenCORE libraries with MinGW-w64 as above, in the MSYS2 UCRT64 shell (see
:doc:`/get-started/windows/mingw`). The Visual Studio solution links their static
libraries, ``libopencore-amrnb.a``, ``libopencore-amrwb.a`` and ``libvo-amrwbenc.a``, by
itself (``PJMEDIA_AUTO_LINK_OPENCORE_AMR_LIBS``; see :doc:`/get-started/windows/build_vs`).

#. Add the ``include`` and ``lib`` directories of the installation to the include and
   library directories, see :ref:`windows_vs_lib_dirs`.
#. Add this to your ``config_site.h``:

   .. code-block:: c

     #define PJMEDIA_HAS_OPENCORE_AMRNB_CODEC 1
     /* And if you want to have AMR-WB support: */
     #define PJMEDIA_HAS_OPENCORE_AMRWB_CODEC 1

#. Build the pjproject solution.

With AMR-WB, the link fails at first, because ``libvo-amrwbenc.a`` needs a function of
GCC's run-time library. For ``x64``:

.. code-block:: text

   error LNK2019: unresolved external symbol ___chkstk_ms referenced in function coder

Append the object that has it, from GCC's ``libgcc.a``, to ``libvo-amrwbenc.a``. In the
UCRT64 shell, in the ``lib`` directory of the installation:

.. code-block:: shell

   $ ar x $(gcc -print-libgcc-file-name) _chkstk_ms.o
   $ ar q libvo-amrwbenc.a _chkstk_ms.o

For ``Win32``, the symbol is ``___chkstk`` and the object ``_chkstk.o``, from a 32-bit
MinGW-w64's ``libgcc.a``; this was not tested.

This was tested on Windows 10 with opencore-amr 0.1.6, vo-amrwbenc 0.1.3, MSYS2's GCC 16
and Visual Studio 2022, for ``x64``.

With the GNU build of MinGW-w64, as in the section above, PJSIP links the OpenCORE DLLs:
put the ``bin`` directory of the installation on ``PATH`` to run the programs.


Testing PJSIP For OpenCORE AMR Support
---------------------------------------------

#. Run ``pjsua``
#. List the codecs with ``Cp`` command from pjsua console:

   .. code-block:: shell
   
      >>> Cp
      List of audio codecs:
        ...
        128	AMR/8000/1
        ...
        128	AMR-WB/16000/1
        ...

      List of video codecs:
        ...

      Enter codec id and its new priority (e.g. "speex/16000 200", "H263 200"),
      or empty to cancel.
      Codec name ("*" for all) and priority: 
      Done
      >>>
 

