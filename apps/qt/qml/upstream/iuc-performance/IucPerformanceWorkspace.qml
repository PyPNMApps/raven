/*
 * Copyright 2026 PNM Viewer contributors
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
    readonly property bool popupVisible: inputDialog.visible || captureDialog.visible || exportDialog.visible
    property alias capturePicker: captureDialog
    property var selectedIucs: []
    property string iucCatalogKey: ""
    property bool ignorePreEq: false
    function openInputs() {
        if (service.busy) return
        syncCatalog()
        inputDialog.open()
    }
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
    Label {text:"Upstream IUC Performance";color:workspace.theme.text;font.bold:true;font.pixelSize:22}
    Flow {
        Layout.fillWidth:true;spacing:8
        ThemeButton {objectName:"iucSelectInputs";theme:workspace.theme;text:"Select inputs…";enabled:!workspace.service.busy;onClicked:workspace.openInputs()}
        ThemeButton {objectName:"iucRun";theme:workspace.theme;text:"Run selected IUCs";enabled:workspace.service.prepared && !workspace.service.busy;onClicked:workspace.service.run()}
        ThemeButton {objectName:"iucCancel";theme:workspace.theme;text:"Cancel";visible:workspace.service.busy;onClicked:workspace.service.cancel()}
        ThemeButton {objectName:"iucExport";theme:workspace.theme;text:"Export JSON";enabled:!workspace.service.busy && (workspace.results.entries || []).length>0;onClicked:exportDialog.open()}
        ThemeButton {objectName:"iucResetZoom";theme:workspace.theme;text:"Reset zoom";enabled:workspace.service.prepared && !workspace.service.busy;onClicked:workspace.service.show_range(0,0)}
        Basic.BusyIndicator {running:workspace.service.busy;visible:running;implicitWidth:28;implicitHeight:28}
    }
    Label {
        visible:!workspace.service.prepared
        text:"Choose a simulation setup and CMTS RxMER capture. Current Pre-EQ is optional."
        color:workspace.theme.muted;wrapMode:Text.Wrap;Layout.fillWidth:true
    }
    MeasurementChart {
        objectName:"iucProbeChart"
        Layout.fillWidth:true;Layout.fillHeight:true;Layout.minimumHeight:220
        theme:workspace.theme;viewport:workspace.viewport.points ? workspace.viewport : ({points:[],total:0,start:0,count:0})
        axisLabel:"Probe RxMER";unit:"dB";rxmerEnabled:true;modulationAnalysisEnabled:false
        onRangeRequested:(start,count)=>workspace.service.show_range(start,count)
    }
    Basic.ScrollView {
        Layout.fillWidth:true
        Layout.preferredHeight:Math.min(300,outcomes.implicitHeight+12)
        clip:true;contentWidth:availableWidth
        ColumnLayout {
            id:outcomes;width:parent.width;spacing:12
            Repeater {
                model:workspace.results.entries || []
                delegate:ColumnLayout {
                    required property var modelData
                    Layout.fillWidth:true
                    Label {
                        text:"IUC "+modelData.iuc+" · "+(modelData.status || (modelData.error ? "Failed before execution" : "Not started"))
                        textFormat:Text.PlainText;color:workspace.theme.text;font.bold:true
                    }
                    Flow {
                        Layout.fillWidth:true;spacing:8
                        SpectrumPowerChip {theme:workspace.theme;title:"Compared bits";value:modelData.compared_source_bits===null ? "—" : String(modelData.compared_source_bits)}
                        SpectrumPowerChip {theme:workspace.theme;title:"Bit errors";value:modelData.bit_errors===null ? "—" : String(modelData.bit_errors)}
                        SpectrumPowerChip {theme:workspace.theme;title:"Payload BER";value:modelData.ber===null ? "—" : String(modelData.ber)}
                        SpectrumPowerChip {theme:workspace.theme;title:"LDPC words";value:modelData.fec ? String(modelData.fec.total_cw) : "—"}
                        SpectrumPowerChip {theme:workspace.theme;title:"Corrected";value:modelData.fec ? String(modelData.fec.ccw) : "—"}
                        SpectrumPowerChip {theme:workspace.theme;title:"Uncorrectable";value:modelData.fec ? String(modelData.fec.ufec) : "—"}
                        SpectrumPowerChip {theme:workspace.theme;title:"Mean iterations";value:modelData.fec && modelData.fec.mean_iterations!==null ? String(modelData.fec.mean_iterations) : "—"}
                    }
                    Label {visible:!!modelData.error;text:modelData.error ? modelData.error.message : "";textFormat:Text.PlainText;color:workspace.theme.text;wrapMode:Text.Wrap;Layout.fillWidth:true}
                }
            }
        }
    }
    Basic.Dialog {
        id:inputDialog;objectName:"iucInputDialog"
        parent:Overlay.overlay;anchors.centerIn:parent
        modal:true;width:Math.min(760,parent.width-32)
        closePolicy:workspace.service.busy ? Popup.NoAutoClose : Popup.CloseOnEscape
        title:"IUC Performance inputs"
        property bool awaitingPreparation:false
        property ThemePalette themePalette:ThemePalette {targetControl:inputDialog;theme:workspace.theme}
        background:Rectangle {color:workspace.theme.panel;border.color:workspace.theme.line;radius:10}
        header:Label {text:inputDialog.title;color:workspace.theme.text;padding:16;font.bold:true}
        contentItem:ColumnLayout {
            spacing:12
            Label {text:"Select an explicit simulation setup, then CMTS RxMER. Add current Pre-EQ when available. Choose the advertised IUCs to test and press Continue.";textFormat:Text.PlainText;color:workspace.theme.text;wrapMode:Text.Wrap;Layout.fillWidth:true}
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
            Flow {
                Layout.fillWidth:true;spacing:8
                Repeater {
                    model:workspace.inputs.iucs || []
                    delegate:Basic.CheckBox {
                        required property int modelData
                        objectName:"iucSelected_"+modelData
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
                onClicked: {inputDialog.awaitingPreparation=true;workspace.service.prepare(JSON.stringify(workspace.selectedIucs),workspace.ignorePreEq)}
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
