/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../common/controls"

// Presentation-only navigation: opening folders never replaces capture/session state.
ColumnLayout {
    id: navigation
    required property Theme theme
    property bool busy: false
    property string activeDirection: "neutral"
    signal singleRequested()
    signal workspaceRequested(string name, bool playback)
    signal fecRequested()
    spacing: 8

    /** Reveal the validated Rust direction after a successful file replacement. */
    function reveal(direction) {
        if (direction === "downstream") downstream.checked = true
        else if (direction === "upstream") upstream.checked = true
        else shared.checked = true
    }
    /** Reveal the upstream collection tools for explicit workspace/test navigation. */
    function showCmtsCollections() {
        downstream.checked=false
        shared.checked=false
        upstream.checked=true
        cmtsRxmer.checked=true
    }
    /** Focus implemented upstream simulation tools without replacing any session. */
    function showIucPerformance() {
        downstream.checked=false
        shared.checked=false
        upstream.checked=true
        cmtsRxmer.checked=false
        preEq.checked=false
    }
    ToolButton {
        id: downstream
        objectName: "toggleDownstream"
        Accessible.name: "Downstream measurements"
        text: (checked ? "▾  " : "▸  ") + "Downstream"
        checkable: true; checked: false; Layout.fillWidth: true
        contentItem: Label { text: downstream.text; color: navigation.activeDirection === "downstream" ? navigation.theme.accent : navigation.theme.text; font.bold: true }
    }
    ColumnLayout {
        visible: downstream.checked
        Layout.fillWidth: true; Layout.leftMargin: 12
        Repeater {
            model: [
                {label:"Single Capture",name:"showSingleCapture"},
                {label:"RxMER · Single Capture",name:"showRxmerSingle"},
                {label:"Channel Estimation · Single",name:"showChannelEstimationSingle"},
                {label:"Modulation Profile",name:"showModulationProfile"},
                {label:"Constellation Display",name:"showConstellation"},
                {label:"Histogram",name:"showHistogram"},
                {label:"FEC Summary",name:"showFecSummary"}
            ]
            ThemeButton {
                required property var modelData
                theme: navigation.theme; text: modelData.label; objectName: modelData.name
                Layout.fillWidth: true; enabled: !navigation.busy
                onClicked: navigation.singleRequested()
            }
        }
        ToolButton {
            id: rxmer
            objectName: "toggleRxmerTools"
            text: (checked ? "▾  " : "▸  ") + "RxMER collections"
            Accessible.name: "RxMER tools"
            checkable: true; checked: false; Layout.fillWidth: true
            contentItem: Label { text: rxmer.text; color: navigation.theme.text; font.bold: true }
        }
        ColumnLayout {
            visible: rxmer.checked; Layout.fillWidth: true; Layout.leftMargin: 8
            ThemeButton { objectName:"showRxmerMinAvgMax";theme:navigation.theme;text:"Min-Avg-Max";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("rxmer",false) }
            ThemeButton { objectName:"showRxmerPlayback";theme:navigation.theme;text:"Playback";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("rxmer",true) }
        }
        ToolButton {
            id: channelEstimation
            objectName: "toggleChannelEstimationTools"
            text: (checked ? "▾  " : "▸  ") + "Channel Estimation collections"
            checkable: true; checked: false; Layout.fillWidth: true
            contentItem: Label { text: channelEstimation.text; color: navigation.theme.text; font.bold: true }
        }
        ColumnLayout {
            visible:channelEstimation.checked;Layout.fillWidth:true;Layout.leftMargin:8
            ThemeButton {objectName:"showChannelEstimationMulti";theme:navigation.theme;text:"Multi Capture";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("channel-estimation",false)}
            ThemeButton {objectName:"showChannelEstimationPlayback";theme:navigation.theme;text:"Playback";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("channel-estimation",true)}
        }
        ThemeButton {objectName:"showOfdmProfilePerformance";theme:navigation.theme;text:"OFDM Profile Performance";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("ofdm",false)}
        ThemeButton {objectName:"showDownstreamFecPerformance";theme:navigation.theme;text:"Downstream FEC Performance";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.fecRequested()}
    }
    ToolButton {
        id: upstream
        objectName: "toggleUpstream"
        Accessible.name: "Upstream measurements"
        text: (checked ? "▾  " : "▸  ") + "Upstream"
        checkable: true; checked: false; Layout.fillWidth: true
        contentItem: Label { text: upstream.text; color: navigation.activeDirection === "upstream" ? navigation.theme.accent : navigation.theme.text; font.bold: true }
    }
    ColumnLayout {
        visible:upstream.checked;Layout.fillWidth:true;Layout.leftMargin:12
        ThemeButton {objectName:"showIucPerformance";theme:navigation.theme;text:"IUC Performance";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("iuc",false)}
        ThemeButton {objectName:"showCmtsRxmerSingle";theme:navigation.theme;text:"CMTS RxMER · Single Capture";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.singleRequested()}
        ToolButton {
            id: cmtsRxmer
            objectName:"toggleCmtsRxmerTools"
            text:(checked ? "▾  " : "▸  ")+"CMTS RxMER collections"
            checkable:true;checked:false;Layout.fillWidth:true
            contentItem:Label {text:cmtsRxmer.text;color:navigation.theme.text;font.bold:true}
        }
        ColumnLayout {
            visible:cmtsRxmer.checked;Layout.fillWidth:true;Layout.leftMargin:8
            ThemeButton {objectName:"showCmtsRxmerMinAvgMax";theme:navigation.theme;text:"Min-Avg-Max";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("cmts-rxmer",false)}
            ThemeButton {objectName:"showCmtsRxmerPlayback";theme:navigation.theme;text:"Playback";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("cmts-rxmer",true)}
        }
        ToolButton {
            id: preEq
            objectName:"togglePreEqTools"
            text:(checked ? "▾  " : "▸  ")+"CM Pre-EQ"
            checkable:true;checked:false;Layout.fillWidth:true
            contentItem:Label {text:preEq.text;color:navigation.theme.text;font.bold:true}
        }
        ColumnLayout {
            visible:preEq.checked;Layout.fillWidth:true;Layout.leftMargin:8
            ThemeButton {objectName:"showUsPreEqCurrent";theme:navigation.theme;text:"Current";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.singleRequested()}
            ThemeButton {objectName:"showUsPreEqLastUpdate";theme:navigation.theme;text:"Last Update";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.singleRequested()}
            ThemeButton {objectName:"showUsPreEqCompare";theme:navigation.theme;text:"Compare";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("pre-eq",false)}
        }
    }
    ToolButton {
        id: shared
        objectName:"toggleSharedMeasurements"
        text:(checked ? "▾  " : "▸  ")+"Shared"
        checkable:true;checked:false;Layout.fillWidth:true
        contentItem:Label {text:shared.text;color:navigation.theme.text;font.bold:true}
    }
    ColumnLayout {
        visible:shared.checked;Layout.fillWidth:true;Layout.leftMargin:12
        ThemeButton {objectName:"showSharedSingleCapture";theme:navigation.theme;text:"Single Capture";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.singleRequested()}
        ToolButton {
            id:spectrum
            objectName:"toggleSpectrumTools"
            text:(checked ? "▾  " : "▸  ")+"Spectrum Analyzer"
            checkable:true;checked:false;Layout.fillWidth:true
            contentItem:Label {text:spectrum.text;color:navigation.theme.text;font.bold:true}
        }
        ColumnLayout {
            visible:spectrum.checked;Layout.fillWidth:true;Layout.leftMargin:8
            ThemeButton {objectName:"showSpectrumMinAvgMax";theme:navigation.theme;text:"Min-Avg-Max";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("spectrum",false)}
            ThemeButton {objectName:"showSpectrumPlayback";theme:navigation.theme;text:"Playback";enabled:!navigation.busy;Layout.fillWidth:true;onClicked:navigation.workspaceRequested("spectrum",true)}
        }
    }
}
