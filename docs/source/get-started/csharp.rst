Getting Started with PJSUA2 in C#
=================================

PJSUA2's C# binding is generated with SWIG from the C++ API: a C# application uses the
same classes and methods as the C++ one, with the fields as properties. It is used in
.NET applications, and in .NET MAUI apps. This page builds the
binding, and shows a first PJSUA2 program in C#, how to register with a SIP server, and
what is specific to C#.

.. contents:: Table of Contents
    :depth: 2


Building the C# binding
-----------------------

This section builds the C# binding with SWIG: for a .NET application on Linux, macOS or
Windows, and for .NET MAUI apps.

The binding has two parts: the C# classes that SWIG generates from the C++ API, in a
namespace chosen when they are generated, and the native library that they call with
``DllImport``: ``libpjsua2.so`` on Linux, ``libpjsua2.dylib`` on macOS and
``pjsua2.dll`` on Windows. An application compiles the classes with its own code, and
ships the native library beside it. On iOS, the native library is a static
``libpjsua2.a`` linked into the app.


Requirements
~~~~~~~~~~~~

- SWIG 4.0 or later, and the .NET SDK. On Debian and Ubuntu:

  .. code-block:: shell

     sudo apt install swig dotnet-sdk-10.0

  On macOS, install SWIG with `Homebrew <https://brew.sh/>`__, ``brew install swig``, and
  the .NET SDK from https://dotnet.microsoft.com/download. On Windows, install SWIG with
  ``winget install SWIG.SWIG``, or from https://www.swig.org/download.html, and the .NET
  SDK from the same page. If a new terminal does not find ``swig``, add the directory of
  ``swig.exe`` to ``PATH``; winget puts it in a ``swigwin-*`` directory under
  ``%LOCALAPPDATA%\Microsoft\WinGet\Packages``.

- PJSIP built for the platform (see :doc:`/get-started/guidelines-platform`).

The CMake build below was tested on Linux (Ubuntu 24.04) with SWIG 4.2 and .NET 10, on an
Intel Mac (macOS 26) with SWIG 4.5 and .NET 10, and on Windows 10 with Visual Studio 2022,
SWIG 4.5 and .NET 9; the Android and iOS builds were not. On Windows, use it rather than the
Visual Studio project, which needs changes to build (see below).


For .NET on Linux, macOS and Windows, with CMake
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Turn on ``PJ_BUILD_SWIG_CSHARP`` when configuring PJSIP (see
:doc:`/get-started/build-systems/cmake/build_instructions`), and choose the namespace of the classes
with ``PJSUA2_CSHARP_NAMESPACE``; its default, ``libpjsua2.maui``, is the one the MAUI
sample uses:

.. code-block:: shell

   cmake -S . -B cmake-build -DPJ_BUILD_SWIG_CSHARP=ON -DPJSUA2_CSHARP_NAMESPACE=pjsua2
   cmake --build cmake-build

CMake builds PJSIP with position-independent code for the binding by itself. The
binding is in ``cmake-build/pjsip-apps/src/swig/csharp``:

- ``cs/``, the C# classes;
- ``lib/``, the native library.

A .NET project compiles the classes and copies the native library to its output
directory, where .NET finds it. For example, a project beside ``cs`` and ``lib``, on
Linux:

.. code-block:: xml

   <Project Sdk="Microsoft.NET.Sdk">
     <PropertyGroup>
       <OutputType>Exe</OutputType>
       <TargetFramework>net10.0</TargetFramework>
     </PropertyGroup>
     <ItemGroup>
       <Compile Include="../cs/*.cs" />
       <None Include="../lib/libpjsua2.so" CopyToOutputDirectory="PreserveNewest" />
     </ItemGroup>
   </Project>

On macOS, copy ``libpjsua2.dylib`` instead, and on Windows ``pjsua2.dll``. The program
below, which uses the namespace ``pjsua2``, builds and runs with this project (``dotnet run``), which also checks that the binding loads. A
``DllNotFoundException`` for ``libpjsua2`` or ``pjsua2`` means that the native library
is not in the output directory or in the system's library search path, or that a library
it uses is not, such as the SSL library's DLLs on Windows; see :ref:`windows_openssl`.

The Makefile in :sourcedir:`pjsip-apps/src/swig/csharp` is for Android and iOS (below);
on desktop Linux it does not build a library that .NET can load.


