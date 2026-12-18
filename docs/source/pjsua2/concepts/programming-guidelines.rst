PJSUA2 Programming Guidelines: Threading, Garbage Collection and Error Handling
===============================================================================

The rules that every PJSUA2 application follows, in C++ and in the Python, Java, Kotlin
and C# bindings: how it receives events, handles errors, works with the library's
threads, and creates and deletes the PJSUA2 objects. The classes are introduced in
:doc:`classes-overview`.

.. contents:: Table of Contents
    :depth: 2


Callbacks
---------

The endpoint, accounts, calls and buddies report their events through virtual methods,
named ``on...()``. To receive an event, the application subclasses the class and
overrides the method, as ``MyAccount`` and ``MyCall`` do in
:doc:`/get-started/cpp`: for example
:cpp:any:`pj::Account::onIncomingCall()`, :cpp:any:`pj::Call::onCallState()` or
:cpp:any:`pj::Buddy::onBuddyState()`. Each callback gets a parameter object, such as
:cpp:any:`pj::OnCallStateParam`, with the details of the event.

A callback runs in one of the library's threads (see `Threading`_), and the library
waits for it, so:

- **Return quickly.** Hand long work, and anything that waits for the user, to another
  thread.
- **Do not let exceptions escape.** In C++, catch the :cpp:any:`pj::Error` that a method
  called in the callback may throw.
- **Protect shared data.** The application's data that callbacks and other threads use
  needs the application's own locking.


Error handling
--------------

The methods report failures with exceptions: a method that fails throws
:cpp:any:`pj::Error`, whose members describe the error:

- ``status``: the PJSIP status code (``pj_status_t``);
- ``title``: the operation that failed;
- ``reason``: the error message;
- ``srcFile`` and ``srcLine``: where in PJSUA2 it was raised;
- :cpp:any:`pj::Error::info()`: all of them as one string.

For example, a program that creates a transport on a port that is in use prints this
with ``err.info()``:

.. code-block:: text

   pjsua_transport_create(type, &tcfg, &tid) error: Address already in use (status=120098) [../src/pjsua2/endpoint.cpp:2757]

In the bindings, :cpp:any:`pj::Error` becomes an exception of the language: ``pj.Error``
in Python, with the same members; ``java.lang.Exception`` in Java and Kotlin, whose
message is the output of ``info()``; and ``ApplicationException`` in C#, whose message is
``C++ pj::Error:`` followed by that output.


Asynchronous operations
-----------------------

Every operation that sends a SIP request is asynchronous: the method returns once the
request is sent, and a callback reports the result later. For example,
:cpp:any:`pj::Call::makeCall()` returning means that the call has started, not that it
is answered; :cpp:any:`pj::Call::onCallState()` reports its progress. Likewise,
:cpp:any:`pj::Account::onRegState()` reports the result of a registration, and
:cpp:any:`pj::Account::onSendRequest()` the response to
:cpp:any:`pj::Account::sendRequest()`.


Threading
---------

The PJSUA2 API is thread-safe: any thread may call it. By default the library has a
worker thread (``uaConfig.threadCnt`` in :cpp:any:`pj::EpConfig`, 1 by default), which
receives the network events and runs the timers, and most callbacks run in it. Some run
in other threads, such as the media threads for
:cpp:any:`pj::Endpoint::onMediaEvent()`. A callback may also run in the application's
thread, during the PJSUA2 method that it called. The application must be ready for its
callbacks to run in any of these threads.

Some languages, such as Python, do not work well with callbacks from threads that they
did not create. For them:

- ``uaConfig.threadCnt = 0`` creates no worker thread. The application polls the library
  with :cpp:any:`pj::Endpoint::libHandleEvents()` from its main thread, and the callbacks
  run in it.
- ``uaConfig.mainThreadOnly = true`` also moves to the main thread the callbacks that
  come from other threads, such as the media threads. The main thread is the one that
  called :cpp:any:`pj::Endpoint::libCreate()`, and it must call
  :cpp:any:`pj::Endpoint::libHandleEvents()` for the callbacks to run.

:doc:`/get-started/python` does both.

