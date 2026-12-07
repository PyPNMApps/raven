/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import "../../common/charts"

// Upstream ownership and backend binding; charts/import controls stay shared.
RxMerCollectionView {
    id: workspace
    required property var service
    upstream: true
    catalog: JSON.parse(service.rxmer_collection_catalog)
    viewport: JSON.parse(service.rxmer_collection_view)
    working: service.rxmer_collection_busy
    onFrameRequested: (group,frame,start,count) => service.show_rxmer_frame(group,frame,start,count)
    onCancelImport: service.cancel_rxmer_collection()
    onGroupRequested: group => service.select_rxmer_group(group)
    onRangeRequested: (start,count) => service.show_rxmer_collection_range(start,count)
}
