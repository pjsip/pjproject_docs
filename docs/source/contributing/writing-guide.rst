Writing Guide for the PJSIP Documentation
=========================================

.. contents:: Table of Contents
   :depth: 2

This guide is for everyone who writes or changes these pages, people and AI agents. How
to set up, build and check the docs is in the repository's ``README.md``
(https://github.com/pjsip/pjproject_docs).


Audience
----------------------------------------------

The docs are read by people and by LLMs (agents fetching pages, search and retrieval
systems). Write every page for both:

- Make each page self-contained. Say which API layer it is about (PJSUA2, PJSUA-LIB or
  the lower layers) and which PJSIP versions it applies to. Do not rely on the reader
  having read another page first; link to it instead.
- Be explicit and exact. Name symbols with their roles so that they link to the API
  reference, give defaults and units, and give the release or ``:pr:`` that introduced
  a feature rather than "recently" or "new".
- Use descriptive page titles and headings. A menu entry may carry a shorter title, set
  in the toctree. The left menu also shows the headings inside pages; do not hide them
  with ``:titlesonly:``.
- Put facts in the text, not only in images. Make code examples complete.
- Use the same term for the same thing throughout.


Titles and URLs
----------------------------------------------

Most readers arrive from a search engine, so titles and URLs matter:

- The page title (the first heading) becomes the HTML title, with "— PJSIP
  Documentation" appended, so it need not contain "PJSIP". It is descriptive and unique:
  it names the platform or feature people search for, "Android features" or "Building
  PJSIP for iOS with CMake", not "Features" or "Build with CMake", which other pages
  share. To shorten a menu entry, give it a title in the toctree; never shorten the page
  title for the menu.
- The file name is the URL. Use lowercase, descriptive words separated by hyphens
  (``dns-srv-failover.rst``). Search engines read an underscore as part of a word.
- URLs are permanent. A moved or renamed page loses some ranking even with a redirect,
  so rename only for a clear gain.


Writing
----------------------------------------------

- Follow the conventions below: heading levels, ``:cpp:any:`` for C and C++ symbols,
  ``:c:macro:`` for macros, ``:pr:`` and ``:issue:`` for pjproject pull requests and
  issues, ``:source:`` and ``:sourcedir:`` for links into the pjproject tree.
- Write plain, compact, direct sentences. The repository's ``README.md`` is the
  reference for how compact.
- Name every PJSUA2 symbol with its namespace, typedefs included:
  ``:cpp:any:`pj::ToneGenerator```, ``:cpp:any:`pj::ToneDescVector```. Without it,
  ``:cpp:any:`` does not resolve.
- Link a topic to the guide page that covers it (the PJSUA-LIB or PJSUA2 Guide, or
  Guides) rather than to its API reference group. Link the API reference only when no
  page covers it; symbols still link to it through ``:cpp:any:``.
- Check every statement about PJSIP's behaviour against the pjproject source at the
  pinned commit. Cite the pull request that introduced a feature with ``:pr:``.
- Give the release a feature first appeared in, with its pull request: "since 2.18
  (:pr:`5278`)". For a feature not released yet, write exactly "in pjproject
  ``master`` after X.Y", X.Y being the last release, followed by the ``:pr:`` role, and
  keep "``master`` after X.Y" on one line: when the next release is out, a search for
  it finds every sentence to change to "since" that release (see the
  ``sync-pjproject`` skill in ``.claude/skills/``).
- Cite the exact pull request every time a release is given, not the release alone, even
  when the page cited the same change earlier: each sentence must stand alone. A
  security fix merged from a private fork has no pull request: cite its commit on
  ``master`` with the ``:commit:`` role, "in pjproject ``master`` after 2.18
  (:commit:`ff5e4209a`)", or link its security advisory.
- The reverse too: every ``:pr:`` citation says the release that has the change, "since
  2.12 (:pr:`2722`)", or "in pjproject ``master`` after 2.18 (:pr:`5605`)". For a bug
  fix, write "fixed in 2.13 (:pr:`3253`)"; in a list of references, put the release
  after the link: "- Initial implementation: :pr:`3184` (2.13)".
- Find the release from the pull request's merge commit: ``gh pr view N -R
  pjsip/pjproject --json mergeCommit``, then ``git tag --contains <commit>`` in the
  pjproject submodule; the first release tag is the release, and no tag means "in
  pjproject ``master`` after" the last release. Do not search commit messages for
  "(#N)": a later commit may mention the same pull request. For an old issue migrated
  from trac, with no commit, take the release from its GitHub milestone.
- ``python tools/docs.py citations`` checks the last three rules in every page: a
  ``:pr:`` whose sentence gives no release, and a "``master`` after X.Y" whose sentence
  cites no ``:pr:``, ``:commit:`` or advisory. ``check`` runs it too, and CI as a check
  of its own, "citations". A citation may be on another line of the same sentence.
- Do not copy lists that pjproject can print, such as every ``configure`` or CMake
  option: say how to list them (``./configure --help``, ``cmake -LH -N <build-dir>``)
  and give one example. A copied list goes out of date.
- trac.pjsip.org is retired; its pages moved to this site. Link a trac page that did not
  move to its Internet Archive copy (``web.archive.org``), and say in the text that it
  is obsolete: what the docs link to there is obsolete.
- Keep the features datasheet complete. When a page covers a feature or an RFC that
  :doc:`/overview/features` and its pages (``overview/features_*.rst``, and the
  ``common/common_*.rst`` files they include) do not list, check it in the source and
  add it there in the same change, with its release and ``:pr:``.
- A page created before it is written is a placeholder: under its title and opening
  sentence, put the comment ``.. PLACEHOLDER: to be written`` (or ``partly written``)
  and a note starting "**To be written.**" with an outline of the page.
  ``python tools/docs.py check`` lists these pages. Remove both when the page is
  written. Placeholders must not reach ``master``.


Example programs
----------------------------------------------

Use snippets. A complete program must keep building as pjproject changes, so there is
one only on the Getting Started pages (the language pages in "Developing with PJSIP",
``get-started/c``, ``cpp``, ``python``, ``java-kotlin`` and ``csharp``, and the PJSIP
Guide's), where it shows the structure of an application: create, initialize, create
transports, start, add accounts, run, destroy. Every other page uses snippets and says
where each goes in that structure: in the settings before :cpp:any:`pjsua_init()`, in
a callback, after :cpp:any:`pjsua_start()`, and so on (for PJSUA-LIB, a step of
:ref:`the life cycle <pjsua_lib_life_cycle>`). What a program's output would show, such
as the order of states or the steps of an operation, goes in the text.

Snippets:

- Every snippet compiles: put it in a function in a scratch file with the headers it
  needs, and build it without warnings (``tools/examples.mk``, as for a program).
- Every variable a snippet uses is declared in it, or the text before it says what the
  variable is and where it comes from ("``call_slot``, the call's slot from
  ``pjsua_call_get_conf_port()``"). A variable the scratch file has to supply is one the
  reader has to guess.
- A short excerpt of output, such as lines of the call report, may show a format. It
  comes from a real run.

A complete program on a Getting Started page is built and run before the page is
changed, and the page shows exactly the code that ran:

- Build pjproject in the submodule, ``docs/source/pjproject``, which
  ``python tools/docs.py setup`` keeps at the pin (``README.md``, "Testing the example
  programs"), configured with the features the program needs (OpenSSL for TLS and
  SRTP), and ``CFLAGS=-fPIC`` for the bindings. The build's files are git-ignored, and
  Doxygen and Sphinx skip them. Put a CMake build directory outside the submodule.
  Extract the page's blocks with ``python tools/docs.py extract``, and build C and C++
  ones with ``tools/examples.mk`` (see the comment at its top). For the bindings, build
  them as the Get Started pages say.
- Run each program at least three times, and show output that every run gives (apart
  from times, ports and addresses).

Programs and output excerpts:

- Programs talk to themselves or to a local address (127.0.0.1, or a second account in
  the same program), never to a public server such as a public STUN server, which would
  reveal the machine's public IP address.
- Output shown on a page may contain a private LAN address (192.168.x.x), but no home
  directory paths, user names, host names or public IP addresses.


Heading convention
----------------------------------------------

::

        ====================
        H0 (for site title)
        ====================
        
        H1 (prefer this for document title)
        ===================================


        We also use this for document title:

        Also H1 and document title
        *********************************

        (Historically, *** is higher level than === in this site, but then the layer
        with *** was deleted, so === becomes H1)


        H2
        ------------------------

        H3
        ~~~~~~~~~~~~~~~~~~~~~~~~~

        Also H3
        ^^^^^^^^^^^^^^^^^^^^^^^^^

        (I prefer ~~~ for H3 since it's less conspicuous)

        H4
        ``````````````
        


Typography conventions
----------------------------------------------

- For PJSIP symbols, use breathe-apidoc constructs, e.g.:

   - **Special for macros**, use ``:c:macro:`MACRO``` construct:

     - PJLIB: ``:c:macro:`PJ_HAS_TCP``` --> :c:macro:`PJ_HAS_TCP`
     - PJLIB-UTIL: ``:c:macro:`PJ_DNS_RESOLVER_MAX_TTL``` --> :c:macro:`PJ_DNS_RESOLVER_MAX_TTL`
     - PJNATH: ``:c:macro:`PJ_STUN_MAX_PKT_LEN``` --> :c:macro:`PJ_STUN_MAX_PKT_LEN`
     - PJMEDIA: ``:c:macro:`PJMEDIA_CONF_USE_AGC``` --> :c:macro:`PJMEDIA_CONF_USE_AGC`
     - PJSIP: ``:c:macro:`PJSIP_MAX_URL_SIZE``` --> :c:macro:`PJSIP_MAX_URL_SIZE`

   - For everything else, use ``:cpp:any:`SYMBOL``` construct:

      - C API: ``:cpp:any:`pjsua_handle_ip_change()``` --> :cpp:any:`pjsua_handle_ip_change()`
      - C struct: ``:cpp:any:`pjsua_ip_change_param``` --> :cpp:any:`pjsua_ip_change_param`
      - C field: ``:cpp:any:`pjsua_callback::on_call_state``` --> :cpp:any:`pjsua_callback::on_call_state`
      - PJSUA2 class: ``:cpp:any:`pj::AccountConfig``` --> :cpp:any:`pj::AccountConfig`
      - PJSUA2 method: ``:cpp:any:`pj::Account::create()``` --> :cpp:any:`pj::Account::create()`
      - PJSUA2 typedef: ``:cpp:any:`pj::ToneDescVector``` --> :cpp:any:`pj::ToneDescVector`

- For other identifier: ``identifier``
- ``command``
- ``file name``
- Bold for **UI items** like **OK** button, **File -> Open** menu, and for normal emphasis like **this** is important.
- Italics for quoted info, e.g. according to RFC 123 Section 1.2: *Open source software is good*.


.. note::

   - An enumerator is not a macro, even if it looks like one: use ``:cpp:any:``, e.g.
     ``:cpp:any:`PJSUA_CALL_REINIT_MEDIA``` --> :cpp:any:`PJSUA_CALL_REINIT_MEDIA`.
   - A macro that Doxygen never sees is not in the reference: one defined only in
     ``#if`` branches that are inactive for Doxygen (``PJ_QOS_IMPLEMENTATION``), or
     set only on the compiler's command line. Write it as an inline literal, in double
     backquotes, without a role.
     ``python tools/docs.py check`` reports every reference that does not resolve.
   - nested struct member wouldn't resolve, e.g.: ``:cpp:any:`pjsua_acc_config::ip_change_cfg::hangup_calls```, so you need to break it down into separate parts, e.g. :cpp:any:`hangup_calls <pjsua_ip_change_acc_cfg::hangup_calls>` of :cpp:any:`pjsua_acc_config::ip_change_cfg`
   - For full reference see https://www.sphinx-doc.org/en/master/usage/restructuredtext/domains.html#cpp-domain


Cross referencing
----------------------------------------------

.. tip::

   Rather than explicitly specifying the role in the link (with ``:doc:`` or
   ``:ref:``), you can use ``:any:`` to make Sphinx automatically detect the best
   role to use for the specified target.


Linking to documentation section
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Links to sections in the menu:

- :any:`overview_toc`
- :any:`building_toc`
- :any:`developing_toc`
- :any:`pjsua_lib_guide_toc`
- :any:`pjsua2_toc`
- :any:`pjsip_guide_toc`
- :any:`guides_toc`

  - :any:`spec_guide_audio_toc`
  - :any:`build_int_guide_toc`
  - :any:`dev_prog_guide_toc`
  - :any:`media_guide_toc`
  - :any:`network_nat_guide_toc`
  - :any:`perf_footprint_guide_toc`
  - :any:`security_guide_toc`
  - :any:`sip_guide_toc`
  - :any:`video_guide_toc`

- :any:`troubleshooting_toc`
- API Reference & Samples: :any:`api_ref_samples_toc`
- :any:`contributing_toc`



Linking to a page
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use ``:any:`` or ``:doc:`` to link to a page.

Sample linking to getting started pages:

- :doc:`/get-started/android/index`
- :doc:`/get-started/ios/index`
- :doc:`/get-started/posix/index`
- :doc:`/get-started/windows/index`

Sample linking to root API reference pages and samples:

- :doc:`/api/pjsua2/index`
- :doc:`/api/pjsua-lib/index`
- :doc:`/api/pjsip/index`
- :doc:`/api/pjmedia/index`
- :doc:`/api/pjnath/index`
- :doc:`/api/pjlib-util/index`
- :doc:`/api/pjlib/index`
- :doc:`/samples/index`

Linking to doxygen group/topic
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To link to specific doxygen group/topic:

- Open the relevant API reference page (e.g. :doc:`/api/pjnath/api-groups`)
- View the source to get the link, e.g. 
  
  ::

        `:doc:`uPnP </api/generated/pjnath/group/group__PJNATH__UPNP>`

  which will be rendered as :doc:`uPnP </api/generated/pjnath/group/group__PJNATH__UPNP>`


Available cross-references:
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To list the labels currently defined, run this in ``docs/source``:

.. code-block:: shell

   $ grep -rn '^.. _' --include=*.rst . | grep -v pjproject/


Creating own cross reference
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
This is if you want to create and cross reference a specific location in a page (rather than the whole page).

First create the link target (analogous to ``<A name>``). Don't forget the underscore before the id:

.. _my_secret_target:

::

        .. _my_secret_target:

Then to reference the target, use `my_secret_target`_ or :ref:`With a text <my_secret_target>` (note: there's no underscore).

See https://www.sphinx-doc.org/en/master/usage/restructuredtext/roles.html#ref-role for more info.


Linking to GitHub
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- Issue :issue:`1234`
- PR :pr:`3291` 
- source :source:`pjmedia/include/pjmedia/config.h`
- source directory :sourcedir:`pjmedia/include`

.. note::

   In practice ``:issue:`` or ``:pr:`` can be used interchangeably since GitHub will redirect to correct URL, but it's best to use the correct construct to avoid unnecessary redirect.


RFC link
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use ``:rfc:\`3711\``` which will be rendered as :rfc:`3711`.


External links
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

E.g. `PJSIP website <https://pjsip.org>`__

Note: use double instead of single underscore.



Linking from external website
----------------------------------------------

Find the target link from the front page: https://docs.pjsip.org/en/latest/index.html



Notes, Warnings, and Blocks
----------------------------------------------

.. note:: 

   This is a note


.. tip::

   This is a tip


.. warning::

   This is a warning


.. code-block:: c

   /* Sample C code */
   puts("Hello world");


.. code-block:: shell

   $ echo Hello world


References:

- https://sublime-and-sphinx-guide.readthedocs.io/en/latest/notes_warnings.html
- https://sublime-and-sphinx-guide.readthedocs.io/en/latest/code_blocks.html


Local TOC
----------------------------------------------
It's recommended to have TOC at the start of the document:

::

        .. contents:: Table of Contents
            :depth: 2


Converting from Trac wiki
----------------------------------------------

This is what I found to get the best conversion result, although bear in mind that the best result still requires a lot of manual editing afterwards. It requires Pandoc though (https://pandoc.org/).

#. Download Trac wiki page to a temporary file
#. Convert:

.. code-block:: shell

        $ trac2down tracwikifile.trac | pandoc -f markdown -t rst > output.rst

Note: ``trac2down.py`` is in the root dir of ``pjproject_docs``

Note: there should be other tools to convert from markdown to rst. I happen to have Pandoc installed.



