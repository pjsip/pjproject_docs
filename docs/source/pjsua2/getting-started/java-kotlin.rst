Getting Started with PJSUA2 in Java and Kotlin
==============================================

PJSUA2's Java binding is generated with SWIG from the C++ API: a Java or Kotlin
application uses the same classes and methods as the C++ one, in the
``org.pjsip.pjsua2`` package, with the fields as getters and setters. This page links to
the instructions for building the binding, and shows a first PJSUA2 program in Java and
in Kotlin, how to register with a SIP server, and what is specific to these languages.

.. contents:: Table of Contents
    :depth: 2


Building the Java binding
-------------------------

To build the Java binding, which Kotlin also uses, see
:doc:`/get-started/pjsua2-bindings/java`; for Android apps, see
:doc:`/get-started/android/index`.


A first program in Java
-----------------------

This is the PJSUA2 program in Java: it creates the library, a UDP transport and an
account with the transport's address, calls that address, answers the call, talks for one
second and hangs up. It uses the default sound device and needs no SIP server.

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
               // The default log level, 4, is very detailed
               epCfg.getLogConfig().setConsoleLevel(3);
               ep.libInit(epCfg);

               // A UDP transport on a port chosen by the system
               TransportConfig tpCfg = new TransportConfig();
               tpCfg.setPort(0);
               int tpId = ep.transportCreate(
                       pjsip_transport_type_e.PJSIP_TRANSPORT_UDP, tpCfg);

               ep.libStart();

               // An account with no registration, whose URI is the transport's
               // address
               TransportInfo tpInfo = ep.transportGetInfo(tpId);
               AccountConfig accCfg = new AccountConfig();
               accCfg.setIdUri("sip:" + tpInfo.getLocalName());
               acc.create(accCfg);

               // Call our own address, audio only, talk for a second, hang up
               MyCall call = new MyCall(acc);
               MyAccount.calls.add(call);
               CallOpParam prm = new CallOpParam(true);
               prm.getOpt().setVideoCount(0);
               prm.getOpt().setTextCount(0);
               call.makeCall(accCfg.getIdUri(), prm);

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

The output, with the library's console log at level 3:

.. code-block:: text

   Failed to load native library openh264
   java.lang.UnsatisfiedLinkError: no openh264 in java.library.path: output
   This could be safely ignored if you don't use OpenH264 video codec.
   18:05:24.587         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   18:05:24.587         sip_endpoint.c  .Creating endpoint instance...
   18:05:24.588                  pjlib  .select() I/O Queue created (0x7e1aac2f2a78)
   18:05:24.588         sip_endpoint.c  .Module "mod-msg-print" registered
   18:05:24.588        sip_transport.c  .Transport manager created.
   18:05:24.588           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   18:05:24.753           pjsua_core.c  .pjsua version 2.18-dev for Linux-7.0.0.44/x86_64/glibc-2.39 initialized
   Call 1 (incoming): INCOMING
   Call 0 (outgoing): CALLING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   18:05:25.850          pjsua_media.c  ...  [CONFIRMED] To: sip:192.168.1.19;tag=ac3736a0-c684-41e3-87ac-a25cfc940677
       Call time: 00h:00m:01s, 1st res in 36 ms, conn in 37ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4002
          SRTP status: Not active Crypto-suite: 
          RX pt=96, last update:00h:00m:00.759s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.3Kbps/27.5Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.062   0.187   0.187   0.062
          TX pt=96, ptime=20, last update:00h:00m:00.759s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.3Kbps/27.5Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev 
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.000   0.000   0.000   0.000
          RTT msec      :   0.000   0.000   0.000   0.000   0.000
   Call 0 (outgoing): DISCONNECTED
   18:05:25.851          pjsua_media.c  ...  [CONFIRMED] To: <sip:192.168.1.19>;tag=dc04d0f6-d035-4c0a-9d4b-e5978bf18679
       Call time: 00h:00m:01s, 1st res in 29 ms, conn in 35ms
       #0 audio speex @16kHz, sendrecv, peer=192.168.1.19:4000
          SRTP status: Not active Crypto-suite: 
          RX pt=96, last update:00h:00m:00.760s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.2Kbps/27.3Kbps
             pkt loss=0 (0.0%), discrd=0 (0.0%), dup=0 (0.0%), reord=0 (0.0%)
                   (msec)    min     avg     max     last    dev
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.062   0.187   0.187   0.062
          TX pt=96, ptime=20, last update:00h:00m:00.001s ago
             total 32pkt 2.1KB (3.4KB +IP hdr) @avg=17.2Kbps/27.3Kbps
             pkt loss=0 (0.0%), dup=0 (0.0%), reorder=0 (0.0%)
                   (msec)    min     avg     max     last    dev 
             loss period:   0.000   0.000   0.000   0.000   0.000
             jitter     :   0.000   0.075   0.187   0.187   0.091
          RTT msec      :   0.106   0.145   0.183   0.106   0.038
   Call 1 (incoming): DISCONNECTED
   18:05:26.888                timer.c  .Dumping timer heap:
   18:05:26.888                timer.c  .  Cur size: 0 entries, max: 3070

As in the C++ version, PJSUA-LIB logs its start and a report of each call when the call
ends.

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
           // The default log level, 4, is very detailed
           epCfg.logConfig.consoleLevel = 3
           ep.libInit(epCfg)

           // A UDP transport on a port chosen by the system
           val tpCfg = TransportConfig()
           tpCfg.port = 0
           val tpId = ep.transportCreate(
                   pjsip_transport_type_e.PJSIP_TRANSPORT_UDP, tpCfg)

           ep.libStart()

           // An account with no registration, whose URI is the transport's
           // address
           val tpInfo = ep.transportGetInfo(tpId)
           val accCfg = AccountConfig()
           accCfg.idUri = "sip:" + tpInfo.localName
           acc.create(accCfg)

           // Call our own address, audio only, talk for a second, hang up
           val call = MyCall(acc)
           calls.add(call)
           val prm = CallOpParam(true)
           prm.opt.videoCount = 0
           prm.opt.textCount = 0
           call.makeCall(accCfg.idUri, prm)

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
output is the same:

.. code-block:: shell

   kotlinc -cp output Pjsua2Demo.kt -include-runtime -d demo.jar
   java -cp output:demo.jar -Djava.library.path=output Pjsua2DemoKt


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
