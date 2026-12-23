DNS SRV Failover: Sending Requests to the Next Server
=====================================================

A SIP server name often resolves to several servers, through DNS SRV records or several
A and AAAA records. This page describes how PJSIP moves to the next server when one
fails: on a send error, which PJSIP has always done; on a timeout or a 503, added in
PJSIP 2.18; and how an application can choose the server itself. It covers the PJSIP
layer and PJSUA-LIB, and PJSUA2 where it has the setting.

How PJSIP resolves a server is described in :doc:`/api/pjsip/features`: with DNS servers
set (:cpp:any:`pjsua_config::nameserver`), PJSIP does DNS SRV lookups and orders the
servers by priority and weight; without them, it uses the system's resolver, which can
still return several addresses for a name.

Failover on send errors (all versions)
--------------------------------------

DNS SRV resolution and this failover have been in PJSIP since 0.8.0 (2007). When a
request cannot be sent to an address, for example because the TCP or TLS connection is
refused, PJSIP sends it to the next address of the destination. Before 2.18, nothing
else moves a request to another server: a server that does not answer, or answers 503
(Service Unavailable), ends the request, and the next request may go to the same server
again. That is still the default.

Failover on timeouts and 503 (PJSIP 2.18)
-----------------------------------------

Since PJSIP 2.18 (:pr:`5293` and :pr:`5298`), PJSIP can also move a request to the next
server when the server does not answer or answers 503, as :rfc:`3263` section 4.3
describes, and remember the servers that failed. It is disabled by default
(:c:macro:`PJSIP_SERVER_FAILOVER` is 0). Enable it with:

- PJSUA-LIB: :cpp:any:`pjsua_config::server_failover`, before :cpp:any:`pjsua_init()`.
- PJSUA2: :cpp:any:`pj::UaConfig::serverFailover`, in :cpp:any:`pj::EpConfig` before
  ``Endpoint::libInit()``.
- The PJSIP layer: ``pjsip_cfg()->endpt.server_failover``.

When it is enabled:

- A request sent with :cpp:any:`pjsip_endpt_send_request()` that times out, gets a 503
  or cannot be sent is sent again, as a new transaction, to the next address the
  destination resolves to. Addresses already tried are skipped. The callback gets only
  the result of the last attempt. In PJSUA-LIB this covers REGISTER, PUBLISH,
  out-of-dialog MESSAGE and the requests of :cpp:any:`pjsua_acc_send_request()`.
- It does not cover INVITE and CANCEL, requests inside a dialog, or a request bound to
  a connection with a transport selector.
- A server that does not answer may still have got the request, for example when its
  answer was lost, so a request can reach two servers.
- PJSIP marks an address as failed when it does not answer, answers 503 with
  Retry-After, or cannot be sent to, while another address answers. A marked address is
  listed after the others whenever a destination resolves to it, for every request,
  INVITE included. The mark clears when the address answers, or after
  :c:macro:`PJSIP_FAILED_SERVER_TIMEOUT` seconds (1800 by default, set at run time with
  ``pjsip_cfg()->endpt.failed_server_timeout``); after a 503, after the time in its
  Retry-After header, up to that limit. At most :c:macro:`PJSIP_MAX_FAILED_SERVERS` (16)
  addresses are remembered.
- PJSUA-LIB forgets the failed servers when it handles an IP address change
  (:cpp:any:`pjsua_handle_ip_change()`).

An application can mark servers itself, for example from its own health checks, with
:cpp:any:`pjsip_endpt_set_server_failed()`, check a mark with
:cpp:any:`pjsip_endpt_is_server_failed()`, and clear all marks with
:cpp:any:`pjsip_endpt_clear_failed_servers()`. An application that already sends
failed requests to another server by itself should leave server failover disabled.

Choosing the server in the application
--------------------------------------

An application that wants to decide which server to use, and when to change it, can
find the servers itself (with DNS SRV, ``getaddrinfo()`` or its own list) and give
PJSIP the address to use. The simplest way is to put the server's IP address in the
account's proxy, so that it becomes the Route header, and change it with
:cpp:any:`pjsua_acc_modify()` when the server fails.

