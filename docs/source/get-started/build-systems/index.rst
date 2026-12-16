PJSIP Build Systems
===================

PJSIP builds with three build systems: the GNU build (autoconf and make), CMake, and the
Visual Studio solution. Each target platform section has the steps for the build systems
that apply to it; the pages here are the reference for each build system, across
targets.

.. toctree::
   :maxdepth: 1

   GNU build (autoconf and make) <gnu>
   CMake </get-started/cmake/index>
   Visual Studio <visual-studio>

Which build system builds which target, with the steps for each. "CI" marks a build that
pjproject's continuous integration runs on every change:

.. list-table::
   :header-rows: 1
   :widths: 22 26 26 26

   * - Target
     - GNU build
     - CMake
     - Visual Studio
   * - Linux, macOS
     - :doc:`yes </get-started/posix/build_gnu>` (CI)
     - :doc:`yes </get-started/posix/build_cmake>`, since 2.16 (CI)
     - no
   * - Other Unix
     - :doc:`yes </get-started/posix/build_gnu>`
     - not validated
     - no
   * - Embedded Linux
     - :doc:`yes </get-started/posix/build_gnu>`, with ``--host``
     - with a toolchain file, not validated
     - no
   * - Android
     - :doc:`yes </get-started/android/build_gnu>`, ``configure-android``
     - :doc:`yes </get-started/android/build_cmake>`, since 2.18 (CI)
     - no
   * - iOS
     - :doc:`yes </get-started/ios/build_gnu>`, ``configure-iphone``
     - :doc:`yes </get-started/ios/build_cmake>`, since 2.18
     - no
   * - Windows
     - :doc:`with MinGW-w64 </get-started/windows/mingw>`
     - :doc:`yes </get-started/windows/build_cmake>`, since 2.18, with Visual Studio (CI,
       x64) or MinGW-w64 (CI)
     - :doc:`yes </get-started/windows/build_vs>` (CI)
   * - Zephyr RTOS
     - no
     - through Zephyr's build (:doc:`/get-started/zephyr/index`, CI)
     - no

The GNU build, and on Windows the Visual Studio solution, are the reference builds. The
targets and the machines they build on are in :doc:`/get-started/guidelines-platform`.