With Visual Studio
~~~~~~~~~~~~~~~~~~

The solution ``pjproject-vs14.sln`` has the project ``swig_csharp_pjsua2``, which runs
SWIG and builds ``pjsua2.dll`` in ``pjsip-apps\src\swig\csharp\output``, with the classes
in the namespace ``pjsua2xamarin.pjsua2``. With Visual Studio 2022, it builds only after
these changes, and only in the solution's ``Debug-Dynamic`` configuration:

- Put ``swig`` in the ``PATH``.
- Retarget the project (*Project > Retarget Projects*, or set its *Platform Toolset* to
  ``v143`` and its *Windows SDK Version* to 10.0): it is set for Visual Studio 2015 and the
  Windows 8.1 SDK.
- Add ``/bigobj`` to its *C/C++ > Command Line > Additional Options*; without it, the
  generated wrapper fails with ``C1128``.
- Select the solution configuration ``Debug-Dynamic``, and build the project itself
  (right-click it, *Build*): no solution configuration includes it in the build. Its
  ``Release`` configuration does not link, since it ignores ``msvcrt.lib``, the run-time
  library that ``/MD`` needs.
- Add the directories of the libraries PJSIP uses, such as OpenH264, to the project's
  library directories.

The resulting ``pjsua2.dll`` and classes run the program below, with its ``using`` line
changed to ``pjsua2xamarin.pjsua2``. The same solution has the Windows Forms sample
``SimplePjsua2CS`` (:sourcedir:`pjsip-apps/src/swig/csharp/sample`), for .NET Framework
4.7.2; it does not build as it is: it expects the classes in its own ``pjsua2`` directory,
and its list of them is older than the classes SWIG generates. See
:doc:`/get-started/windows/build_vs` for building PJSIP with Visual Studio.


For .NET MAUI on Android and iOS
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The .NET MAUI sample in :sourcedir:`pjsip-apps/src/swig/csharp/pjsua2maui` runs on
Android and iOS. Build PJSIP for the platform (:doc:`/get-started/android/index` or
:doc:`/get-started/ios/index`), then generate the binding into the sample:

.. code-block:: shell

   cd pjsip-apps/src/swig/csharp
   make

On Android, this builds ``libpjsua2.so`` for the ABI that PJSIP was built for, with
``libc++_shared.so``; on iOS, a static ``libpjsua2.a`` with every library it needs. It
copies them and the C# classes, in the namespace ``libpjsua2.maui``, into the sample's
``Platforms/Android`` or ``Platforms/iOS`` directory, and does the same for the older
Xamarin sample in ``pjsua2xamarin``. With CMake, ``PJ_BUILD_SWIG_CSHARP`` does the same
when building for Android or iOS, into the MAUI project that ``PJSUA2_MAUI_DIR`` names
(see :doc:`/get-started/build-systems/cmake/options`).

In pjproject ``master`` after 2.18 (:pr:`4999`, :pr:`5565`), the sample also runs on
Mac Catalyst and on Windows, both experimental, and needs the .NET 10 SDK (its solution
is ``pjsua2maui.slnx``):

- Mac Catalyst: configure PJSIP with ``configure-iphone`` and a ``-macabi`` target, as
  the sample's README shows; ``make`` in ``pjsip-apps/src/swig/csharp`` then puts the
  binding in the sample's ``Platforms/MacCatalyst`` directory.
- Windows: build the binding with CMake and ``PJ_BUILD_SWIG_CSHARP``, then copy the C#
  classes to the sample's ``Platforms/Windows/pjsua2`` directory and ``pjsua2.dll`` to
  ``Platforms/Windows/Native/x64``. CMake copies the binding into the MAUI project by
  itself only for Android and iOS.

The sample's README, :source:`pjsip-apps/src/swig/csharp/pjsua2maui/README.md`, gives
the steps to set up the .NET MAUI tools and run the app on each platform.


A first program
---------------

This is the PJSUA2 program in C#: it creates the library, a UDP transport on port 50060
and an account, calls its own address, ``sip:127.0.0.1:50060``, answers the call, talks
for one second and hangs up. It uses the default sound device and needs no SIP server.

