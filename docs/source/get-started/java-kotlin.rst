Getting Started with PJSUA2 in Java and Kotlin
==============================================

PJSUA2's Java binding is generated with SWIG from the C++ API: a Java or Kotlin
application uses the same classes and methods as the C++ one, in the
``org.pjsip.pjsua2`` package, with the fields as getters and setters. This page builds
the binding, and shows a first PJSUA2 program in Java and
in Kotlin, how to register with a SIP server, and what is specific to these languages.

.. contents:: Table of Contents
    :depth: 2


Building the Java binding
-------------------------

This section builds the Java binding, which Kotlin also uses, for a desktop JVM, with
GNU make, CMake or Visual Studio, and checks that it loads. For Android, the binding is
built as part of the :doc:`Android build </get-started/android/build_instructions>`.

The binding has two parts: the Java classes of the ``org.pjsip.pjsua2`` package, which
SWIG generates from the C++ API, and the JNI library that they load with
``System.loadLibrary("pjsua2")``: ``libpjsua2.so`` on Linux, ``libpjsua2.jnilib`` on
macOS and ``pjsua2.dll`` on Windows. A program needs the classes on its class path and
the directory of the library in ``java.library.path``. The commands below separate the
class path entries with ``:``; on Windows, use ``;`` instead.


Requirements
~~~~~~~~~~~~

- SWIG 4.0 or later, and a JDK, version 8 or later. On Debian and Ubuntu:

  .. code-block:: shell

     sudo apt install swig default-jdk-headless

  On macOS, install SWIG with `Homebrew <https://brew.sh/>`__, ``brew install swig``, and
  a JDK, such as `Eclipse Temurin <https://adoptium.net/>`__. On Windows, install a JDK
  with ``winget install Microsoft.OpenJDK.21``, and SWIG with ``winget install SWIG.SWIG``
  (see :doc:`/get-started/csharp` if a new terminal does not find ``swig``).

- PJSIP built for the platform (see :doc:`/get-started/guidelines-platform`). With GNU
  make, build it with ``-fPIC``: ``./configure CFLAGS=-fPIC``, or ``export CFLAGS += -fPIC``
  in ``user.mak``. CMake builds position-independent code by itself when a binding is
  enabled.

The GNU make and CMake builds were tested on Linux (Ubuntu 24.04) with SWIG 4.2 and
OpenJDK 21, and on an Intel Mac (macOS 26) with SWIG 4.5 and OpenJDK 21; the CMake and
Visual Studio builds on Windows 10, with Visual Studio 2022, SWIG 4.5 and OpenJDK 21.


With GNU make
~~~~~~~~~~~~~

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


With CMake
~~~~~~~~~~

Turn on ``PJ_BUILD_SWIG_JAVA`` when configuring PJSIP (see
:doc:`/get-started/build-systems/cmake/build_instructions` and :doc:`/get-started/build-systems/cmake/options`):

.. code-block:: shell

   cmake -S . -B cmake-build -DPJ_BUILD_SWIG_JAVA=ON
   cmake --build cmake-build

With Visual Studio, add ``-DCMAKE_CXX_FLAGS_INIT=/bigobj`` to the first command: the
generated wrapper has more sections than an object file allows by default, and fails
with ``C1128`` without it. Since the option only sets the initial flags, configure a new
build directory, or add ``--fresh``.

The binding is in ``cmake-build/pjsip-apps/src/swig``:

- ``libpjsua2.so`` (``libpjsua2.jnilib`` on macOS, ``pjsua2.dll`` on Windows), the JNI
  library;
- ``pjsua2.jar``, the classes of the binding;
- ``pjsua2_java_samples.jar``, the two samples.

A program is compiled and run with ``pjsua2.jar`` on its class path:

.. code-block:: shell

   javac -cp cmake-build/pjsip-apps/src/swig/pjsua2.jar Pjsua2Demo.java
   java -cp cmake-build/pjsip-apps/src/swig/pjsua2.jar:. \
        -Djava.library.path=cmake-build/pjsip-apps/src/swig Pjsua2Demo


With Visual Studio
~~~~~~~~~~~~~~~~~~

