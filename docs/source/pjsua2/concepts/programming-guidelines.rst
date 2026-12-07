PJSUA2 Programming Guidelines: Threading, Garbage Collection and Error Handling
===============================================================================

.. contents:: Table of Contents
    :depth: 2

Class Usage Patterns
--------------------
With the methods of the main classes above, you will be able to invoke various 
operations to the object quite easily. But how can we get events/notifications 
from these classes? Each of the main classes above (except Media) will get their 
events in the callback methods. So to handle these events, just derive a class 
from the corresponding class (Endpoint, Call, Account, or Buddy) and implement/override 
the relevant method (depending on which event you want to handle), such as
:cpp:any:`pj::Account::onIncomingCall()`, :cpp:any:`pj::Call::onCallState()` or
:cpp:any:`pj::Buddy::onBuddyState()`. Each callback gets a parameter object, such as
:cpp:any:`pj::OnCallStateParam`. More will be explained in later sections.

Error Handling
--------------
We use exceptions as means to report error, as this would make the program flows 
more naturally. Operations which yield error will raise :cpp:class:`pj::Error` 
exception. If you prefer to display the error in more structured manner, the 
:cpp:class:`pj::Error` class has 
several members to explain the error: the status code (``status``), the operation that
raised the error (``title``), the error message (``reason``), and the source file and
line where it was raised (``srcFile``, ``srcLine``). :cpp:any:`pj::Error::info()` gives
all of them as one string. In the language bindings, :cpp:class:`pj::Error` becomes an
exception of the language.

Asynchronous Operations
-----------------------
If you have developed applications with PJSIP, you'll know about this already. 
In PJSIP, all operations that involve sending and receiving SIP messages are 
asynchronous, meaning that the function that invokes the operation will complete 
immediately, and you will be given the completion status in a callback.

Take a look for example the :cpp:func:`pj::Call::makeCall()` method of the :cpp:class:`pj::Call` 
class. This function  is used to initiate outgoing call to a destination. When 
this function returns  successfully, it does not mean that the call has been 
established, but rather  it means that the call has been initiated successfully. 
You will be given the report of the call progress and/or completion in the 
:cpp:func:`pj::Call::onCallState()` callback method of :cpp:class:`pj::Call` class.

Threading
---------
For platforms that require polling, the PJSUA2 module provides its own worker 
thread to poll PJSIP, so it is not necessary to instantiate own your polling 
thread. Application should be prepared to have the 
callbacks called by different thread than the main thread. The PJSUA2 module 
itself is thread safe.

Often though, especially if you use PJSUA2 with high level languages such as 
Python, it is required to disable PJSUA2 internal worker threads by setting 
:cpp:struct:`EpConfig.uaConfig.threadCnt <pj::EpConfig>` to 0, because Python 
doesn't  like to be called by external thread (such as PJSIP's worker thread).
The application then polls the library with :cpp:any:`pj::Endpoint::libHandleEvents()`
from its main thread, and :cpp:any:`pj::UaConfig::mainThreadOnly` also moves the
callbacks from other threads, such as the media threads, to it.

A thread that the application creates itself must be registered with
:cpp:any:`pj::Endpoint::libRegisterThread()` before it calls PJSUA2.


Object Lifetime
---------------
The application creates the PJSUA2 objects and deletes them itself. A
:cpp:any:`pj::Call` is no longer valid once :cpp:any:`pj::Call::onCallState()` reports it
disconnected, so in C++ and Python the usual place to delete it is in that callback (see
:ref:`pjsua2_call_disconnection`); in Java, Kotlin and C#, remove it from the
application's list there and delete it later, outside the callback. Deleting an account
hangs up its calls, but does not delete their objects.

At shutdown, call :cpp:any:`pj::Endpoint::libDestroy()` before deleting the accounts if
calls may still be running: a call that was just hung up is freed only when its BYE
transaction completes, and libDestroy() ends it. Delete call objects while the library
is running, before libDestroy(). The programs in :doc:`/pjsua2/getting-started/index`
follow this order. In Java, Kotlin, C# and Python, do not leave the deletion to the
garbage collector, as explained below.


.. _gc_problems:

Problems with Garbage Collection
--------------------------------
Garbage collection (GC) exists in run-time such as Java and Python, and there 
are some problems with it when it comes to PJSUA2 usage:

- it delays the destruction of objects (including PJSUA2 objects), causing 
  the code in object's destructor to be executed out of order
- the GC operation may run on different thread not previously registered 
  to PJLIB, causing assertion

Due to problems above, application '''MUST immediately destroy PJSUA2 objects 
using object's delete() method (in Java)''', instead of relying on the GC 
to clean up the object.

For example, to delete an Account, it's **NOT** enough to just let it go 
out of scope. Application MUST delete it manually like this (in Java):

.. code-block:: c++

    acc.delete();


Objects Persistence
-------------------
PJSUA2 includes :cpp:class:`pj::PersistentObject` class to provide functionality 
to read/write data from/to a document (string or file). The data can be simple 
data types such as boolean, number, string, and string arrays, or a user defined 
object. Currently the implementation supports reading and writing from/to JSON 
document (:rfc:`4627`), 
but the framework allows application to extend the API to support other document formats.

As such, classes which inherit from PersistentObject, such as 
:cpp:class:`pj::EpConfig` (endpoint configuration), 
:cpp:class:`pj::AccountConfig` (account configuration), and 
:cpp:class:`pj::BuddyConfig` (buddy configuration) can be loaded/saved from/to 
a file. Heres an example to save a config to a file:

.. code-block:: c++

    EpConfig epCfg;
    JsonDocument jDoc;
    epCfg.uaConfig.maxCalls = 61;
    epCfg.uaConfig.userAgent = "Just JSON Test";
    jDoc.writeObject(epCfg);
    jDoc.saveFile("jsontest.json");

To load from the file:

.. code-block:: c++

    EpConfig epCfg;
    JsonDocument jDoc;
    jDoc.loadFile("jsontest.json");
    jDoc.readObject(epCfg);
