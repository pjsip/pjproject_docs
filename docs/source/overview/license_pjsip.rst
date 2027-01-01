PJSIP License Overview
======================
In a nutshell, PJSIP is released under dual-license scheme, namely GPL and
proprietary license. 

PJSIP may be linked with bundled or external third-party software, most of 
them are open source, but some may require specific licensing terms.

Below are more detailed terms of PJSIP license.


The SOFTWARE
=====================
PJSIP software ("**the SOFTWARE**") consists of:

.. list-table::
   :header-rows: 0

   * - `PJLIB <../api/pjlib/index.html>`_
     - A cross-platforms portability and framework library
   * - `PJLIB-UTIL <../api/pjlib-util/index.html>`_
     - An adjunct library to pjlib which provides various utility functions
   * - `PJNATH <../api/pjnath/index.html>`_
     - A NAT traversal helper library
   * - `PJMEDIA <../api/pjmedia/index.html>`_
     - A multimedia communications library
   * - `PJSIP <../api/pjsip/index.html>`_
     - A SIP protocol stack collections
   * - `PJSUA-LIB <../api/pjsua-lib/index.html>`_
     - High level C user agent library
   * - `PJSUA2 <../api/pjsua2/index.html>`_
     - High level C++/Java/Python/SWIG user agent library

and any and all build scripts, makefiles, tools, samples, and/or applications available 
and/or required to use or modify such software.

**The SOFTWARE** may provide links to third party libraries or code (collectively 
"**Third Party Software**") to implement various functions, and access to Third Party Software 
may be included along with **the SOFTWARE** delivery as a convenience. Third Party Software 
does not comprise part of **the SOFTWARE**. 


License
------------------------
**The SOFTWARE** is released under dual license, open source (GPL) or 
an alternative license.

**The SOFTWARE** may be used according to Free Software GNU General Public License (GPL) version 2, 
or (at your option) any later version, with special exception to permit linking with 
some Open Source Third Party libraries set out in the following section.

The GPL allows you to compile, modify, link, or combine **the SOFTWARE** with other software, 
commercial or non-commercial, as long as the resulting program complies with GPL (see 
the GPL Compliance Guide for what this means). Copy of GNU General Public License is 
available on the http://www.gnu.org. More information about GPL can be found in
`GPL FAQ <http://www.gnu.org/licenses/gpl-faq.html>`__.

.. _alt_license:

Alternative license
------------------------
If you can't comply with the GPL, for example because your product is closed source, PJSIP
is available under the **PJSIP Enhanced License**, which allows non-open source use of
**the SOFTWARE**. It comes with technical support directly from PJSIP's developers.

- **One license per company, royalty-free.** A one-time fee, with no per-device fees or
  royalties: your volume does not change the price.
- **Any number of products.** Software clients, servers and hardware devices, including
  other models and later products.
- **All of the SOFTWARE.** Every module listed above: PJLIB, PJLIB-UTIL, PJNATH, PJMEDIA,
  PJSIP, PJSUA-LIB and PJSUA2. Partial licenses are not offered.
- **Perpetual.** You can use any PJSIP version released up to the end of your maintenance,
  indefinitely.
- **Twelve months of maintenance included:** email support, fixes and updates, including
  new features as they are developed. Development is open, so you can see what is coming
  in the `milestones on GitHub <https://github.com/pjsip/pjproject/milestones>`__.
- **Renewal is optional.** After the first twelve months you can renew the maintenance. If
  you don't, you keep using PJSIP in your products as before; later updates are then
  under the GPL only.
- **Start now, license before you ship.** You can develop and test your product under the
  GPL. The license must be in place before you distribute the product, and it then covers
  the PJSIP code in it, including what you built beforehand.
- **Free support during your evaluation:** 30 days of priority email support.

The license covers PJSIP's own modules. Third-party components keep their own licenses, so
check their terms for the components in your build: see
:doc:`/overview/license_3rd_party`. Codecs you do not need can be left out of the build,
and the default resampler, which is LGPL, can be replaced by the Speex resampler at build
time (:c:macro:`PJMEDIA_RESAMPLE_IMP`).

**To get a quote, email licensing@pjsip.org.** A short message is enough: your company,
what you are building, and any questions. You get the price and the terms in reply, and
the full wording of the license on request. Payment is by wire transfer.


Special Exception
------------------------
As a special exception to GPL, the author of **the SOFTWARE** gives permission to link 
**the SOFTWARE** with Open Source Third Party Software in the following section, and distribute
the linked combinations. GNU General Public License must be obeyed in all respects for all 
of the  code used other than those Third Party Software. 


Third Party Software Licensing Requirements
------------------------------------------------
In addition to the licensing requirements of **the SOFTWARE**, you must make sure that your 
software meets the licensing requirements of the third party libraries in the following 
section. Some third party libraries may require attributions to be placed in **the SOFTWARE**, 
significant portion of **the SOFTWARE**, and/or in the accompanying documentation. 
