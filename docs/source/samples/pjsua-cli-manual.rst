PJSUA Command Line Interface (CLI) Manual
==========================================

.. contents:: Table of Contents
    :depth: 3


Introduction
-------------

CLI is a feature of pjsua that enables user to execute commands from telnet/console interface.
It is available since PJSIP 2.2 (:issue:`1643`).

Features:

* Command completion, the system will detect if a fraction of a word makes up a unique command.
* Arguments/command-params completion (telnet only).
* Command history (the use of up and down arrow; telnet only).

The console interface reads whole lines: it shows the choices of a command when the line
ends with "?", after Enter, and has no Tab completion or history.

CLI mode is enabled/disabled by running pjsua with these options:

.. list-table:: 
   :header-rows: 0

   * - **--use-cli**
     - Enables CLI mode
   * - **--cli-telnet-port=PORT**
     - Enable the telnet interface on this port; 0 picks any free port, which pjsua prints
       as "Telnet to ADDRESS:PORT" (telnet is off without this option; it needs TCP support)
   * - **--no-cli-console**
     - Disable console interface

``--cli-telnet-port`` and ``--no-cli-console`` take effect only with ``--use-cli``. An
argument with spaces can be quoted with ``'…'``, ``"…"`` or ``{…}``.

.. note:: 

   for mobile pjsua (Android, iOS, BB10, Symbian) CLI (telnet) will be enabled by default,
   on port 2323 (any free port on Symbian), without the console interface.

The telnet interface listens on all the host's addresses and asks for no password: anyone
who can reach its port can control pjsua. Use it on a trusted network only, or restrict
access to the port to trusted hosts.

Commands
---------

Commands are specified using tree structure (commands/sub-commands).

  e.g : to make new call use ("**call new sip:localhost**")

Command shortcuts are executed on the root command without the need to specify the full command path.

  e.g : to hangup call use ("**g**") and not ("**call g**")

Some commands might need parameters/arguments to be entered. There are 3 types of arguments:

* Choice. User needs to pick the option from the option list (by typing “tab” or “?” key in
  telnet, or ending the line with “?” in the console).
  
  e.g : select next account ("**acc next**") + tab
   
  .. code-block:: shell

     [0]   <sip:192.168.1.6:5060>
     [1]   *<sip:192.168.1.6:5060;transport=TCP>
     [2]   <sip:192.168.1.6:5061;transport=TLS>
   
  Expected input : 0/1/2. ("**acc next 1**")

* Input. User needs to specify the input required by the commands.

  e.g : answer call ("**call answer**") + tab
  
  .. code-block:: shell

     <code> Answer code
   
  Expected input : answer code ("**call answer 200**")

* Mixed. User is presented by Choice type and input type.

  e.g : make new call ("call new") + tab
  
  .. code-block:: shell

     [-1]   All buddies
     [0]    Current dialog
     [URL]  An URL

  Expected input : -1/0/destination ("**call new 0**" or "**call new sip:localhost**")

The following commands can be specified when invoking pjsua in CLI mode.

Root commands
^^^^^^^^^^^^^

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **log**
     - 
     - Change log level
   * - **exit**
     - 
     - Exit session
   * - **call**
     - 
     - Call and related commands
   * - **im**
     - 
     - IM and presence commands
   * - **acc**
     - 
     - Account commands
   * - **audio**
     - 
     - Conference and media commands
   * - **stat**
     - 
     - Status and config commands
   * - **sleep**
     - 
     - Suspend keyboard input
   * - **network**
     - 
     - Detect network type
   * - **shutdown**
     - 
     - Shutdown application
   * - **restart**
     - 
     - Restart application
   * - **video**
     - 
     - Video commands (in builds with video)
   * - **ip_change**
     - 
     - Handle IP change (since 2.7, :issue:`2041`)
   * - **toggle_sdp_offer**
     - **o**
     - Toggle SDP offer use on subsequent calls and UPDATEs (since 2.15, :pr:`3869`)

