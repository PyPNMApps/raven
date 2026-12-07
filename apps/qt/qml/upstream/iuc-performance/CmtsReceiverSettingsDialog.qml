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
    required property var settings
    property ThemePalette themePalette: ThemePalette { targetControl: dialog; theme: dialog.theme }
    title: "CMTS receiver settings"
    modal: true
    anchors.centerIn: parent
    width: Math.min(560, parent.width - 32)
    height: Math.min(305, parent.height - 32)
    background: Rectangle { radius: 8; color: dialog.theme.panel; border.color: dialog.theme.line }
    header: Basic.Label { text: dialog.title; color: dialog.theme.text; font.bold: true; padding: 16 }
    contentItem: ColumnLayout {
        spacing: 10
        Repeater {
            model: dialog.settings ? [
                { name: "Received-pilot estimator", value: dialog.settings.estimator },
                { name: "Maximum pilot bracket gap", value: dialog.settings.maximum_pilot_gap + " carriers" + (dialog.settings.pilot_gap_active ? "" : " (inactive)") },
                { name: "Reference complex variance", value: dialog.settings.reference_variance },
                { name: "Equalizer response-power floor", value: dialog.settings.equalizer_power_floor },
                { name: "LDPC iteration limit", value: dialog.settings.ldpc_iterations }
            ] : []
            delegate: RowLayout {
                required property var modelData
                Layout.fillWidth: true
                Basic.Label { text: modelData.name; color: dialog.theme.muted; Layout.fillWidth: true; wrapMode: Text.Wrap }
                Basic.Label { text: String(modelData.value); color: dialog.theme.text; font.bold: true }
            }
        }
    }
    footer: Basic.DialogButtonBox {
        ThemeButton { theme: dialog.theme; text: "Close"; onClicked: dialog.close() }
    }
}
