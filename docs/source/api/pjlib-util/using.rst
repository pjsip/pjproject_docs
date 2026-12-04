Using PJLIB-UTIL in an Application
==================================

PJLIB-UTIL is a library of utilities built on PJLIB, the base library of PJSIP. This page
explains how to build with it and initialize it, shows a complete program, and gives the
rules for using it. It applies to applications written directly against PJLIB-UTIL; an
application on PJSUA-LIB or PJSUA2 gets PJLIB-UTIL initialized by them.

PJLIB-UTIL is built with the rest of PJSIP; follow the steps for your target platform in
the Get Started section, starting from :doc:`/get-started/guidelines-platform`. With the
GNU build, the library is ``pjlib-util/lib/libpjlib-util-<target>.a``, and it is linked
before PJLIB. pkg-config (``libpjproject``) gives the flags for all of PJSIP.


A minimal PJLIB-UTIL program
----------------------------

This program parses a JSON document, prints its members, adds one, and writes the
document back. ``<pjlib-util.h>`` includes all of PJLIB-UTIL; a program can include
individual headers instead, such as ``<pjlib-util/json.h>``.

.. code-block:: c

   #include <pjlib.h>
   #include <pjlib-util.h>

   #define THIS_FILE   "json_demo.c"

   int main(void)
   {
       char doc[] = "{ \"user\": \"alice\", \"port\": 5060, \"tls\": true }";
       unsigned size = sizeof(doc) - 1;
       pj_caching_pool cp;
       pj_pool_t *pool;
       pj_json_err_info err;
       pj_json_elem *root, *el;
       pj_str_t name, value;
       char out[256];
       unsigned out_len = sizeof(out);

       /* Initialize PJLIB first, then PJLIB-UTIL */
       if (pj_init() != PJ_SUCCESS)
           return 1;
       pjlib_util_init();

       pj_caching_pool_init(&cp, &pj_pool_factory_default_policy, 0);
       pool = pj_pool_create(&cp.factory, "json", 1000, 1000, NULL);

       /* Parse the document. The elements point into doc and the pool. */
       root = pj_json_parse(pool, doc, &size, &err);
       if (!root) {
           PJ_LOG(1, (THIS_FILE, "Parse error at line %u column %u",
                      err.line, err.col));
           goto on_return;
       }

       /* Walk the members of the object */
       for (el = root->value.children.next;
            el != (pj_json_elem*)&root->value.children;
            el = el->next)
       {
           if (el->type == PJ_JSON_VAL_STRING) {
               PJ_LOG(3, (THIS_FILE, "%.*s is the string \"%.*s\"",
                          (int)el->name.slen, el->name.ptr,
                          (int)el->value.str.slen, el->value.str.ptr));
           } else if (el->type == PJ_JSON_VAL_NUMBER) {
               PJ_LOG(3, (THIS_FILE, "%.*s is the number %d",
                          (int)el->name.slen, el->name.ptr,
                          (int)el->value.num));
           } else if (el->type == PJ_JSON_VAL_BOOL) {
               PJ_LOG(3, (THIS_FILE, "%.*s is %s",
                          (int)el->name.slen, el->name.ptr,
                          el->value.is_true ? "true" : "false"));
           }
       }

       /* Add a member, then write the document back */
       el = PJ_POOL_ZALLOC_T(pool, pj_json_elem);
       name = pj_str("transport");
       value = pj_str("udp");
       pj_json_elem_string(el, &name, &value);
       pj_json_elem_add(root, el);

       if (pj_json_write(root, out, &out_len) == PJ_SUCCESS)
           PJ_LOG(3, (THIS_FILE, "Written: %.*s", (int)out_len, out));

   on_return:
       pj_pool_release(pool);
       pj_caching_pool_destroy(&cp);
       pj_shutdown();
       return 0;
   }

The output, after PJLIB's own log line:

.. code-block:: text

   10:51:54.429            json_demo.c  user is the string "alice"
   10:51:54.429            json_demo.c  port is the number 5060
   10:51:54.429            json_demo.c  tls is true
   10:51:54.429            json_demo.c  Written: {
      "user":                 "alice",
      "port":                 5060,
      "tls":                  true,
      "transport":            "udp"
   }

Used here: :cpp:any:`pjlib_util_init()`, :cpp:any:`pj_json_parse()`,
:cpp:any:`pj_json_elem_string()`, :cpp:any:`pj_json_elem_add()` and
:cpp:any:`pj_json_write()`. For the PJLIB parts, see :doc:`/api/pjlib/using`.


Guidelines for using PJLIB-UTIL
-------------------------------

- **Call** :cpp:any:`pjlib_util_init()` **after** :cpp:any:`pj_init()`. It registers the
  messages of PJLIB-UTIL's error codes, so that :cpp:any:`pj_strerror()` can describe
  them. Calling it again is harmless; PJSUA-LIB calls it in :cpp:any:`pjsua_create()`.
- **Keep the input and the pool alive.** The JSON parser, the XML parser and the scanner
  return :cpp:any:`pj_str_t` strings that point into the buffer that was parsed, and
  allocate their results from the pool given to them. Both must stay valid while the
  results are used. The JSON and XML parsers need the buffer to be NUL-terminated, or to
  have room for the NUL.
- **Run the asynchronous parts on PJLIB's event loop.** The DNS resolver, the HTTP client
  and the WebSocket client do their work through an I/O queue and a timer heap given to
  them, and call back from there. Poll both (:cpp:any:`pj_ioqueue_poll()`,
  :cpp:any:`pj_timer_heap_poll()`), or give them the ones of a PJSIP endpoint, which
  polls its own.
- **Treat the WebSocket client as experimental.** Its API may change; see its limitations
  in :doc:`features`.
