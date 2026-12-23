Getting around NAT (for media)
==================================

.. contents:: Table of Contents
    :depth: 2


Problems with NAT will cause no packets are getting received, either by
local or remote party. Below are general guide to get around the NAT problem.
The examples use the :doc:`pjsua </samples/pjsua>` application; in an
application, the same settings are in :cpp:any:`pjsua_config` (STUN servers),
:cpp:any:`pjsua_acc_config` (ICE and TURN), :cpp:any:`pjsua_media_config`
(VAD) and :cpp:any:`pjsua_transport_config` (ports and public address), or
their PJSUA2 counterparts.


Use STUN and/or TURN and/or ICE
-------------------------------

One of the obvious reason why no incoming packet is received is because
the application sends private IP address as its RTP address. This can be
verified by looking at the SDP ``c=`` line that is sent by the
application.

If the SDP ``c=`` line contains private address, then probably you need
to use STUN or TURN. You can enable STUN support in *pjsua* by using
``--stun-srv`` option from the command line. For example:

.. code-block:: shell

    $ ./pjsua --stun-srv stun.pjsip.org

Another example to use TURN and ICE:

.. code-block:: shell

    $ ./pjsua --use-ice --use-turn --turn-srv turn.pjsip.org --turn-user [username] --turn-passwd ***

Disabling VAD
-------------

Normally NAT router only forwards incoming packets to internal network
after the internal host has sent some packets to remote destination. But
this may not happen if Voice Activity Detector (VAD)/Silence Detector is
enabled, because then no RTP packet will be transmitted when there is no
voice activity on the microphone.

So as workaround solution, try to disable VAD to see if this is the
case. You can disable VAD in *pjsua* by using ``--no-vad`` option
from the command line.

Using Port Forwarding
---------------------

*pjsua* can also be configured in port forwarding environment, for both
SIP UDP/TCP and media (RTP) transports. To do this, you have to
configure your router to forward UDP/TCP port 5060 to the application,
and also UDP ports for RTP. By default, *pjsua* (and *PJSUA-API*)
allocates UDP ports for RTP/RTCP from port 4000 for RTP and 4001 for
RTCP, and upwards: each media stream of a call (audio, video) needs two
UDP sockets, and the ports are allocated as calls are made, each
account counting from the start port on its own. Without a range, the
ports keep going up as more calls are made. To keep them within the
forwarded ports, set :cpp:any:`pjsua_transport_config::port_range` in
the account's :cpp:any:`pjsua_acc_config::rtp_cfg`: the ports then stay
within [start port, start port + range], and start again from the start
port when they reach its end.

.. note::

   The default port 5060 for SIP can be changed with ``--local-port``
   option, while the default RTP start port of 4000 can be changed with
   ``--rtp-port`` option.

After port forwarding has been configured in the router, you just need
to specify the router’s public IP address to pjsua, with
``--ip-addr`` command line option. With this option, all addresses
advertised by *pjsua* will use this address rather than the internal IP
address.

Still having NAT problem?
--------------------------
Also check :any:`/troubleshooting/network/blocked-networks` for potential solutions.
