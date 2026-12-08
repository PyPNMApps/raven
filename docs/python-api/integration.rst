Inspect a capture
=================

Download the `CMTS golden binary <../../../tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin>`_
alongside the `standalone example <../../../bindings/python/examples/inspect_capture.py>`_.
Run the example with the Python interpreter from your installed environment.
The example reports a source offset for malformed inputs and retains valid zero readings.

.. code-block:: python

   from raven_pnm import CmtsUsOfdmaRxMer, CodecDocument, PnmFile

   capture = PnmFile.from_file("golden.bin")
   measurement = capture.decode()
   if isinstance(measurement, CmtsUsOfdmaRxMer):
       print(measurement.statistics["arithmetic_mean_db"])  # 21.875 dB
   text = capture.to_codec().to_json()
   assert CodecDocument.from_json(text).to_bytes() == capture.original_bytes()

Use :class:`raven_pnm.DsChannelEstimation` and :class:`raven_pnm.UsOfdmaPreEq`
for complex samples. :class:`raven_pnm.DsFecSummary` exposes captured interval
counters. The `integration guide <../../../bindings/python/README.md>`_ covers
bounded pages, memory ownership, JSON export, error handling and optional NumPy.
