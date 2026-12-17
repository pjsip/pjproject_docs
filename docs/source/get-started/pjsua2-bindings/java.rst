Building the PJSUA2 Java Binding
================================

This page builds the PJSUA2 Java binding with SWIG, for a desktop JVM, with GNU make,
CMake or Visual Studio, and checks that it loads. Kotlin uses the same binding. For
Android, the binding is built as part of the
:doc:`Android build </get-started/android/build_instructions>`. To program with it, see
:doc:`/pjsua2/getting-started/java-kotlin`.

The binding has two parts: the Java classes of the ``org.pjsip.pjsua2`` package, which
SWIG generates from the C++ API, and the JNI library that they load with
``System.loadLibrary("pjsua2")``: ``libpjsua2.so`` on Linux, ``libpjsua2.jnilib`` on
macOS and ``pjsua2.dll`` on Windows. A program needs the classes on its class path and
the directory of the library in ``java.library.path``.

.. contents:: Table of Contents
    :depth: 2


Requirements
------------

- SWIG 4.0 or later, and a JDK, version 8 or later. On Debian and Ubuntu:

  .. code-block:: shell

     sudo apt install swig default-jdk-headless

- PJSIP built for the platform (see :doc:`/get-started/guidelines-platform`). With GNU
  make, build it with ``-fPIC``, as :doc:`index` says; CMake does this by itself when a
  binding is enabled.

These builds were tested on Linux (Ubuntu 24.04) with SWIG 4.2 and OpenJDK 21, at the
PJSIP commit these docs describe; the macOS and Visual Studio builds were not.


With GNU make
-------------

After building PJSIP with ``-fPIC``:

.. code-block:: shell

   cd pjsip-apps/src/swig/java
   make

The Makefile finds the JDK from ``javac`` in the ``PATH``, or from ``JAVA_HOME`` when it
is set. It writes everything to ``output``:

- ``libpjsua2.so`` (``libpjsua2.jnilib`` on macOS), the JNI library;
- ``org/pjsip/pjsua2/``, the generated Java sources and their compiled classes;
- the classes of the two samples, ``test.java`` and ``sample.java``.

There is nothing to install: ``make install`` does nothing. Use the classes and the
library from ``output``, or copy them where the application expects them. For example,
to compile and run a program against them:

.. code-block:: shell

   javac -cp output Pjsua2Demo.java
   java -cp output:. -Djava.library.path=output Pjsua2Demo

On Windows, separate the class path entries with ``;`` instead of ``:``.


With CMake
----------

Turn on ``PJ_BUILD_SWIG_JAVA`` when configuring PJSIP (see
:doc:`/get-started/cmake/build_instructions` and :doc:`/get-started/cmake/options`):

.. code-block:: shell

   cmake -S . -B build -DPJ_BUILD_SWIG_JAVA=ON
   cmake --build build

The binding is in ``build/pjsip-apps/src/swig``:

- ``libpjsua2.so`` (``libpjsua2.jnilib`` on macOS, ``pjsua2.dll`` on Windows), the JNI
  library;
- ``pjsua2.jar``, the classes of the binding;
- ``pjsua2_java_samples.jar``, the two samples.

A program is compiled and run with ``pjsua2.jar`` on its class path:

.. code-block:: shell

   javac -cp build/pjsip-apps/src/swig/pjsua2.jar Pjsua2Demo.java
   java -cp build/pjsip-apps/src/swig/pjsua2.jar:. \
        -Djava.library.path=build/pjsip-apps/src/swig Pjsua2Demo


With Visual Studio
------------------

The solution ``pjproject-vs14.sln`` has the project ``swig_java_pjsua2``, which builds
``pjsua2.dll``, the generated Java sources and their classes, and the samples, in
``pjsip-apps\src\swig\java\output``. Before building it:

- put ``swig`` and ``javac`` in the ``PATH``;
- add the JDK's ``include`` and ``include\win32`` directories to the project's include
  directories;
- build PJSIP with a dynamic configuration, ``Debug-Dynamic`` or ``Release-Dynamic``,
  the configurations the project has.

See :doc:`/get-started/windows/build_vs` for building PJSIP with Visual Studio.


Checking that the binding loads
-------------------------------

The ``test`` sample loads the library and uses one class:

.. code-block:: shell

   cd pjsip-apps/src/swig/java
   make test

With CMake, run it from the build directory:

.. code-block:: shell

   cd build/pjsip-apps/src/swig
   java -cp pjsua2.jar:pjsua2_java_samples.jar -Djava.library.path=. test

It prints ``Library loaded`` and ``Hello world``. Before them, the binding tries to load
the OpenH264 library, for video calls, and reports that it is not found: ignore this
when OpenH264 is not used. A ``java.lang.UnsatisfiedLinkError`` for ``pjsua2`` means
that ``java.library.path`` does not contain the directory of the JNI library.

:doc:`/pjsua2/getting-started/java-kotlin` has a first program, in Java and in Kotlin.
