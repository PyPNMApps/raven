Loading, diagnostics and codec
==============================

.. currentmodule:: raven_pnm

PnmFile
-------

.. autoclass:: PnmFile
   :members:
   :undoc-members:

DecodeLimits
------------

.. autoclass:: DecodeLimits
   :members:
   :undoc-members:

supported_formats
-----------------

.. autofunction:: supported_formats

FormatDescriptor
----------------

.. autoclass:: FormatDescriptor
   :members:
   :undoc-members:

PnmFileType
-----------

.. autoclass:: PnmFileType
   :members:
   :undoc-members:

PnmHeader
---------

.. autoclass:: PnmHeader
   :members:
   :undoc-members:

ParseErrorCode
--------------

.. autoclass:: ParseErrorCode
   :members:
   :undoc-members:

ParseDiagnostic
---------------

.. autoclass:: ParseDiagnostic
   :members:
   :undoc-members:

ParseFailure
------------

.. autoexception:: ParseFailure

   Rust supplies the error code (str), source field (str) and zero-based byte offset (int).

DecodedMeasurement
------------------

.. autodata:: DecodedMeasurement

CodecDocument
-------------

.. autoclass:: CodecDocument
   :members:
   :undoc-members:
