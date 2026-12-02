Building the PJSUA2 Python Binding
==================================

This page builds the PJSUA2 Python module with SWIG. Do the
:doc:`common requirements <index>` first. To program with it, see
:doc:`/pjsua2/getting-started/python`.

1. Install SWIG as shown in :doc:`index`, and Python development package:

   For Debian based distributions (such as Ubuntu):

   .. code-block:: shell

      sudo apt-get install swig python3-dev

   For Windows (on MinGW/MinGW-w64 + MSYS2):

   .. code-block:: shell

      pacman -S swig python python-setuptools

   .. note::
      Make sure there's no existing Python installation to avoid conflicts

2. Build:

   .. code-block:: shell

      cd pjsip-apps/src/swig/python
      make
      make install

   .. note::

      The above will install the module to user's ``site-packages`` directory.

      If you're currently on a **virtualenv**, run ``python setup.py install`` instead.

   For Windows, you need to use GNU tools, e.g: `MinGW/MinGW-w64`, and follow the above :doc:`common requirements <index>`. Note that some video features may not work such as DirectShow renderer.

3. Test the installation:

   .. code-block:: shell

      $ python3
      > import pjsua2
      > ^Z
