Logging in PJSUA2
=================

PJSIP writes a log of what it does, which is the first thing to look at when something
goes wrong, and which a bug report needs. This page explains how a PJSUA2 application sets
the log's detail, sends it to a file or to its own code, and adds its own lines, in C++;
the other languages use the same classes (see :ref:`each language's page <by_language>`).
It applies to the current PJSIP release.

.. contents:: Table of Contents
    :depth: 2


Log levels
----------

Each log line has a level, from 0 to 6; the lower, the more important:

- 0: fatal error; 1: error; 2: warning; 3: information;
- 4: debugging, including every SIP message sent and received, and the SDP;
- 5: trace; 6: more detailed trace.

A level is the most detail that goes to a destination: 4 means every line of level 4
and below. Lines above :c:macro:`PJ_LOG_MAX_LEVEL`, 5 by default, are left out when
PJSIP is built; level 6 needs PJSIP built with a higher value.

Use level 4 or higher for the log that an application keeps, since the lower levels
leave out the SIP messages that most problems need. See
:doc:`/troubleshooting/logging-and-diagnostics` for what to collect for a bug report.


The settings
------------

The log settings are in the endpoint's :cpp:any:`pj::LogConfig`
(``EpConfig::logConfig``), and apply from :cpp:any:`pj::Endpoint::libInit()`; PJSUA2 has
no method to change them later:

- ``level``: the level of the log, 5 by default; this is also what goes to the file.
- ``consoleLevel``: the level of the lines that go to the console, 4 by default, or to
  the application's log writer instead, if it has one.
- ``msgLogging``: whether to log the SIP messages, true by default.
- ``filename``: a file that gets the log too; empty, the default, means none. The file
  is overwritten, unless ``fileFlags`` has ``PJ_O_APPEND``.
- ``decor``: what each line has besides the message, a bitmask of
  ``pj_log_decoration`` values; by default the time with microseconds, the sender,
  indentation and a newline, and color on Windows.

The programs in this guide set ``consoleLevel`` to 2, for short output. The lines that
they print before their own output come from :cpp:any:`pj::Endpoint::libCreate()`,
before ``libInit()`` applies the settings.


Sending the log to the application
----------------------------------

A :cpp:any:`pj::LogWriter` receives the lines that would go to the console, so that the
application can show them, keep them or send them to its own logging. Subclass it,
implement :cpp:any:`pj::LogWriter::write()`, which gets a :cpp:any:`pj::LogEntry` with
the ``level``, the decorated line in ``msg``, and the ``threadId`` and ``threadName`` of
the thread, and set an instance, created with ``new``, in ``LogConfig::writer``. The
endpoint deletes it in :cpp:any:`pj::Endpoint::libDestroy()`.

``write()`` is called from any thread that logs, the library's included. Keep it short,
and make it safe to call from several threads at once. Lines that it logs itself are
dropped. Lines up to ``consoleLevel`` reach it, so set ``consoleLevel`` to the detail
the application wants.

:cpp:any:`pj::Endpoint::utilLogWrite()` writes the application's own lines to the log,
with a level, a sender name and the message, where they reach the file, the console and
the writer like the library's lines.


A program
---------

This program writes the full log to a file, and sends the lines up to level 3 to its
log writer:

.. code-block:: c++

   #include <pjsua2.hpp>
   #include <fstream>
   #include <iostream>
   #include <string>

   using namespace pj;

   /* Receives the log lines that would go to the console */
   class MyLogWriter : public LogWriter
   {
   public:
       void write(const LogEntry &entry) override
       {
           /* The line ends with a newline (PJ_LOG_HAS_NEWLINE) */
           std::cout << "Level " << entry.level << ": " << entry.msg;
       }
   };

   int main()
   {
       Endpoint ep;

       try {
           ep.libCreate();

           EpConfig ep_cfg;
           /* Everything up to level 5 in the file, up to level 3 to the writer */
           ep_cfg.logConfig.level = 5;
           ep_cfg.logConfig.filename = "pjsip.log";
           ep_cfg.logConfig.consoleLevel = 3;
           /* Without the time, sender and indentation */
           ep_cfg.logConfig.decor = PJ_LOG_HAS_NEWLINE;
           /* The endpoint deletes the writer in libDestroy() */
           ep_cfg.logConfig.writer = new MyLogWriter;
           ep.libInit(ep_cfg);

           TransportConfig tp_cfg;
           tp_cfg.port = 50060;
           ep.transportCreate(PJSIP_TRANSPORT_UDP, tp_cfg);

           ep.libStart();

           /* The application's own lines go to the same log */
           ep.utilLogWrite(3, "app", "Started");

           ep.libDestroy();
       } catch (Error &err) {
           std::cout << "Error: " << err.info() << std::endl;
           return 1;
       }

       /* The file has the details too */
       std::ifstream log("pjsip.log");
       std::string line;
       int count = 0;
       while (std::getline(log, line))
           ++count;
       std::cout << "pjsip.log: " << count << " lines" << std::endl;
       return 0;
   }

Its output:

.. code-block:: text

   14:09:22.186         os_core_unix.c !pjlib 2.18-dev for POSIX initialized
   14:09:22.187         sip_endpoint.c  .Creating endpoint instance...
   14:09:22.188                  pjlib  .select() I/O Queue created (0x5665368e8218)
   14:09:22.188         sip_endpoint.c  .Module "mod-msg-print" registered
   14:09:22.188        sip_transport.c  .Transport manager created.
   14:09:22.188           pjsua_core.c  .PJSUA state changed: NULL --> CREATED
   Level 3: pjsua version 2.18-dev for Linux-7.0.0.44/x86_64/glibc-2.39 initialized
   Level 3: Started
   Level 3: Dumping timer heap:
   Level 3:   Cur size: 0 entries, max: 3070
   pjsip.log: 106 lines

The lines from ``libCreate()`` come first, on the console, with the default decoration.
From ``libInit()`` on, the writer gets the level 3 lines, without decoration: the
library's version, the application's own line, and the timer heap that ``libDestroy()``
reports. The file has every line up to level 5, 106 here.

This is the last page of the PJSUA2 Guide. The :doc:`/api/pjsua2/index` describes every
class and method.