The solution ``pjproject-vs14.sln`` has the project ``swig_java_pjsua2``, which builds
``pjsua2.dll``, the generated Java sources and their classes, and the samples, in
``pjsip-apps\src\swig\java\output``. Before building it:

- put ``swig`` and ``javac`` in the ``PATH``;
- add the JDK's ``include`` and ``include\win32`` directories to the project's include
  directories;
- if the Windows SDK 10.0.26100.0, which the project names, is not installed, retarget
  the project (*Project > Retarget Projects*).

Then select the solution configuration ``Debug-Dynamic``, and build the project itself
(right-click it, *Build*): no solution configuration includes it in the build. Its
``Release-Dynamic`` configuration does not link, since it ignores ``msvcrt.lib``, the
run-time library that ``/MD`` needs.

See :doc:`/get-started/windows/build_vs` for building PJSIP with Visual Studio.


Checking that the binding loads
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``test`` sample loads the library and uses one class:

.. code-block:: shell

   cd pjsip-apps/src/swig/java
   make test

With CMake, run it from the build directory:

.. code-block:: shell

   cd cmake-build/pjsip-apps/src/swig
   java -cp pjsua2.jar:pjsua2_java_samples.jar -Djava.library.path=. test

It prints ``Library loaded`` and ``Hello world``. Between them, the binding tries to load
the OpenH264 library, for video calls, and reports that it is not found: ignore this
when OpenH264 is not used. A ``java.lang.UnsatisfiedLinkError`` for ``pjsua2`` means
that ``java.library.path`` does not contain the directory of the JNI library.


A first program in Java
-----------------------

This is the PJSUA2 program in Java: it creates the library, a UDP transport on port
50060 and an account, calls its own address, ``sip:127.0.0.1:50060``, answers the call,
talks for one second and hangs up. It uses the default sound device and needs no SIP
server.

