/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
//! Reused scanner/presentation/export/report behavior with upstream source identities.
use sha2::{Digest, Sha256};
use std::{
    fs,
    io::Write,
    path::{Path, PathBuf},
    sync::atomic::AtomicBool,
};
use viewer::measurements::rxmer::{
    collection::{
        session::{CollectionKind, Session, SessionResult},
        upstream, ImportLimits,
    },
    RxMerAnalysisRequest,
};
fn captures() -> PathBuf {
    Path::new(pnm_fixtures::CMTS_RXMER_COLLECTION_DIRECTORY).join("captures")
}
fn scan() -> upstream::Collection {
    upstream::Collection::scan(
        &captures(),
        ImportLimits::default(),
        &AtomicBool::new(false),
    )
    .unwrap()
}
fn main_group(collection: &upstream::Collection) -> usize {
    collection
        .catalog
        .groups
        .iter()
        .find(|group| {
            group.key.ccap_id == "synthetic-ccap.invalid" && group.key.sample_count == 3800
        })
        .unwrap()
        .id
}

#[test]
fn binary_headers_isolate_source_and_grid_and_deduplicate_before_aggregation() {
    let collection = scan();
    assert_eq!(collection.catalog.accepted_count, 6);
    assert_eq!(collection.catalog.duplicate_count, 1);
    assert_eq!(collection.catalog.skipped_count, 2);
    assert_eq!(collection.catalog.groups.len(), 3);
    let group = main_group(&collection);
    let result = collection.aggregate(group).unwrap();
    assert_eq!(result.sources.len(), 4);
    assert_eq!(result.sources[0].capture_time, 1_800_000_000);
    assert_eq!(result.sources[3].capture_time, 1_800_000_090);
    assert_eq!(result.group.if_index, 16_909_060);
    for source in &result.sources {
        let name = Path::new(&source.name).file_name().unwrap();
        assert_eq!(
            source.source_sha256,
            format!(
                "{:x}",
                Sha256::digest(fs::read(captures().join(name)).unwrap())
            )
        );
    }
    assert!(collection.aggregate(usize::MAX).is_err());
    let single = upstream::Collection::scan(
        &captures().join("z-first.bin"),
        ImportLimits::default(),
        &AtomicBool::new(false),
    )
    .unwrap();
    assert_eq!(single.catalog.accepted_count, 1);
}

#[test]
fn zoom_playback_full_raw_export_and_offline_report_share_the_existing_owners() {
    let collection = scan();
    let group = main_group(&collection);
    let session = Session::scan(
        CollectionKind::CmtsUpstream,
        &captures(),
        ImportLimits::default(),
        &AtomicBool::new(false),
    )
    .unwrap();
    let result = session.aggregate(group).unwrap();
    let full = result.viewport(0, result.sample_count()).unwrap();
    assert!(full["points"].as_array().unwrap().len() <= 1024);
    let zoom = result.viewport(50, 101).unwrap();
    assert_eq!(zoom["points"].as_array().unwrap().len(), 101);
    assert!(zoom["points"]
        .as_array()
        .unwrap()
        .iter()
        .any(|point| point["sample_index"] == 70 && point["value"].is_null()));
    let frame = session.frame(group, 3).unwrap();
    let play = frame.playback_viewport(group, 3, 4, 50, 101).unwrap();
    assert_eq!(play["capture_epoch"], 1_800_000_090);
    assert_eq!(play["frame_count"], 4);
    assert!(play.get("rxmer_statistics").is_none());
    assert!(session.frame(group, 4).is_err());
    assert!(result.viewport(3800, 1).is_err());
    assert!(result
        .analyze_average(0, 10, RxMerAnalysisRequest::default())
        .is_err());
    let directory = tempfile::tempdir().unwrap();
    let destination = directory.path().join("all.json");
    result.write_json_new(&destination).unwrap();
    assert!(result.write_json_new(&destination).is_err());
    let exported: serde_json::Value =
        serde_json::from_slice(&fs::read(destination).unwrap()).unwrap();
    assert_eq!(exported["points"].as_array().unwrap().len(), 3800);
    assert_eq!(
        exported["sources"][0]["raw_rxmer_quarter_db"]
            .as_array()
            .unwrap()
            .len(),
        3800
    );
    assert!(exported.get("Upstream").is_none());
    if let SessionResult::Upstream(native) = result {
        let report = viewer::reports::adapter::from_cmts_rxmer_collection(&native, 7).unwrap();
        assert_eq!(
            report["prepared_question_id"],
            "cmts-upstream-rxmer-collection"
        );
        assert_eq!(report["prepared_question_version"], "1.0");
        assert!(report["prepared_question"]
            .as_str()
            .unwrap()
            .contains("Do not infer IUC"));
        assert!(report.to_string().contains("source set sha256"));
    } else {
        panic!("upstream result required");
    }
}

