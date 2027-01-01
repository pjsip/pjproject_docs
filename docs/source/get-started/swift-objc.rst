Getting Started with PJSIP in Swift and Objective-C
===================================================

A Swift or Objective-C application uses PJSUA-LIB, PJSIP's high-level C API, through
``PJSIP.xcframework``, available since release 2.18 for iOS, and for macOS when built
from source (experimental). This page shows a first PJSUA-LIB program in Swift, how to
register with a SIP server, and what is specific to Swift and to Objective-C. The
:doc:`PJSUA-LIB Guide </pjsua-lib/intro>` then covers the API in detail; its C code
translates directly.

PJSUA2, the C++ API, is not available to Swift. Objective-C++ (``.mm``) files can use it;
see :ref:`swift_objc_objc`.

.. contents:: Table of Contents
    :depth: 2


A first program
---------------

This program creates the library, a UDP transport on port 50060 and an account for it,
calls its own address, ``sip:127.0.0.1:50060``, answers the call, talks for one second
and hangs up. It uses the default sound device and needs no SIP server. It is a
command-line program for macOS, so that it runs without a device or a simulator; the
calls to PJSUA-LIB are the same on iOS. The call is audio only: by default a call also
offers a video stream, when video is enabled in the build, and a real-time text stream.

``main.swift``:

.. code-block:: swift

   import Foundation
   import PJSIP

   // Signalled when the outgoing call is answered, and when it has ended
   let confirmed = DispatchSemaphore(value: 0)
   let disconnected = DispatchSemaphore(value: 0)

   // Log the error, clean up and exit if a call to the library fails
   func check(_ status: pj_status_t, _ title: String) {
       if status != PJ_SUCCESS.rawValue {
           pjsua_perror("Demo", title, status)
           pjsua_destroy()
           exit(1)
       }
   }

   // A pj_str_t with a copy of a Swift string; free it with free(s.ptr)
   func pjStr(_ s: String) -> pj_str_t {
       return pj_str(strdup(s))
   }

   // A Swift string with a copy of a pj_str_t
   nonisolated func string(_ s: pj_str_t) -> String {
       return String(decoding: UnsafeRawBufferPointer(start: s.ptr, count: s.slen),
                     as: UTF8.self)
   }

   // Answer every incoming call
   nonisolated func onIncomingCall(accId: pjsua_acc_id, callId: pjsua_call_id,
                                   rdata: UnsafeMutablePointer<pjsip_rx_data>?) {
       pjsua_call_answer(callId, PJSIP_SC_OK.rawValue, nil, nil)
   }

   nonisolated func onCallState(callId: pjsua_call_id,
                                event: UnsafeMutablePointer<pjsip_event>?) {
       var ci = pjsua_call_info()
       pjsua_call_get_info(callId, &ci)
       let outgoing = (ci.role == PJSIP_ROLE_UAC)
       print("Call \(callId) (\(outgoing ? "outgoing" : "incoming")): " +
             string(ci.state_text))
       if outgoing && ci.state == PJSIP_INV_STATE_CONFIRMED {
           confirmed.signal()
       } else if outgoing && ci.state == PJSIP_INV_STATE_DISCONNECTED {
           disconnected.signal()
       }
   }

   // Connect the call's audio to the sound device when media is active
   nonisolated func onCallMediaState(callId: pjsua_call_id) {
       var ci = pjsua_call_info()
       pjsua_call_get_info(callId, &ci)
       if ci.media_status == PJSUA_CALL_MEDIA_ACTIVE {
           pjsua_conf_connect(ci.conf_slot, 0)
           pjsua_conf_connect(0, ci.conf_slot)
       }
   }

   check(pjsua_create(), "pjsua_create()")

   var cfg = pjsua_config()
   pjsua_config_default(&cfg)
   cfg.cb.on_incoming_call = onIncomingCall
   cfg.cb.on_call_state = onCallState
   cfg.cb.on_call_media_state = onCallMediaState

   var logCfg = pjsua_logging_config()
   pjsua_logging_config_default(&logCfg)
   // Short output for the sample; the default, 4, aids troubleshooting
   logCfg.console_level = 2
   check(pjsua_init(&cfg, &logCfg, nil), "pjsua_init()")

   // A UDP transport on port 50060
   var tpCfg = pjsua_transport_config()
   var tpId = pjsua_transport_id()
   pjsua_transport_config_default(&tpCfg)
   tpCfg.port = 50060
   check(pjsua_transport_create(PJSIP_TRANSPORT_UDP, &tpCfg, &tpId),
         "pjsua_transport_create()")

   check(pjsua_start(), "pjsua_start()")

   // A local account for the transport, with no registration
   var accId = pjsua_acc_id()
   check(pjsua_acc_add_local(tpId, pj_bool_t(PJ_TRUE.rawValue), &accId),
         "pjsua_acc_add_local()")

   // Call our own address, audio only, talk for a second, hang up
   var callOpt = pjsua_call_setting()
   pjsua_call_setting_default(&callOpt)
   callOpt.vid_cnt = 0
   callOpt.txt_cnt = 0
   var uri = pjStr("sip:127.0.0.1:50060")
   check(pjsua_call_make_call(accId, &uri, &callOpt, nil, nil, nil),
         "pjsua_call_make_call()")
   free(uri.ptr)

   if confirmed.wait(timeout: .now() + 5) == .success {
       sleep(1)
       pjsua_call_hangup_all()
       _ = disconnected.wait(timeout: .now() + 5)
   }

   pjsua_destroy()