.. code-block:: java

   import java.util.List;
   import java.util.concurrent.CopyOnWriteArrayList;
   import java.util.function.BooleanSupplier;
   import org.pjsip.pjsua2.*;

   class MyCall extends Call {
       static volatile int confirmed = 0;
       static volatile int disconnected = 0;

       MyCall(Account acc) {
           super(acc);
       }

       MyCall(Account acc, int callId) {
           super(acc, callId);
       }

       @Override
       public void onCallState(OnCallStateParam prm) {
           try {
               CallInfo ci = getInfo();
               boolean outgoing = (ci.getRole() == pjsip_role_e.PJSIP_ROLE_UAC);

               System.out.println("Call " + ci.getId() + " ("
                                  + (outgoing ? "outgoing" : "incoming") + "): "
                                  + ci.getStateText());
               if (ci.getState() == pjsip_inv_state.PJSIP_INV_STATE_CONFIRMED)
                   confirmed++;
               else if (ci.getState() ==
                        pjsip_inv_state.PJSIP_INV_STATE_DISCONNECTED)
                   disconnected++;
           } catch (Exception e) {
               System.out.println(e);
           }
       }

       // Connect the call's audio to the sound device when media is active
       @Override
       public void onCallMediaState(OnCallMediaStateParam prm) {
           try {
               CallInfo ci = getInfo();
               AudDevManager mgr = Endpoint.instance().audDevManager();
               CallMediaInfoVector media = ci.getMedia();

               for (int i = 0; i < media.size(); i++) {
                   CallMediaInfo mi = media.get(i);
                   if (mi.getType() == pjmedia_type.PJMEDIA_TYPE_AUDIO &&
                       mi.getStatus() ==
                           pjsua_call_media_status.PJSUA_CALL_MEDIA_ACTIVE)
                   {
                       AudioMedia audMed = getAudioMedia(i);
                       audMed.startTransmit(mgr.getPlaybackDevMedia());
                       mgr.getCaptureDevMedia().startTransmit(audMed);
                   }
               }
           } catch (Exception e) {
               System.out.println(e);
           }
       }
   }

   class MyAccount extends Account {
       // Java must keep a reference to each call object, or the garbage
       // collector may delete it
       static final List<MyCall> calls = new CopyOnWriteArrayList<>();

       // Answer every incoming call
       @Override
       public void onIncomingCall(OnIncomingCallParam iprm) {
           MyCall call = new MyCall(this, iprm.getCallId());
           calls.add(call);
           try {
               CallOpParam prm = new CallOpParam();
               prm.setStatusCode(pjsip_status_code.PJSIP_SC_OK);
               call.answer(prm);
           } catch (Exception e) {
               System.out.println(e);
           }
       }
   }

   public class Pjsua2Demo {
       static {
           System.loadLibrary("pjsua2");
       }

       // Wait until the condition holds, for up to 5 seconds
       static void waitFor(BooleanSupplier cond) throws InterruptedException {
           for (int i = 0; i < 500 && !cond.getAsBoolean(); i++)
               Thread.sleep(10);
       }

       public static void main(String[] args) {
           Endpoint ep = new Endpoint();
           MyAccount acc = new MyAccount();

           try {
               ep.libCreate();

               EpConfig epCfg = new EpConfig();
               // Short output for the sample; the default, 4, aids troubleshooting
               epCfg.getLogConfig().setConsoleLevel(2);
               ep.libInit(epCfg);

               // A UDP transport on port 50060
               TransportConfig tpCfg = new TransportConfig();
               tpCfg.setPort(50060);
               ep.transportCreate(
                       pjsip_transport_type_e.PJSIP_TRANSPORT_UDP, tpCfg);

               ep.libStart();

               // A local account, with no registration
               AccountConfig accCfg = new AccountConfig();
               accCfg.setIdUri("sip:127.0.0.1:50060");
               acc.create(accCfg);

               // Call our own address, audio only, talk for a second, hang up
               MyCall call = new MyCall(acc);
               MyAccount.calls.add(call);
               CallOpParam prm = new CallOpParam(true);
               prm.getOpt().setVideoCount(0);
               prm.getOpt().setTextCount(0);
               call.makeCall("sip:127.0.0.1:50060", prm);

               waitFor(() -> MyCall.confirmed == 2);
               Thread.sleep(1000);
               ep.hangupAllCalls();
               waitFor(() -> MyCall.disconnected == 2);
           } catch (Exception e) {
               System.out.println("Error: " + e);
           } finally {
               // Delete the call objects while the library is running, then
               // destroy the library, then delete the account and the endpoint
               for (MyCall c : MyAccount.calls)
                   c.delete();
               MyAccount.calls.clear();
               try {
                   ep.libDestroy();
               } catch (Exception e) {
                   System.out.println("Error: " + e);
               }
               acc.delete();
               ep.delete();
           }
       }
   }

It is compiled against the binding's classes and run with the directory of
``libpjsua2.so`` in ``java.library.path``; with the binding built in
``pjsip-apps/src/swig/java``, its classes and library are in ``output``:

.. code-block:: shell

   javac -cp output Pjsua2Demo.java
   java -cp output:. -Djava.library.path=output Pjsua2Demo

The output, with the library's console log at level 2:

.. code-block:: text

   Failed to load native library openh264
   java.lang.UnsatisfiedLinkError: no openh264 in java.library.path: output
   This could be safely ignored if you don't use OpenH264 video codec.
   07:30:32.705         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   07:30:32.706         sip_endpoint.c  .Creating endpoint instance...
   07:30:32.706                  pjlib  .select() I/O Queue created (0x77f54c2fade8)
   07:30:32.706         sip_endpoint.c  .Module "mod-msg-print" registered
   07:30:32.706        sip_transport.c  .Transport manager created.
   07:30:32.706           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 1 (incoming): INCOMING
   Call 0 (outgoing): CALLING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   Call 0 (outgoing): DISCONNECTED
   Call 1 (incoming): DISCONNECTED

As in the C++ version, the library's lines are logged by
:cpp:any:`pj::Endpoint::libCreate()`, before the log level is applied, and the program's
first two lines, ``CALLING`` and ``INCOMING``, can come in either order.

The first three lines come from the binding, which tries to load the OpenH264 library
for video calls; they can be ignored when OpenH264 is not used.

How it works:

- The classes are those of the C++ API; a field such as ``port`` is set with
  ``setPort()`` and read with ``getPort()``, and enumerations are Java enums, such as
  ``pjsip_inv_state.PJSIP_INV_STATE_DISCONNECTED``.
- ``MyAccount`` and ``MyCall`` subclass ``Account`` and ``Call`` and override their
  callbacks, which run in the library's worker thread.
- The ``calls`` list keeps a reference to every call object, so that the garbage
  collector does not delete it.
- At the end, the program deletes the call objects with ``delete()``, destroys the
  library with ``libDestroy()``, then deletes the account and the endpoint. It does not
  leave this to the garbage collector, and it does not delete a call inside its own
  callback.


A first program in Kotlin
-------------------------

The same program in Kotlin, which uses the Java binding; the getters and setters are
Kotlin properties, such as ``tpCfg.port``:

.. code-block:: kotlin

   import java.util.concurrent.CopyOnWriteArrayList
   import org.pjsip.pjsua2.*

   // Kotlin must keep a reference to each call object, or the garbage
   // collector may delete it
   val calls = CopyOnWriteArrayList<MyCall>()

   @Volatile var confirmed = 0
   @Volatile var disconnected = 0

   class MyCall(acc: Account, callId: Int = -1) : Call(acc, callId) {
       override fun onCallState(prm: OnCallStateParam) {
           val ci = info
           val outgoing = (ci.role == pjsip_role_e.PJSIP_ROLE_UAC)
           val role = if (outgoing) "outgoing" else "incoming"
           println("Call ${ci.id} ($role): ${ci.stateText}")
           when (ci.state) {
               pjsip_inv_state.PJSIP_INV_STATE_CONFIRMED -> confirmed++
               pjsip_inv_state.PJSIP_INV_STATE_DISCONNECTED -> disconnected++
               else -> {}
           }
       }

       // Connect the call's audio to the sound device when media is active
       override fun onCallMediaState(prm: OnCallMediaStateParam) {
           val mgr = Endpoint.instance().audDevManager()
           val media = info.media
           for (i in media.indices) {
               if (media[i].type == pjmedia_type.PJMEDIA_TYPE_AUDIO &&
                   media[i].status ==
                       pjsua_call_media_status.PJSUA_CALL_MEDIA_ACTIVE)
               {
                   val audMed = getAudioMedia(i)
                   audMed.startTransmit(mgr.playbackDevMedia)
                   mgr.captureDevMedia.startTransmit(audMed)
               }
           }
       }
   }

   class MyAccount : Account() {
       // Answer every incoming call
       override fun onIncomingCall(iprm: OnIncomingCallParam) {
           val call = MyCall(this, iprm.callId)
           calls.add(call)
           val prm = CallOpParam()
           prm.statusCode = pjsip_status_code.PJSIP_SC_OK
           call.answer(prm)
       }
   }

   // Wait until the condition holds, for up to 5 seconds
   fun waitFor(cond: () -> Boolean) {
       for (i in 0 until 500) {
           if (cond()) return
           Thread.sleep(10)
       }
   }

   fun main() {
       System.loadLibrary("pjsua2")
       val ep = Endpoint()
       val acc = MyAccount()

       try {
           ep.libCreate()

           val epCfg = EpConfig()
           // Short output for the sample; the default, 4, aids troubleshooting
           epCfg.logConfig.consoleLevel = 2
           ep.libInit(epCfg)

           // A UDP transport on port 50060
           val tpCfg = TransportConfig()
           tpCfg.port = 50060
           ep.transportCreate(
                   pjsip_transport_type_e.PJSIP_TRANSPORT_UDP, tpCfg)

           ep.libStart()

           // A local account, with no registration
           val accCfg = AccountConfig()
           accCfg.idUri = "sip:127.0.0.1:50060"
           acc.create(accCfg)

           // Call our own address, audio only, talk for a second, hang up
           val call = MyCall(acc)
           calls.add(call)
           val prm = CallOpParam(true)
           prm.opt.videoCount = 0
           prm.opt.textCount = 0
           call.makeCall("sip:127.0.0.1:50060", prm)

           waitFor { confirmed == 2 }
           Thread.sleep(1000)
           ep.hangupAllCalls()
           waitFor { disconnected == 2 }
       } catch (e: Exception) {
           println("Error: $e")
       } finally {
           // Delete the call objects while the library is running, then
           // destroy the library, then delete the account and the endpoint
           calls.forEach { it.delete() }
           calls.clear()
           ep.libDestroy()
           acc.delete()
           ep.delete()
       }
   }