#[test]
fn limits_cancellation_wrong_sources_and_corrupt_inputs_preserve_existing_session() {
    let existing = Session::scan(
        CollectionKind::CmtsUpstream,
        &captures(),
        ImportLimits::default(),
        &AtomicBool::new(false),
    )
    .unwrap();
    let before = existing.catalog_json().unwrap();
    for name in ["wrong-source-pnn4.bin", "truncated-pnn105.bin"] {
        assert!(Session::scan(
            CollectionKind::CmtsUpstream,
            &captures().join(name),
            ImportLimits::default(),
            &AtomicBool::new(false)
        )
        .is_err());
    }
    assert!(Session::scan(
        CollectionKind::Downstream,
        &captures().join("z-first.bin"),
        ImportLimits::default(),
        &AtomicBool::new(false)
    )
    .is_err());
    assert!(Session::scan(
        CollectionKind::CmtsUpstream,
        &captures(),
        ImportLimits::default(),
        &AtomicBool::new(true)
    )
    .is_err());
    assert!(Session::scan(
        CollectionKind::CmtsUpstream,
        &captures(),
        ImportLimits {
            max_samples: 10,
            ..Default::default()
        },
        &AtomicBool::new(false)
    )
    .is_err());
    assert!(Session::scan(
        CollectionKind::CmtsUpstream,
        &captures(),
        ImportLimits {
            max_entries: 1,
            ..Default::default()
        },
        &AtomicBool::new(false)
    )
    .is_err());
    assert_eq!(existing.catalog_json().unwrap(), before);
}

#[test]
fn tar_gzip_and_zip_import_use_the_shared_content_scanner() {
    let directory = tempfile::tempdir().unwrap();
    let mut builder = tar::Builder::new(Vec::new());
    for name in ["a-last.bin", "z-first.bin", "n-third.bin", "m-second.bin"] {
        let bytes = fs::read(captures().join(name)).unwrap();
        let mut header = tar::Header::new_gnu();
        header.set_size(bytes.len() as u64);
        header.set_mode(0o644);
        header.set_cksum();
        builder
            .append_data(&mut header, name, bytes.as_slice())
            .unwrap();
    }
    let tar = builder.into_inner().unwrap();
    let mut gzip = flate2::write::GzEncoder::new(Vec::new(), flate2::Compression::default());
    gzip.write_all(&tar).unwrap();
    let mut zip = zip::ZipWriter::new(std::io::Cursor::new(Vec::new()));
    zip.start_file("opaque.capture", zip::write::SimpleFileOptions::default())
        .unwrap();
    zip.write_all(&fs::read(captures().join("z-first.bin")).unwrap())
        .unwrap();
    let zip = zip.finish().unwrap().into_inner();
    for (name, bytes, expected) in [
        ("opaque.tar", tar, 4),
        ("opaque.tgz", gzip.finish().unwrap(), 4),
        ("opaque.zip", zip, 1),
    ] {
        let path = directory.path().join(name);
        fs::write(&path, bytes).unwrap();
        let imported =
            upstream::Collection::scan(&path, ImportLimits::default(), &AtomicBool::new(false))
                .unwrap();
        assert_eq!(imported.catalog.accepted_count, expected);
        assert_eq!(imported.catalog.groups.len(), 1);
    }
}