The output, with the library's console log at level 2:

.. code-block:: text

   14:53:02.082         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   14:53:02.083         sip_endpoint.c  .Creating endpoint instance...
   14:53:02.083                  pjlib  .select() I/O Queue created (0x7fe42681c618)
   14:53:02.083         sip_endpoint.c  .Module "mod-msg-print" registered
   14:53:02.083        sip_transport.c  .Transport manager created.
   14:53:02.083           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Call 0 (outgoing): CALLING
   Call 1 (incoming): CONNECTING
   Call 0 (outgoing): CONNECTING
   Call 0 (outgoing): CONFIRMED
   Call 1 (incoming): CONFIRMED
   Call 0 (outgoing): DISCONNECTED
   Call 1 (incoming): DISCONNECTED

The library's lines at the top are logged by :cpp:any:`pjsua_create()`, before
:cpp:any:`pjsua_init()` applies the log level; the rest are the program's own. The program
follows the same steps as the C one; :doc:`/get-started/c` explains them, and what a call
prints at the default log level.


Building and running
--------------------

With the Swift Package Manager, which comes with Xcode:

#. Build ``PJSIP.xcframework`` for macOS, as :doc:`/get-started/posix/framework` shows:
   the framework attached to the releases is for iOS only.
#. Put it in a new directory with this ``Package.swift``, and the program above in
   ``Sources/Demo/main.swift``:

   .. code-block:: swift

      // swift-tools-version:5.9
      import PackageDescription

      let package = Package(
          name: "Demo",
          platforms: [.macOS(.v11)],
          targets: [
              .binaryTarget(name: "PJSIP", path: "PJSIP.xcframework"),
              .executableTarget(
                  name: "Demo",
                  dependencies: ["PJSIP"],
                  linkerSettings: [
                      .linkedLibrary("c++"),
                      .linkedFramework("AVFoundation"),
                      .linkedFramework("AudioToolbox"),
                      .linkedFramework("CoreAudio"),
                      .linkedFramework("CoreGraphics"),
                      .linkedFramework("CoreMedia"),
                      .linkedFramework("CoreVideo"),
                      .linkedFramework("Foundation"),
                      .linkedFramework("AppKit"),
                      .linkedFramework("Metal"),
                      .linkedFramework("MetalKit"),
                      .linkedFramework("Network"),
                      .linkedFramework("QuartzCore"),
                      .linkedFramework("Security"),
                      .linkedFramework("VideoToolbox"),
                  ]
              ),
          ]
      )

#. In that directory, run ``swift run``. macOS may ask to let the terminal application use
   the microphone.

An application in Xcode adds the framework to its project instead: see
:doc:`/get-started/ios/framework` for iOS and :doc:`/get-started/posix/framework` for
macOS. An application that needs another configuration links the libraries of a source
build, and reaches the API through a bridging header that defines ``PJ_AUTOCONF`` as 1 and
includes ``pjsua.h``, as :sourcedir:`pjsip-apps/src/pjsua/ios-swift` does.


Registering with a SIP server
-----------------------------

To register with a SIP server, add an account with its SIP URI, the registrar and the
credentials, with :cpp:any:`pjsua_acc_add()`, instead of the local account of the first
program, and set :cpp:any:`pjsua_callback::on_reg_state2` to learn the result:

.. code-block:: swift

   nonisolated func onRegState2(accId: pjsua_acc_id,
                                info: UnsafeMutablePointer<pjsua_reg_info>?) {
       guard let info = info?.pointee, let param = info.cbparam?.pointee else { return }
       print("\(info.renew != 0 ? "Registration" : "Unregistration"): " +
             "\(param.code) \(string(param.reason))")
   }

   // Before pjsua_init()
   cfg.cb.on_reg_state2 = onRegState2

   // After pjsua_start(), instead of pjsua_acc_add_local()
   var accCfg = pjsua_acc_config()
   pjsua_acc_config_default(&accCfg)
   accCfg.id = pjStr("sip:alice@example.com")
   accCfg.reg_uri = pjStr("sip:example.com")
   accCfg.cred_count = 1
   accCfg.cred_info.0.realm = pjStr("*")
   accCfg.cred_info.0.scheme = pjStr("digest")
   accCfg.cred_info.0.username = pjStr("alice")
   accCfg.cred_info.0.data_type = Int32(PJSIP_CRED_DATA_PLAIN_PASSWD.rawValue)
   accCfg.cred_info.0.data = pjStr("secret")
   check(pjsua_acc_add(&accCfg, pj_bool_t(PJ_TRUE.rawValue), &accId), "pjsua_acc_add()")

   for s in [accCfg.id, accCfg.reg_uri, accCfg.cred_info.0.realm,
             accCfg.cred_info.0.scheme, accCfg.cred_info.0.username,
             accCfg.cred_info.0.data] {
       free(s.ptr)
   }

:cpp:any:`pjsua_acc_add()` copies the settings, so the strings can be freed after it. The
account registers when it is added, refreshes the registration, and unregisters when it is
deleted or the library is destroyed. See :doc:`/pjsua-lib/accounts` for the account
settings.


.. _swift_objc_ios:

In an iOS application
---------------------

An iOS application takes the same steps, with these differences:

- it asks the user for the microphone, and sets up the audio session, which PJSIP leaves to
  the application, before the first call;
- it calls PJSUA-LIB from a thread other than the main one, and shows what the callbacks
  report in the main one;
- it reports errors to the user, rather than exiting as ``check()`` above does, and does
  not end by itself: iOS suspends it in the background.

This SwiftUI application calls its own address, as the first program does. Add the first
program's ``pjStr()``, marked ``nonisolated``, ``string()``, ``onIncomingCall()``,
``onCallMediaState()`` and ``check()``, and ``registerThread()`` from
:ref:`swift_objc_threads`:

