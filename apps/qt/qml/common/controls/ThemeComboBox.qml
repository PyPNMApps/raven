/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls.Basic as Basic

Basic.ComboBox {
    id: control
    required property Theme theme
    property ThemePalette themePalette: ThemePalette { targetControl: control; theme: control.theme }

    padding: 4
    spacing: 6
    indicator: Text {
        x: control.mirrored ? control.padding : control.width - width - control.padding
        y: control.topPadding + (control.availableHeight - height) / 2
        text: "▾"
        color: control.enabled ? control.theme.text : control.theme.muted
        font: control.font
    }
    background: Rectangle {
        implicitWidth: 120
        implicitHeight: 28
        radius: 4
        color: control.down ? control.theme.accentSoft : control.theme.button
        border.color: control.visualFocus ? control.theme.accent : control.theme.line
    }
    delegate: Basic.ItemDelegate {
        required property int index
        width: ListView.view.width
        text: control.textAt(index)
        highlighted: control.highlightedIndex === index
        hoverEnabled: control.hoverEnabled
        font.weight: control.currentIndex === index ? Font.DemiBold : Font.Normal
        palette.text: control.theme.text
        palette.highlightedText: control.theme.text
        background: Rectangle {
            color: parent.highlighted || parent.hovered ? control.theme.accentSoft : control.theme.panel
        }
    }
}