.. code-block:: c#

   using System;
   using System.Collections.Concurrent;
   using System.Threading;
   using pjsua2;

   class MyCall : Call
   {
       public static volatile int Confirmed = 0;
       public static volatile int Disconnected = 0;

       public MyCall(Account acc, int callId = -1) : base(acc, callId)
       {
       }

       public override void onCallState(OnCallStateParam prm)
       {
           CallInfo ci = getInfo();
           bool outgoing = (ci.role == pjsip_role_e.PJSIP_ROLE_UAC);

           Console.WriteLine("Call " + ci.id + " ("
                             + (outgoing ? "outgoing" : "incoming") + "): "
                             + ci.stateText);
           if (ci.state == pjsip_inv_state.PJSIP_INV_STATE_CONFIRMED)
               Confirmed++;
           else if (ci.state == pjsip_inv_state.PJSIP_INV_STATE_DISCONNECTED)
               Disconnected++;
       }

       // Connect the call's audio to the sound device when media is active
       public override void onCallMediaState(OnCallMediaStateParam prm)
       {
           CallInfo ci = getInfo();
           AudDevManager mgr = Endpoint.instance().audDevManager();

           for (int i = 0; i < ci.media.Count; i++) {
               if (ci.media[i].type == pjmedia_type.PJMEDIA_TYPE_AUDIO &&
                   ci.media[i].status ==
                       pjsua_call_media_status.PJSUA_CALL_MEDIA_ACTIVE)
               {
                   AudioMedia audMed = getAudioMedia(i);
                   audMed.startTransmit(mgr.getPlaybackDevMedia());
                   mgr.getCaptureDevMedia().startTransmit(audMed);
               }
           }
       }
   }

   class MyAccount : Account
   {
       // C# must keep a reference to each call object, or the garbage
       // collector may delete it
       public static ConcurrentBag<MyCall> Calls = new ConcurrentBag<MyCall>();

       // Answer every incoming call
       public override void onIncomingCall(OnIncomingCallParam iprm)
       {
           MyCall call = new MyCall(this, iprm.callId);
           Calls.Add(call);
           CallOpParam prm = new CallOpParam();
           prm.statusCode = pjsip_status_code.PJSIP_SC_OK;
           call.answer(prm);
       }
   }

   class Program
   {
       // Wait until the condition holds, for up to 5 seconds
       static void WaitFor(Func<bool> cond)
       {
           for (int i = 0; i < 500 && !cond(); i++)
               Thread.Sleep(10);
       }

       static int Main()
       {
           Endpoint ep = new Endpoint();
           MyAccount acc = new MyAccount();
           int status = 0;

           try {
               ep.libCreate();

               EpConfig epCfg = new EpConfig();
               // Short output for the sample; the default, 4, aids troubleshooting
               epCfg.logConfig.consoleLevel = 2;
               ep.libInit(epCfg);

               // A UDP transport on port 50060
               TransportConfig tpCfg = new TransportConfig();
               tpCfg.port = 50060;
               ep.transportCreate(
                       pjsip_transport_type_e.PJSIP_TRANSPORT_UDP, tpCfg);

               ep.libStart();

               // A local account, with no registration
               AccountConfig accCfg = new AccountConfig();
               accCfg.idUri = "sip:127.0.0.1:50060";
               acc.create(accCfg);

               // Call our own address, audio only, talk for a second, hang up
               MyCall call = new MyCall(acc);
               MyAccount.Calls.Add(call);
               CallOpParam prm = new CallOpParam(true);
               prm.opt.videoCount = 0;
               prm.opt.textCount = 0;
               call.makeCall("sip:127.0.0.1:50060", prm);

               WaitFor(() => MyCall.Confirmed == 2);
               Thread.Sleep(1000);
               ep.hangupAllCalls();
               WaitFor(() => MyCall.Disconnected == 2);
           } catch (Exception e) {
               Console.WriteLine("Error: " + e.Message);
               status = 1;
           } finally {
               // Dispose of the call objects while the library is running, then
               // destroy the library, then dispose of the account and endpoint
               foreach (MyCall c in MyAccount.Calls)
                   c.Dispose();
               ep.libDestroy();
               acc.Dispose();
               ep.Dispose();
           }
           return status;
       }
   }

The binding consists of the C# classes that SWIG generates and the native library
``libpjsua2`` that they call. For this program, SWIG generated the classes in the
``pjsua2`` namespace (``swig -c++ -csharp -namespace pjsua2 ... pjsua2.i``), and the
project compiles them with the program:

