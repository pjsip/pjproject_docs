PJSUA2 Classes Overview
=======================

.. contents:: Table of Contents
    :depth: 2

Here are the main classes of the PJSUA2:

:cpp:class:`pj::Endpoint`
-------------------------
This is the main class of PJSUA2. You need to instantiate one and exactly one of 
this class, and from the instance you can then initialize and start the library.

:cpp:class:`pj::Account`
------------------------
An account specifies the identity of the person (or endpoint) on one side of SIP 
conversation. At least one account instance needs to be created before anything 
else, and from the account instance you can start making/receiving calls as well 
as adding buddies.

:cpp:class:`pj::Media`
----------------------
This is an abstract base class that represents a media element which is capable 
to either produce media or takes media. It is then subclassed into :cpp:class:`pj::AudioMedia`, 
which is then subclassed into concrete classes such as :cpp:class:`pj::AudioMediaPlayer` 
and :cpp:class:`pj::AudioMediaRecorder`.

:cpp:class:`pj::Call`
---------------------
This class represents an ongoing call (or speaking technically, an INVITE session) and 
can be used to manipulate it, such as to answer the call, hangup the call, put the call 
on hold, transfer the call, etc.

:cpp:class:`pj::Buddy`
----------------------
This class represents a remote buddy (a person, or a SIP endpoint). You can 
subscribe to presence status of a buddy to know whether the buddy is 
online/offline/etc., and you can send and receive instant messages to/from the buddy.


PJSUA2 and PJSUA-LIB
--------------------
PJSUA2 is a thin layer over :doc:`PJSUA-LIB </api/pjsua-lib/index>`, PJSIP's C API: an
:cpp:any:`pj::Account` is a PJSUA-LIB account, a :cpp:any:`pj::Call` a PJSUA-LIB call,
and the settings classes convert to and from PJSUA-LIB's structures. What
:doc:`/api/pjsua-lib/features` says about the library, its limits and its media applies
to PJSUA2 too. A C++ application can also call PJSUA-LIB's C API, for example with the
ID of a call from :cpp:any:`pj::Call::getId()`.