It is compiled into a JAR with the Kotlin runtime and run like the Java program; its
output is the same. With the GNU build, in ``pjsip-apps/src/swig/java``:

.. code-block:: shell

   kotlinc -cp output Pjsua2Demo.kt -include-runtime -d demo.jar
   java -cp output:demo.jar -Djava.library.path=output Pjsua2DemoKt

With CMake, from pjproject's directory:

.. code-block:: shell

   kotlinc -cp cmake-build/pjsip-apps/src/swig/pjsua2.jar Pjsua2Demo.kt \
           -include-runtime -d demo.jar
   java -cp cmake-build/pjsip-apps/src/swig/pjsua2.jar:demo.jar \
        -Djava.library.path=cmake-build/pjsip-apps/src/swig Pjsua2DemoKt


Registering with a SIP server
-----------------------------

To register with a SIP server, give the account its SIP URI, the registrar and the
credentials, and override ``onRegState()`` to learn the result. In Java:

.. code-block:: java

   class MyAccount extends Account {
       @Override
       public void onRegState(OnRegStateParam prm) {
           try {
               AccountInfo ai = getInfo();
               System.out.println((ai.getRegIsActive() ? "Registered: "
                                                       : "Unregistered: ")
                                  + prm.getCode() + " " + prm.getReason());
           } catch (Exception e) {
               System.out.println(e);
           }
       }
   }

   AccountConfig accCfg = new AccountConfig();
   accCfg.setIdUri("sip:alice@example.com");
   accCfg.getRegConfig().setRegistrarUri("sip:example.com");
   accCfg.getSipConfig().getAuthCreds().add(
           new AuthCredInfo("digest", "*", "alice", 0, "secret"));
   acc.create(accCfg);

In Kotlin:

.. code-block:: kotlin

   class MyAccount : Account() {
       override fun onRegState(prm: OnRegStateParam) {
           println((if (info.regIsActive) "Registered: " else "Unregistered: ") +
                   "${prm.code} ${prm.reason}")
       }
   }

   val accCfg = AccountConfig()
   accCfg.idUri = "sip:alice@example.com"
   accCfg.regConfig.registrarUri = "sip:example.com"
   accCfg.sipConfig.authCreds.add(AuthCredInfo("digest", "*", "alice", 0, "secret"))
   acc.create(accCfg)

The account registers when it is created, refreshes the registration, and unregisters
when it is deleted. See :doc:`/pjsua2/using/account` for the account settings.


What is specific to Java and Kotlin
-----------------------------------

- **Keep references to the objects, and delete them yourself.** The garbage collector
  may delete a PJSUA2 object that nothing refers to, and with it the call or account it
  stands for, at a time and in an order the library does not expect. Keep the objects in
  fields or lists, and delete them explicitly with ``delete()``: the calls, then, after
  :cpp:any:`pj::Endpoint::libDestroy()`, the accounts and the endpoint. See
  :ref:`gc_problems`.
- **Do not delete a call inside its own callback**, as the C++ version does; remove it
  from its list there and delete it later, from another context, as the Android sample
  app does.
- **Callbacks run in the library's worker thread.** On Android, post the work that
  touches the UI to the main thread. Threads that the application creates must be
  registered with :cpp:any:`pj::Endpoint::libRegisterThread()` before they call PJSUA2.
- **Errors are exceptions**: :cpp:any:`pj::Error` arrives as a ``java.lang.Exception``,
  whose message is the error's ``info()``.

The sample applications, including the Android app in Java and in Kotlin, are listed in
:doc:`/api/pjsua2/samples`. Next, :doc:`/pjsua2/concepts/index` explains the classes and
rules that this program relies on.