.. code-block:: xml

   <Project Sdk="Microsoft.NET.Sdk">
     <PropertyGroup>
       <OutputType>Exe</OutputType>
       <TargetFramework>net10.0</TargetFramework>
     </PropertyGroup>
     <ItemGroup>
       <Compile Include="../cs/*.cs" />
     </ItemGroup>
   </Project>

It was built and run with .NET 10 on Linux, with ``libpjsua2.so`` in the library search
path. The output, with the library's console log at level 2:

.. code-block:: text

   07:30:51.259         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   07:30:51.259         sip_endpoint.c  .Creating endpoint instance...
   07:30:51.260                  pjlib  .select() I/O Queue created (0x634174577ef8)
   07:30:51.260         sip_endpoint.c  .Module "mod-msg-print" registered
   07:30:51.260        sip_transport.c  .Transport manager created.
   07:30:51.260           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0 (outgoing): CALLING
   Call 1 (incoming): INCOMING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   Call 0 (outgoing): DISCONNECTED
   Call 1 (incoming): DISCONNECTED

As in the C++ version, the library's lines are logged by
:cpp:any:`pj::Endpoint::libCreate()`, before the log level is applied, and the program's
first two lines, ``CALLING`` and ``INCOMING``, can come in either order.

How it works:

- The classes are those of the C++ API; fields are properties with the same names, such
  as ``tpCfg.port``, and enumerations are C# enums, such as
  ``pjsip_inv_state.PJSIP_INV_STATE_DISCONNECTED``.
- ``MyAccount`` and ``MyCall`` subclass ``Account`` and ``Call`` and override their
  callbacks, which run in the library's worker thread.
- ``MyAccount.Calls`` keeps a reference to every call object, so that the garbage
  collector does not delete it.
- At the end, the program disposes of the call objects with ``Dispose()``, destroys the
  library with ``libDestroy()``, then disposes of the account and the endpoint. It does
  not leave this to the garbage collector, and it does not dispose of a call inside its
  own callback.


Registering with a SIP server
-----------------------------

To register with a SIP server, give the account its SIP URI, the registrar and the
credentials, and override ``onRegState()`` to learn the result:

.. code-block:: c#

   class MyAccount : Account
   {
       public override void onRegState(OnRegStateParam prm)
       {
           AccountInfo ai = getInfo();
           Console.WriteLine((ai.regIsActive ? "Registered: " : "Unregistered: ")
                             + (int)prm.code + " " + prm.reason);
       }
   }

   AccountConfig accCfg = new AccountConfig();
   accCfg.idUri = "sip:alice@example.com";
   accCfg.regConfig.registrarUri = "sip:example.com";
   accCfg.sipConfig.authCreds.Add(
       new AuthCredInfo("digest", "*", "alice", 0, "secret"));
   acc.create(accCfg);

The account registers when it is created, refreshes the registration, and unregisters
when it is deleted. See :doc:`/pjsua2/using/account` for the account settings.


What is specific to C#
----------------------

- **Keep references to the objects, and dispose of them yourself.** The garbage
  collector may finalize a PJSUA2 object that nothing refers to, and with it the call or
  account it stands for, at a time and in an order the library does not expect. Keep the
  objects in fields or collections, and call ``Dispose()``: on the calls, then, after
  :cpp:any:`pj::Endpoint::libDestroy()`, on the accounts and the endpoint. See
  :ref:`gc_problems`.
- **Do not dispose of a call inside its own callback**; remove it from its collection
  there and dispose of it later, from another context.
- **Callbacks run in the library's worker thread.** In a MAUI app, dispatch the work
  that touches the UI to the main thread. Threads that the application creates must be
  registered with :cpp:any:`pj::Endpoint::libRegisterThread()` before they call PJSUA2.
- **Errors are exceptions**: :cpp:any:`pj::Error` arrives as an
  ``ApplicationException``, whose message is ``C++ pj::Error:`` followed by the error's
  ``info()``.

The .NET MAUI app in :sourcedir:`pjsip-apps/src/swig/csharp/pjsua2maui`, for Android and
iOS, and the other C# samples are listed in :doc:`/api/pjsua2/samples`. Next,
:doc:`/pjsua2/concepts/index` explains the classes and rules that this program relies
on.