.. warning::

   **An IP address in the proxy does not work with TLS.** PJSIP takes the name it sends
   as the TLS SNI and the name it checks in the server certificate (CN or
   subjectAltName) from the same place, the host of the next-hop URI. With an IP
   address there, PJSIP sends the IP address as SNI, which :rfc:`6066` does not allow,
   and the certificate check fails unless the certificate lists that IP address. The
   handshake fails or the certificate is rejected. UDP and TCP have no such check, so an
   IP address in the proxy works for them.

For TLS, keep the **host name** in the proxy, so that SNI and the certificate check use
it, and choose the server's *address* separately. A PJSUA-LIB application can do this
with an external resolver or with server affinity; an application at the PJSIP layer
can use the transport API.

With an external resolver
~~~~~~~~~~~~~~~~~~~~~~~~~

Register an external resolver with :cpp:any:`pjsip_endpt_set_ext_resolver()`. PJSIP
keeps the next-hop host name for SNI and the certificate check, while the resolver
decides which addresses that name resolves to, and in which order, so it can leave out
or put last a server that fails. PJSIP then sends to the addresses in that order, and
moves to the next one when a connection fails.

The resolver is a single ``resolve`` callback. This one uses ``pj_getaddrinfo()``; an
application would put its own server list, or the order its failover logic prefers, in
its place:

.. code-block:: c

    static void my_resolve(pjsip_resolver_t *res, pj_pool_t *pool,
                           const pjsip_host_info *target, void *token,
                           pjsip_resolver_callback *cb)
    {
        pjsip_server_addresses svr;
        pj_addrinfo ai[8];
        unsigned i, cnt = PJ_ARRAY_SIZE(ai);
        pj_status_t status;

        PJ_UNUSED_ARG(res);
        PJ_UNUSED_ARG(pool);
        pj_bzero(&svr, sizeof(svr));

        /* Find the addresses of the host, or look them up in the
         * application's own table, leaving out the servers that are down.
         */
        status = pj_getaddrinfo(pj_AF_UNSPEC(), &target->addr.host, &cnt, ai);
        if (status != PJ_SUCCESS) {
            cb(status, token, &svr);    /* svr.count is 0: nothing found */
            return;
        }

        for (i = 0; i < cnt; ++i) {
            pj_sockaddr_cp(&svr.entry[i].addr, &ai[i].ai_addr);
            pj_sockaddr_set_port(&svr.entry[i].addr,
                                 (pj_uint16_t)(target->addr.port ?
                                               target->addr.port : 5061));
            svr.entry[i].addr_len = pj_sockaddr_get_len(&svr.entry[i].addr);
            svr.entry[i].type = target->type;   /* keep the transport, TLS */
            svr.entry[i].name = target->addr.host;
        }
        svr.count = cnt;

        cb(status, token, &svr);    /* give PJSIP the addresses, in order */
    }

Install it once, after :cpp:any:`pjsua_init()`:

.. code-block:: c

    static pjsip_ext_resolver ext;

    pj_bzero(&ext, sizeof(ext));
    ext.resolve = &my_resolve;
    pjsip_endpt_set_ext_resolver(pjsua_get_pjsip_endpt(), &ext);

``ext`` is static because PJSIP keeps the pointer.

.. note::

   Setting an external resolver destroys PJSIP's DNS resolver, the one
   :cpp:any:`pjsua_config::nameserver` creates. A resolver callback that wants DNS SRV
   lookups, with their priorities and weights, creates its own
   :cpp:any:`pj_dns_resolver` with :cpp:any:`pj_dns_resolver_create()` and looks the
   name up with :cpp:any:`pj_dns_srv_resolve()`. The lookup is then asynchronous:
   call ``cb`` when it completes, not from ``my_resolve()``.

With server failover enabled, the addresses the external resolver returns are used in
its order, except that the servers marked as failed are listed last.

