# Technical reference

[Documentation index](../README.md) · [Developer guide](../development/README.md)

**[Scientific validation and reproducible calculations](scientific-validation.md)**

Use this section for contracts, units and mathematical interpretation. User
controls live in the [measurement guides](../ui/measurements.md); current module
ownership lives in the [developer guide](../development/README.md).

## File formats and decoding APIs

- [Capability matrix and scientific scope](api-capabilities.md) · [External Rust integration and Rustdoc](../development/rust.md#use-pnm-from-another-crate) · [Wheel installation, Python examples and generated reference](../../bindings/python/README.md#install-a-matching-wheel)
- [Supported formats, JSON fields, limits and evidence](formats.md)
- CMTS upstream OFDMA RxMER: [wire format](cmts-upstream-rxmer/format.md),
  [Rust API](cmts-upstream-rxmer/api.md), [validation and consumer contract](cmts-upstream-rxmer/validation.md)
- [Lossless binary codec](pnm-codec.md)
- [Optional Python decoding API](../../bindings/python/README.md)
- [CLI behavior](../cli/usage.md), [complete JSON and synthetic HEX examples](../cli/examples/README.md)
- [Core Rust examples](../../crates/core/examples/README.md)

## Analysis mathematics

- [Spectrum integration in dBmV, ENBW and 75 Ω](spectrum-power.md)
- [RxMER temporal Min/Avg/Max and grouping](rxmer-min-avg-max.md)
- [Standard spectrum temporal analysis](spectrum-collections.md)
- [Complex channel-estimation averaging and group delay](../development/channel-estimation-collections.md#complex-mean-before-group-delay)
- [QAM resources, decision geometry and MER/EVM](../development/qam-resources.md)

The latter two guides retain their established implementation locations.
Their design/evidence role is not improved by moving them merely for symmetry.
Math remains owned by the existing Rust/MERLIN implementation; docs do not add
an independent calculation or claim field validation.

## AI evidence contracts

- [Evidence schema v1](ai/evidence-v1.schema.json)
- [Response schema v1](ai/response-v1.schema.json)
- [Implementation and approval boundary](../development/ai-assistance.md)
- [Prepared questions](../development/ai-prepared-prompts.md)

Schemas, test vectors, source hashes and outcomes are protected records.
See the [validation catalog](../history/README.md#validation-evidence) for their
scope and the distinction between private specification evidence and public docs.
