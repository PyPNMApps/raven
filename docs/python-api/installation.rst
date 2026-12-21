Installation and compatibility
==============================

Use a platform-matching wheel with regular CPython 3.12, 3.13 or 3.14.
Install the downloaded wheel in a virtual environment and import
``raven_pnm``. A prebuilt wheel needs neither Qt nor Rust.
Building the native extension from source requires Rust 1.100.1.
See the `Rust developer guide <../../development/rust.md>`_ for the
first-party compiler minimum and selected toolchain.
The `wheel installation guide <../../../bindings/python/README.md>`_
identifies actual release artifacts, their retention, source-build
prerequisites and platform coverage. Pin the wheel and retain its checksum.

In the environment that will process the capture, verify the installed
distribution and compare it with the intended checkout before analysis.

.. code-block:: python

   from importlib.metadata import version
   import raven_pnm

   print(version("raven-pnm"), len(raven_pnm.supported_formats()))

Downloaded repositories can browse this site offline by opening
``docs/generated/python-api/index.html``. GitHub's repository viewer displays
the HTML source. Keep the checkout layout to follow links to the Markdown guides.
