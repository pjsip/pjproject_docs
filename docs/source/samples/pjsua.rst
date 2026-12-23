pjsua, the PJSUA-LIB Reference Application
===========================================

pjsua is PJSIP's reference application: a SIP user agent built on
:doc:`PJSUA-LIB </pjsua-lib/intro>`, with a command line interface, which exposes
nearly every feature of the library. Its source is in :sourcedir:`pjsip-apps/src/pjsua`.
The GNU build writes it to ``pjsip-apps/bin`` as ``pjsua-<target>`` (for example
``pjsua-x86_64-pc-linux-gnu``); ``pjsua --help`` lists its options.

With ``--use-cli``, pjsua takes commands from the console and over telnet, as the CLI
manual describes.

.. toctree::
   :maxdepth: 1

   CLI manual <pjsua-cli-manual>
