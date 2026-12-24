Spectrum and latency
====================

.. currentmodule:: raven_pnm

SpectrumAnalysis
----------------

.. autoclass:: SpectrumAnalysis
   :members:
   :undoc-members:
   :inherited-members: object
   :exclude-members: FAMILY

SpectrumBin
-----------

.. autoclass:: SpectrumBin
   :members:
   :undoc-members:

LatencyReport
-------------

.. autoclass:: LatencyReport
   :members:
   :undoc-members:
   :inherited-members: object
   :exclude-members: FAMILY

LatencyInterval
---------------

.. autoclass:: LatencyInterval
   :members:
   :undoc-members:

Experimental FBC impairment analysis
-------------------------------------

Use a decoded spectrum with the optional Rust-backed analysis module.
The original measurement and its lossless codec JSON remain unchanged.
The following example uses the sanitized spectrum fixture.

.. code-block:: python

   from raven_pnm import SpectrumAnalysis
   from raven_pnm.sid import analyze

   capture = SpectrumAnalysis.from_file("spectrum_analyzer.bin")
   report = analyze(capture)
   print(report.status, report.unique_affected_bins)
   for candidate in report.candidates:
       print(candidate.shape, candidate.ranges, candidate.change_db)
   analysis_json = report.to_json()

Ranges are zero-based and inclusive. Missing context makes the automatic
scan exploratory. Confirm the channel plan before interpreting a step or
tilt. A paired reference must be compatible and independently selected.
Experimental candidates are not verified physical fault diagnoses.

.. autofunction:: raven_pnm.sid.analyze

.. autoclass:: raven_pnm.sid.Config
   :members:

.. autoclass:: raven_pnm.sid.BinUse
   :members:

.. autoclass:: raven_pnm.sid.Report
   :members:

.. autoclass:: raven_pnm.sid.Candidate
   :members:

.. autoclass:: raven_pnm.sid.BinRange
   :members:

Experimental evidence (schema 2.0)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use an independently verified tone list where available. Omit it to
request exploratory peak matching. Supply expected_step_db only for
an isolated pair of occupied channels. The original report remains
available as baseline with its own status and bin count.

.. code-block:: python

   from raven_pnm import SpectrumAnalysis
   from raven_pnm.sid import Context, analyze_evidence

   capture = SpectrumAnalysis.from_file("polynomial.bin")
   evidence = analyze_evidence(capture, context=Context(carriers_hz=(64000000, 72000000)))
   for finding in evidence.findings:
       print(finding.shape, finding.ranges, finding.change_db, finding.limitation)
   analysis_json = evidence.to_json()

.. autofunction:: raven_pnm.sid.analyze_evidence

.. autoclass:: raven_pnm.sid.Context
   :members:

.. autoclass:: raven_pnm.sid.Band
   :members:

.. autoclass:: raven_pnm.sid.Evidence
   :members:

.. autoclass:: raven_pnm.sid.Finding
   :members:

.. autoclass:: raven_pnm.sid.Transition
   :members:
