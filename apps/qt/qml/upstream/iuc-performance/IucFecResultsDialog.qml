/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls.Basic as Basic
import QtQuick.Layouts
import "../../common/controls"

Basic.Dialog {
    id: dialog
    required property Theme theme
    required property var entries
    required property var modulations
    readonly property int iucColumnWidth: 112
    readonly property var metricTitles: ["Compared bits", "Bit errors", "Payload BER", "LDPC words",
                                         "Corrected", "Uncorrectable", "Mean iterations"]
    property ThemePalette themePalette: ThemePalette { targetControl: dialog; theme: dialog.theme }
    title: "IUC Performance Results"
    modal: true
    anchors.centerIn: parent
    width: Math.min(1120, parent.width - 32)
    height: Math.min(implicitHeight, parent.height - 32)
    closePolicy: Basic.Popup.CloseOnEscape
    background: Rectangle { radius: 8; color: dialog.theme.panel; border.color: dialog.theme.line }
    header: Basic.Label { text: dialog.title; color: dialog.theme.text; font.bold: true; padding: 16 }
    contentItem: Basic.ScrollView {
        id: scroll
        clip: true
        contentWidth: availableWidth
        contentHeight: table.implicitHeight
        implicitHeight: contentHeight
        Basic.ScrollBar.horizontal.policy: Basic.ScrollBar.AlwaysOff
        ColumnLayout {
            id: table
            width: scroll.availableWidth
            spacing: 8
            RowLayout {
                Layout.fillWidth: true
                spacing: 6
                Basic.Label {
                    Layout.minimumWidth: dialog.iucColumnWidth
                    Layout.maximumWidth: dialog.iucColumnWidth
                    text: "IUC / outcome"
                    color: dialog.theme.muted
                }
                Repeater {
                    model: dialog.metricTitles
                    delegate: Basic.Label {
                        required property string modelData
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1
                        Layout.minimumWidth: 0
                        horizontalAlignment: Text.AlignHCenter
                        wrapMode: Text.Wrap
                        text: modelData
                        color: dialog.theme.muted
                    }
                }
            }
            Repeater {
                model: dialog.entries
                delegate: ColumnLayout {
                    id: resultRow
                    required property var modelData
                    Layout.fillWidth: true
                    spacing: 4
                    Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: dialog.theme.line }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 6
                        ColumnLayout {
                            Layout.minimumWidth: dialog.iucColumnWidth
                            Layout.maximumWidth: dialog.iucColumnWidth
                            spacing: 2
                            MetadataChip {
                                id: iucChip
                                objectName: "iucFecChip" + resultRow.modelData.iuc
                                theme: dialog.theme
                                title: "IUC"
                                value: String(resultRow.modelData.iuc)
                                Accessible.description: dialog.modulations[resultRow.modelData.iuc] || ""
                                HoverHandler { id: hover }
                                Basic.ToolTip.text: Accessible.description
                                Basic.ToolTip.visible: hover.hovered && Basic.ToolTip.text.length > 0
                            }
                            Basic.Label {
                                objectName: "iucFecOutcome" + resultRow.modelData.iuc
                                Layout.fillWidth: true
                                wrapMode: Text.Wrap
                                text: resultRow.modelData.status || (resultRow.modelData.error ? "Failed before execution" : "Not started")
                                color: dialog.theme.text
                            }
                        }
                        Repeater {
                            model: [resultRow.modelData.compared_source_bits, resultRow.modelData.bit_errors,
                                    resultRow.modelData.ber, resultRow.modelData.fec && resultRow.modelData.fec.total_cw,
                                    resultRow.modelData.fec && resultRow.modelData.fec.ccw,
                                    resultRow.modelData.fec && resultRow.modelData.fec.ufec,
                                    resultRow.modelData.fec && resultRow.modelData.fec.mean_iterations]
                            delegate: Basic.Label {
                                required property var modelData
                                required property int index
                                objectName: "iucFecValue" + resultRow.modelData.iuc + "_" + index
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                Layout.minimumWidth: 0
                                horizontalAlignment: Text.AlignHCenter
                                wrapMode: Text.WrapAnywhere
                                text: modelData == null ? "—" : String(modelData)
                                color: dialog.theme.text
                                font.bold: true
                                Accessible.name: iucChip.Accessible.name + ", " + dialog.metricTitles[index] + ": " + text
                            }
                        }
                    }
                    Basic.Label {
                        objectName: "iucFecError" + resultRow.modelData.iuc
                        Layout.fillWidth: true
                        visible: text.length > 0
                        text: resultRow.modelData.error ? resultRow.modelData.error.message : ""
                        textFormat: Text.PlainText
                        color: dialog.theme.text
                        wrapMode: Text.Wrap
                    }
                }
            }
        }
    }
    footer: Basic.DialogButtonBox {
        ThemeButton { objectName: "iucFecClose"; theme: dialog.theme; text: "Close"; onClicked: dialog.close() }
    }
}
