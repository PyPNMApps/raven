/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick

// Explicit offline native check: --cmts-rxmer-smoke DIRECTORY_URL NEW_EXPORT_URL OUTPUT_PREFIX.
// Uses the curated mixed synthetic collection, actual workers, charts, reports and exports.
Timer {
    id: smoke
    required property var service
    required property var downstreamService
    required property var workspace
    required property var applicationWindow
    required property var navigation
    required property var reportDialog
    required property var errorDialog
    required property var theme
    required property Item surface
    readonly property int argumentIndex: Qt.application.arguments.indexOf("--cmts-rxmer-smoke")
    readonly property string input: Qt.application.arguments[argumentIndex+1] || ""
    property int stage: 0
    property int ticks: 0
    property string savedDownstreamMetadata: ""
    property string savedDownstreamCatalog: ""
    property string savedCatalog: ""
    property string savedView: ""
    property int groupId: -1
    interval: 100; repeat: true; running: argumentIndex>=0
    function fail(message) {console.error("CMTS_RXMER_SMOKE_FAILED: "+message);stop();Qt.exit(1)}
    function snapshot(suffix,next) {
        stop()
        if (!surface.grabToImage(function(frame) {
            if (!frame.saveToFile(Qt.application.arguments[argumentIndex+3]+suffix)) {smoke.fail("Could not save native frame");return}
            stage=next;start()
        })) fail("Could not request native frame")
    }
    onTriggered: {
        ticks++
        if (ticks>600) {fail("Timed out");return}
        if (stage!==17 && service.rxmer_collection_error.length>0) {fail(service.rxmer_collection_error);return}
        if (stage===0) {
            if (Qt.application.arguments.length<argumentIndex+4) {fail("Missing arguments");return}
            downstreamService.open_file(input+"/wrong-source-pnn4.bin")
            stage=1
        } else if (stage===1 && downstreamService.loaded && !downstreamService.busy) {
            downstreamService.import_rxmer_collection(input+"/wrong-source-pnn4.bin")
            stage=2
        } else if (stage===2 && !downstreamService.rxmer_collection_busy) {
            if (JSON.parse(downstreamService.rxmer_collection_catalog).accepted_count!==1) {fail("No downstream control session");return}
            savedDownstreamMetadata=downstreamService.metadata_json
            savedDownstreamCatalog=downstreamService.rxmer_collection_catalog
            applicationWindow.selectWorkspace("cmts-rxmer")
            navigation.showCmtsCollections()
            theme.preference=1
            service.import_cmts_rxmer_collection(input+"/z-first.bin")
            service.cancel_rxmer_collection()
            service.import_cmts_rxmer_collection(input)
            stage=3
        } else if (stage===3 && !service.rxmer_collection_busy) {
            const catalog=JSON.parse(service.rxmer_collection_catalog)
            if (catalog.accepted_count!==6 || catalog.groups.length!==3 || catalog.duplicate_count!==1 || catalog.skipped_count!==2) {fail("Incorrect import/stale publication");return}
            const group=catalog.groups.find(function(value){return value.ccap_id==="synthetic-ccap.invalid" && value.sample_count===3800})
            if (!group || group.capture_count!==4 || group.if_index!==16909060) {fail("Incorrect upstream grouping");return}
            workspace.closeDialogs()
            groupId=group.id
            workspace.selectGroup(group.mac_address,group.id)
            stage=4
        } else if (stage===4 && !service.rxmer_collection_busy && JSON.parse(service.rxmer_collection_view).group) {
            const view=JSON.parse(service.rxmer_collection_view)
            if (view.capture_count!==4 || view.total!==3800 || view.points.length>1024 || view.group.channel_id!==undefined) {fail("Incorrect full overview/identity");return}
            service.show_rxmer_collection_range(50,101)
            stage=5
        } else if (stage===5) {
            const zoom=JSON.parse(service.rxmer_collection_view)
            if (zoom.start!==50 || zoom.count!==101 || !zoom.points.some(function(point){return point.sample_index===70 && point.value===null})) {fail("Zoom lost original indices/gap");return}
            service.show_rxmer_collection_range(0,3800)
            stage=6
        } else if (stage===6) {
            snapshot("-min-avg-max-dark.png",7)
        } else if (stage===7) {
            theme.preference=2;stage=8
        } else if (stage===8) {
            snapshot("-min-avg-max-light.png",9)
        } else if (stage===9) {
            applicationWindow.openEngineeringReport()
            if (!reportDialog.visible) {fail("Local report did not open");return}
            reportDialog.close()
            const report=JSON.parse(service.engineering_report("cmts-rxmer-collection"))
            if (report.prepared_question_id!=="cmts-upstream-rxmer-collection" || report.prepared_question_version!=="1.0") {fail("Missing report/prepared question");return}
            service.export_rxmer_collection(Qt.application.arguments[argumentIndex+2])
            stage=10
        } else if (stage===10 && !service.rxmer_collection_busy) {
            applicationWindow.cmtsPlaybackSelected=true
            stage=11
        } else if (stage===11 && JSON.parse(service.rxmer_collection_view).frame_index===0) {
            workspace.showFrame(3)
            theme.preference=1
            stage=12
        } else if (stage===12) {
            const frame=JSON.parse(service.rxmer_collection_view)
            if (frame.frame_index!==3 || frame.capture_epoch!==1800000090 || frame.frame_count!==4 || frame.average_mer_db===null) {fail("Playback time ordering failed");return}
            snapshot("-playback-dark.png",13)
        } else if (stage===13) {
            theme.preference=2;stage=14
        } else if (stage===14) {
            snapshot("-playback-light.png",15)
        } else if (stage===15) {
            service.export_rxmer_collection(Qt.application.arguments[argumentIndex+2]+".frame.json")
            stage=16
        } else if (stage===16 && !service.rxmer_collection_busy) {
            savedCatalog=service.rxmer_collection_catalog
            savedView=service.rxmer_collection_view
            service.import_cmts_rxmer_collection(input+"/wrong-source-pnn4.bin")
            stage=17
        } else if (stage===17 && !service.rxmer_collection_busy && service.rxmer_collection_error.length>0) {
            if (service.rxmer_collection_catalog!==savedCatalog || service.rxmer_collection_view!==savedView) {fail("Bad replacement discarded the prior session");return}
            errorDialog.close()
            service.rxmer_collection_error=""
            if (downstreamService.metadata_json!==savedDownstreamMetadata || downstreamService.rxmer_collection_catalog!==savedDownstreamCatalog) {fail("Upstream work changed downstream state");return}
            console.log("CMTS_RXMER_SMOKE_OK")
            stop();Qt.quit()
        }
    }
}
