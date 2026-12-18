PJSIP on Linux, macOS and Unix
******************************

This section builds PJSIP for Linux, macOS and other Unix systems such as FreeBSD, and for
embedded Linux by cross-compiling. It then shows how to build an application with the
libraries.

.. toctree::
   :maxdepth: 1
   :caption: Table of Contents

   Building PJSIP <build_instructions>
   Using PJSIP in an application <using>


Build platforms
---------------

Linux, macOS and other Unix systems build PJSIP for themselves; embedded Linux is built
on Linux, by cross-compiling. There are three ways to build it (:doc:`build_instructions`):

- the GNU build, with ``./configure`` and ``make``, which works on every system here,
  including cross-compiling; pjproject's CI builds it on Linux and macOS,
- CMake, since release 2.16 (:pr:`4494`); pjproject's CI builds it on Linux and macOS, and it is not
  validated on other Unix systems or for cross-compiling,
- on macOS, the XCFramework script, since release 2.18, experimental: it builds one
  fixed configuration into ``PJSIP.xcframework`` for an Xcode application.

All the target and build platforms are in :doc:`/get-started/guidelines-platform`.
