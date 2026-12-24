/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Experimental analysis of one downstream PNN9 capture and an optional paired reference.
use pnm::pnm::{
    analysis::downstream::impairments::{
        evidence::{analyze, Context},
        Config,
    },
    parser::{cm_spectrum_analysis::CmSpectrumAnalysis, parse_limits::ParseLimits},
};
use std::{error::Error, io::Read, path::PathBuf};

fn read(path: PathBuf) -> std::io::Result<Vec<u8>> {
    let mut data = Vec::new();
    let max = 1_048_576;
    std::fs::File::open(path)?
        .take(max + 1)
        .read_to_end(&mut data)?;
    if data.len() > max as usize {
        return Err(std::io::Error::other("Capture exceeds example budget"));
    }
    Ok(data)
}
fn main() -> Result<(), Box<dyn Error>> {
    let mut args = std::env::args_os().skip(1).map(PathBuf::from);
    let capture = read(
        args.next()
            .ok_or("Supply PNN9, optional context JSON and optional reference")?,
    )?;
    let context = args
        .next()
        .map(read)
        .transpose()?
        .map(|bytes| serde_json::from_slice::<Context>(&bytes))
        .transpose()?
        .unwrap_or_default();
    let reference = args.next().map(read).transpose()?;
    if args.next().is_some() {
        return Err("Unexpected argument".into());
    }
    let spectrum = CmSpectrumAnalysis::parse(&capture, ParseLimits::default())?;
    let paired = reference
        .as_deref()
        .map(|b| CmSpectrumAnalysis::parse(b, ParseLimits::default()))
        .transpose()?;
    let report = analyze(
        &spectrum,
        None,
        paired.as_ref(),
        Config::default(),
        context,
        &std::sync::atomic::AtomicBool::new(false),
    )
    .map_err(|e| format!("{e:?}"))?;
    println!("{}", report.to_json()?);
    Ok(())
}
