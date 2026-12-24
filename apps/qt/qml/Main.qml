/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import QtCore
import Pnm.Viewer
import "ai"
import "ai/report"
import "common/charts"
import "common/controls"
import "common/dialogs"
import "downstream/channel-estimation"
import "downstream/constellation"
import "downstream/fec-performance"
import "downstream/histogram"
import "downstream/modulation-profile"
import "downstream/rxmer"
import "shell"
import "spectrum"
import "upstream/iuc-performance"
import "upstream/pre-eq"
import "upstream/rxmer"

ApplicationWindow {
    id: window
    width: 1280
    height: 820
    minimumWidth: 860
    minimumHeight: 680
    visible: true
    title: "RAVEN"
    color: appTheme.background
    property ThemePalette themePalette: ThemePalette { targetControl: window; theme: appTheme }
    font.family: "Sans Serif"
    font.pixelSize: 13

    Theme { id: appTheme }
    ViewerBackend { id: backend }
    ViewerBackend { id: cmtsCollectionBackend }
    IucPerformanceBackend { id: iucBackend }
    ViewerBackend { id: comparisonBackend }
    SpectrumCollectionBackend { id: spectrumBackend }
    ChannelEstimationCollectionBackend { id: channelEstimationBackend }
    ProfilePerformanceBackend { id: ofdmBackend }
    UpdateBackend { id: updateBackend }
    AiBackend { id: aiBackend }
    ReportBackend { id: reportBackend }
    function openEngineeringReport() {
        rxmerCollection.pausePlayback()
        cmtsRxmerCollection.pausePlayback()
        spectrumCollection.pausePlayback()
        channelEstimationCollection.pausePlayback()
        if(iucSelected) engineeringReports.present(iucBackend.engineering_report())
        else if(ofdmSelected) engineeringReports.present(ofdmBackend.engineering_report())
        else if(channelEstimationSelected) engineeringReports.present(channelEstimationBackend.engineering_report())
        else if(spectrumCollectionSelected) engineeringReports.present(spectrumBackend.engineering_report())
        else if(comparisonSelected) engineeringReports.present(comparisonBackend.engineering_report("pre-eq"))
        else if(cmtsCollectionSelected) engineeringReports.present(cmtsCollectionBackend.engineering_report("cmts-rxmer-collection"))
        else if(rxmerCollectionSelected) engineeringReports.present(backend.engineering_report(rxmerPlaybackSelected ? "rxmer-playback" : "rxmer-collection"))
        else if(backend.loaded) engineeringReports.present(backend.engineering_report("single"))
        else engineeringReports.gallery()
    }
    EngineeringReportDialog {
        id:engineeringReports;theme:appTheme;service:reportBackend;parent:Overlay.overlay
        onCurrentRequested:window.openEngineeringReport()
    }
    Connections {
        target:backend
        function onMetadata_jsonChanged(){engineeringReports.close()}
        function onViewport_jsonChanged(){engineeringReports.close()}
        function onRxmer_collection_viewChanged(){engineeringReports.close()}
    }
    Connections {target:cmtsCollectionBackend;function onRxmer_collection_viewChanged(){engineeringReports.close()}function onRxmer_collection_errorChanged(){fileError.showError(cmtsCollectionBackend.rxmer_collection_error)}}
    Connections {target:comparisonBackend;function onPre_eq_jsonChanged(){engineeringReports.close()}}
    Connections {target:spectrumBackend;function onView_jsonChanged(){engineeringReports.close()}}
    Connections {target:channelEstimationBackend;function onView_jsonChanged(){engineeringReports.close()}}
    Connections {target:ofdmBackend;function onResult_jsonChanged(){engineeringReports.close()}}
    Connections {target:iucBackend;function onResult_jsonChanged(){engineeringReports.close()}function onError_messageChanged(){fileError.showError(iucBackend.error_message)}}

    readonly property url initialCaptureFolder: {
        const demos = backend.examples_folder()
        if (demos.toString().length > 0) {
            return demos
        }
        return StandardPaths.standardLocations(StandardPaths.HomeLocation)[0]
    }
    SmokeTest {
        theme: appTheme
        iqChart: singleIqChart
        viewerBackend: backend
        applicationWindow: window
        surface: captureSurface
        openCaptureDialog: openDialog
        captureSelectionDialogs: [openDialog, collectionFolderDialog, collectionArchiveDialog, collectionCaptureDialog,
            channelEstimationFolderDialog, channelEstimationArchiveDialog, spectrumFolderDialog, spectrumArchiveDialog, preEqOriginalDialog, preEqOpenDialog, ofdmWorkspace.capturePicker, iucWorkspace.capturePicker]
        exportCaptureDialog: saveDialog
    }
    OfdmProfileSmoke {
        aiService: aiBackend
        service: ofdmBackend
        workspace: ofdmWorkspace
        surface: captureSurface
        applicationWindow: window
        theme: appTheme
    }
    IucPerformanceSmoke {
        service:iucBackend;downstreamService:backend;collectionService:cmtsCollectionBackend
        workspace:iucWorkspace;navigation:directionNavigation;applicationWindow:window;reportDialog:engineeringReports
        errorDialog:fileError;theme:appTheme;surface:window.contentItem.parent
    }
    CmtsRxMerSmoke {
        service:cmtsCollectionBackend;downstreamService:backend;workspace:cmtsRxmerCollection
        applicationWindow:window;navigation:directionNavigation;reportDialog:engineeringReports
        errorDialog:fileError;theme:appTheme;surface:captureSurface
    }
    ChannelEstimationCollectionSmoke {
        service:channelEstimationBackend; workspace:channelEstimationCollection; applicationWindow:window; theme:appTheme; surface:window.contentItem.parent
    }
    AiSetupSmoke {
        service: aiBackend
        settingsDialog: aiServices
        assistanceChip: aiAssistanceChip
        systemDialog: systemDialog
        systemAiAction: systemAiSettingsAction
        theme: appTheme
        surface: window.contentItem.parent
    }
    ReportSmoke {service:reportBackend;dialog:engineeringReports;theme:appTheme;surface:window.contentItem.parent}
    Component.onCompleted: {
        if(Qt.application.arguments.indexOf("--reports-demo")>=0) Qt.callLater(function(){engineeringReports.gallery()})
        backend.set_dark_icon(appTheme.dark)
        // Packaged smoke checks stay offline; normal launch checks once, asynchronously.
        if (Qt.application.arguments.indexOf("--qml-compatibility-smoke") < 0 && Qt.application.arguments.indexOf("--iuc-smoke") < 0 && Qt.application.arguments.indexOf("--cmts-rxmer-smoke") < 0 && Qt.application.arguments.indexOf("--channel-estimation-smoke") < 0 && Qt.application.arguments.indexOf("--reports-demo") < 0 && Qt.application.arguments.indexOf("--report-smoke") < 0 && Qt.application.arguments.indexOf("--smoke-test") < 0 && Qt.application.arguments.indexOf("--ofdm-smoke") < 0 && Qt.application.arguments.indexOf("--ai-setup-smoke") < 0) {
            Qt.callLater(function() { updateBackend.check_updates() })
        }
    }
    Connections {
        target: appTheme
        function onDarkChanged() { backend.set_dark_icon(appTheme.dark) }
    }
    property string captureDirection: "neutral"
    readonly property var metadata: JSON.parse(backend.metadata_json)
    readonly property var viewport: JSON.parse(backend.viewport_json)
    property var spectrumPresentations: ({})
    function saveSpectrumPresentation() {
        spectrumPresentations[spectrumTools.workspace.active || 0] = spectrumControls.presentation()
    }
    function restoreSpectrumPresentation() {
        spectrumControls.restorePresentation(spectrumPresentations[spectrumTools.workspace.active || 0])
    }
    Connections {
        target: backend
        function onRxmer_collection_errorChanged() { fileError.showError(backend.rxmer_collection_error) }
        function onError_messageChanged() { fileError.showError(backend.error_message) }
        function onPre_eq_errorChanged() { fileError.showError(backend.pre_eq_error) }

        function onLoadedChanged() { if (!backend.loaded) window.captureDirection = "neutral" }
        function onCapture_revisionChanged() {
            const identity = JSON.parse(backend.navigation_json)
            window.captureDirection = identity.direction || "neutral"
            directionNavigation.reveal(window.captureDirection)
            window.selectWorkspace("single")
        }
        function onMetadata_jsonChanged() {
            window.selectWorkspace("single")
            window.spectrumPresentations = ({})
            spectrumControls.restorePresentation(null)
            bitLoadingDialog.close()
        }
    }
    Connections {
        target: ofdmBackend
        function onError_messageChanged() { fileError.showError(ofdmBackend.error_message) }
    }
    function selectWorkspace(name) {
        engineeringReports.close()
        rxmerCollection.pausePlayback()
        cmtsRxmerCollection.pausePlayback()
        spectrumCollection.pausePlayback()
        channelEstimationCollection.pausePlayback()
        iucSelected=name==="iuc"
        cmtsCollectionSelected=name==="cmts-rxmer"
        rxmerCollectionSelected=name==="rxmer"
        spectrumCollectionSelected=name==="spectrum"
        channelEstimationSelected=name==="channel-estimation"
        comparisonSelected=name==="pre-eq"
        ofdmSelected=name==="ofdm"
    }
    property bool channelEstimationSelected:false
    property bool spectrumCollectionSelected:false
    property bool spectrumPlaybackSelected:false
    property bool ofdmSelected: false
    property bool comparisonSelected: false
    property bool iucSelected: false
    property bool cmtsCollectionSelected: false
    property bool cmtsPlaybackSelected: false
    property bool rxmerCollectionSelected: false
    property bool rxmerPlaybackSelected: false
    property bool averageAnalysisSelected: false
    readonly property var preEqAttachment: JSON.parse(comparisonBackend.pre_eq_attachment_json)
    readonly property var preEqResult: JSON.parse(comparisonBackend.pre_eq_json)
    property bool navigationVisible: true
    readonly property bool blocked: iucBackend.busy || iucWorkspace.popupVisible || cmtsCollectionBackend.rxmer_collection_busy || cmtsRxmerCollection.popupVisible || collectionCaptureDialog.visible || channelEstimationBackend.busy || channelEstimationCollection.popupVisible || channelEstimationFolderDialog.visible || channelEstimationArchiveDialog.visible || channelEstimationSaveDialog.visible || engineeringReports.visible || ofdmBackend.busy || ofdmWorkspace.popupVisible || spectrumBackend.busy || comparisonBackend.busy || comparisonBackend.pre_eq_busy || spectrumCollection.popupVisible || spectrumFolderDialog.visible || spectrumArchiveDialog.visible || spectrumSaveDialog.visible || preEqOriginalDialog.visible || backend.busy || backend.pre_eq_busy || backend.rxmer_collection_busy || rxmerCollection.popupVisible || collectionArchiveDialog.visible || collectionFolderDialog.visible || collectionSaveDialog.visible || fileError.visible || preEqOpenDialog.visible || preEqSaveDialog.visible || openDialog.visible || saveDialog.visible || systemDialog.visible || aiServices.visible || chartSettings.visible || aboutDialog.visible || profileBandwidth.popupVisible || bitLoadingDialog.visible || analysisSaveDialog.visible

    CaptureDropArea {
        parent: Overlay.overlay
        anchors.fill: parent
        z: 1
        theme: appTheme
        blocked: window.iucSelected || window.ofdmSelected || window.blocked || settingsMenu.visible || spectrumTools.popupVisible
        attachmentTarget: comparisonBackend.pre_eq_current && window.comparisonSelected ? preEqWorkspace.updateTarget : null
        onAttachmentDropped: captureUrl => comparisonBackend.attach_pre_eq_update(captureUrl)
        onFileDropped: captureUrl => {
            if (window.channelEstimationSelected) channelEstimationBackend.import_collection(captureUrl)
            else if (window.spectrumCollectionSelected) spectrumBackend.import_collection(captureUrl)
            else if (window.cmtsCollectionSelected) cmtsCollectionBackend.import_cmts_rxmer_collection(captureUrl)
            else if (window.rxmerCollectionSelected) backend.import_rxmer_collection(captureUrl)
            else if (window.comparisonSelected) comparisonBackend.open_pre_eq_original(captureUrl)
            else backend.open_file(captureUrl)
        }
    }

    Connections { target:spectrumBackend;function onError_messageChanged(){fileError.showError(spectrumBackend.error_message)} }
    Connections { target:comparisonBackend;function onError_messageChanged(){fileError.showError(comparisonBackend.error_message)}function onPre_eq_errorChanged(){fileError.showError(comparisonBackend.pre_eq_error)} }
    Connections { target:channelEstimationBackend; function onError_messageChanged(){fileError.showError(channelEstimationBackend.error_message)} }
    FolderDialog { id:channelEstimationFolderDialog; title:"Choose channel-estimation capture folder"; currentFolder:window.initialCaptureFolder; onAccepted:channelEstimationBackend.import_collection(selectedFolder) }
    FileDialog { id:channelEstimationArchiveDialog; title:"Open channel-estimation archive"; currentFolder:window.initialCaptureFolder; nameFilters:["Capture archives (*.zip *.tar *.tar.gz *.tgz)","All files (*)"]; onAccepted:channelEstimationBackend.import_collection(selectedFile) }
    FileDialog { id:channelEstimationSaveDialog; title:"Export multi channel estimation"; fileMode:FileDialog.SaveFile; nameFilters:["JSON files (*.json)"]; defaultSuffix:"json"; onAccepted:channelEstimationBackend.export_json(selectedFile) }
    FolderDialog {id:spectrumFolderDialog;title:"Choose standard spectrum capture folder";currentFolder:window.initialCaptureFolder;onAccepted:spectrumBackend.import_collection(selectedFolder)}
    FileDialog {id:spectrumArchiveDialog;title:"Open standard spectrum capture archive";currentFolder:window.initialCaptureFolder;nameFilters:["Capture archives (*.zip *.tar *.tar.gz *.tgz)","All files (*)"];onAccepted:spectrumBackend.import_collection(selectedFile)}
    FileDialog {
        id: sidSaveDialog
        title: "Export experimental spectrum candidates"
        fileMode: FileDialog.SaveFile
        nameFilters: ["JSON files (*.json)"]
        defaultSuffix: "json"
        onAccepted: backend.export_sid(selectedFile)
    }
    FileDialog {id:spectrumSaveDialog;title:"Export full-resolution spectrum analysis";fileMode:FileDialog.SaveFile;nameFilters:["JSON files (*.json)"];defaultSuffix:"json";onAccepted:spectrumBackend.export_json(selectedFile)}
    FileDialog {id:preEqOriginalDialog;title:"Open original US Pre-EQ capture";fileMode:FileDialog.OpenFile;nameFilters:["PNM captures (*)"];currentFolder:window.initialCaptureFolder;onAccepted:comparisonBackend.open_pre_eq_original(selectedFile)}
    FileErrorDialog { id: fileError; theme: appTheme }

    RxMerBitLoadingDialog {
        id: bitLoadingDialog
        theme: appTheme
        analysis: JSON.parse(backend.rxmer_analysis_json)
        working: backend.rxmer_analysis_busy
        errorMessage: backend.rxmer_analysis_error
        onAnalysisRequested: (start, count, model, margin, cap) => {
            if (window.averageAnalysisSelected) backend.analyze_rxmer_average(start, count, model, margin, cap)
            else backend.analyze_rxmer(start, count, model, margin, cap)
        }
        onCancelRequested: backend.cancel_rxmer_analysis()
        onExportRequested: analysisSaveDialog.open()
    }
    function importSelectedRxmerCollection(url) {
        if (window.cmtsCollectionSelected) cmtsCollectionBackend.import_cmts_rxmer_collection(url)
        else backend.import_rxmer_collection(url)
    }
    FileDialog {
        id: collectionCaptureDialog
        title: window.cmtsCollectionSelected ? "Open CMTS upstream RxMER capture" : "Open downstream RxMER capture"
        currentFolder: window.initialCaptureFolder
        nameFilters: ["PNM captures (*)"]
        onAccepted: window.importSelectedRxmerCollection(selectedFile)
    }
    FolderDialog {
        id: collectionFolderDialog
        title: "Choose RxMER capture folder"
        currentFolder: window.initialCaptureFolder
        onAccepted: window.importSelectedRxmerCollection(selectedFolder)
    }
    FileDialog {
        id: collectionArchiveDialog
        title: "Open RxMER capture archive"
        currentFolder: window.initialCaptureFolder
        nameFilters: ["Capture archives (*.tar *.zip *.tar.gz *.tgz)", "All files (*)"]
        onAccepted: window.importSelectedRxmerCollection(selectedFile)
    }
    FileDialog {
        id: collectionSaveDialog
        title: "Export full-resolution RxMER Min-Avg-Max"
        fileMode: FileDialog.SaveFile
        nameFilters: ["JSON files (*.json)"]
        defaultSuffix: "json"
        onAccepted: (window.cmtsCollectionSelected ? cmtsCollectionBackend : backend).export_rxmer_collection(selectedFile)
    }
    FileDialog {
        id: preEqOpenDialog
        title: "Attach Pre-EQ Last Update"
        fileMode: FileDialog.OpenFile
        nameFilters: ["PNM captures (*)"]
        currentFolder: window.initialCaptureFolder
        onAccepted: comparisonBackend.attach_pre_eq_update(selectedFile)
    }
    FileDialog {
        id: preEqSaveDialog
        title: "Export full-resolution Pre-EQ comparison (new file)"
        fileMode: FileDialog.SaveFile
        nameFilters: ["JSON files (*.json)"]
        defaultSuffix: "json"
        onAccepted: comparisonBackend.export_pre_eq(selectedFile)
    }
    FileDialog {
        id: analysisSaveDialog
        title: "Export full-resolution RxMER analysis (new file)"
        fileMode: FileDialog.SaveFile
        nameFilters: ["JSON files (*.json)"]
        defaultSuffix: "json"
        onAccepted: backend.export_rxmer_analysis(selectedFile)
    }
    FileDialog {
        id: openDialog
        title: "Open PNM capture"
        fileMode: FileDialog.OpenFile
        nameFilters: ["PNM captures (*)"]
        currentFolder: window.initialCaptureFolder
        onAccepted: backend.open_file(selectedFile)
    }
    FileDialog {
        id: saveDialog
        title: "Export full-resolution JSON (new file)"
        fileMode: FileDialog.SaveFile
        nameFilters: ["JSON files (*.json)"]
        defaultSuffix: "json"
        onAccepted: backend.export_json(selectedFile)
    }
    Shortcut { sequences: [StandardKey.Open]; enabled: !window.blocked; onActivated: openDialog.open() }
    Shortcut { sequences: [StandardKey.Close]; enabled: !window.blocked; onActivated: backend.close_capture() }

    header: ToolBar {
        height: 38
        background: Rectangle { color: appTheme.sidebar }
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 8
            anchors.rightMargin: 8
            spacing: 8
            ToolButton { text: "Open"; Accessible.name: "Open PNM file"; enabled: !window.blocked; onClicked: openDialog.open() }
            ToolButton {
                text: "Settings"
                enabled: !window.blocked
                onClicked: settingsMenu.open()
                Menu {
                    property ThemePalette themePalette: ThemePalette { targetControl: settingsMenu; theme: appTheme }
                    id: settingsMenu
                    y: parent.height
                    MenuItem { text: "System…"; onTriggered: systemDialog.open() }
                    MenuItem { text: "Charts…"; onTriggered: chartSettings.open() }
                }
            }
            ToolButton {objectName:"openEngineeringReports";text:"Reports";enabled:!window.blocked;onClicked:window.openEngineeringReport()}
            ToolButton { text: "About"; enabled: !window.blocked; onClicked: aboutDialog.open() }
            Item { Layout.fillWidth: true }
            BusyIndicator { running: backend.busy; visible: running; Layout.preferredWidth: 24; Layout.preferredHeight: 24; Accessible.name: "Processing capture" }
            AiAssistanceChip {
                id: aiAssistanceChip
                theme: appTheme
                configuration: JSON.parse(aiBackend.state_json)
                demoMode: aiBackend.demo_mode
                enabled: !window.blocked
                onClicked: aiServices.open()
            }
            UpdateChip {
                updates: updateBackend
                enabled: !window.blocked
                onClicked: aboutDialog.open()
            }
            PanelToggle {
                theme: appTheme
                checked: window.navigationVisible
                Accessible.name: checked ? "Hide navigation" : "Show navigation"
                onClicked: window.navigationVisible = !window.navigationVisible
            }
        }
    }
    Dialog {
        property ThemePalette themePalette: ThemePalette { targetControl: systemDialog; theme: appTheme }
        id: systemDialog
        title: "System settings"
        anchors.centerIn: parent
        width: 360
        modal: true
        standardButtons: Dialog.Close
        ColumnLayout {
            anchors.fill: parent
            spacing: 16
            Label { text: "Appearance"; color: appTheme.text }
            ThemeComboBox {
                theme: appTheme
                objectName: "themeSelector"
                Accessible.name: "Appearance"
                model: ["System", "Dark", "Light"]
                currentIndex: appTheme.preference
                Layout.fillWidth: true
                onActivated: appTheme.preference = currentIndex
            }
            Label { text: "System follows your desktop appearance.\nPreferences apply to this session."; color: appTheme.muted }
            ThemeButton {
                id: systemAiSettingsAction
                objectName: "systemAiSettings"
                theme: appTheme
                text: "AI…"
                Layout.fillWidth: true
                onClicked: { systemDialog.close(); aiServices.open() }
            }
        }
    }
    Connections {
        target: ofdmBackend
        function onSource_idChanged() { aiBackend.context_changed(ofdmBackend.source_id) }
    }
    AiServicesDialog { id: aiServices; theme: appTheme; service: aiBackend; parent: Overlay.overlay }
    ChartSettingsDialog { id: chartSettings; theme: appTheme; anchors.centerIn: parent }
    AboutDialog {
        id: aboutDialog
        anchors.centerIn: parent
        theme: appTheme
        updates: updateBackend
        appVersion: backend.app_version
        merlinVersion: backend.merlin_version
        captureBusy: iucBackend.busy || cmtsCollectionBackend.rxmer_collection_busy || channelEstimationBackend.busy || ofdmBackend.busy || backend.busy || comparisonBackend.busy || comparisonBackend.pre_eq_busy || spectrumBackend.busy || backend.rxmer_collection_busy
        onRestartRequested: Qt.quit()
        onOpenReleaseRequested: address => Qt.openUrlExternally(address)
        onOpenIssueRequested: address => Qt.openUrlExternally(address)
        onOpenUninstallRequested: Qt.openUrlExternally("ms-settings:appsfeatures")
    }
    Rectangle {
        id: captureSurface
        anchors.fill: parent
        color: appTheme.background
        RowLayout {
        anchors.fill: parent
        spacing: 0
        Rectangle {
            visible: window.navigationVisible
            Layout.preferredWidth: (window.cmtsCollectionSelected || window.rxmerCollectionSelected || window.spectrumCollectionSelected || window.channelEstimationSelected) ? 340 : 300
            Layout.fillHeight: true
            color: appTheme.sidebar
            ScrollView {
                id: navigationScroll
                anchors.fill: parent
                anchors.margins: 12
                contentWidth: availableWidth
                clip: true
                ColumnLayout {
                width: navigationScroll.availableWidth
                spacing: 16
                Image {
                    id: brandLogo
                    Layout.topMargin: 8
                    Layout.fillWidth: true
                    Layout.preferredHeight: 100
                    Layout.preferredWidth: 148
                    source: appTheme.dark ? "qrc:/branding/logo-dark.png" : "qrc:/branding/logo-light.png"
                    fillMode: Image.PreserveAspectFit
                    mipmap: true
                    Accessible.role: Accessible.Graphic
                    Accessible.name: "PyPNMApps RAVEN"

                    // Fade the displayed image edges, not its wider layout container.
                    // Preserve original artwork and blend into either live sidebar theme.
                    readonly property color softSidebar: Qt.rgba(appTheme.sidebar.r, appTheme.sidebar.g, appTheme.sidebar.b, 0.55)
                    readonly property color clearSidebar: Qt.rgba(appTheme.sidebar.r, appTheme.sidebar.g, appTheme.sidebar.b, 0)
                    Item {
                        anchors.centerIn: parent
                        width: brandLogo.paintedWidth
                        height: brandLogo.paintedHeight
                        Rectangle {
                            anchors { left: parent.left; right: parent.right; top: parent.top }
                            height: parent.height * 0.30
                            gradient: Gradient {
                                GradientStop { position: 0; color: appTheme.sidebar }
                                GradientStop { position: 0.15; color: appTheme.sidebar }
                                GradientStop { position: 0.55; color: brandLogo.softSidebar }
                                GradientStop { position: 1; color: brandLogo.clearSidebar }
                            }
                        }
                        Rectangle {
                            anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                            height: parent.height * 0.30
                            gradient: Gradient {
                                GradientStop { position: 0; color: brandLogo.clearSidebar }
                                GradientStop { position: 0.45; color: brandLogo.softSidebar }
                                GradientStop { position: 0.85; color: appTheme.sidebar }
                                GradientStop { position: 1; color: appTheme.sidebar }
                            }
                        }
                        Rectangle {
                            anchors { left: parent.left; top: parent.top; bottom: parent.bottom }
                            width: parent.width * 0.14
                            gradient: Gradient {
                                orientation: Gradient.Horizontal
                                GradientStop { position: 0; color: appTheme.sidebar }
                                GradientStop { position: 0.15; color: appTheme.sidebar }
                                GradientStop { position: 0.55; color: brandLogo.softSidebar }
                                GradientStop { position: 1; color: brandLogo.clearSidebar }
                            }
                        }
                        Rectangle {
                            anchors { right: parent.right; top: parent.top; bottom: parent.bottom }
                            width: parent.width * 0.14
                            gradient: Gradient {
                                orientation: Gradient.Horizontal
                                GradientStop { position: 0; color: brandLogo.clearSidebar }
                                GradientStop { position: 0.45; color: brandLogo.softSidebar }
                                GradientStop { position: 0.85; color: appTheme.sidebar }
                                GradientStop { position: 1; color: appTheme.sidebar }
                            }
                        }
                    }
                }

                Label { text: "WORKSPACE"; color: appTheme.muted; font.pixelSize: 10 }
                Label { text: window.iucSelected ? "IUC Performance" : window.cmtsCollectionSelected ? "CMTS RxMER" : window.ofdmSelected ? "OFDM Profile Performance" : window.comparisonSelected ? "US Pre-EQ" : window.channelEstimationSelected ? "DS Channel Estimation" : window.spectrumCollectionSelected ? "Spectrum Analyzer" : window.rxmerCollectionSelected ? "RxMER" : backend.loaded ? (window.metadata.title || "Measurement") : "Home"; color: appTheme.accent; Layout.fillWidth: true; wrapMode: Text.Wrap }
                DirectionNavigation {
                    id: directionNavigation
                    Layout.fillWidth: true
                    theme: appTheme
                    busy: window.blocked
                    activeDirection: window.ofdmSelected || window.rxmerCollectionSelected || window.channelEstimationSelected
                        ? "downstream" : window.iucSelected || window.cmtsCollectionSelected || window.comparisonSelected ? "upstream"
                        : window.spectrumCollectionSelected ? "neutral" : window.captureDirection
                    onSingleRequested: {
                        window.selectWorkspace("single")
                        openDialog.open()
                    }
                    onWorkspaceRequested: (name, playback) => {
                        window.rxmerPlaybackSelected = playback
                        if (name === "cmts-rxmer") window.cmtsPlaybackSelected = playback
                        if (name === "iuc" && !iucBackend.prepared) Qt.callLater(function(){iucWorkspace.openInputs()})
                        if (name === "spectrum") window.spectrumPlaybackSelected = playback
                        window.selectWorkspace(name)
                        if (name === "channel-estimation") channelEstimationCollection.playbackMode = playback
                        if (name === "ofdm" && !ofdmBackend.prepared && !ofdmBackend.busy) ofdmWorkspace.openInputs()
                    }
                    onFecRequested: {
                        window.selectWorkspace("ofdm")
                        ofdmWorkspace.openFecPerformance()
                    }
                }
                    RxMerCollectionTree {
                        namePrefix:"cmtsRxmer"; visible:window.cmtsCollectionSelected && (catalog.groups || []).length>0
                        Layout.fillWidth:true;Layout.preferredHeight:Math.max(140,window.height-680);theme:appTheme
                        catalog:JSON.parse(cmtsCollectionBackend.rxmer_collection_catalog);selectedMac:cmtsRxmerCollection.selectedMac
                        working:cmtsCollectionBackend.rxmer_collection_busy;selectedGroup:cmtsRxmerCollection.selectedGroup
                        playbackEnabled:window.cmtsPlaybackSelected;selectedFrame:cmtsRxmerCollection.viewport.frame_index===undefined ? -1 : cmtsRxmerCollection.viewport.frame_index
                        onGroupRequested:(mac,group)=>cmtsRxmerCollection.selectGroup(mac,group)
                        onFrameRequested:(mac,group,frame)=>{
                            cmtsRxmerCollection.pausePlayback()
                            if (cmtsRxmerCollection.selectedGroup!==group) cmtsRxmerCollection.selectGroup(mac,group)
                            cmtsRxmerCollection.showFrame(frame)
                        }
                    }
                    RxMerCollectionTree {
                        visible: window.rxmerCollectionSelected && (catalog.groups || []).length>0
                        Layout.fillWidth: true
                        Layout.preferredHeight: Math.max(140,window.height-680)
                        theme: appTheme
                        catalog: JSON.parse(backend.rxmer_collection_catalog)
                        selectedMac: rxmerCollection.selectedMac
                        working: backend.rxmer_collection_busy
                        playbackEnabled: window.rxmerPlaybackSelected
                        selectedGroup: rxmerCollection.selectedGroup
                        selectedFrame: rxmerCollection.viewport.frame_index===undefined ? -1 : rxmerCollection.viewport.frame_index
                        onFrameRequested: (macAddress,groupId,frameIndex) => {
                            rxmerCollection.pausePlayback()
                            cmtsRxmerCollection.pausePlayback()
                            if (rxmerCollection.selectedGroup!==groupId) {
                                rxmerCollection.selectGroup(macAddress,groupId)
                            }
                            rxmerCollection.showFrame(frameIndex)
                        }
                        onGroupRequested: (macAddress,groupId) => rxmerCollection.selectGroup(macAddress,groupId)
                    }
                    RxMerCollectionTree {
                        namePrefix:"channelEstimation"; visible:window.channelEstimationSelected && (catalog.groups || []).length>0
                        Layout.fillWidth:true; Layout.preferredHeight:Math.max(140,window.height-680); theme:appTheme
                        catalog:JSON.parse(channelEstimationBackend.catalog_json); selectedMac:channelEstimationCollection.selectedMac; working:channelEstimationBackend.busy
                        selectedGroup:channelEstimationCollection.selectedGroup
                        playbackEnabled:channelEstimationCollection.playbackMode
                        selectedFrame:channelEstimationCollection.viewport.frame_index || 0
                        onFrameRequested:(mac,groupId,frame)=>{
                            channelEstimationCollection.pausePlayback()
                            if (channelEstimationCollection.selectedGroup !== groupId) channelEstimationCollection.selectGroup(mac,groupId)
                            channelEstimationCollection.showFrame(frame)
                        }
                        onGroupRequested:(mac,groupId)=>channelEstimationCollection.selectGroup(mac,groupId)
                    }
                    RxMerCollectionTree {
                        namePrefix:"spectrum";visible:window.spectrumCollectionSelected && (catalog.groups || []).length>0
                        Layout.fillWidth:true;Layout.preferredHeight:Math.max(140,window.height-680);theme:appTheme
                        catalog:JSON.parse(spectrumBackend.catalog_json);selectedMac:spectrumCollection.selectedMac;working:spectrumBackend.busy
                        playbackEnabled:window.spectrumPlaybackSelected;selectedGroup:spectrumCollection.selectedGroup;selectedFrame:spectrumCollection.viewport.frame_index===undefined ? -1 : spectrumCollection.viewport.frame_index
                        onGroupRequested:(macAddress,groupId)=>spectrumCollection.selectGroup(macAddress,groupId)
                        onFrameRequested:(macAddress,groupId,frameIndex)=>spectrumCollection.selectFrame(macAddress,groupId,frameIndex)
                    }
                Item { Layout.fillHeight: true }
                }
            }
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.margins: 4
            spacing: 10
            Label {
                visible: backend.error_message.length > 0
                text: backend.error_message
                color: appTheme.dark ? "#ffb4ab" : "#a92b26"
                wrapMode: Text.Wrap
                Layout.fillWidth: true
                Accessible.role: Accessible.AlertMessage
            }
                Rectangle {
                    visible: !backend.loaded && !window.iucSelected && !window.cmtsCollectionSelected && !window.rxmerCollectionSelected && !window.spectrumCollectionSelected && !window.channelEstimationSelected && !window.comparisonSelected && !window.ofdmSelected
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    color: appTheme.panel
                    border.color: appTheme.line
                    radius: 14
                    ColumnLayout {
                        anchors.centerIn: parent
                        spacing: 20
                        Label { text: "YOUR CAPTURE, ON YOUR DESKTOP"; color: appTheme.accent; font.pixelSize: 10; font.letterSpacing: 1.6; Layout.alignment: Qt.AlignHCenter }
                        Label { text: "Explore a PNM capture"; color: appTheme.text; font.pixelSize: 26; font.bold: true; Layout.alignment: Qt.AlignHCenter }
                        ThemeButton {
                            theme: appTheme
                            objectName: "openCaptureButton"
                            text: "Open capture"
                            enabled: !window.blocked
                            highlighted: true
                            Layout.alignment: Qt.AlignHCenter
                            onClicked: openDialog.open()
                        }
                    }
                }
                RxMerCollectionView {
                    id: rxmerCollection
                    visible: window.rxmerCollectionSelected
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    theme: appTheme
                    catalog: JSON.parse(backend.rxmer_collection_catalog)
                    viewport: JSON.parse(backend.rxmer_collection_view)
                    working: backend.rxmer_collection_busy
                    playbackMode: window.rxmerPlaybackSelected
                    playbackBlocked: window.blocked || !window.active
                    onFrameRequested: (groupId,frameIndex,start,count) => backend.show_rxmer_frame(groupId,frameIndex,start,count)
                    onChooseFile: collectionCaptureDialog.open()
                    onChooseDirectory: collectionFolderDialog.open()
                    onChooseArchive: collectionArchiveDialog.open()
                    onCancelImport: backend.cancel_rxmer_collection()
                    onGroupRequested: groupId => backend.select_rxmer_group(groupId)
                    onRangeRequested: (start,count) => backend.show_rxmer_collection_range(start,count)
                    onBitLoadingRequested: (start,count) => { window.averageAnalysisSelected=true; bitLoadingDialog.openRange(start,count) }
                    onExportRequested: collectionSaveDialog.open()
                }
                IucPerformanceWorkspace {
                    id:iucWorkspace;visible:window.iucSelected;Layout.fillWidth:true;Layout.fillHeight:true
                    theme:appTheme;service:iucBackend;demoFolder:window.initialCaptureFolder
                }
                CmtsRxMerWorkspace {
                    id:cmtsRxmerCollection;visible:window.cmtsCollectionSelected;Layout.fillWidth:true;Layout.fillHeight:true
                    theme:appTheme;service:cmtsCollectionBackend;playbackMode:window.cmtsPlaybackSelected
                    playbackBlocked:window.blocked || !window.active
                    onChooseFile:collectionCaptureDialog.open();onChooseDirectory:collectionFolderDialog.open();onChooseArchive:collectionArchiveDialog.open()
                    onExportRequested:collectionSaveDialog.open()
                }
                ChannelEstimationCollectionView {
                    id:channelEstimationCollection; visible:window.channelEstimationSelected; Layout.fillWidth:true; Layout.fillHeight:true
                    theme:appTheme; service:channelEstimationBackend; playbackBlocked:window.blocked
                    onChooseDirectory:channelEstimationFolderDialog.open(); onChooseArchive:channelEstimationArchiveDialog.open(); onExportRequested:channelEstimationSaveDialog.open()
                }
                SpectrumCollectionView {
                    id:spectrumCollection;visible:window.spectrumCollectionSelected;Layout.fillWidth:true;Layout.fillHeight:true
                    theme:appTheme;service:spectrumBackend;playbackMode:window.spectrumPlaybackSelected;playbackBlocked:window.blocked
                    onChooseDirectory:spectrumFolderDialog.open();onChooseArchive:spectrumArchiveDialog.open();onExportRequested:spectrumSaveDialog.open()
                }
                OfdmProfileWorkspace {
                    id:ofdmWorkspace;visible:window.ofdmSelected;Layout.fillWidth:true;Layout.fillHeight:true
                    theme:appTheme;service:ofdmBackend;aiService:aiBackend;initialFolder:window.initialCaptureFolder
                    onAiSetupRequested: aiServices.open()
                }
                PreEqWorkspace {
                    id:preEqWorkspace;visible:window.comparisonSelected;Layout.fillWidth:true;Layout.fillHeight:true
                    theme:appTheme;service:comparisonBackend
                    onChooseOriginal:preEqOriginalDialog.open();onChooseUpdate:preEqOpenDialog.open();onExportRequested:preEqSaveDialog.open()
                }
                Rectangle {
                    visible: backend.loaded && !window.iucSelected && !window.comparisonSelected && !window.cmtsCollectionSelected && !window.rxmerCollectionSelected && !window.spectrumCollectionSelected && !window.channelEstimationSelected && !window.ofdmSelected
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.minimumHeight: 300
                    color: appTheme.panel
                    border.color: appTheme.line
                    radius: 12
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 10
                        spacing: 8
                        RowLayout {
                            Layout.fillWidth: true
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 6
                                Label { text: (window.metadata.title || "Measurement"); elide: Text.ElideMiddle; Layout.fillWidth: true; color: appTheme.text; font.pixelSize: 17; font.bold: true }
                                Flow {
                                    Layout.fillWidth: true
                                    spacing: 8
                                    Repeater {
                                        model: window.metadata.chips || []
                                        Rectangle {
                                            required property var modelData
                                            implicitWidth: chipContent.implicitWidth + 24
                                            implicitHeight: 30
                                            radius: height / 2
                                            color: appTheme.dark ? "#0affffff" : "#06000000"
                                            border.color: appTheme.line
                                            Row {
                                                id: chipContent
                                                anchors.centerIn: parent
                                                spacing: 8
                                                Label { text: modelData.title; color: appTheme.accent; font.pixelSize: 12; font.bold: true }
                                                Label { text: modelData.value === undefined ? "" : modelData.value.toString(); textFormat: Text.PlainText; color: appTheme.text; font.pixelSize: 12 }
                                            }
                                        }
                                    }
                                    Repeater {
                                        model: spectrumTools.powerChips
                                        SpectrumPowerChip {
                                            required property var modelData
                                            theme: appTheme
                                            title: modelData.title
                                            value: modelData.value
                                        }
                                    }
                                    ProfileBandwidth {
                                        id: profileBandwidth
                                        visible: window.metadata.modulation_profile !== undefined
                                        theme: appTheme
                                        metadata: window.metadata.modulation_profile || ({profiles: []})
                                        enabled: !backend.busy
                                    }
                                }
                            }
                            ToolButton { text: "⇩"; font.pixelSize: 22; Layout.preferredWidth: 32; Layout.preferredHeight: 32; Accessible.name: "Export JSON"; ToolTip.visible: hovered; ToolTip.text: "Export JSON"; enabled: !window.blocked; onClicked: saveDialog.open() }
                            ToolButton { text: "×"; font.pixelSize: 22; Layout.preferredWidth: 32; Layout.preferredHeight: 32; Accessible.name: "Close capture"; ToolTip.visible: hovered; ToolTip.text: "Close capture"; enabled: !window.blocked; onClicked: backend.close_capture() }
                        }
                        RowLayout {
                            visible: (window.metadata.views || []).length > 0
                            spacing: 6
                            Repeater {
                                model: window.metadata.views || []
                                ToolButton {
                                    required property string modelData
                                    required property int index
                                    text: modelData
                                    Accessible.name: modelData
                                    readonly property bool selected: window.metadata.view_index === index
                                    Accessible.description: selected ? "Selected view" : "Show " + modelData
                                    enabled: !window.blocked
                                    onClicked: backend.select_view(index)
                                    background: Rectangle {
                                        radius: 6
                                        color: parent.selected ? appTheme.button : "transparent"
                                        border.color: parent.selected ? appTheme.accent : appTheme.line
                                    }
                                }
                            }
                        }
                        ModulationControls {
                            visible: window.metadata.modulation_profile !== undefined
                            theme: appTheme
                            metadata: window.metadata.modulation_profile || ({profiles: []})
                            Layout.fillWidth: true
                            onProfileRequested: index => backend.toggle_modulation_profile(index)
                            onMetricRequested: index => backend.select_modulation_metric(index)
                            onAllRequested: backend.select_all_modulation_profiles()
                            onCarrierRequested: index => backend.toggle_modulation_carrier(index)
                            onAllCarriersRequested: backend.select_all_modulation_carriers()
                        }
                        SpectrumTools {
                            id: spectrumTools
                            visible: window.metadata.spectrum_analysis !== undefined
                            enabled: !window.blocked
                            theme: appTheme
                            workspace: JSON.parse(backend.spectrum_workspace_json)
                            validateRange: (start, stop, unit) => backend.spectrum_range_error(start, stop, unit)
                            Layout.fillWidth: true
                            onRangeRequested: (start, stop, unit) => {
                                window.saveSpectrumPresentation()
                                backend.open_spectrum_band(start, stop, unit)
                                window.restoreSpectrumPresentation()
                            }
                            onTabRequested: index => {
                                window.saveSpectrumPresentation()
                                backend.select_spectrum_tab(index)
                                window.restoreSpectrumPresentation()
                            }
                            onCloseRequested: index => {
                                window.saveSpectrumPresentation()
                                backend.close_spectrum_tab(index)
                                const states = window.spectrumPresentations
                                for (let tab = index; tab < (spectrumTools.workspace.tabs || []).length; tab++) {
                                    states[tab] = states[tab + 1]
                                }
                                delete states[(spectrumTools.workspace.tabs || []).length]
                                window.restoreSpectrumPresentation()
                            }
                        }
                        SpectrumControls {
                            id: spectrumControls
                            visible: window.metadata.spectrum_analysis !== undefined
                            enabled: !window.blocked
                            theme: appTheme
                            sampleCount: window.metadata.sample_count || 0
                            averageWindow: window.viewport.spectrum_average ? window.viewport.spectrum_average.window_points : 0
                            Layout.fillWidth: true
                            onAverageRequested: windowPoints => backend.apply_spectrum_average(windowPoints)
                        }
                        SidPanel {
                            id: sidPanel
                            visible: spectrumControls.visible
                            Layout.fillWidth: true
                            enabled: !window.blocked
                            theme: appTheme
                            report: JSON.parse(backend.sid_json)
                            onAnalyze: minimum => backend.run_sid(minimum)
                            onCancel: backend.cancel_sid()
                            onSave: sidSaveDialog.open()
                            onZoom: (start, count) => {
                                if (spectrumTools.workspace.active > 0) {
                                    window.saveSpectrumPresentation()
                                    backend.select_spectrum_tab(0)
                                    window.restoreSpectrumPresentation()
                                }
                                backend.show_range(start, count)
                            }
                        }
                        ConstellationChart {
                            visible: window.viewport.constellation !== undefined
                            theme: appTheme
                            constellation: window.viewport.constellation || ({})
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            onBoundsRequested: (firstI, lastI, firstQ, lastQ) => backend.zoom_constellation(firstI, lastI, firstQ, lastQ)
                            onResetRequested: backend.select_view(0)
                        }
                        IqScatterChart {
                            id: singleIqChart
                            visible: window.metadata.view_index === 2
                            theme: appTheme
                            density: window.viewport.iq_density || ({})
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                        }
                        HistogramChart {
                            visible: window.metadata.histogram === true
                            theme: appTheme
                            viewport: window.viewport
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            onRangeRequested: (start, count) => backend.show_range(start, count)
                        }
                        FecSummaryChart {
                            visible: window.metadata.fec_summary !== undefined
                            theme: appTheme
                            metadata: window.metadata.fec_summary || ({profiles: [], profile_index: 0})
                            viewport: window.viewport
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            onProfileRequested: index => backend.select_fec_profile(index)
                            onTimeRangeRequested: (first, last) => backend.show_fec_time_range(first, last)
                            onRangeRequested: (start, count) => backend.show_range(start, count)
                        }
                        MeasurementChart {
                            sidBands: sidPanel.visible ? sidPanel.bands : []
                            spectrumEnabled: window.metadata.spectrum_analysis !== undefined
                            onFrequencyRequested: spectrumTools.openFrequency()
                            onPowerRequested: (first, last) => backend.calculate_spectrum_power(first, last)
                            showSpectrumAverage: spectrumControls.showAverage
                            visible: window.viewport.constellation === undefined && window.metadata.view_index !== 2 && window.metadata.histogram !== true && window.metadata.fec_summary === undefined
                            rxmerEnabled: window.metadata.title === "Downstream RxMER"
                            onBitLoadingRequested: { window.averageAnalysisSelected=false; bitLoadingDialog.openRange(window.viewport.start || 0, window.viewport.count || 0) }
                            stepPlot: window.metadata.modulation_profile !== undefined
                            unit: window.metadata.unit || "dB"
                            axisLabel: window.metadata.axis_label || "Amplitude"
                            minimum: window.metadata.minimum === undefined ? 0 : window.metadata.minimum
                            maximum: window.metadata.maximum === undefined ? 64 : window.metadata.maximum
                            theme: appTheme
                            viewport: window.viewport
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            onRangeRequested: (start, count) => backend.show_range(start, count)
                        }
                    }
                }

        }
    }
    }
}