Call and related commands [**call**]
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **new**
     - 
     - Make a new call/INVITE
   * - **multi**
     -
     -  Make multiple calls
   * - **answer**
     - 
     - Answer call
   * - **hangup**
     - **g**
     - Hangup call
   * - **hangup_all**
     - **hA**
     - Hangup all call
   * - **hold**
     - **H**
     - Hold call
   * - **reinvite**
     - **v**
     - Re-invite (release hold)
   * - **update**
     - **U**
     - Send update request
   * - **next**
     - **]**
     - Select next call
   * - **previous**
     - **[**
     - Select previous call
   * - **transfer**
     - **x**
     - Transfer call
   * - **transfer_replaces**
     - **X**
     - Transfer replace call
   * - **redirect**
     - **R**
     - Redirect call
   * - **d_2833**
     - **#**
     - Send DTMF (RFC 2833)
   * - **d_info**
     - **\***
     - Send DTMF with SIP INFO
   * - **dump_q**
     - **dq**
     - Dump (call) quality
   * - **send_arb**
     - **S**
     - Send arbitrary request
   * - **list**
     -
     - Show current call
   * - **rtt**
     - **rt**
     - Send real-time text via RTP (since 2.16, :pr:`4344`)
   * - **playwav start** / **playwav stop**
     -
     - Start or stop playing a WAV file to a call (since 2.17, :pr:`4723`)
   * - **recwav start** / **recwav stop**
     -
     - Start or stop recording a call to a WAV file (since 2.17, :pr:`4723`)
   * - **media_dir**
     -
     - Set media direction for subsequent call offers/answers (since 2.18, :pr:`5291`)

IM and Presence commands [**im**]
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **add_b**
     - **+b**
     - Add buddy
   * - **del_b**
     - **-b**
     - Delete buddy
   * - **send_im**
     - **i**
     - Send IM
   * - **sub_pre**
     - 
     -  Subscribe presence
   * - **unsub_pre**
     - 
     - Unsubscribe presence
   * - **tog_state**
     - 
     - Toggle online state
   * - **pre_text**
     - **T**
     - Specify custom presence text
   * - **bud_list**
     - **bl**
     - Show buddy list

Account commands [**acc**]
^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **add**
     - **+a**
     - Add new account
   * - **del**
     - **-a**
     - Delete account
   * - **mod**
     - **!a**
     - Modify account
   * - **reg**
     - **rr**
     - Send (Refresh) register request to register
   * - **unreg**
     - **ru**
     - Send Register request to unregister
   * - **next**
     - **<**
     - Select the next account for sending outgoing requests
   * - **prev**
     - **>**
     - Select the previous account for sending outgoing requests
   * - **show**
     - **l**
     - Show account list

Conference and Media commands [**audio**]
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **list**
     - **cl**
     - Show conference list
   * - **conf_con**
     - **cc**
     - Conference connect
   * - **conf_dis**
     - **cd**
     - Conference disconnect
   * - **adjust_vol**
     - **V**
     - Adjust volume
   * - **speakertog** 
     - 
     - Toggle audio output route  
   * - **codec_prio**
     - **Cp**
     - Arrange codec priorities

Status and config commands[**stat**]
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **dump_stat**
     - **ds**
     - Dump status
   * - **dump_detail**
     - **dd**
     -  Dump detail status
   * - **dump_conf**
     - **dc**
     - Dump configuration to screen
   * - **write_setting**
     - **f**
     - Write current configuration file

Video commands [**video**]
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **enable**
     - 
     - Enable video
   * - **disable**
     - 
     - Disable video
   * - **acc**
     - 
     - Video setting for current account
   * - **call**
     - **vcl**
     - Video call commands/settings
   * - **device**
     - **vv**
     - Video device commands
   * - **codec**
     - 
     - Video codec commands
   * - **win**
     - 
     - Video windows settings/commands
   * - **conf**
     - 
     - Video conference commands: **list**, **cc** (connect), **cd** (disconnect)

Video setting for current account [**video acc**]
``````````````````````````````````````````````````

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **show**
     -
     - Show video setting for current account
   * - **autorx**
     - **ar**
     - Automatically show incoming video (On/Off)
   * - **autotx**
     - **at**
     - Automatically offer video (On/Off)
   * - **cap_id**
     - **ci**
     - Set default capture device for current account
   * - **ren_id**
     - **ri**
     - Set default renderer device for current account

Video call commands/settings [**video call**]
`````````````````````````````````````````````

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **rx**
     - 
     - Enable/disable video RX for stream in curr call
   * - **tx**
     - 
     - Enable/disable video TX for stream in curr call
   * - **add**
     - 
     - Add video stream for current call
   * - **enable**
     - 
     - Enable stream #N in current call
   * - **disable**
     - 
     - Disable stream #N in current call
   * - **cap**
     - 
     - Set capture dev ID for stream #N in current call

Video device commands [**video device**]
````````````````````````````````````````

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **list**
     - 
     - Show all video devices
   * - **refresh**
     - 
     - Refresh video device list
   * - **prev**
     - 
     - Enable/disable preview for specified device ID

Video codec commands [**video codec**]
````````````````````````````````````````

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **list**
     -
     - Show video codec list
   * - **prio**
     -
     - Set video codec priority
   * - **fps**
     -
     - Set video codec framerate
   * - **bitrate**
     -
     - Set video codec bitrate
   * - **size**
     -
     - Set codec ID size/resolution

Video windows settings/commands [**video win**]
```````````````````````````````````````````````

.. list-table:: 
   :header-rows: 1

   * - Commands
     - Shortcut
     - Description
   * - **list**
     - 
     - List all active video windows
   * - **arrange**
     - 
     - Auto arrange windows
   * - **show**
     - 
     - Show specific windows
   * - **hide**
     - 
     - Hide specific windows
   * - **move**
     - 
     - Move window position
   * - **resize**
     - 
     - Resize window to specific width/height
