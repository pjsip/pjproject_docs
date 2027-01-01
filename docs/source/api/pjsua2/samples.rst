PJSUA2 Samples
--------------

The applications built on PJSUA2, in C++ and through the SWIG bindings, in
:sourcedir:`pjsip-apps/src`. To build the bindings, see
the page of the language: :doc:`Python </get-started/python>`,
:doc:`Java and Kotlin </get-started/java-kotlin>` or :doc:`C# </get-started/csharp>`.

.. list-table::
   :header-rows: 1

   * - Sample
     - Library(s)
     - Description
   * - :source:`pjsua2_hello_reg.cpp <pjsip-apps/src/samples/pjsua2_hello_reg.cpp>`
     - PJSUA2 (C++)
     - The smallest PJSUA2 program: it creates the endpoint and a UDP transport, and
       registers an account to a SIP server. Edit the account settings in the source.
   * - :source:`pjsua2_demo.cpp <pjsip-apps/src/samples/pjsua2_demo.cpp>`
     - PJSUA2 (C++)
     - Several small tests of PJSUA2, chosen in the source: saving and loading the
       account and endpoint settings in JSON, a call, the WAV player and recorder, and
       more.
   * - :source:`test.py <pjsip-apps/src/swig/python/test.py>`
     - PJSUA2 (Python)
     - Tests of the Python binding, run after building it.
   * - :sourcedir:`pygui <pjsip-apps/src/pygui>`
     - PJSUA2 (Python)
     - A user agent with a graphical interface, in Python with Tkinter: accounts, audio
       calls, presence and instant messaging.
   * - :sourcedir:`Java samples <pjsip-apps/src/swig/java>`
     - PJSUA2 (Java)
     - ``test.java`` and ``sample.java``, console programs run with ``make test`` after
       building the Java binding, and ``sample2.java``, a JavaFX application.
   * - :sourcedir:`Android app <pjsip-apps/src/swig/java/android>`
     - PJSUA2 (Android, Java and Kotlin)
     - A user agent with audio and video calls, in Java (``app``) and in Kotlin
       (``app-kotlin``). See :doc:`/get-started/android/java-sip-client`.
   * - :sourcedir:`iOS Swift app <pjsip-apps/src/pjsua2/ios-swift-pjsua2>`
     - PJSUA2 (iOS, Swift)
     - A simple app that makes audio and video calls.
   * - :source:`sample.cs <pjsip-apps/src/swig/csharp/sample.cs>`,
       :sourcedir:`SimplePjsua2CS <pjsip-apps/src/swig/csharp/sample>`
     - PJSUA2 (C#)
     - A console program and a Windows Forms application using the C# binding.
   * - :sourcedir:`pjsua2maui <pjsip-apps/src/swig/csharp/pjsua2maui>`
     - PJSUA2 (C#, .NET MAUI)
     - A .NET MAUI app for Android and iOS that makes audio and video calls (:pr:`4078`);
       in pjproject ``master`` after 2.18 (:pr:`4999`), also for Mac Catalyst and Windows,
       both experimental.
       It replaces the Xamarin app.
   * - :sourcedir:`pjsua2xamarin <pjsip-apps/src/swig/csharp/pjsua2xamarin>`
     - PJSUA2 (C#, Xamarin)
     - The older Xamarin version of the app above. Xamarin is no longer supported by
       Microsoft; use the .NET MAUI app.
