/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Coherent synthetic upstream captures, encoded only by the authoritative core codec.
mod upstream_collection;
use pnm::pnm::{
    codec::{model::*, CodecDocument, CodecLimits},
    parser::pnm_header::PnmFormatVersion,
};
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::{fs, path::PathBuf};

const FFT_SIZE: usize = 4096;
const CARRIERS: usize = 3800;
const FIRST_INDEX: u16 = 148;
const ZERO_HZ: u32 = 10_000_000;
const SPACING_KHZ: u8 = 25;
const EPOCH: u32 = 1_800_000_000;
const SEED: u32 = 0x36_00_07_50;
const CM_MAC: [u8; 6] = [0, 0xca, 0, 0, 0, 1];
const IF_INDEX: u32 = 0x01020304;

#[derive(Serialize)]
struct FixtureRecord {
    path: String,
    pnm_type: &'static str,
    major: u8,
    minor: u8,
    capture_time: u32,
    byte_count: usize,
    sha256: String,
    expected: &'static str,
}
#[derive(Serialize)]
struct DatasetGrid {
    fft_size: usize,
    sampling_rate_hz: u32,
    zero_frequency_hz: u32,
    first_subcarrier_index: u16,
    last_subcarrier_index: u16,
    spacing_khz: u8,
    active_carriers: usize,
    first_frequency_hz: u32,
    last_frequency_hz: u32,
    occupied_bandwidth_hz: u32,
}
#[derive(Serialize)]
struct StatisticsTarget {
    arithmetic_mean_db: f64,
    population_standard_deviation_db: f64,
    raw_center: u8,
    raw_squared_offset_sum: u32,
    histogram_counts_by_absolute_offset: [usize; 11],
    quantization_db: f64,
}
#[derive(Serialize)]
struct SpecReference {
    document: &'static str,
    location: &'static str,
    evidence_kind: &'static str,
    source_sha256: &'static str,
}
#[derive(Serialize)]
struct DatasetManifest {
    schema_version: u8,
    dataset_id: &'static str,
    source: &'static str,
    generation_seed: u32,
    generator: &'static str,
    cm_mac_address: &'static str,
    cmts_mac_address: &'static str,
    ccap_id: &'static str,
    cm_channel_id: u8,
    cmts_if_index: u32,
    association: &'static str,
    rpd_id: &'static str,
    rpd_port: u8,
    averages: u16,
    pre_eq_raw: u8,
    pre_eq_interpretation: &'static str,
    grid: DatasetGrid,
    statistics: StatisticsTarget,
    coefficient_response: &'static str,
    specifications: Vec<SpecReference>,
    files: Vec<FixtureRecord>,
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut arguments = std::env::args_os().skip(1);
    let requested = PathBuf::from(
        arguments
            .next()
            .ok_or("Supply a NEW directory under local/")?,
    );
    let collection = match arguments.next() {
        None => false,
        Some(option) if option == "--collection" => true,
        _ => return Err("Use an output directory, optionally followed by --collection".into()),
    };
    if arguments.next().is_some() {
        return Err("Too many fixture generator arguments".into());
    }
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../..")
        .canonicalize()?;
    let parent = requested
        .parent()
        .ok_or("Supply an output parent")?
        .canonicalize()?;
    if !parent.starts_with(root.join("local")) {
        return Err("Output must be a new directory inside this checkout's local/".into());
    }
    let output = parent.join(requested.file_name().ok_or("Supply a directory name")?);
    fs::create_dir(&output)?;
    if collection {
        return upstream_collection::generate(&output);
    }
    let counts = [498, 479, 404, 307, 216, 122, 68, 33, 11, 7, 4];
    let mut raw_mer = Vec::with_capacity(CARRIERS);
    for (offset, count) in counts.into_iter().enumerate() {
        for _ in 0..count {
            raw_mer.push(144 - offset as u8);
            if offset != 0 {
                raw_mer.push(144 + offset as u8);
            }
        }
    }
    pnm_fixtures::generation::shuffle_samples(&mut raw_mer, SEED);
    let mut ccap = vec![0; 256];
    let name = b"synthetic-ccap.invalid";
    ccap[..name.len()].copy_from_slice(name);
    let rxmer = document(
        105,
        2,
        EPOCH,
        MeasurementFields::Cmts(CmtsFields {
            if_index: IF_INDEX,
            ccap_id_raw: ccap,
            rpd_id: [0; 6],
            rpd_port: 0,
            cm_mac_address: CM_MAC,
            averages: 25,
            pre_eq_raw: 1,
            zero_frequency_hz: ZERO_HZ,
            first_subcarrier_index: FIRST_INDEX,
            spacing_khz: SPACING_KHZ,
            raw_samples: raw_mer,
        }),
    );
    let mut files = vec![write_fixture(&output,"rxmer-baseline.bin",&rxmer,"3800 valid quarter-dB samples; mean 36 dB; population SD 0.75 dB; no intentional frequency tilt/notch")?];
    for (filename, current, varied, timestamp, expected) in [
        ("pre-eq-a-current.bin",true,false,EPOCH,"Unity correction, exact S2.13 [8192,0] on every carrier"),
        ("pre-eq-b-current.bin",true,true,EPOCH+8,"Controlled inverse two-tap correction in S2.13; not measured channel distortion"),
        ("pre-eq-b-last-update.bin",false,true,EPOCH+8,"Separate PNN7 S1.14 absolute Set example, newer than A by 8 seconds; mode is not encoded in PNM"),
    ] {
        let samples = GridSamples { grid: CarrierGrid {channel_id:5,mac_address:CM_MAC,zero_frequency_hz:ZERO_HZ,first_subcarrier_index:FIRST_INDEX,spacing_khz:SPACING_KHZ}, raw_samples: coefficients(if current {8192.0} else {16384.0},varied) };
        let fields = UpstreamFields {samples,cmts_mac_address:CM_MAC};
        let kind = if current {MeasurementFields::UpstreamCurrent(fields)} else {MeasurementFields::UpstreamLast(fields)};
        let capture = document(if current {6} else {7},1,timestamp,kind);
        files.push(write_fixture(&output,filename,&capture,expected)?);
    }
    let manifest = DatasetManifest {
        schema_version:1,dataset_id:"upstream-4k-25khz-36db-v1",source:"Synthetic, deterministic Rust generation; no customer data or real-device interoperability claim",generation_seed:SEED,
        generator:"apps/viewer/examples/upstream_fixtures.rs",cm_mac_address:"00:ca:00:00:00:01",cmts_mac_address:"00:ca:00:00:00:01",ccap_id:"synthetic-ccap.invalid",cm_channel_id:5,cmts_if_index:IF_INDEX,
        association:"Explicit synthetic dataset mapping only: CM channel 5 is NOT equated with CMTS ifIndex; CCAP FQDN does not encode CMTS MAC",rpd_id:"00:00:00:00:00:00",rpd_port:0,averages:25,pre_eq_raw:1,pre_eq_interpretation:"Preserved raw code only; no unverified Boolean/measurement-plane inference",
        grid:DatasetGrid {fft_size:FFT_SIZE,sampling_rate_hz:102_400_000,zero_frequency_hz:ZERO_HZ,first_subcarrier_index:FIRST_INDEX,last_subcarrier_index:3947,spacing_khz:SPACING_KHZ,active_carriers:CARRIERS,first_frequency_hz:13_700_000,last_frequency_hz:108_675_000,occupied_bandwidth_hz:95_000_000},
        statistics:StatisticsTarget {arithmetic_mean_db:36.0,population_standard_deviation_db:0.75,raw_center:144,raw_squared_offset_sum:34200,histogram_counts_by_absolute_offset:counts,quantization_db:0.25},
        coefficient_response:"A=1; B[k]=1/(1+0.08*exp(-j*2*pi*3*k/4096)), physical k=148..3947; quantize I/Q to nearest encoded step without padding/interpolation; PNN7 is separate S1.14 Set example",
        specifications:vec![
            SpecReference {document:"CM-SP-PHYv3.1-I20-230419",location:"7.2.5.3; 7.3.2 Table 7, PDF pages 47-48",evidence_kind:"Clear local layout-preserving text; no new rendered-PDF claim",source_sha256:"9b3baf641c7fb4309f2999c908d605545a443e6b2d14de73a31a5521d1dc0bb4"},
            SpecReference {document:"CM-SP-CM-OSSIv3.1-I27-250219",location:"D.2.13 Tables 77/78, PDF pages 189-191; S1.14/S2.13",evidence_kind:"Clear local text extract; existing core codec field evidence reused",source_sha256:"c751aabcfd26b2c1a2748f6273dbc92510d8cc0f1695b31e1560e52e251be33e"},
            SpecReference {document:"CM-SP-CCAP-OSSIv3.1-I18-200610",location:"7.3.2.5; 7.3.5.5 Table 410",evidence_kind:"Existing reviewed PDF/codec evidence; not CM-OSSI authority for CMTS layout",source_sha256:"a74611960b377d8f23e9d9929af6c272c671164eba858a087432e7ce66c0d0aa"}
        ],files,
    };
    fs::write(
        output.join("manifest.json"),
        serde_json::to_string_pretty(&manifest)? + "\n",
    )?;
    println!(
        "Generated synthetic upstream foundation at {}",
        output.display()
    );
    Ok(())
}

