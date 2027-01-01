PJNATH Samples
--------------

The samples of PJNATH, PJSIP's library for NAT traversal. Each runs from a terminal, and
the source has more information.

.. list-table::
   :header-rows: 1

   * - Sample
     - Description
   * - :source:`icedemo.c <pjsip-apps/src/samples/icedemo.c>`
     - Interactive demo of :doc:`ICE </api/generated/pjnath/group/group__PJNATH__ICE>`
       without SIP signaling: run two instances, and copy and paste the candidates of
       each to the other in place of the signaling. It gathers host, STUN and TURN
       candidates, connects to the TURN server over UDP or TCP, can resolve the servers
       with DNS SRV, and supports regular and aggressive nomination.

       |

       .. tip::

          Press ``h`` for instructions.
   * - :sourcedir:`pjturn-client <pjnath/src/pjturn-client>`
     - Interactive TURN client: allocates a relayed address and manages permissions and
       channel bindings, using the :doc:`TURN client transport
       </api/generated/pjnath/group/group__PJNATH__TURN__SOCK>`. Connects to the server
       over UDP or TCP, with credentials, optional fingerprint and DNS SRV resolution.
   * - :sourcedir:`pjturn-srv <pjnath/src/pjturn-srv>`
     - A simple TURN server, mainly for testing. Do not expose it to untrusted networks.
