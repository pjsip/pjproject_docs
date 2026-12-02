Building the PJSUA2 Java Binding
================================

This page builds the PJSUA2 Java binding with SWIG, for the desktop JVM. Do the
:doc:`common requirements <index>` first. For Android, the binding is built as part of
the :doc:`Android build </get-started/android/build_instructions>`. To program with it, see
:doc:`/pjsua2/getting-started/java-kotlin`.

.. PLACEHOLDER: partly written

.. note::

   **To be written.** This page will also cover:

   - the JDK versions supported, and the build on Linux, macOS and Windows
   - what ``make install`` installs, and how to put the JAR and the native library on
     the class and library paths
   - checking that the binding loads

1. Install SWIG as shown in :doc:`index`.
2. Install JDK.
3. Build:

   .. code-block:: shell

      cd pjsip-apps/src/swig/java
      make
      make install

