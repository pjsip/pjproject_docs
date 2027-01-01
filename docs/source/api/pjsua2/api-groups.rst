PJSUA2 API Groups
=================

This page lists the API of PJSUA2, PJSIP's C++ API, by topic. Its classes are in the
``pj`` namespace, in the headers under :sourcedir:`pjsip/include/pjsua2` (include
``<pjsua2.hpp>``), grouped under :doc:`PJSUA2 API Reference
</api/generated/pjsip/group/group__PJSUA2__Ref>`. The same classes are available in
Java, Kotlin, C# and Python through the SWIG bindings. Each group is large, so this page
also lists its main classes; each link leads to the generated reference. For the
concepts behind the API and how to use it, see the :doc:`PJSUA2 Guide </pjsua2/intro>`,
starting with :doc:`/pjsua2/concepts/classes-overview`.

.. contents:: Table of Contents
    :depth: 2


Endpoint
--------

:doc:`Endpoint </api/generated/pjsip/group/group__PJSUA2__UA>`: the library itself and
its settings.

- :cpp:any:`pj::Endpoint`: the singleton that creates, initializes, starts and destroys
  the library (:cpp:any:`pj::Endpoint::libCreate()`, :cpp:any:`pj::Endpoint::libInit()`,
  :cpp:any:`pj::Endpoint::libStart()`, :cpp:any:`pj::Endpoint::libDestroy()`), creates
  transports, gives access to the audio and video device managers and the codecs, and
  has the library-wide callbacks, such as :cpp:any:`pj::Endpoint::onIpChangeProgress()`.
- Settings: :cpp:any:`pj::EpConfig`, with :cpp:any:`pj::UaConfig`,
  :cpp:any:`pj::LogConfig` and :cpp:any:`pj::MediaConfig`.
- Logging: :cpp:any:`pj::LogWriter`, to receive the log in the application.
- Network: :cpp:any:`pj::IpChangeParam`, and the TLS information
  (:cpp:any:`pj::TlsInfo`, :cpp:any:`pj::SslCertInfo`).


Accounts
--------

:doc:`Account </api/generated/pjsip/group/group__PJSUA2__ACC>`:

- :cpp:any:`pj::Account`: subclass it and override its callbacks, such as
  :cpp:any:`pj::Account::onIncomingCall()`, :cpp:any:`pj::Account::onRegState()` and
  :cpp:any:`pj::Account::onInstantMessage()`.
- Settings: :cpp:any:`pj::AccountConfig`, with :cpp:any:`pj::AccountRegConfig`,
  :cpp:any:`pj::AccountSipConfig`, :cpp:any:`pj::AccountCallConfig`,
  :cpp:any:`pj::AccountPresConfig`, :cpp:any:`pj::AccountMwiConfig`,
  :cpp:any:`pj::AccountNatConfig`, :cpp:any:`pj::AccountMediaConfig`,
  :cpp:any:`pj::AccountVideoConfig`, :cpp:any:`pj::AccountTextConfig` and
  :cpp:any:`pj::AccountIpChangeConfig`.
- :cpp:any:`pj::AccountInfo`, and :cpp:any:`pj::DeferredResponse` for answering a request
  later.


Calls
-----

:doc:`Call </api/generated/pjsip/group/group__PJSUA2__CALL>`:

- :cpp:any:`pj::Call`: subclass it and override its callbacks, such as
  :cpp:any:`pj::Call::onCallState()` and :cpp:any:`pj::Call::onCallMediaState()`; make,
  answer, hold, transfer and hang up calls with :cpp:any:`pj::Call::makeCall()`,
  :cpp:any:`pj::Call::answer()`, :cpp:any:`pj::Call::setHold()`,
  :cpp:any:`pj::Call::xfer()` and :cpp:any:`pj::Call::hangup()`.
- :cpp:any:`pj::CallOpParam`, the parameters of these operations.

:doc:`Call Related Types </api/generated/pjsip/group/group__PJSUA2__Call__Data__Structure>`:
the data of calls.

- :cpp:any:`pj::CallInfo`, with :cpp:any:`pj::CallMediaInfo` for each stream;
  :cpp:any:`pj::CallSetting`, the number of audio, video and text streams and the call
  flags.
- Statistics: :cpp:any:`pj::StreamInfo`, :cpp:any:`pj::StreamStat`,
  :cpp:any:`pj::RtcpStat`, :cpp:any:`pj::JbufState`.
- The parameters of the call callbacks, such as :cpp:any:`pj::OnCallStateParam` and
  :cpp:any:`pj::OnCallTransferRequestParam`.


Media
-----

:doc:`Media </api/generated/pjsip/group/group__PJSUA2__MED>`:

- :cpp:any:`pj::AudioMedia`, a port of the conference bridge, connected with
  :cpp:any:`pj::AudioMedia::startTransmit()`; :cpp:any:`pj::AudioMediaPlayer`,
  :cpp:any:`pj::AudioMediaRecorder`, :cpp:any:`pj::ToneGenerator`,
  :cpp:any:`pj::AudioMediaPort` for custom media, and :cpp:any:`pj::AudioMediaAiPort`.
- Sound devices: :cpp:any:`pj::AudDevManager`, :cpp:any:`pj::ExtraAudioDevice`.
- Video: :cpp:any:`pj::VideoMedia`, :cpp:any:`pj::VideoWindow`,
  :cpp:any:`pj::VideoPreview`, :cpp:any:`pj::VidDevManager`,
  :cpp:any:`pj::VideoPlayer` and :cpp:any:`pj::VideoRecorder`.
- Codecs: :cpp:any:`pj::CodecInfo`, :cpp:any:`pj::CodecParam`,
  :cpp:any:`pj::VidCodecParam`, :cpp:any:`pj::CodecOpusConfig`.


Presence
--------

:doc:`Presence </api/generated/pjsip/group/group__PJSUA2__PRES>`:

- :cpp:any:`pj::Buddy`: subclass it and override
  :cpp:any:`pj::Buddy::onBuddyState()`; :cpp:any:`pj::BuddyConfig`,
  :cpp:any:`pj::BuddyInfo` and :cpp:any:`pj::PresenceStatus`.


Persistence
-----------

:doc:`Persistent API </api/generated/pjsip/group/group__PJSUA2__PERSISTENT>`: saving
and loading the settings classes, which are :cpp:any:`pj::PersistentObject`.

- :cpp:any:`pj::PersistentDocument` and :cpp:any:`pj::ContainerNode`.
- :doc:`JSON Persistent Support </api/generated/pjsip/group/group__PJSUA2__JSON>`:
  :cpp:any:`pj::JsonDocument`.


Data structures
---------------

:doc:`Data Structure </api/generated/pjsip/group/group__PJSUA2__DS>`:

- :doc:`SIP Types </api/generated/pjsip/group/group__PJSUA2__SIP__Types>`:
  :cpp:any:`pj::TransportConfig`, :cpp:any:`pj::TlsConfig`,
  :cpp:any:`pj::AuthCredInfo`, :cpp:any:`pj::SipHeader`, :cpp:any:`pj::SipTxOption`
  for the headers and body added to requests, and :cpp:any:`pj::SipEvent`.
- :doc:`General Data Structure </api/generated/pjsip/group/group__PJSUA2__TYPES>`:
  :cpp:any:`pj::Error`, the exception that PJSUA2 throws, :cpp:any:`pj::Version` and
  :cpp:any:`pj::TimeVal`.
- :doc:`Compile time settings </api/generated/pjsip/group/group__PJSUA2__CFG__Compile>`:
  the ``PJSUA2_*`` macros.
