Handling Network Changes in PJSUA-LIB
=====================================

When the device moves to another network, as a phone does between Wi-Fi and cellular,
its IP address changes, and the registrations, connections and calls of a PJSUA-LIB
application stop working until the library is told. This page explains how, in C. It is
part of the :doc:`PJSUA-LIB Guide </pjsua-lib/intro>`, applies to the current PJSIP
release, and gives the release that added a recent feature. Its snippets go into an
application built as in :doc:`/pjsua-lib/getting-started`; each says where in :ref:`the
life cycle <pjsua_lib_life_cycle>` it belongs. For the details, mobile
tuning and how each platform reports a change, see
:doc:`/guides/network/ip-address-change`.

.. contents:: Table of Contents
    :depth: 2


Reporting a change
------------------

PJSIP does not watch the network. The application learns of a change from the system,
and then, while the library runs (after :cpp:any:`pjsua_start()`), calls
:cpp:any:`pjsua_handle_ip_change()` once the new network is up, with a
:cpp:any:`pjsua_ip_change_param` filled by :cpp:any:`pjsua_ip_change_param_default()`:

.. code-block:: c

   pjsua_ip_change_param prm;
   pj_status_t status;

   pjsua_ip_change_param_default(&prm);
   status = pjsua_handle_ip_change(&prm);

The library then works through these steps, each set by a
:cpp:any:`pjsua_ip_change_param` field or by the accounts' settings:

1. With ``shutdown_transport``, true by default since 2.15 (:pr:`3781`), it closes every
   TCP and TLS connection, which would otherwise wait on the old address.
2. With ``restart_listener``, true by default, it restarts the transports' listeners; a
   restart that fails is tried again after ``restart_lis_delay`` milliseconds, 10 by
   default (:c:macro:`PJSUA_TRANSPORT_RESTART_DELAY_TIME`). A listener bound to an
   address is bound to any address afterwards.
3. For each registered account on TCP or TLS whose ``shutdown_tp`` is true, the default,
   it closes the account's connection.
4. Each account with a registrar registers again, with the new address in its Contact,
   when its ``allow_contact_rewrite`` is on, the default (see :doc:`nat-traversal`). An
   account that the application unregistered with :cpp:any:`pjsua_acc_set_registration()`
   stays unregistered.
5. It updates the calls of each account: it hangs them up when ``hangup_calls`` is true,
   false by default, and otherwise sends each a re-INVITE with ``reinvite_flags``,
   ``PJSUA_CALL_REINIT_MEDIA``, ``PJSUA_CALL_UPDATE_CONTACT`` and
   ``PJSUA_CALL_UPDATE_VIA`` by default, after the registration, if any; 0 sends none.

The account settings are in its :cpp:any:`pjsua_ip_change_acc_cfg`
(:cpp:any:`pjsua_acc_config::ip_change_cfg`), set before :cpp:any:`pjsua_acc_add()`. ``reinv_use_update``, false by default,
sends UPDATE instead of re-INVITE when the other side allows it, since 2.13 (:pr:`3146`).

:cpp:any:`pjsua_callback::on_ip_change_progress` reports each step, with the operation,
such as ``PJSUA_IP_CHANGE_OP_RESTART_LIS`` or ``PJSUA_IP_CHANGE_OP_ACC_REINVITE_CALLS``,
its status, and in a :cpp:any:`pjsua_ip_change_op_info` the transport, account or call it
applied to; the last one is ``PJSUA_IP_CHANGE_OP_COMPLETED``. Set it in the
:cpp:any:`pjsua_config` given to :cpp:any:`pjsua_init()`:

.. code-block:: c

   static void on_ip_change_progress(pjsua_ip_change_op op, pj_status_t status,
                                     const pjsua_ip_change_op_info *info)
   {
       if (op == PJSUA_IP_CHANGE_OP_ACC_REINVITE_CALLS) {
           PJ_LOG(3, ("app", "IP change: call %d updated, status %d",
                      info->acc_reinvite_calls.call_id, status));
       } else if (op == PJSUA_IP_CHANGE_OP_COMPLETED) {
           PJ_LOG(3, ("app", "IP change: completed"));
       }
   }

For an application with a call over UDP and no registration, the callback reports
``PJSUA_IP_CHANGE_OP_SHUTDOWN_TP``, then ``PJSUA_IP_CHANGE_OP_RESTART_LIS`` for the UDP
transport, ``PJSUA_IP_CHANGE_OP_ACC_REINVITE_CALLS`` for the call, and
``PJSUA_IP_CHANGE_OP_COMPLETED``; the call's
:cpp:any:`pjsua_callback::on_call_media_state` then reports its media again, with the new
media transport. With a registered account, the account's steps come before the call's:
``PJSUA_IP_CHANGE_OP_ACC_SHUTDOWN_TP`` for TCP and TLS, and
``PJSUA_IP_CHANGE_OP_ACC_UPDATE_CONTACT`` for the registration.


Other settings that depend on the network
-----------------------------------------

- DNS servers: if the application sets :cpp:any:`pjsua_config::nameserver` from the
  network's settings, :cpp:any:`pjsua_update_nameservers()` replaces them and discards
  the cached answers, since 2.18 (:pr:`5290`).
- STUN servers: :cpp:any:`pjsua_update_stun_servers()` replaces them, for example with
  servers of the new network.
- Changing an account with :cpp:any:`pjsua_acc_modify()` during a change registers at
  once, over the old connection. Set :cpp:any:`pjsua_acc_config::disable_reg_on_modify`
  (since 2.15, :pr:`3910`), and let :cpp:any:`pjsua_handle_ip_change()` register.

Next, :doc:`/pjsua-lib/logging` explains the library's log and how to use it.
