/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
use cxx_qt_build::{CxxQtBuilder, QmlModule};

/// Embeds the release label maintained by the MERLIN pin updater.
fn merlin_release() {
    const SOURCE: &str = include_str!("../../LICENSES/merlin/SOURCE.txt");
    println!("cargo:rerun-if-changed=../../LICENSES/merlin/SOURCE.txt");
    let tag = SOURCE
        .lines()
        .find_map(|line| line.strip_prefix("Tag: "))
        .expect("MERLIN provenance must specify its release tag");
    println!("cargo:rustc-env=RAVEN_MERLIN_TAG={tag}");
}

/// Compiles the branded Windows shell icon into the GUI executable.
///
/// Uses the active Windows SDK resource compiler without changing PATH or
/// adding a runtime dependency. The resource is linked only into the GUI binary.
///
/// # Panics
/// Terminates the build if required paths or the resource compiler are missing.
fn windows_icon() {
    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() != Ok("windows") {
        return;
    }
    let manifest = std::path::PathBuf::from(std::env::var_os("CARGO_MANIFEST_DIR").unwrap());
    let root = manifest.parent().and_then(std::path::Path::parent).unwrap();
    let icon = root.join("packaging/windows/raven.ico");
    println!("cargo:rerun-if-changed={}", icon.display());
    let output = std::path::PathBuf::from(std::env::var_os("OUT_DIR").unwrap());
    let source = output.join("viewer-icon.rc");
    let resource = output.join("viewer-icon.res");
    let icon_path = icon
        .to_str()
        .expect("Icon path must be UTF-8")
        .replace('\\', "/");
    std::fs::write(
        &source,
        format!("#pragma code_page(65001)\n1 ICON \"{icon_path}\"\n"),
    )
    .unwrap();
    let status = std::process::Command::new("rc.exe")
        .arg("/nologo")
        .arg("/fo")
        .arg(&resource)
        .arg(&source)
        .status()
        .expect("Windows SDK rc.exe is required to embed the application icon");
    assert!(status.success(), "Windows icon resource compilation failed");
    println!("cargo:rustc-link-arg-bin=raven={}", resource.display());
}
/// Compiles branding resources while tracking only real source paths.
///
/// The pinned qt-build-utils resource-list helper includes its trailing blank
/// line. Passing that empty path to Cargo watches the entire crate, including
/// generated outputs, and repeatedly invalidates otherwise unchanged builds.
/// Keep the same rcc compiler and resource aliases without modifying the SDK.
///
/// # Returns
/// Generated C++ resource source, whose initializer must be linked directly.
///
/// # Panics
/// Stops the build if Qt tools or any resource input cannot be read/compiled.
fn branding_resources() -> std::path::PathBuf {
    let mut qt = qt_build_utils::QtBuild::new(vec!["Core".into()])
        .expect("Could not find Qt for branding resources");
    println!("cargo::rerun-if-changed=branding.qrc");
    println!("cargo::rerun-if-changed=src/branding.h");
    for resource in qt.qrc_list(&"branding.qrc") {
        if !resource.as_os_str().is_empty() {
            println!("cargo::rerun-if-changed={}", resource.display());
        }
    }
    qt.qrc(&"branding.qrc")
}

/// Compiles the Qt bridge and embeds the local QML interface.
///
/// Links the system Qt Quick renderer; no WebView assets are included.
fn main() {
    merlin_release();
    windows_icon();
    let branding = branding_resources();
    CxxQtBuilder::new()
        .cc_builder(|builder| {
            let mut resource_builder = builder.clone();
            resource_builder.cpp(true).std("c++17").file(&branding);

            // Link the object directly so its resource initializer runs before
            // QML loads images, even when no Rust symbol references the object.
            for object in resource_builder.compile_intermediates() {
                println!("cargo::rustc-link-arg={}", object.display());
            }
            builder.include("src");
        })
        .qt_module("Network")
        .qt_module("Quick")
        .qt_module("QuickControls2")
        .qml_module(QmlModule {
            uri: "Pnm.Viewer",
            rust_files: &[
                "src/ai.rs",
                "src/reports.rs",
                "src/backend.rs",
                "src/update.rs",
                "src/spectrum_collection.rs",
                "src/channel_estimation_collection.rs",
                "src/profile_performance.rs",
                "src/iuc_performance.rs",
            ],
            qml_files: &[
                "qml/Main.qml",
                "qml/shell/DirectionNavigation.qml",
                "qml/ai/AiAssistanceChip.qml",
                "qml/ai/AiServicesDialog.qml",
                "qml/ai/connection/AiProviderSettingsDialog.qml",
                "qml/ai/AiAnalysisDialog.qml",
                "qml/ai/AiTextPane.qml",
                "qml/ai/report/AiReportView.qml",
                "qml/ai/report/ReportBlocks.qml",
                "qml/ai/report/ReportMarkdown.qml",
                "qml/ai/report/ReportChart.qml",
                "qml/ai/report/ReportTable.qml",
                "qml/ai/report/ReportImage.qml",
                "qml/ai/report/ReportEvidence.qml",
                "qml/ai/report/ReportExpandable.qml",
                "qml/ai/report/ReportUnavailable.qml",
                "qml/ai/report/EngineeringReportDialog.qml",
                "qml/ai/report/ReportSmoke.qml",
                "qml/ai/AiSetupSmoke.qml",
                "qml/common/dialogs/AboutDialog.qml",
                "qml/shell/UpdateChip.qml",
                "qml/common/controls/Theme.qml",
                "qml/common/controls/ThemePalette.qml",
                "qml/common/controls/ThemeTextArea.qml",
                "qml/common/controls/ThemeTextField.qml",
                "qml/common/controls/ThemeComboBox.qml",
                "qml/common/dialogs/ChartSettingsDialog.qml",
                "qml/common/controls/ThemeButton.qml",
                "qml/common/controls/ThemeCheckBox.qml",
                "qml/upstream/pre-eq/PreEqComparisonSidebar.qml",
                "qml/common/dialogs/FileErrorDialog.qml",
                "qml/common/charts/RxMerCollectionView.qml",
                "qml/upstream/rxmer/CmtsRxMerWorkspace.qml",
                "qml/upstream/iuc-performance/CmtsReceiverSettingsDialog.qml",
                "qml/upstream/iuc-performance/IucFecResultsDialog.qml",
                "qml/upstream/iuc-performance/IucPerformanceWorkspace.qml",
                "qml/upstream/iuc-performance/IucPerformanceSmoke.qml",
                "qml/upstream/rxmer/CmtsRxMerSmoke.qml",
                "qml/common/controls/RxMerPlaybackControls.qml",
                "qml/common/controls/RxMerCollectionTree.qml",
                "qml/common/controls/MetadataChip.qml",
                "qml/upstream/pre-eq/PreEqComparisonChart.qml",
                "qml/upstream/pre-eq/PreEqComparisonView.qml",
                "qml/common/charts/MeasurementChart.qml",
                "qml/spectrum/SpectrumControls.qml",
                "qml/spectrum/SidPanel.qml",
                "qml/spectrum/SpectrumCollectionView.qml",
                "qml/downstream/channel-estimation/ChannelEstimationCollectionView.qml",
                "qml/downstream/channel-estimation/ChannelEstimationCollectionSmoke.qml",
                "qml/upstream/pre-eq/PreEqWorkspace.qml",
                "qml/downstream/fec-performance/OfdmProfileWorkspace.qml",
                "qml/downstream/fec-performance/OfdmProfileSmoke.qml",
                "qml/downstream/fec-performance/OfdmProfileInputDialog.qml",
                "qml/downstream/fec-performance/OfdmFecResultsDialog.qml",
                "qml/spectrum/SpectrumTools.qml",
                "qml/common/controls/SpectrumPowerChip.qml",
                "qml/common/charts/IqScatterChart.qml",
                "qml/downstream/rxmer/RxMerBitLoadingDialog.qml",
                "qml/downstream/rxmer/RxMerBitLoadingChart.qml",
                "qml/downstream/constellation/ConstellationChart.qml",
                "qml/downstream/constellation/ConstellationMerOverlay.qml",
                "qml/downstream/histogram/HistogramChart.qml",
                "qml/downstream/fec-performance/FecSummaryChart.qml",
                "qml/common/controls/PanelToggle.qml",
                "qml/shell/SmokeTest.qml",
                "qml/common/controls/CaptureDropArea.qml",
                "qml/downstream/modulation-profile/ModulationControls.qml",
                "qml/common/controls/MeasurementToggle.qml",
                "qml/downstream/modulation-profile/ProfileBandwidth.qml",
            ],
            ..Default::default()
        })
        .build();
}
