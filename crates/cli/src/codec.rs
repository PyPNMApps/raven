/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Explicit lossless conversion operations; ordinary analysis output is unchanged.
use super::{Arguments, Failure, DECODE_ERROR, USAGE_ERROR};
use pnm::pnm::codec::{CodecDocument, CodecLimits};
use std::{io::Write, path::Path};

#[derive(Clone, Copy)]
pub(super) enum Operation {
    Decode,
    Encode,
}
/// Converts a selected capture or lossless document, preserving no-overwrite publication.
/// # Arguments
/// * `operation` - Explicit codec direction, independent of ordinary analysis options.
/// * `input`, `bytes`, `arguments` - Selected original path, bounded bytes and output selection.
/// # Returns
/// Successful text or byte publication without changing existing inputs/outputs.
/// # Errors
/// Propagates native codec/UTF-8/I/O errors and rejects mixed analysis/codec options.
pub(super) fn run(
    operation: Operation,
    input: &Path,
    bytes: &[u8],
    arguments: &Arguments,
) -> Result<(), Failure> {
    if arguments.header_only || arguments.analysis.enabled || arguments.pre_eq.correction.is_some()
    {
        return Err(Failure(
            USAGE_ERROR,
            "codec and analysis/header options cannot be combined".into(),
        ));
    }
    let limits = CodecLimits::default();
    let output = match operation {
        Operation::Decode => CodecDocument::from_bytes(bytes, limits)?
            .to_json(limits)?
            .into_bytes(),
        Operation::Encode => CodecDocument::from_json(
            std::str::from_utf8(bytes)
                .map_err(|_| Failure(DECODE_ERROR, "codec input must be UTF-8 JSON".into()))?,
            limits,
        )?
        .to_bytes(limits)?,
    };
    if arguments.stdout {
        let mut stdout = std::io::stdout().lock();
        stdout.write_all(&output)?;
        if matches!(operation, Operation::Decode) {
            stdout.write_all(b"\n")?;
        }
        stdout.flush()?;
    } else {
        let destination = arguments.output.clone().unwrap_or_else(|| {
            input.with_extension(if matches!(operation, Operation::Encode) {
                "bin"
            } else {
                "codec.json"
            })
        });
        if matches!(operation, Operation::Encode) {
            super::output::save_binary(&destination, &output)?;
        } else {
            super::output::save(&destination, &output)?;
        }
        eprintln!("Wrote {}", destination.display());
    }
    Ok(())
}
