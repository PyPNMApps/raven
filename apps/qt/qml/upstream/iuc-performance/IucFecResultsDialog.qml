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
    readonly property var entry: entries[selector.currentIndex] || null
    property ThemePalette themePalette: ThemePalette { targetControl: dialog; theme: dialog.theme }
    title: "IUC FEC results"
    modal: true
    anchors.centerIn: parent
    width: Math.min(1020, parent.width - 32)
    closePolicy: Basic.Popup.CloseOnEscape
    onAboutToShow: selector.currentIndex = entries.length ? 0 : -1
    background: Rectangle { radius: 8; color: dialog.theme.panel; border.color: dialog.theme.line }
    header: Basic.Label { text: dialog.title; color: dialog.theme.text; font.bold: true; padding: 16 }
    contentItem: ColumnLayout {
        spacing: 12
        RowLayout {
            spacing: 8
            ThemeComboBox {
                id: selector
                objectName: "iucFecSelector"
                theme: dialog.theme
                Accessible.name: "IUC result"
                Accessible.description: dialog.entry ? dialog.modulations[dialog.entry.iuc] || "" : ""
                hoverEnabled: true
                Basic.ToolTip.text: Accessible.description
                Basic.ToolTip.visible: hovered && Basic.ToolTip.text.length > 0
                model: dialog.entries.map(result => "IUC " + result.iuc)
            }
            ThemeButton {
                objectName: "iucFecPrevious"
                theme: dialog.theme
                text: "Previous"
                enabled: selector.currentIndex > 0
                onClicked: selector.decrementCurrentIndex()
            }
            ThemeButton {
                objectName: "iucFecNext"
                theme: dialog.theme
                text: "Next"
                enabled: selector.currentIndex + 1 < dialog.entries.length
                onClicked: selector.incrementCurrentIndex()
            }
        }
        Basic.Label {
            objectName: "iucFecOutcome"
            visible: !!dialog.entry
            text: dialog.entry ? dialog.entry.status || (dialog.entry.error ? "Failed before execution" : "Not started") : ""
            color: dialog.theme.text
            font.bold: true
        }
        GridLayout {
            id: grid
            objectName: "iucFecMetrics"
            Layout.fillWidth: true
            columnSpacing: 8
            rowSpacing: 8
            uniformCellWidths: true
            columns: Math.max(1, Math.min(7, Math.floor((dialog.availableWidth + columnSpacing) / (116 + columnSpacing))))
            readonly property var metrics: dialog.entry ? [
                {title: "Compared bits", value: dialog.entry.compared_source_bits},
                {title: "Bit errors", value: dialog.entry.bit_errors},
                {title: "Payload BER", value: dialog.entry.ber},
                {title: "LDPC words", value: dialog.entry.fec && dialog.entry.fec.total_cw},
                {title: "Corrected", value: dialog.entry.fec && dialog.entry.fec.ccw},
                {title: "Uncorrectable", value: dialog.entry.fec && dialog.entry.fec.ufec},
                {title: "Mean iterations", value: dialog.entry.fec && dialog.entry.fec.mean_iterations}
            ] : []
            Repeater {
                model: grid.metrics
                delegate: SpectrumPowerChip {
                    required property var modelData
                    required property int index
                    objectName: "iucMetricChip" + index
                    Layout.fillWidth: true
                    Layout.columnSpan: index === grid.metrics.length - 1 ? grid.columns - index % grid.columns : 1
                    theme: dialog.theme
                    title: modelData.title
                    value: modelData.value == null ? "—" : String(modelData.value)
                }
            }
        }
        Basic.Label {
            objectName: "iucFecError"
            Layout.fillWidth: true
            visible: text.length > 0
            text: dialog.entry && dialog.entry.error ? dialog.entry.error.message : ""
            textFormat: Text.PlainText
            color: dialog.theme.text
            wrapMode: Text.Wrap
        }
    }
    footer: Basic.DialogButtonBox {
        ThemeButton { objectName: "iucFecClose"; theme: dialog.theme; text: "Close"; onClicked: dialog.close() }
    }
}
