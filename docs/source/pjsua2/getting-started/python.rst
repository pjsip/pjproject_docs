Using PJSUA2 in Python
======================

This page shows a first PJSUA2 program in Python. To build the Python module, see
:doc:`/get-started/pjsua2-bindings/python`.

.. PLACEHOLDER: partly written

.. note::

   **To be written.** This page will also cover:

   - Python specifics: threads, garbage collection, subclassing callbacks
   - packaging an application with the module

Hello World
-----------
The equivalence of the C++ sample code in :doc:`cpp` in Python3 is as follows:

.. code-block:: python

  import pjsua2 as pj

  # Subclass to extend the Account and get notifications etc.
  class Account(pj.Account):
    def onRegState(self, prm):
        print("***OnRegState: " + prm.reason)

  # pjsua2 test function
  def pjsua2_test():
    # Create and initialize the library
    ep_cfg = pj.EpConfig()
    ep = pj.Endpoint()
    ep.libCreate()
    ep.libInit(ep_cfg)
    
    # Create SIP transport. Error handling sample is shown
    sipTpConfig = pj.TransportConfig();
    sipTpConfig.port = 5060;
    ep.transportCreate(pj.PJSIP_TRANSPORT_UDP, sipTpConfig);
    # Start the library
    ep.libStart();
    
    acfg = pj.AccountConfig();
    acfg.idUri = "sip:test@sip.pjsip.org";
    acfg.regConfig.registrarUri = "sip:sip.pjsip.org";
    cred = pj.AuthCredInfo("digest", "*", "test", 0, "pwtest");
    acfg.sipConfig.authCreds.append( cred );
    # Create the account
    acc = Account();
    acc.create(acfg);
    # Here we don't have anything else to do..
    time.sleep(10);

    # Destroy the library
    ep.libDestroy()

  #
  # main()
  #
  if __name__ == "__main__":
    pjsua2_test()