A thread that the application creates itself, or that a language runtime creates, must
be registered with :cpp:any:`pj::Endpoint::libRegisterThread()` before it calls PJSUA2.
:cpp:any:`pj::Endpoint::libIsThreadRegistered()` says whether the current thread is.
Each registration keeps a little memory until :cpp:any:`pj::Endpoint::libDestroy()`, so
register a thread once, not before each call.


Object lifetime
---------------

The application creates the PJSUA2 objects and deletes them itself, in an order that
the library needs:

- **Calls:** a :cpp:any:`pj::Call` is no longer valid once
  :cpp:any:`pj::Call::onCallState()` reports it disconnected. In C++ and Python the usual
  place to delete it is that callback (see :ref:`pjsua2_call_disconnection`); in Java,
  Kotlin and C#, remove it from the application's list there and delete it later,
  outside the callback.
- **Buddies:** delete an account's :cpp:any:`pj::Buddy` objects before the account.
- **Accounts:** deleting an account does not hang up its calls, which go on without it,
  with a warning in the log. Hang them up and wait until they are disconnected before
  deleting the account, or, at shutdown, destroy the library first. See
  :doc:`/pjsua2/using/account`.
- **Shutdown:** delete the call objects while the library is running, then call
  :cpp:any:`pj::Endpoint::libDestroy()`, which hangs up what is left of the calls and
  unregisters the accounts, then delete the accounts and the endpoint. A call that was
  just hung up is reported disconnected at once, but PJSUA-LIB keeps it until its BYE
  transaction completes; destroying the library before deleting the accounts makes this
  safe. See :doc:`/pjsua2/using/endpoint`.

The first programs on :ref:`each language's page <by_language>` follow this order.


.. _gc_problems:

Garbage collection
------------------

In Java, Kotlin and C#, a garbage collector deletes objects, and it causes two problems
with PJSUA2 objects:

- It deletes them late, in no particular order, so that their destructors run after the
  library is destroyed, or in a different order from the one above.
- It deletes them in its own thread, which is not registered with the library, and the
  library then asserts.

So delete every PJSUA2 object explicitly, rather than leave it to the garbage collector:
with ``delete()`` in Java and Kotlin, and ``Dispose()`` in C#. For example, letting an
account, ``acc``, go out of scope is not enough; delete it:

.. code-block:: java

   acc.delete();

The opposite problem also exists: the garbage collector may delete an object that the
library still uses, such as a call that the application answered and then forgot. Keep
a reference to every PJSUA2 object until it is deleted, as the first programs in
:doc:`Python </get-started/python>`, :doc:`Java and Kotlin </get-started/java-kotlin>`
and :doc:`C# </get-started/csharp>` keep their calls in a list.

Python deletes an object when its last reference goes away, so ``del`` deletes it at
once if nothing else refers to it.


Saving and loading the settings
-------------------------------

The settings classes, such as :cpp:any:`pj::EpConfig`, :cpp:any:`pj::AccountConfig` and
:cpp:any:`pj::BuddyConfig`, can be written to and read from a document, through the
:cpp:any:`pj::PersistentObject` class that they inherit. PJSUA2 has one document format,
JSON (:rfc:`4627`), in :cpp:any:`pj::JsonDocument`; an application can add others by
subclassing :cpp:any:`pj::PersistentDocument`.

To save the endpoint's settings to a file:

.. code-block:: c++

   EpConfig ep_cfg;
   JsonDocument jdoc;

   ep_cfg.uaConfig.maxCalls = 2;
   ep_cfg.uaConfig.userAgent = "My PJSUA2 application";
   jdoc.writeObject(ep_cfg);
   jdoc.saveFile("ep.json");

To load them:

.. code-block:: c++

   EpConfig ep_cfg;
   JsonDocument jdoc;

   jdoc.loadFile("ep.json");
   jdoc.readObject(ep_cfg);

Both throw :cpp:any:`pj::Error` on failure, such as a missing file. The file has every
setting, under the class's name, ``EpConfig`` here. :cpp:any:`pj::AccountConfig` and
:cpp:any:`pj::BuddyConfig` are saved and loaded in the same way, and one document may
hold several objects, read back in the order they were written.

Next, :doc:`/pjsua2/using/endpoint` explains the endpoint, where every application
starts.