.. code-block:: swift

   import AVFoundation
   import PJSIP
   import SwiftUI

   // What the user interface shows
   @MainActor final class SipStatus: ObservableObject {
       static let shared = SipStatus()
       @Published var text = "Starting"
   }

   nonisolated func show(_ text: String) {
       DispatchQueue.main.async { SipStatus.shared.text = text }
   }

   // Calls PJSUA-LIB from a queue of its own, not from the main thread
   nonisolated enum Sip {
       static let queue = DispatchQueue(label: "sip")

       static func start() {
           // Without access, calls work but the other end hears nothing
           AVCaptureDevice.requestAccess(for: .audio) { _ in
               queue.async { startLibrary() }
           }
       }

       static func startLibrary() {
           // PJSIP leaves the audio session to the application
           let session = AVAudioSession.sharedInstance()
           do {
               try session.setCategory(.playAndRecord, mode: .voiceChat)
               try session.setActive(true)
           } catch {
               show("Audio session: \(error.localizedDescription)")
               return
           }

           // Here: the first program's steps, from pjsua_create() to adding the account

           show("Ready")
       }

       static func call(_ dest: String) {
           queue.async {
               registerThread()
               var opt = pjsua_call_setting()
               pjsua_call_setting_default(&opt)
               opt.vid_cnt = 0
               opt.txt_cnt = 0
               var uri = pjStr(dest)
               let status = pjsua_call_make_call(pjsua_acc_get_default(), &uri, &opt,
                                                 nil, nil, nil)
               free(uri.ptr)
               if status != PJ_SUCCESS.rawValue {
                   show("Call failed: \(status)")
               }
           }
       }

       static func hangUp() {
           queue.async {
               registerThread()
               pjsua_call_hangup_all()
           }
       }
   }

   nonisolated func onCallState(callId: pjsua_call_id,
                                event: UnsafeMutablePointer<pjsip_event>?) {
       var ci = pjsua_call_info()
       pjsua_call_get_info(callId, &ci)
       show("Call \(callId): \(string(ci.state_text))")
   }

   @main
   struct DemoApp: App {
       @StateObject private var status = SipStatus.shared

       init() {
           Sip.start()
       }

       var body: some Scene {
           WindowGroup {
               VStack(spacing: 20) {
                   Text(status.text)
                   Button("Call") { Sip.call("sip:127.0.0.1:50060") }
                   Button("Hang up") { Sip.hangUp() }
               }
           }
       }
   }

The application needs ``NSMicrophoneUsageDescription`` in its ``Info.plist``, and the
*Audio* background mode for calls to continue in the background. Without the user's
permission, its calls connect but send silence. ``nonisolated enum`` needs Xcode 16.3 or
later.

See :doc:`/get-started/ios/framework` to add ``PJSIP.xcframework`` to the Xcode project,
:doc:`/get-started/ios/using` for the project's other settings, the permissions and the
sample applications, and :doc:`/get-started/ios/push-notifications` to receive calls when the
application is suspended.


What is specific to Swift
-------------------------

- **Callbacks cannot capture.** The callbacks in :cpp:any:`pjsua_callback` are C function
  pointers: give a global function, or a closure that captures nothing. To reach the
  application's objects, use a global or static variable, or the object's user data, such
  as :cpp:any:`pjsua_acc_set_user_data()`.
- **Callbacks run in the library's threads.** Pass work on the user interface to the main
  thread, with ``DispatchQueue.main.async``, after copying what it needs from the
  callback's parameters, which are valid only during the callback.
- **Mark callback functions nonisolated.** New app projects in Xcode 26 have *Default Actor
  Isolation* set to *MainActor*, which applies to global functions too. In the Swift 6
  language mode, giving such a function as a callback then fails with "a C function
  pointer can only be formed from a reference to a 'func' or a literal closure".
- **Constants are often enumerations.** ``PJ_SUCCESS`` and ``PJ_TRUE`` are values of a C
  enumeration: compare a status with ``PJ_SUCCESS.rawValue``, and write
  ``pj_bool_t(PJ_TRUE.rawValue)`` for a ``pj_bool_t``. Enumerations of the same type
  compare directly, as ``ci.state`` above.
- **Strings:** a ``pj_str_t`` points to memory that Swift does not manage. Do not make one
  from a Swift string passed directly to :cpp:any:`pj_str()`, whose C copy lasts only for
  that call; copy the string, as ``pjStr()`` above does.
