Getting Started with Building PJSIP
===================================

PJSIP is built from source for the platform it will run on, the target platform. This
page gives the steps from the source to PJSIP built for your target, and the pages that
describe each step. It applies to the current PJSIP release.

#. **Get the source**, a release or the Git repository: :doc:`getting`.
#. **Find your target platform** in :doc:`guidelines-platform`, with the platforms you can
   build on and the build systems you can use for it.
#. **Build PJSIP** with the instructions for your target:

   - :doc:`android/index`
   - :doc:`ios/index`
   - :doc:`posix/index`
   - :doc:`windows/index`
   - :doc:`zephyr/index`

   Each section covers building PJSIP for the target and, depending on the target, its
   sample applications, putting PJSIP into your own application, and common issues.
#. **For the build systems themselves**, the GNU build (``configure`` and ``make``),
   CMake and Visual Studio, with their options: :doc:`build-systems/index`.
#. **To program in Python, Java, Kotlin or C#**, also build the PJSUA2 binding for the
   language, as its page in :any:`developing_toc` shows: :doc:`Python <python>`,
   :doc:`Java and Kotlin <java-kotlin>` or :doc:`C# <csharp>`.

Then continue with :doc:`guidelines-api`, to choose the API and the programming language
of your application, and to write a first program.

.. toctree::
   :hidden:

   getting
   Target and build platforms <guidelines-platform>
