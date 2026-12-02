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