- **Structures that point into themselves.** Some strings of :cpp:any:`pjsua_call_info`,
  such as ``remote_info``, point to a buffer inside the structure, and Swift may move or
  copy a variable after the call that filled it. Read them while its address is fixed
  (``callId`` is the call's ID, and ``string()`` is from the first program):

  .. code-block:: swift

     var ci = pjsua_call_info()
     let remote = withUnsafeMutablePointer(to: &ci) { p -> String in
         guard pjsua_call_get_info(callId, p) == PJ_SUCCESS.rawValue else { return "" }
         return string(p.pointee.remote_info)
     }

  ``state_text`` is not in the buffer, so the first program reads it directly.
- **Arrays are tuples.** Swift imports a fixed-size C array as a tuple, so its elements are
  ``cred_info.0``, ``cred_info.1`` and so on.
- **Macros with parameters are not available,** such as ``PJ_LOG()``. When
  ``PJ_TIMER_DEBUG`` is set, the default, :cpp:any:`pjsua_schedule_timer2()` is one too:
  call ``pjsua_schedule_timer2_dbg()``.


.. _swift_objc_threads:

Calling PJSUA-LIB from other threads
------------------------------------

A thread that PJSIP did not create must be registered before it calls PJSUA-LIB, other than
the one that called :cpp:any:`pjsua_create()`. This includes the threads of Dispatch queues,
where a queue's blocks can run in any thread, so check in each block:

.. code-block:: swift

   // Register the current thread with PJSIP, if it is not registered yet
   nonisolated func registerThread() {
       if pj_thread_is_registered() != 0 { return }
       let size = Int(PJ_THREAD_DESC_SIZE)
       // Not freed: it must stay valid for as long as the thread runs
       let desc = UnsafeMutablePointer<Int>.allocate(capacity: size)
       desc.initialize(repeating: 0, count: size)
       var thread: OpaquePointer?
       pj_thread_register("app", desc, &thread)
   }

   DispatchQueue.global().async {
       registerThread()
       pjsua_call_hangup_all()
   }

PJSUA-LIB functions can block, so call them from a thread other than the main one in an
application with a user interface. See :doc:`/guides/internals/threads-init-shutdown`.


.. _swift_objc_objc:

Objective-C and Objective-C++
-----------------------------

Objective-C uses PJSUA-LIB as C does: the program of :doc:`/get-started/c` compiles
unchanged as a ``.m`` file, with ``PJSIP.xcframework`` and the system frameworks above. An
``NSString`` becomes a ``pj_str_t`` with ``pj_str((char *)uri.UTF8String)``, which is valid
while the ``NSString`` is, at most until the current autorelease pool is drained. Register
the threads of Dispatch queues here too:

.. code-block:: objc

   static void register_thread(void)
   {
       static __thread pj_thread_desc desc;
       pj_thread_t *thread;

       if (!pj_thread_is_registered())
           pj_thread_register("app", desc, &thread);
   }

Objective-C++ can also use PJSUA2. Catch its exceptions before they reach Objective-C or
Swift code, and keep C++ types out of the class's header, so that Swift can import it. For
example, in ``SipEngine.mm``, where ``SipEngine.h`` declares ``start:`` and ``stop``:

.. code-block:: objc

   #import "SipEngine.h"
   #include <pjsua2.hpp>

   @implementation SipEngine {
       pj::Endpoint _ep;
   }

   - (BOOL)start:(NSError **)error
   {
       try {
           _ep.libCreate();
           _ep.libInit(pj::EpConfig());
           _ep.libStart();
           return YES;
       } catch (const pj::Error &e) {
           if (error) {
               NSString *text = @(e.reason.c_str());
               *error = [NSError errorWithDomain:@"PJSIP" code:e.status
                                        userInfo:@{NSLocalizedDescriptionKey: text}];
           }
           return NO;
       }
   }

   - (void)stop
   {
       try {
           _ep.libDestroy();
       } catch (const pj::Error &) {
       }
   }

   @end

:doc:`/get-started/cpp` shows a first PJSUA2 program, and
:sourcedir:`pjsip-apps/src/pjsua2/ios-swift-pjsua2` is a sample application in Swift with
such a wrapper.
