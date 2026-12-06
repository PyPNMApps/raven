/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: Apache-2.0
 */
//! Real executable codec directions and safe exact-byte output.
use std::{fs, process::Command};
#[test]
fn codec_output_is_binary_exact_and_never_overwrites() {
    let directory = std::env::temp_dir().join(format!("raven-codec-cli-{}", std::process::id()));
    fs::create_dir(&directory).unwrap();
    let input = directory.join("input.bin");
    fs::write(&input, pnm_fixtures::CODEC_CMTS).unwrap();
    let text = Command::new(env!("CARGO_BIN_EXE_pnm-decode"))
        .args(["--codec-json", "--stdout"])
        .arg(&input)
        .output()
        .unwrap();
    assert!(
        text.status.success(),
        "{}",
        String::from_utf8_lossy(&text.stderr)
    );
    let json = directory.join("document.json");
    fs::write(&json, text.stdout).unwrap();
    let output = directory.join("output.bin");
    let run = || {
        Command::new(env!("CARGO_BIN_EXE_pnm-decode"))
            .arg("--encode-codec")
            .arg(&json)
            .arg("--output")
            .arg(&output)
            .output()
            .unwrap()
    };
    assert!(run().status.success());
    assert_eq!(fs::read(&output).unwrap(), pnm_fixtures::CODEC_CMTS);
    assert!(!run().status.success());
    assert_eq!(fs::read(&output).unwrap(), pnm_fixtures::CODEC_CMTS);
    let stdout = Command::new(env!("CARGO_BIN_EXE_pnm-decode"))
        .arg("--encode-codec")
        .arg(&json)
        .arg("--stdout")
        .output()
        .unwrap();
    assert!(stdout.status.success());
    assert_eq!(stdout.stdout, pnm_fixtures::CODEC_CMTS);
    fs::remove_dir_all(directory).unwrap();
}
#[test]
fn codec_options_reject_mixed_modes() {
    for args in [
        ["--codec-json", "--header-only"],
        ["--codec-json", "--encode-codec"],
    ] {
        let result = Command::new(env!("CARGO_BIN_EXE_pnm-decode"))
            .args(args)
            .arg(concat!(
                env!("CARGO_MANIFEST_DIR"),
                "/../../tests/fixtures/pypnm/tests/files/rxmer.bin"
            ))
            .output()
            .unwrap();
        assert_eq!(result.status.code(), Some(2));
    }
}
