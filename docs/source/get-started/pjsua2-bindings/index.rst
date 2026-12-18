Building the PJSUA2 Language Bindings
=====================================

PJSUA2 is the C++ API of PJSIP. The PJSUA2 C++ library is built by default by the PJSIP
build system for every platform in Building PJSIP; it needs only the standard C++ library.
Python, Java and C# programs use PJSUA2 through bindings generated with
`SWIG <https://www.swig.org>`__. This page lists what the three bindings need; each has
its own page. For Android, the Java binding is built as part of the
:doc:`Android build </get-started/android/build_instructions>`. To program with PJSUA2, see
the :doc:`PJSUA2 Guide </pjsua2/intro>`.

.. toctree::
   :maxdepth: 1

   Python <python>
   Java <java>
   C# <csharp>


Common Requirements
-------------------

#. On Linux/MacOS X/Unix, you need to build PJPROJECT with ``-fPIC`` option. 
   You can either put it in ``user.mak`` file in root pjproject directory like 
   this:

   .. code-block::

      export CFLAGS += -fPIC

   or you can specify it when calling :any:`configure`:

   .. code-block:: shell

      ./configure CFLAGS="-fPIC"

   Then rebuild pjproject. CMake does not need this: it builds position-independent
   code by itself when a binding is enabled (``PJ_BUILD_SWIG_JAVA``,
   ``PJ_BUILD_SWIG_PYTHON`` or ``PJ_BUILD_SWIG_CSHARP``).

#. Install `SWIG <http://www.swig.org>`_

   For Debian based distributions (such as Ubuntu):

   .. code-block:: shell

      sudo apt-get install swig

   For Windows and other platforms please see https://www.swig.org/download.html
