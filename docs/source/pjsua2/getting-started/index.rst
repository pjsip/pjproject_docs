Getting Started with PJSUA2
===========================

PJSUA2 is the C++ API of PJSIP, also available in Python, Java, Kotlin and C# through
SWIG bindings. Each page below shows the same first program in one language, how to build
and run it, how to register with a SIP server, and what is specific to programming PJSUA2
in that language.

The program creates the library, a UDP transport on port 50060 and an account, calls its
own address, ``sip:127.0.0.1:50060``, answers the call, talks for a second and hangs up.
It uses the computer's sound device and needs no SIP server. Every version has been built
and run, and each page shows its output.

.. toctree::
   :maxdepth: 1

   C++ <cpp>
   Python <python>
   Java and Kotlin <java-kotlin>
   C# <csharp>

To build PJSIP and the PJSUA2 C++ library for your platform, see :doc:`Get Started
</get-started/getting>`; for the Python, Java and C# bindings, see
:doc:`/get-started/pjsua2-bindings/index`. Larger sample applications in each language are
listed in :doc:`/api/pjsua2/samples`. After the first program,
:doc:`/pjsua2/concepts/index` explains the classes and rules it relies on.
