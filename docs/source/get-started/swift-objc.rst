Getting Started with PJSIP in Swift and Objective-C
===================================================

On iOS, a Swift or Objective-C app uses PJSUA-LIB, PJSIP's C API, through the PJSIP
XCFramework, available since release 2.18.

.. PLACEHOLDER: to be written

.. note::

   **To be written** (on a Mac: the program must be built and run). Outline:

   - Introduction: Swift and Objective-C use PJSUA-LIB through the XCFramework
     (``import PJSIP``); PJSUA2 only from Objective-C++ (``.mm``). Getting the framework
     and adding it to Xcode: link to :doc:`/get-started/ios/framework` and
     :doc:`/get-started/posix/framework`.
   - A first program in Swift: the same as on the other language pages (UDP on port
     50060, call itself, answer, one second, hang up), as a command-line program.
   - Registering with a SIP server, in Swift.
   - What is specific to Swift: callbacks are C function pointers and cannot capture;
     ``pj_str_t`` from Swift strings and their lifetime; enums with ``.rawValue`` and
     ``pj_bool_t``; fixed arrays as tuples (``cred_info.0``); callbacks run in PJSIP's
     threads (UI work through ``DispatchQueue.main``); ``pj_thread_register()`` for
     other threads.
   - In an iOS app: where the program's steps go, the microphone permission and the
     background modes (:doc:`/get-started/ios/index`).
   - Objective-C: the program of :doc:`/get-started/c` compiles as a ``.m`` file;
     ``NSString`` and ``pj_str_t``, Grand Central Dispatch queues, and PJSUA2 from
     Objective-C++.
