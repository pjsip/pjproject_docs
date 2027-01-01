PJLIB API Groups
================

This page lists the API of PJLIB, the base library of PJSIP, by topic. Each link leads to
the reference of one group of functions, types and macros, generated from the PJLIB
headers. It is part of the :doc:`PJLIB API Reference <index>`; for an overview of what
PJLIB provides, see :doc:`features`.

.. contents:: Table of Contents
    :depth: 2


Basic types, configuration and initialization
---------------------------------------------

- :doc:`Basic Data Types and Library Functionality </api/generated/pjlib/group/group__PJ__BASIC>`
- :doc:`Build Configuration </api/generated/pjlib/group/group__pj__config>`
- :doc:`Building Dynamic Link Libraries (DLL/DSO) </api/generated/pjlib/group/group__pj__dll__target>`

Infrastructure
--------------

- Errors: :doc:`Error Subsystem </api/generated/pjlib/group/group__pj__errno>`,
  :doc:`PJLIB's Own Error Codes </api/generated/pjlib/group/group__pj__errnum>`
- :doc:`Logging Facility </api/generated/pjlib/group/group__PJ__LOG>`
- :doc:`Assertion Macro </api/generated/pjlib/group/group__pj__assert>`
- :doc:`Exception Handling </api/generated/pjlib/group/group__PJ__EXCEPT>`
- :doc:`Character Type (ctype) </api/generated/pjlib/group/group__pj__ctype>`
- :doc:`Mathematics and Statistics </api/generated/pjlib/group/group__pj__math>`
- :doc:`Command Line Argument Parser </api/generated/pjlib/group/group__PJ__ARGPARSE>`
- :doc:`Terminal </api/generated/pjlib/group/group__PJ__TERM>`

Data structures
---------------

- :doc:`Array Helper </api/generated/pjlib/group/group__PJ__ARRAY>`
- :doc:`Hash Table </api/generated/pjlib/group/group__PJ__HASH>`
- :doc:`Linked List </api/generated/pjlib/group/group__PJ__LIST>`
- :doc:`Red/Black Balanced Tree </api/generated/pjlib/group/group__PJ__RBTREE>`
- :doc:`Circular Buffer </api/generated/pjlib/group/group__PJ__FIFOBUF>`
- :doc:`Atomic Queue for Single Producer and Consumer </api/generated/pjlib/group/group__PJ__ATOMIC__QUEUE>`
- :doc:`Single Linked List with LIFO In/Out Policy </api/generated/pjlib/group/group__PJ__ATOMIC__SLIST>`

Network
-------

- Addresses: :doc:`IP Interface and Routing Helper </api/generated/pjlib/group/group__pj__ip__helper>`,
  :doc:`Network Address Resolution </api/generated/pjlib/group/group__pj__addr__resolve>`
- I/O: :doc:`Socket Abstraction </api/generated/pjlib/group/group__PJ__SOCK>`,
  :doc:`Socket select() API </api/generated/pjlib/group/group__PJ__SOCK__SELECT>`,
  :doc:`Active Socket I/O </api/generated/pjlib/group/group__PJ__ACTIVESOCK>`,
  :doc:`IOQueue: I/O Event Dispatching with Proactor Pattern </api/generated/pjlib/group/group__PJ__IOQUEUE>`
- :doc:`Secure Socket I/O </api/generated/pjlib/group/group__PJ__SSL__SOCK>`; see also
  :doc:`/guides/security/ssl-tls`
- :doc:`Socket Quality of Service (QoS) API </api/generated/pjlib/group/group__socket__qos>`;
  see also :doc:`/guides/network/qos`

Files
-----

- :doc:`File Access </api/generated/pjlib/group/group__PJ__FILE__ACCESS>`
- :doc:`File I/O </api/generated/pjlib/group/group__PJ__FILE__IO>`

.. _pjlib_pool:

Memory management
-----------------

- :doc:`Fast Memory Pool </api/generated/pjlib/group/group__PJ__POOL__GROUP>` (introduction)
- :doc:`Memory Pool Object </api/generated/pjlib/group/group__PJ__POOL>`
- :doc:`Stack/Buffer Based Memory Pool Allocator </api/generated/pjlib/group/group__PJ__POOL__BUFFER>`
- :doc:`Caching Pool Factory </api/generated/pjlib/group/group__PJ__CACHING__POOL>`
- :doc:`Pool Factory and Policy </api/generated/pjlib/group/group__PJ__POOL__FACTORY>`

.. _pjlib_string:

Strings and Unicode
-------------------

Strings in PJLIB are not NUL-terminated, and are represented with :cpp:any:`pj_str_t`.

- :doc:`String Operations </api/generated/pjlib/group/group__PJ__PSTR>`
- :doc:`Unicode Support </api/generated/pjlib/group/group__PJ__UNICODE>`

Threads and concurrency
-----------------------

- :doc:`Threads </api/generated/pjlib/group/group__PJ__THREAD>`
- :doc:`Thread Local Storage </api/generated/pjlib/group/group__PJ__TLS>`
- :doc:`Atomic Variables </api/generated/pjlib/group/group__PJ__ATOMIC>`
- :doc:`Critical Sections </api/generated/pjlib/group/group__PJ__CRIT__SEC>`
- :doc:`Mutexes </api/generated/pjlib/group/group__PJ__MUTEX>`
- :doc:`Reader/Writer Mutex </api/generated/pjlib/group/group__PJ__RW__MUTEX>`
- :doc:`Semaphores </api/generated/pjlib/group/group__PJ__SEM>`
- :doc:`Lock Objects </api/generated/pjlib/group/group__PJ__LOCK>`
- :doc:`Group Lock </api/generated/pjlib/group/group__PJ__GRP__LOCK>`; see also
  :doc:`/guides/internals/group-lock`
- :doc:`Event Object </api/generated/pjlib/group/group__PJ__EVENT>`
- :doc:`Barrier Sections </api/generated/pjlib/group/group__PJ__BARRIER__SEC>`

Operating system
----------------

- :doc:`Operating System Dependent Functionality </api/generated/pjlib/group/group__PJ__OS>`
- :doc:`System Information </api/generated/pjlib/group/group__PJ__SYS__INFO>`
- :doc:`Java Native Interface Specific </api/generated/pjlib/group/group__PJ__JNI>` (Android)
- :doc:`Symbian OS Specific </api/generated/pjlib/group/group__PJ__SYMBIAN__OS>` (a platform
  no longer supported)

Time and timers
---------------

- :doc:`Time Data Type and Manipulation </api/generated/pjlib/group/group__PJ__TIME>`
- :doc:`High Resolution Timestamp </api/generated/pjlib/group/group__PJ__TIMESTAMP>`
- :doc:`Timer Heap Management </api/generated/pjlib/group/group__PJ__TIMER>`

Random numbers and unique identifiers
-------------------------------------

- :doc:`Random Number Generator </api/generated/pjlib/group/group__PJ__RAND>`
- :doc:`Globally Unique Identifier </api/generated/pjlib/group/group__PJ__GUID>`

Applications and testing
------------------------

- :doc:`Application Execution </api/generated/pjlib/group/group__PJ__APP__OS>`: a portable
  ``main()``
- :doc:`Unit Testing Framework </api/generated/pjlib/group/group__PJ__UNITTEST>`
