iPhone/iOS
*****************************************

This section builds PJSIP for iPhone and iPad applications, and for the iOS simulator.
An application uses :doc:`PJSUA-LIB </pjsua-lib/intro>` from C, Objective-C or Swift, or
:doc:`PJSUA2 </pjsua2/intro>` from C++. pjproject has sample applications in Objective-C
and in Swift. The section also covers receiving calls with push notifications, and common
issues.

.. toctree::
   :maxdepth: 1
   :caption: Table of Contents

   Building PJSIP <build_instructions>
   Push notifications <push-notifications>
   Common issues <issues>


Build platforms
---------------

PJSIP for iOS is built on macOS, with Xcode and its iOS SDK. There are three ways to get it
(:doc:`build_instructions`):

- the GNU build, with ``./configure-iphone`` and ``make``, which the rest of this section
  uses,
- CMake, since release 2.18,
- ``PJSIP.xcframework``, PJSIP prebuilt for iOS and the simulator, since release 2.18:
  nothing to build, but its configuration is fixed.

pjproject's CI does not build for iOS. All the target and build platforms are in
:doc:`/get-started/guidelines-platform`.
