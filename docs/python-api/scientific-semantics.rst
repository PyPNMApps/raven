Scientific conventions and capabilities
=======================================

* **RxMER** — preserve physical carrier indices, frequencies in Hz, original
  quarter-dB codes and unavailable readings. The `CMTS reference <../../reference/cmts-upstream-rxmer/api.md>`_
  explains which carriers contribute to native dB statistics.
* **Channel estimation** — complex I/Q, magnitude relative to unit amplitude,
  unwrapped phase, delay in seconds, gaps and the frequency grid are defined in
  the `channel response reference <../../development/channel-estimation-collections.md>`_.
  Temporal analysis has a different public surface from single-capture records.
* **Pre-equalization** — current and last-update files use different fixed-point
  formats. Read the `format and analysis contracts <../../reference/formats.md>`_
  before interpreting a coefficient or predicting an applied change.
* **FEC** — measured profile counters come from capture intervals. Downstream
  profile and upstream IUC simulations run in MERLIN-backed application adapters.
  See the `availability matrix <../../reference/api-capabilities.md>`_ for the
  interfaces, BER coverage and exclusions.
* **Representations** — measurement JSON exposes engineering data. The
  `lossless codec contract <../../reference/pnm-codec.md>`_ preserves original
  codes for reconstruction.

The `Rust integration and Rustdoc guide <../../development/rust.md>`_
covers crate paths, features and generation of the independent Rust reference.
