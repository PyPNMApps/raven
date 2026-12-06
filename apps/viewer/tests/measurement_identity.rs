/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
use pnm::pnm::parser::measurement_identity::{CollectionPoint, RfDirection};
use viewer::capture::Capture;

#[test]
fn capture_routing_ignores_filenames_and_preserves_analysis_bytes() {
    for (bytes, direction, source) in [
        (
            pnm_fixtures::RXMER,
            RfDirection::Downstream,
            CollectionPoint::Cm,
        ),
        (
            pnm_fixtures::UPSTREAM_PRE_EQ,
            RfDirection::Upstream,
            CollectionPoint::Cm,
        ),
        (
            pnm_fixtures::UPSTREAM_PRE_EQ_LAST,
            RfDirection::Upstream,
            CollectionPoint::Cm,
        ),
        (
            pnm_fixtures::CODEC_CMTS,
            RfDirection::Upstream,
            CollectionPoint::Cmts,
        ),
        (
            pnm_fixtures::SPECTRUM,
            RfDirection::Neutral,
            CollectionPoint::Cm,
        ),
    ] {
        let capture = Capture::from_bytes(bytes.to_vec(), "misleading.ds.unknown".into()).unwrap();
        let before = capture.json().unwrap();
        let identity = capture.measurement_identity().unwrap();
        assert_eq!((identity.direction, identity.source), (direction, source));
        assert_eq!(capture.json().unwrap(), before);
    }
    assert!(Capture::from_bytes(b"not a PNM capture".to_vec(), "rxmer.bin".into()).is_err());
}