With server affinity
~~~~~~~~~~~~~~~~~~~~

Server affinity, added in PJSIP 2.18 (:pr:`4966` for TCP and TLS, :pr:`4977` for UDP),
pins an account to one server. Its own page, :doc:`server-affinity`, describes it in
full. To choose the server, enable it in the account and pin the address with
:cpp:any:`pjsua_acc_set_affinity_addr()`. The host name in ``proxy[0]`` (or else
``reg_uri``) is used for SNI and the certificate check, and the address is used to
connect:

.. code-block:: c

    pjsua_acc_config cfg;
    pjsua_acc_id acc_id;
    pj_sockaddr addr;
    pj_str_t ip = pj_str("198.51.100.10");

    pjsua_acc_config_default(&cfg);
    cfg.id = pj_str("sip:alice@example.com");
    cfg.reg_uri = pj_str("sip:example.com");

    /* The host name gives SNI and the name to check in the certificate,
     * not the address to connect to.
     */
    cfg.proxy_cnt = 1;
    cfg.proxy[0] = pj_str("sip:sip.example.com;transport=tls;lr");

    /* Leave cfg.transport_id at PJSUA_INVALID_ID: an account bound to a
     * transport does not use server affinity.
     */
    cfg.server_affinity = PJSUA_SERVER_AFFINITY_ENABLED;

    pjsua_acc_add(&cfg, PJ_TRUE, &acc_id);

    /* Connect to 198.51.100.10:5061, and check the certificate for
     * "sip.example.com".
     */
    pj_sockaddr_init(pj_AF_INET(), &addr, NULL, 5061);
    pj_inet_pton(pj_AF_INET(), &ip, &addr.ipv4.sin_addr);
    pjsua_acc_set_affinity_addr(acc_id, &addr);

When the server fails, call :cpp:any:`pjsua_acc_set_affinity_addr()` again with the next
server's address. When it reuses the pinned TLS connection, PJSIP does not check the
host name again for each request, which is safe here because the handshake checked the
right name.

Server affinity is not only for TLS: it pins TCP and TLS accounts through the transport
selector, and UDP accounts through a Route header that is not sent. It is the
recommended way for an application to choose the server for any transport; for TLS it
also keeps SNI and the certificate check right.

With the transport API (PJSIP layer)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

At the PJSIP layer, :cpp:any:`pjsip_endpt_acquire_transport2()` takes the address to
connect to and the TLS name separately: its ``remote`` argument is the address, and
``dest_info.name`` of its ``tdata`` argument is the name for SNI and the certificate
check. It only reads ``dest_info`` and does not keep the ``tdata``, so a
zero-initialized :cpp:any:`pjsip_tx_data` that is not otherwise used will do, as PJSIP
does internally. Here ``endpt`` is the endpoint, ``pool`` a pool, and ``ip_addr`` the
server's address:

.. code-block:: c

    pjsip_tx_data dummy;
    pjsip_transport *tp;

    pj_bzero(&dummy, sizeof(dummy));
    pj_strdup2(pool, &dummy.dest_info.name, "sip.example.com");

    pjsip_endpt_acquire_transport2(endpt, PJSIP_TRANSPORT_TLS,
                                   &ip_addr, pj_sockaddr_get_len(&ip_addr),
                                   NULL, &dummy, &tp);

To send a request on that connection, set a transport selector of type
``PJSIP_TPSELECTOR_TRANSPORT`` with ``u.transport`` set to ``tp`` on the
:cpp:any:`pjsip_tx_data` of the request, with :cpp:any:`pjsip_tx_data_set_transport()`,
before sending it.

.. note::

   A PJSUA-LIB application cannot use this. The account's transport
   (:cpp:any:`pjsua_acc_config::transport_id`, :cpp:any:`pjsua_acc_set_transport()`)
   selects only the local listener for TCP and TLS, not a connection, so it cannot pin
   the server. This is for an application that manages its own dialogs and
   transactions and sets the transport selector itself. A PJSUA-LIB application uses an
   external resolver or server affinity instead.
