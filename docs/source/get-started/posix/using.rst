Using PJSIP in an Application on Linux, macOS and Unix
======================================================

This page builds a first application with PJSIP on Linux, macOS and other Unix systems,
after PJSIP is built as :doc:`build_instructions` says: with the GNU build or with
CMake. Put the application in its own directory, outside the PJSIP source tree.


The application
---------------

``myapp.c`` creates PJSUA-LIB, logs a line and destroys it:

.. code-block:: c

   #include <pjsua-lib/pjsua.h>

   int main(void)
   {
       pjsua_create();
       PJ_LOG(3, ("myapp.c", "Hello PJSIP! Bye PJSIP."));
       pjsua_destroy();
       return 0;
   }

For a complete first program, see :doc:`/get-started/c`.


With the GNU build
------------------

An application's ``Makefile`` can include ``build.mak`` from the PJSIP source tree, which
gives the compiler (``PJ_CC``), the flags (``PJ_CFLAGS``, ``PJ_LDFLAGS``) and the
libraries (``PJ_LDLIBS``, and ``PJ_LDXXLIBS`` for PJSUA2). Set ``PJDIR`` to the top of
the PJSIP source tree; the command lines start with a tab:

.. code-block:: makefile

   PJDIR = /path/to/pjproject
   include $(PJDIR)/build.mak

   myapp: myapp.c
   	$(PJ_CC) -o $@ $< $(PJ_CFLAGS) $(PJ_LDFLAGS) $(PJ_LDLIBS)

   clean:
   	rm -f myapp

Then run ``make``.

After ``make install``, pkg-config gives the same flags, without the source tree. With
the static libraries, the default, add ``--static``:

.. code-block:: shell

   cc -o myapp myapp.c $(pkg-config --cflags --libs --static libpjproject)

``cmake --install`` installs ``libpjproject.pc`` too, so this works after a CMake build
as well. :doc:`/get-started/build-systems/gnu` describes ``build.mak`` and installing.


With CMake
----------

After ``cmake --install``, a CMake project finds PJSIP with ``find_package(Pj)``. Its
``CMakeLists.txt``:

.. code-block:: cmake

   cmake_minimum_required(VERSION 3.16)
   project(myapp C CXX)

   find_package(Pj REQUIRED)

   add_executable(myapp myapp.c)
   target_link_libraries(myapp PRIVATE Pj::pjsua-lib)

C++ is enabled even for a C application: the PJSIP libraries contain C++ code, and a
static build needs the C++ runtime. Build it, pointing CMake at the prefix PJSIP was
installed in:

.. code-block:: shell

   cmake -S . -B cmake-build -DCMAKE_PREFIX_PATH=/opt/pjsip
   cmake --build cmake-build

:doc:`/get-started/build-systems/cmake/using` describes the targets, such as
``Pj::pjsua2``, and the package's other settings.
