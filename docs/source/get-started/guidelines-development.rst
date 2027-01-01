Development guidelines
======================

Preparation
------------
* **Essential:** Familiarise yourself with SIP. While there is no need to be an expert, 
  some SIP knowledge is essential. 
* Check out the features in :doc:`Features/Datasheet </overview/features>`.
* Familiarize with the structure of https://docs.pjsip.org. All documentations
  are hosted here.

.. _dev_start:

Development
-------------
* **Essential:** Follow the :doc:`Getting Started </get-started/getting>`
  instructions to build PJSIP for your platform.
* **Essential:** Interactive debugging capability is essential during development


Coding Style
-------------
Our coding style will be discussed in the :doc:`next section </contributing/coding-style>`.


Deployment
-----------
* **Essential:** Logging is essential when troubleshooting any problems. The application MUST be 
  equipped with logging capability. Enable PJSIP log at level 5.
* **Recommended:** Build the production binaries with ``NDEBUG`` defined. Assertions are meant
  to catch programming errors during development, and by default a failed one stops the
  application. With ``NDEBUG``, it is only logged, and ``PJ_ASSERT_RETURN()`` returns an error.
  To define it:

  * ``./configure`` based builds: add ``export CFLAGS += -DNDEBUG`` to ``user.mak`` in the PJ
    root directory before building. Specifying only ``CFLAGS=-DNDEBUG`` to ``./configure``
    would drop the default ``-O2``.
  * CMake: ``-DCMAKE_BUILD_TYPE=Release``, or ``--config Release`` when building with a
    multi-config generator.
  * Visual Studio: the Release configurations already define it.

  This affects neither the logging nor the debug symbols: for the latter, also add ``-g``, or
  use ``-DCMAKE_BUILD_TYPE=RelWithDebInfo`` with CMake.


.. _config_site.h:

config_site.h
---------------------
Depending on the platform, you may need to create ``pjlib/include/pj/config_site.h`` file. 
This file contains compile-time customizations that are specific for your application, hence this
file is not included in PJSIP distribution.

If ``config_site.h`` doesn't exist, the GNU build creates an empty one when you run ``make``, and
CMake when it configures. The Visual Studio solution doesn't create it.

It is recommended to start with default settings in :source:`pjlib/include/pj/config_site_sample.h`,
by including this file in your ``config_site.h``, i.e.:

  .. code-block:: c

        #include <pj/config_site_sample.h>

The default settings should be good to get you started. You can always optimize later after 
things are running okay.

