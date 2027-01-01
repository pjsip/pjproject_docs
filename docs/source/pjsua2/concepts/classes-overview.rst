PJSUA2 Classes Overview
=======================

The classes of PJSUA2, PJSIP's C++ API for SIP user agents, and how they fit together.
They are in the ``pj`` namespace, declared in ``<pjsua2.hpp>``, and the Python, Java,
Kotlin and C# bindings have the same classes (see :ref:`each language's page
<by_language>`). :doc:`/api/pjsua2/api-groups` lists every class in the API reference.

.. contents:: Table of Contents
    :depth: 2


The main classes
----------------

An application has one endpoint, one or more accounts, and the calls and buddies of
each account:

.. code-block:: text

   Endpoint                     the library: transports, media, codecs
    ├── Account                 a SIP identity: registration, presence
    │    ├── Call               a call of this account
    │    └── Buddy              a contact whose presence the account follows
    └── AudDevManager,          the sound and video devices
        VidDevManager

:cpp:any:`pj::Endpoint`
   The library. An application creates exactly one, and through it starts and stops the
   library, creates the SIP transports, and reaches the media devices, codecs and
   conference bridge. See :doc:`/pjsua2/using/endpoint`.

:cpp:any:`pj::Account`
   A SIP identity: the URI in the From header of the requests, the registration with a
   SIP server, the credentials and proxies, and the presence status. Every call and buddy
   belongs to an account. See :doc:`/pjsua2/using/account`.

:cpp:any:`pj::Call`
   A call, outgoing or incoming: it is made, answered, held, transferred and hung up,
   and its media are connected through it. See :doc:`/pjsua2/using/calls`.

:cpp:any:`pj::Buddy`
   A contact of an account, whose presence the account subscribes to and with whom it
   exchanges instant messages. See :doc:`/pjsua2/using/presence`.

:cpp:any:`pj::Media` and its subclasses
   A source or sink of media, connected to others through the conference bridge with
   ``startTransmit()``. :cpp:any:`pj::AudioMedia` is an audio port of the bridge:

   - the audio of a call, from :cpp:any:`pj::Call::getAudioMedia()`, and the sound device,
     from :cpp:any:`pj::AudDevManager::getCaptureDevMedia()` and
     :cpp:any:`pj::AudDevManager::getPlaybackDevMedia()`;
   - :cpp:any:`pj::AudioMediaPlayer` and :cpp:any:`pj::AudioMediaRecorder`, which play and
     record WAV files;
   - :cpp:any:`pj::ToneGenerator`, which plays DTMF and other tones;
   - :cpp:any:`pj::AudioMediaPort`, through which the application sends and receives audio
     frames itself (since 2.14, :pr:`3569`);
   - :cpp:any:`pj::AudioMediaAiPort`, which connects to a speech AI service (since 2.17,
     :pr:`4870`);
   - :cpp:any:`pj::ExtraAudioDevice`, a second sound device.

   :cpp:any:`pj::VideoMedia` is a port of the video conference bridge, with
   :cpp:any:`pj::VideoWindow`, :cpp:any:`pj::VideoPreview`, and the AVI file
   :cpp:any:`pj::VideoPlayer` and :cpp:any:`pj::VideoRecorder` (since 2.16, :pr:`4459` and
   :pr:`4443`). See :doc:`/pjsua2/using/media`.

:cpp:any:`pj::AudDevManager` and :cpp:any:`pj::VidDevManager`
   The sound and video devices: which ones exist, which ones are used, and their
   settings. The endpoint has one of each. See :doc:`/pjsua2/using/audio-devices`.

The endpoint, account, call and buddy report their events through virtual methods,
named ``on...()``, which the application overrides in its own subclasses; see
:doc:`programming-guidelines`.


The data classes
----------------

The other classes hold data, in public fields, and their constructors set the defaults.
Their names say what they are for:

- ``...Config``: the settings of an object, given when it is created and saved as JSON
  (see :doc:`programming-guidelines`): :cpp:any:`pj::EpConfig`,
  :cpp:any:`pj::AccountConfig`, :cpp:any:`pj::BuddyConfig` and
  :cpp:any:`pj::TransportConfig`.
- ``...Info``: the state of an object, returned by its ``getInfo()`` method:
  :cpp:any:`pj::AccountInfo`, :cpp:any:`pj::CallInfo`, :cpp:any:`pj::BuddyInfo`,
  :cpp:any:`pj::TransportInfo`, :cpp:any:`pj::AudioDevInfo` and others.
- ``On...Param``: the parameter of a callback, such as
  :cpp:any:`pj::OnCallStateParam` for :cpp:any:`pj::Call::onCallState()`. A callback
  that may answer, such as :cpp:any:`pj::Account::onIncomingSubscribe()`, sets fields
  of its parameter.
- ``...Param``: the parameters of a method, such as :cpp:any:`pj::CallOpParam` for
  :cpp:any:`pj::Call::makeCall()`, :cpp:any:`pj::Call::answer()` and
  :cpp:any:`pj::Call::hangup()`.

:cpp:any:`pj::Error` is the exception that the methods throw when they fail (see
:doc:`programming-guidelines`).


PJSUA2 and PJSUA-LIB
--------------------

PJSUA2 is a thin layer over :doc:`PJSUA-LIB </api/pjsua-lib/index>`, PJSIP's C API: an
:cpp:any:`pj::Account` is a PJSUA-LIB account, a :cpp:any:`pj::Call` a PJSUA-LIB call,
and the settings classes convert to and from PJSUA-LIB's structures. What
:doc:`/pjsua-lib/concepts/overview` says about the library, its limits and its media applies
to PJSUA2 too. A C++ application can also call PJSUA-LIB's C API, for example with the
ID of a call from :cpp:any:`pj::Call::getId()`; the static ``lookup()`` methods, such as
:cpp:any:`pj::Account::lookup()` and :cpp:any:`pj::Call::lookup()`, find the object of
an ID.

Next, :doc:`programming-guidelines` explains the rules for using these classes:
callbacks, errors, threads and the lifetime of the objects.
