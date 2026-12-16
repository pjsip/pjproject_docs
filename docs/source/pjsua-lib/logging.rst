Logging in PJSUA-LIB
====================

PJSIP writes a log of what it does, which is the first thing to look at when something
goes wrong, and which a bug report needs. This page explains how a PJSUA-LIB application
sets the log's detail, sends it to a file or to its own code, and adds its own lines, in
C. It is part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, and applies to the
current PJSIP release. Its snippets go into an application built as in
:doc:`getting-started`; each says where in :ref:`the life cycle <pjsua_lib_life_cycle>`
it belongs.

.. contents:: Table of Contents
    :depth: 2


Log levels
----------

Each log line has a level, from 0 to 6; the lower, the more important:

- 0: fatal error; 1: error; 2: warning; 3: information;
- 4: debugging, including every SIP message sent and received, and the SDP;
- 5: trace; 6: more detailed trace.

A level is the most detail that goes to a destination: 4 means every line of level 4 and
below. Lines above :c:macro:`PJ_LOG_MAX_LEVEL`, 5 by default, are left out when PJSIP is
built; level 6 needs PJSIP built with a higher value.

Use level 4 or higher for the log that an application keeps, since the lower levels leave
out the SIP messages that most problems need. See
:doc:`/troubleshooting/logging-and-diagnostics` for what to collect for a bug report.


The settings
------------

The log settings are in a :cpp:any:`pjsua_logging_config`, filled by
:cpp:any:`pjsua_logging_config_default()` after :cpp:any:`pjsua_create()` and given to
:cpp:any:`pjsua_init()`:

- ``level``: the level of the log, 5 by default; this is also what goes to the file.
- ``console_level``: the level of the lines that go to the console, 4 by default, or to
  the application's callback instead, if it has one.
- ``msg_logging``: whether to log the SIP messages, true by default.
- ``log_filename``: a file that gets the log too; empty, the default, means none. The
  file is overwritten, unless ``log_file_flags`` has ``PJ_O_APPEND``.
- ``decor``: what each line has besides the message, a bitmask of
  ``pj_log_decoration`` values; by default the time with microseconds, the sender,
  indentation and a newline, and color on Windows.

:cpp:any:`pjsua_reconfigure_logging()` applies new settings at any time after
:cpp:any:`pjsua_create()`, for example to raise the level while the user reproduces a
problem. Here ``log_cfg`` is the :cpp:any:`pjsua_logging_config` that the application
gave to :cpp:any:`pjsua_init()`:

.. code-block:: c

   pj_status_t status;

   log_cfg.console_level = 5;
   status = pjsua_reconfigure_logging(&log_cfg);

The new settings replace all the old ones, and a ``log_filename`` set again opens the
file again, overwriting it unless ``log_file_flags`` has ``PJ_O_APPEND``.

The programs in this guide set ``console_level`` to 2, for short output. The lines that
they print before their own output come from :cpp:any:`pjsua_create()`, before
:cpp:any:`pjsua_init()` applies the settings.


Sending the log to the application
----------------------------------

Set ``cb`` in :cpp:any:`pjsua_logging_config` to a function that receives the lines that
would go to the console, so that the application can show them, keep them or send them
to its own logging. It gets the line's level and the decorated line, which is not
NUL-terminated, with its length. Lines up to ``console_level`` reach it, so set
``console_level`` to the detail the application wants.

This callback prints the lines, and the settings send every line up to level 5 to a file
and the lines up to level 3, without decoration, to the callback. Here ``log_cfg`` is the
:cpp:any:`pjsua_logging_config` that the application gives to :cpp:any:`pjsua_init()`:

.. code-block:: c

   static void log_cb(int level, const char *data, int len)
   {
       /* The line ends with a newline (PJ_LOG_HAS_NEWLINE) */
       printf("Level %d: %.*s", level, len, data);
   }

   /* Before pjsua_init() */
   pjsua_logging_config_default(&log_cfg);
   log_cfg.level = 5;
   log_cfg.log_filename = pj_str("pjsip.log");
   log_cfg.console_level = 3;
   log_cfg.decor = PJ_LOG_HAS_NEWLINE;
   log_cfg.cb = &log_cb;

The callback is called from any thread that logs, the library's included. Keep it short,
and make it safe to call from several threads at once. Lines that it logs itself are
dropped.

The application writes its own lines to the log with :c:macro:`PJ_LOG`, with a level, a
sender name and a ``printf`` format, where they reach the file, the console and the
callback like the library's lines. Note the double parentheses:

.. code-block:: c

   PJ_LOG(3, ("app", "%u accounts", pjsua_acc_get_count()));

This is the last page of the PJSUA-LIB Guide. The :doc:`/api/pjsua-lib/index` describes
every structure and function.
