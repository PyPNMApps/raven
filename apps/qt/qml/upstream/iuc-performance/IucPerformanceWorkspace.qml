/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Basic as Basic
import QtQuick.Layouts
import QtQuick.Dialogs
import "../../common/charts"
import "../../common/controls"

ColumnLayout {
    id: workspace
    required property Theme theme
    required property var service
    property url demoFolder
    readonly property var inputs: JSON.parse(service.inputs_json)
    readonly property var results: JSON.parse(service.result_json)
    readonly property var viewport: JSON.parse(service.chart_json)
    readonly property bool popupVisible: fecDialog.visible || receiverDialog.visible || inputDialog.visible || captureDialog.visible || exportDialog.visible
    property alias capturePicker: captureDialog
    property var selectedIucs: []
    property string iucCatalogKey: ""
    property bool ignorePreEq: false
    property bool bitLoading: false
    property var hiddenIucs: []
    readonly property var profiles: viewport.profiles || []
    function modulationFor(iuc) {
        return (inputs.modulations || {})[iuc] || ""
    }
    function toggleTrace(iuc) {
        hiddenIucs = hiddenIucs.includes(iuc) ? hiddenIucs.filter(value => value !== iuc) : hiddenIucs.concat(iuc)
    }
    onIucCatalogKeyChanged: hiddenIucs = []

    function openInputs() {
        if (service.busy) return
        syncCatalog()
        inputDialog.open()
    }
    function prepareTraffic() {
        inputDialog.awaitingPreparation = true
        workspace.service.prepare(JSON.stringify(selectedIucs), ignorePreEq,
            trafficMode.currentIndex === 0 ? "" : trafficAmount.text,
            trafficMode.currentIndex === 0 ? "allocation" : trafficUnit.currentText)
    }
    function openReceiverSettings() { receiverDialog.open() }
    function closeReceiverSettings() { receiverDialog.close() }
    function closeInputs() { inputDialog.close() }
    function chooseRole(role) {
        captureDialog.inputRole=role
        captureDialog.open()
    }
    function syncCatalog() {
        const key=JSON.stringify([inputs.setup,inputs.iucs])
        if (key!==iucCatalogKey) {
            iucCatalogKey=key
            selectedIucs=(inputs.iucs || []).slice()
        }
    }
    onInputsChanged: syncCatalog()
    spacing: 10
    Item {
        id: header
        Layout.fillWidth: true
        Layout.minimumWidth: 0
        Layout.maximumWidth: workspace.width
        readonly property bool stacked: width < heading.implicitWidth + actions.implicitWidth + 8
        implicitHeight: stacked ? heading.implicitHeight + 4 + actions.implicitHeight
                                : Math.max(heading.implicitHeight, actions.implicitHeight)

        RowLayout {
            id: heading
            anchors.left: parent.left
            anchors.right: header.stacked ? parent.right : actions.left
            anchors.rightMargin: header.stacked ? 0 : 8
            y: header.stacked ? 0 : (header.height - height) / 2
            spacing: 8
            Label {
                Layout.fillWidth: true
                text: "Upstream IUC Performance"
                color: workspace.theme.text
                font.bold: true
                font.pixelSize: 22
                Layout.minimumWidth: 0
                elide: Text.ElideRight
            }
            Basic.BusyIndicator {
                objectName: "iucRunActivity"
                running: workspace.service.running
                visible: running
                implicitWidth: 28
                implicitHeight: 28
                palette.dark: workspace.theme.accent
            }
            Label {
                objectName: "iucRunStatus"
                visible: workspace.service.running
                text: workspace.service.stopping ? "Stopping…" : "Running…"
                color: workspace.theme.text
            }
        }
        RowLayout {
            id: actions
            width: Math.min(implicitWidth, header.width)
            anchors.right: parent.right
            y: header.stacked ? heading.height + 4 : (header.height - height) / 2
            spacing: 8
            ThemeButton {
                id: resultsButton
                objectName: "iucFecResults"
                Layout.fillWidth: true
                Layout.minimumWidth: 0
                Binding { target: resultsButton.contentItem; property: "wrapMode"; value: Text.Wrap }
                theme: workspace.theme
                text: "IUC Performance Results"
                enabled: !workspace.service.busy && fecDialog.entries.length > 0
                onClicked: fecDialog.open()
            }
            ThemeButton {
                objectName: "iucStart"
                theme: workspace.theme
                text: "Start"
                enabled: workspace.service.prepared && !workspace.service.busy && !workspace.popupVisible
                onClicked: workspace.service.run()
            }
            ThemeButton {
                objectName: "iucStop"
                theme: workspace.theme
                text: "Stop"
                enabled: workspace.service.running && !workspace.service.stopping
                onClicked: workspace.service.cancel()
            }
        }
    }
    Flow {
        Layout.fillWidth:true;spacing:8
        ThemeButton {objectName:"iucSelectInputs";theme:workspace.theme;text:"Select inputs…";enabled:!workspace.service.busy;onClicked:workspace.openInputs()}
        ThemeButton {objectName:"iucReceiverSettings";theme:workspace.theme;text:"CMTS receiver settings…";enabled:workspace.service.prepared && !workspace.service.busy;onClicked:workspace.openReceiverSettings()}
        ThemeButton {objectName:"iucExport";theme:workspace.theme;text:"Export JSON";enabled:!workspace.service.busy && (workspace.results.entries || []).length>0;onClicked:exportDialog.open()}
        ThemeButton {objectName:"iucResetZoom";theme:workspace.theme;text:"Reset zoom";enabled:workspace.service.prepared && !workspace.service.busy;onClicked:workspace.service.show_range(0,0)}
        Basic.BusyIndicator {running:workspace.service.busy && !workspace.service.running;visible:running;implicitWidth:28;implicitHeight:28}
    }
    Label {
        visible:!workspace.service.prepared
        text:"Choose a simulation setup and CMTS RxMER capture. Current Pre-EQ is optional."
        color:workspace.theme.muted;wrapMode:Text.Wrap;Layout.fillWidth:true
    }
    Label {
        objectName: "iucAcceptedTraffic"
        visible: workspace.service.prepared
        Layout.fillWidth: true
        color: workspace.theme.muted
        text: workspace.viewport.requested_bits_per_iuc
            ? "Traffic per IUC · " + workspace.viewport.requested_bits_per_iuc + " payload bits"
            : "Traffic per IUC · Configured grants"
    }
    Flow {
        Layout.fillWidth: true
        Layout.preferredHeight: childrenRect.height
        spacing: 8
        visible: workspace.profiles.length > 0
        ThemeButton {
            objectName: "iucShannonMode"
            theme: workspace.theme
            text: "RxMER + Shannon MER"
            highlighted: !workspace.bitLoading
            onClicked: workspace.bitLoading = false
        }
        ThemeButton {
            objectName: "iucLoadingMode"
            theme: workspace.theme
            text: "IUC bit loading"
            highlighted: workspace.bitLoading
            onClicked: workspace.bitLoading = true
        }
        MeasurementToggle {
            id: probeToggle
            objectName: "iucProbeToggle"
            text: "Probe RxMER"
            theme: workspace.theme
            visible: !workspace.bitLoading
            checked: true
        }
        Repeater {
            model: workspace.profiles
            delegate: MeasurementToggle {
                required property var modelData
                required property int index
                objectName: "iucTrace" + modelData.iuc
                hoverEnabled: true
                Accessible.description: workspace.modulationFor(modelData.iuc)
                ToolTip.text: Accessible.description
                ToolTip.visible: hovered && ToolTip.text.length > 0
                theme: workspace.theme
                traceColor: theme.profileColor(index + 1)
                readonly property var uniformLevel: workspace.bitLoading ? modelData.uniform_bits_per_symbol : modelData.uniform_shannon_mer_db
                text: "IUC " + modelData.iuc + (uniformLevel == null ? "" : " · " +
                    (workspace.bitLoading ? uniformLevel + " bits/symbol" : uniformLevel.toFixed(2) + " dB"))
                implicitWidth: Math.max(108, contentItem.implicitWidth + leftPadding + rightPadding)
                checked: !workspace.hiddenIucs.includes(modelData.iuc)
                onClicked: workspace.toggleTrace(modelData.iuc)
            }
        }
    }
    CmtsReceiverSettingsDialog {
        id: receiverDialog
        objectName: "iucReceiverDialog"
        parent: Overlay.overlay
        theme: workspace.theme
        settings: workspace.viewport.receiver || null
    }
    MeasurementChart {
        objectName:"iucProbeChart"
        Layout.fillWidth:true;Layout.fillHeight:true;Layout.minimumHeight:220
        theme:workspace.theme;viewport:workspace.viewport.points ? workspace.viewport : ({points:[],total:0,start:0,count:0})
        axisLabel: workspace.bitLoading ? "IUC bit loading" : "Probe RxMER / ideal Shannon MER"
        unit: workspace.bitLoading ? "bits/symbol" : "dB"
        maximum: workspace.bitLoading ? 12 : 64
        showPrimaryTrace: !workspace.bitLoading && probeToggle.checked
        modulationAnalysisEnabled: false
        extraSeries: {
            const traces = []
            workspace.profiles.forEach((profile, index) => {
                if (!workspace.hiddenIucs.includes(profile.iuc)) {
                    traces.push({color: workspace.theme.profileColor(index + 1), step: true,
                        points: profile.points.map(point => ({frequency_hz: point.frequency_hz,
                            value: workspace.bitLoading ? point.bits_per_symbol : point.shannon_mer_db}))})
                }
            })
            return traces
        }
        onRangeRequested:(start,count)=>workspace.service.show_range(start,count)
    }
    IucFecResultsDialog {
        id: fecDialog
        objectName: "iucFecDialog"
        parent: Overlay.overlay
        theme: workspace.theme
        entries: workspace.results.entries || []
        modulations: workspace.inputs.modulations || ({})
    }
    Basic.Dialog {
        id:inputDialog;objectName:"iucInputDialog"
        parent:Overlay.overlay;anchors.centerIn:parent
        modal:true;width:Math.min(760,parent.width-32)
        closePolicy:workspace.service.busy ? Popup.NoAutoClose : Popup.CloseOnEscape
        title:"IUC Performance inputs"
        property bool awaitingPreparation:false
        property ThemePalette themePalette:ThemePalette {targetControl:inputDialog;theme:workspace.theme}
        background: Rectangle {
            color: workspace.theme.panel
            border.color: dropTarget.containsDrag ? workspace.theme.accent : workspace.theme.line
            border.width: dropTarget.containsDrag ? 2 : 1
            radius: 10
            CaptureDropArea {
                id: dropTarget
                objectName: "iucFileDrop"
                anchors.fill: parent
                theme: workspace.theme
                blocked: !inputDialog.opened || workspace.service.busy || captureDialog.visible
                maximumFiles: 3
                dropHint: "Drop IUC input files"
                onFilesDropped: urls => workspace.service.drop_files(urls, workspace.ignorePreEq)
            }
        }
        header:Label {text:inputDialog.title;color:workspace.theme.text;padding:16;font.bold:true}
        contentItem:ColumnLayout {
            spacing:12
            Label {text:"Drop the setup JSON, CMTS RxMER and optional current Pre-EQ here, together or one at a time. You can also browse below.";textFormat:Text.PlainText;color:workspace.theme.text;wrapMode:Text.Wrap;Layout.fillWidth:true}
            RowLayout {
                ThemeButton {objectName:"iucChooseSetup";theme:workspace.theme;text:"Simulation setup…";enabled:!workspace.service.busy;onClicked:workspace.chooseRole("setup")}
                Label {text:workspace.inputs.setup || "Not selected";textFormat:Text.PlainText;color:workspace.theme.muted;wrapMode:Text.Wrap;Layout.fillWidth:true}
            }
            RowLayout {
                ThemeButton {objectName:"iucChooseRxmer";theme:workspace.theme;text:"CMTS RxMER…";enabled:!workspace.service.busy;onClicked:workspace.chooseRole("rxmer")}
                Label {text:workspace.inputs.rxmer || "Not selected";textFormat:Text.PlainText;color:workspace.theme.muted;wrapMode:Text.Wrap;Layout.fillWidth:true}
            }
            RowLayout {
                ThemeButton {objectName:"iucChoosePreEq";theme:workspace.theme;text:"Current Pre-EQ…";enabled:!workspace.service.busy;onClicked:workspace.chooseRole("pre_eq")}
                Label {text:workspace.inputs.pre_eq || "Optional";textFormat:Text.PlainText;color:workspace.theme.muted;wrapMode:Text.Wrap;Layout.fillWidth:true}
                Basic.CheckBox {objectName:"iucIgnorePreEq";text:"Ignore";enabled:!!workspace.inputs.pre_eq && !workspace.service.busy;checked:workspace.ignorePreEq;onToggled:workspace.ignorePreEq=checked}
            }
            Label {
                objectName: "iucDropStatus"
                Layout.fillWidth: true
                visible: text.length > 0
                color: workspace.theme.muted
                wrapMode: Text.Wrap
                textFormat: Text.PlainText
                text: {
                    switch (workspace.inputs.drop_check) {
                    case "compatible": return "Files compatible. Choose the IUCs to test."
                    case "compatible_without_retained_bank": return "Setup and RxMER compatible. Retained Pre-EQ excluded from this check."
                    case "awaiting_inputs":
                        if (!workspace.inputs.setup && !workspace.inputs.rxmer) return "Add the setup and CMTS RxMER to check compatibility."
                        return workspace.inputs.setup ? "Add CMTS RxMER to check compatibility." : "Add the setup to check compatibility."
                    default: return ""
                    }
                }
            }
            RowLayout {
                enabled: !workspace.service.busy
                Label { text: "Traffic per IUC"; color: workspace.theme.text }
                ThemeComboBox {
                    id: trafficMode
                    objectName: "iucTrafficMode"
                    theme: workspace.theme
                    implicitContentWidthPolicy: Basic.ComboBox.WidestTextWhenCompleted
                    Accessible.name: "Traffic per IUC"
                    model: ["Configured grants", "Fixed payload"]
                }
                ThemeTextField {
                    id: trafficAmount
                    objectName: "iucTrafficAmount"
                    theme: workspace.theme
                    visible: trafficMode.currentIndex === 1
                    Layout.preferredWidth: 110
                    Accessible.name: "Payload amount per IUC"
                    text: "1"
                    maximumLength: 20
                    validator: RegularExpressionValidator { regularExpression: /[1-9][0-9]{0,19}/ }
                }
                ThemeComboBox {
                    id: trafficUnit
                    objectName: "iucTrafficUnit"
                    theme: workspace.theme
                    visible: trafficAmount.visible
                    Accessible.name: "Payload unit"
                    model: ["bits", "bytes", "KiB", "MiB"]
                    currentIndex: 2
                }
            }
            Flow {
                Layout.fillWidth:true;spacing:8
                Repeater {
                    model:workspace.inputs.iucs || []
                    delegate:Basic.CheckBox {
                        required property int modelData
                        objectName:"iucSelected_"+modelData
                        hoverEnabled: true
                        Accessible.description: workspace.modulationFor(modelData)
                        ToolTip.text: Accessible.description
                        ToolTip.visible: hovered && ToolTip.text.length > 0
                        text:"IUC "+modelData
                        enabled:!workspace.service.busy
                        checked:workspace.selectedIucs.indexOf(modelData)>=0
                        onToggled: {
                            const selected=workspace.selectedIucs.filter(value=>value!==modelData)
                            if (checked) selected.push(modelData)
                            workspace.selectedIucs=selected
                        }
                    }
                }
            }
            Basic.BusyIndicator {running:workspace.service.busy;visible:running;Layout.alignment:Qt.AlignHCenter}
        }
        footer:Basic.DialogButtonBox {
            ThemeButton {
                objectName:"iucContinue";theme:workspace.theme;text:"Continue"
                enabled:!workspace.service.busy && !!workspace.inputs.setup && !!workspace.inputs.rxmer && workspace.selectedIucs.length>0
                    && (trafficMode.currentIndex === 0 || trafficAmount.acceptableInput)
                onClicked: workspace.prepareTraffic()
            }
            ThemeButton {theme:workspace.theme;text:"Close";onClicked:{if(workspace.service.busy) workspace.service.cancel();inputDialog.close()}}
        }
        onClosed:awaitingPreparation=false
    }
    Connections {
        target:workspace.service
        function onBusyChanged() {
            if (inputDialog.awaitingPreparation && !workspace.service.busy && workspace.service.prepared && workspace.service.error_message.length===0) inputDialog.close()
        }
    }
    FileDialog {
        id:captureDialog
        property string inputRole:"rxmer"
        title:inputRole==="setup" ? "Open explicit IUC simulation setup" : inputRole==="pre_eq" ? "Open current Pre-EQ capture" : "Open CMTS RxMER capture"
        currentFolder:workspace.demoFolder
        nameFilters:inputRole==="setup" ? ["IUC simulation setup (*.json)","All files (*)"] : ["PNM captures (*)"]
        onAccepted:workspace.service.choose_file(inputRole,selectedFile)
    }
    FileDialog {
        id:exportDialog;title:"Export IUC performance results"
        fileMode:FileDialog.SaveFile;nameFilters:["JSON files (*.json)"];defaultSuffix:"json"
        onAccepted:workspace.service.export_results(selectedFile)
    }
}
