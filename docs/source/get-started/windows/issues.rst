Common issues when developing on Windows
===============================================

.. contents:: Table of Contents
    :depth: 2


Troubleshooting crash problem on Win32
-----------------------------------------------
  
Building Application with Debugging Info
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
To find where a crash happens, build the application with debugging info, also in Release. It
does not slow the application down; it only adds the .PDB (Program Database) file.

With Visual Studio 2022, the ``Release`` configuration of :doc:`build_vs` already generates it,
for example ``pjsip-apps\bin\pjsua-x86_64-x64-vc14-Release.pdb``. If your own project does not,
open its Properties, set *C/C++ > General > Debug Information Format* to *Program Database
(/Zi)* and *Linker > Debugging > Generate Debug Info* to *Yes*, and rebuild.

With :doc:`build_cmake`, build the ``RelWithDebInfo`` configuration instead, which is optimized
and generates the .PDB files.

Distributing Application
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Keep the .PDB file (for the application) of every build you distribute; it is needed to read the
crash dumps below. For a debugger on the target machine to show the crash location, also
distribute the .PDB file alongside the application, in the same directory.

.. note::

     whenever the application is rebuilt, don't forget to update the .PDB file 
     as well or otherwise the debugging information will not contain the correct 
     information.

Testing if Crash Reporting Works
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Before running the application with real usage, it's probably better to test 
if the error reporting works correctly.

Add a code somewhere to simulate a crash, something like:

.. code-block:: c

      int *p = (int *)0;
      *p = 0;

It's probably best to place this crash generator code somewhere deep in the 
libraries to make sure that crash in the library is properly reported.

Checking the Crash Report
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
If a just-in-time debugger, such as Visual Studio's, is registered on the target machine, Windows
offers to start it when the application crashes.

Otherwise, have Windows Error Reporting save a crash dump: create the registry key
``HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps``. The dumps
are then saved in ``%LOCALAPPDATA%\CrashDumps``. Open the dump file in Visual Studio or WinDbg,
with the application's .PDB file, to see where exactly the crash happens along with other
useful information.