fn document(code: u8, major: u8, timestamp: u32, measurement: MeasurementFields) -> CodecDocument {
    CodecDocument {
        schema_version: 1,
        header: CodecHeader {
            signature: [b'P', b'N', b'N', code],
            format_version: PnmFormatVersion { major, minor: 0 },
            capture_time: Some(timestamp),
        },
        measurement,
    }
}

fn coefficients(scale: f64, varied: bool) -> EncodedSamples {
    let mut raw_iq = Vec::with_capacity(CARRIERS * 4);
    for index in 0..CARRIERS {
        let phase = std::f64::consts::TAU * 3.0 * (usize::from(FIRST_INDEX) + index) as f64
            / FFT_SIZE as f64;
        let (real, imaginary) = if varied {
            let channel_real = 1.0 + 0.08 * phase.cos();
            let channel_imaginary = -0.08 * phase.sin();
            let power = channel_real * channel_real + channel_imaginary * channel_imaginary;
            (channel_real / power, -channel_imaginary / power)
        } else {
            (1.0, 0.0)
        };
        for coefficient in [real, imaginary] {
            let encoded = (coefficient * scale).round();
            assert!(encoded >= f64::from(i16::MIN) && encoded <= f64::from(i16::MAX));
            raw_iq.extend_from_slice(&(encoded as i16).to_be_bytes());
        }
    }
    raw_iq
}

fn write_fixture(
    output: &std::path::Path,
    name: &str,
    capture: &CodecDocument,
    expected: &'static str,
) -> Result<FixtureRecord, Box<dyn std::error::Error>> {
    let bytes = capture.to_bytes(CodecLimits::default())?;
    let sha256 = format!("{:x}", Sha256::digest(&bytes));
    fs::write(output.join(name), &bytes)?;
    Ok(FixtureRecord {
        path: name.into(),
        pnm_type: capture.measurement.file_type(),
        major: capture.header.format_version.major,
        minor: capture.header.format_version.minor,
        capture_time: capture
            .header
            .capture_time
            .ok_or("Synthetic capture requires time")?,
        byte_count: bytes.len(),
        sha256,
        expected,
    })
}
