Using PJNATH in an Application
==============================

PJNATH is PJSIP's library for NAT traversal, built on PJLIB and PJLIB-UTIL. This page
explains how to build with it and initialize it, shows a complete program, and gives the
rules for using it. It applies to applications written directly against PJNATH; an
application on PJSUA-LIB or PJSUA2 gets PJNATH initialized by them, and configures NAT
traversal through their settings instead.

PJNATH is built with the rest of PJSIP; follow the steps for your target platform in the
Get Started section, starting from :doc:`/get-started/guidelines-platform`. With the GNU
build, the library is ``pjnath/lib/libpjnath-<target>.a``, linked before PJLIB-UTIL and
PJLIB. pkg-config (``libpjproject``) gives the flags for all of PJSIP.


A minimal PJNATH program
------------------------

This program builds a STUN Binding response, as a STUN server sends it, encodes it into a
packet, decodes the packet as a client does, and prints the public address it carries. It
needs no network. ``<pjnath.h>`` includes all of PJNATH.

.. code-block:: c

   #include <pjlib.h>
   #include <pjlib-util.h>
   #include <pjnath.h>

   #define THIS_FILE   "stun_demo.c"

   int main(void)
   {
       static const pj_uint8_t tsx_id[12] = { 1,2,3,4,5,6,7,8,9,10,11,12 };
       pj_caching_pool cp;
       pj_pool_t *pool;
       pj_stun_msg *msg, *rx_msg;
       pj_stun_sockaddr_attr *mapped;
       pj_sockaddr addr;
       pj_str_t ip = pj_str("203.0.113.5"), software = pj_str("stun_demo");
       pj_uint8_t packet[512];
       pj_size_t len;
       char addr_text[PJ_INET6_ADDRSTRLEN + 10];
       pj_status_t status;

       /* Initialize PJLIB, PJLIB-UTIL and PJNATH, in this order */
       if (pj_init() != PJ_SUCCESS)
           return 1;
       pjlib_util_init();
       pjnath_init();

       pj_caching_pool_init(&cp, &pj_pool_factory_default_policy, 0);
       pool = pj_pool_create(&cp.factory, "stun", 1000, 1000, NULL);

       /* Build a Binding success response, as a STUN server sends it */
       pj_stun_msg_create(pool, PJ_STUN_BINDING_RESPONSE, PJ_STUN_MAGIC,
                          tsx_id, &msg);
       pj_sockaddr_init(pj_AF_INET(), &addr, &ip, 40000);
       pj_stun_msg_add_sockaddr_attr(pool, msg, PJ_STUN_ATTR_XOR_MAPPED_ADDR,
                                     PJ_TRUE, &addr, pj_sockaddr_get_len(&addr));
       pj_stun_msg_add_string_attr(pool, msg, PJ_STUN_ATTR_SOFTWARE, &software);

       /* Encode it into a packet */
       status = pj_stun_msg_encode(msg, packet, sizeof(packet), 0, NULL, &len);
       if (status != PJ_SUCCESS) {
           PJ_PERROR(1, (THIS_FILE, status, "Encoding failed"));
           goto on_return;
       }
       PJ_LOG(3, (THIS_FILE, "Encoded a %d byte packet", (int)len));

       /* Decode the packet, as a STUN client does when it arrives */
       status = pj_stun_msg_decode(pool, packet, len, PJ_STUN_IS_DATAGRAM,
                                   &rx_msg, NULL, NULL);
       if (status != PJ_SUCCESS) {
           PJ_PERROR(1, (THIS_FILE, status, "Decoding failed"));
           goto on_return;
       }

       /* Find the public address that the server saw */
       mapped = (pj_stun_sockaddr_attr*)
                pj_stun_msg_find_attr(rx_msg, PJ_STUN_ATTR_XOR_MAPPED_ADDR, 0);
       if (mapped) {
           PJ_LOG(3, (THIS_FILE, "Mapped address: %s",
                      pj_sockaddr_print(&mapped->sockaddr, addr_text,
                                        sizeof(addr_text), 3)));
       }

   on_return:
       pj_pool_release(pool);
       pj_caching_pool_destroy(&cp);
       pj_shutdown();
       return 0;
   }

The output, after PJLIB's own log line:

.. code-block:: text

   11:16:28.356            stun_demo.c  Encoded a 48 byte packet
   11:16:28.356            stun_demo.c  Mapped address: 203.0.113.5:40000

Used here: :cpp:any:`pjnath_init()`, :cpp:any:`pj_stun_msg_create()`,
:cpp:any:`pj_stun_msg_add_sockaddr_attr()`, :cpp:any:`pj_stun_msg_add_string_attr()`,
:cpp:any:`pj_stun_msg_encode()`, :cpp:any:`pj_stun_msg_decode()` and
:cpp:any:`pj_stun_msg_find_attr()`. For a program that runs ICE over the network, see the
``icedemo.c`` sample in :doc:`samples`.


Guidelines for using PJNATH
---------------------------

- **Initialize in order:** :cpp:any:`pj_init()`, :cpp:any:`pjlib_util_init()`, then
  :cpp:any:`pjnath_init()`, which registers the messages of PJNATH's error codes and of
  the STUN error responses for :cpp:any:`pj_strerror()`. PJSUA-LIB calls all three in
  :cpp:any:`pjsua_create()`.
- **Set up a STUN configuration.** The transports and sessions take a
  :cpp:any:`pj_stun_config`, initialized with :cpp:any:`pj_stun_config_init()`: the pool
  factory, the I/O queue and the timer heap they run on, and the timing of STUN
  retransmissions. One configuration can serve many objects.
- **Run the event loop.** Everything in PJNATH is asynchronous and calls back from
  :cpp:any:`pj_ioqueue_poll()` and :cpp:any:`pj_timer_heap_poll()` on the configuration's
  I/O queue and timer heap. Poll both, from the application's loop or from worker
  threads.
- **Use the transports unless you have your own sockets.** The ICE stream, TURN and STUN
  transports own their sockets. Use the sessions only to run the protocols over
  transports of your own; see :doc:`features`.
- **Give ICE a DNS resolver** to find STUN and TURN servers by SRV records, with a
  PJLIB-UTIL :cpp:any:`pj_dns_resolver`; without one, give the servers as IP addresses
  or host names.
