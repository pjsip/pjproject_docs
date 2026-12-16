Android
*****************************************

This section builds PJSIP for Android, and Android SIP applications with it: voice and
video calls, with TLS and SRTP. An application uses the :doc:`PJSUA2 API
</pjsua2/intro>` from Java or Kotlin, through the JNI binding that the build generates.
The section has Java and Kotlin sample applications, and a command line sample.

.. toctree::
   :maxdepth: 1
   :caption: Table of Contents

   Overview <sip-client-overview>
   Features <sip-sdk-features>
   Requirements <requirements>
   Building PJSIP <build_instructions>
   Java sample app <java-sip-client>
   Kotlin sample app <kotlin-sip-client>
   Command-line sample app <cli-sip-client>
   Your own application <additional-guides>
   Common issues <issues>


Build platforms
---------------

PJSIP for Android is built on Linux or macOS, with the Android NDK. Android Studio is
needed for the application, not for PJSIP. There are three ways to build it
(:doc:`build_instructions`):

- the GNU build, with ``./configure-android`` and ``make``, which the rest of this section
  uses,
- CMake, with the NDK's toolchain file, since release 2.18; pjproject's CI builds it for
  every Android ABI,
- the Android Archive (AAR) script, since release 2.18, experimental: it builds one
  fixed configuration of PJSUA2 into a file that an application adds as a dependency.

All the target and build platforms are in :doc:`/get-started/guidelines-platform`.
