Building the PJSUA2 C# Binding (.NET and MAUI)
==============================================

This page builds the PJSUA2 C# binding with SWIG: for a .NET application on Linux,
macOS or Windows, and for .NET MAUI apps on Android and iOS. To program with it, see
:doc:`/pjsua2/getting-started/csharp`.

The binding has two parts: the C# classes that SWIG generates from the C++ API, in a
namespace chosen when they are generated, and the native library that they call with
``DllImport``: ``libpjsua2.so`` on Linux, ``libpjsua2.dylib`` on macOS and
``pjsua2.dll`` on Windows. An application compiles the classes with its own code, and
ships the native library beside it. On iOS, the native library is a static
``libpjsua2.a`` linked into the app.

.. contents:: Table of Contents
    :depth: 2


Requirements
------------

- SWIG 4.0 or later, and the .NET SDK. On Debian and Ubuntu:

  .. code-block:: shell

     sudo apt install swig dotnet-sdk-10.0

- PJSIP built for the platform (see :doc:`/get-started/guidelines-platform`).

The CMake build below was tested on Linux (Ubuntu 24.04) with SWIG 4.2 and .NET 10, at
the PJSIP commit these docs describe; the Visual Studio, Android and iOS builds were not.


For .NET on Linux, macOS and Windows, with CMake
------------------------------------------------

Turn on ``PJ_BUILD_SWIG_CSHARP`` when configuring PJSIP (see
:doc:`/get-started/cmake/build_instructions`), and choose the namespace of the classes
with ``PJSUA2_CSHARP_NAMESPACE``; its default, ``libpjsua2.maui``, is the one the MAUI
sample uses:

.. code-block:: shell

   cmake -S . -B build -DPJ_BUILD_SWIG_CSHARP=ON -DPJSUA2_CSHARP_NAMESPACE=pjsua2
   cmake --build build

CMake builds PJSIP with position-independent code for the binding by itself. The
binding is in ``build/pjsip-apps/src/swig/csharp``:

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
on :doc:`/pjsua2/getting-started/csharp`, which uses the namespace ``pjsua2``, builds
and runs with this project (``dotnet run``), which also checks that the binding loads. A
``DllNotFoundException`` for ``libpjsua2`` or ``pjsua2`` means that the native library
is not in the output directory or in the system's library search path.

The Makefile in :sourcedir:`pjsip-apps/src/swig/csharp` is for Android and iOS (below);
on desktop Linux it does not build a library that .NET can load.


With Visual Studio
------------------

The solution ``pjproject-vs14.sln`` has the project ``swig_csharp_pjsua2``, which runs
SWIG and builds ``pjsua2.dll`` in ``pjsip-apps\src\swig\csharp\output``, with the classes
in the namespace ``pjsua2xamarin.pjsua2``. Before building it:

- put ``swig`` in the ``PATH``;
- build PJSIP with a dynamic configuration, ``Debug-Dynamic`` or ``Release-Dynamic``,
  since the project builds a DLL;
- add the directories of the libraries PJSIP uses, such as OpenH264, to the project's
  library directories.

The same solution has the Windows Forms sample ``SimplePjsua2CS``
(:sourcedir:`pjsip-apps/src/swig/csharp/sample`), for .NET Framework 4.7.2. See
:doc:`/get-started/windows/build_vs` for building PJSIP with Visual Studio.


For .NET MAUI on Android and iOS
--------------------------------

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
(see :doc:`/get-started/cmake/options`).

The sample's README, :source:`pjsip-apps/src/swig/csharp/pjsua2maui/README.md`, gives
the steps to set up the .NET MAUI tools and run the app on each platform.
