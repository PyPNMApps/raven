/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../common/controls"

ColumnLayout {
    id: panel
    required property Theme theme
    property var report: ({})
    property int selected: -1
    property bool isolated: false
    property bool showBands: true
    property bool showTable: true
    readonly property bool running: ["running", "pending"].includes(report.status)
    readonly property var original: report.baseline || report
    readonly property var findings: report.findings || report.candidates || []
    readonly property var current: rows.length ? rows[Math.max(0, Math.min(selected, rows.length - 1))].candidate : null
    readonly property var rows: {
        const result = []
        for (const candidate of findings)
            for (const range of candidate.ranges)
                result.push({candidate, range})
        // Put the new interpretations first while retaining all baseline rows.
        if (report.findings) {
            const expanded = ["irregular_wave", "excess_band", "floor_rise", "product",
                              "low_pass", "high_pass", "band_pass", "band_stop", "level_mismatch"]
            result.sort((a,b) => Number(expanded.includes(b.candidate.shape))
                               - Number(expanded.includes(a.candidate.shape)))
        }
        return result
    }
    readonly property var bands: !showBands ? [] : rows.map((row, i) => ({
        first: row.range.first_center_hz, last: row.range.last_center_hz,
        selected: i === selected
    })).filter(band => !isolated || band.selected)
    readonly property string summary: ({
        completed: findings.length === 1 ? "1 candidate"
                     : findings.length + " candidates",
        truncated: "Partial results",
        no_candidates: "No candidates",
        insufficient_evidence: "Insufficient evidence",
        failed: "Analysis failed",
        canceled: "Canceled",
        running: "Analyzing…",
        pending: "Pending",
        unsupported: "Unsupported"
    })[report.status] || "Pending"
    signal analyze(real minimum)
    signal cancel()
    signal save()
    signal zoom(int start, int count)
    onReportChanged: {
        selected = -1
        isolated = false
        const source = report.baseline || report
        if (source.config) minimum.text = String(source.config.min_change_db)
    }
    function zoomSelected() {
        if (selected < 0) return
        const r = rows[selected].range
        const pad = Math.max(2, Math.ceil((r.last_bin - r.first_bin + 1) * 0.1))
        const start = Math.max(0, r.first_bin - pad)
        zoom(start, Math.min(original.source.bin_count, r.last_bin + 1 + pad) - start)
    }

    GridLayout {
        Layout.fillWidth: true
        columns: panel.width < 850 ? 4 : 9
        Label {
            text: "Experimental SID · " + panel.summary
            color: panel.theme.text
            font.bold: true
            Layout.columnSpan: panel.width < 850 ? 4 : 1
            Layout.fillWidth: true
            elide: Text.ElideRight
        }
        MeasurementToggle {
            theme: panel.theme
            text: "Bands"
            implicitWidth: 78
            checked: panel.showBands
            traceColor: panel.theme.accent
            onClicked: panel.showBands = !panel.showBands
        }
        MeasurementToggle {
            theme: panel.theme
            text: "Table"
            implicitWidth: 76
            checked: panel.showTable
            showIndicator: false
            onClicked: panel.showTable = !panel.showTable
        }
        ThemeButton {
            theme: panel.theme
            text: panel.isolated ? "Show all" : "Isolate"
            implicitWidth: 78
            enabled: panel.selected >= 0
            onClicked: { panel.showBands = true; panel.isolated = !panel.isolated }
        }
        ThemeButton {
            theme: panel.theme
            text: "Zoom"
            implicitWidth: 68
            enabled: panel.selected >= 0
            onClicked: panel.zoomSelected()
        }
        Label { text: "Min dB"; color: panel.theme.muted }
        ThemeTextField {
            id: minimum
            theme: panel.theme
            text: "3"
            Accessible.name: "Minimum change in dB"
            validator: DoubleValidator { bottom: 0.01; top: 65536; locale: "C"; notation: DoubleValidator.StandardNotation }
            Layout.preferredWidth: 56
            onAccepted: if (acceptableInput) panel.analyze(Number(text))
        }
        ThemeButton {
            theme: panel.theme
            text: panel.running ? "Cancel" : "Rerun"
            implicitWidth: 75
            enabled: panel.running || minimum.acceptableInput
            onClicked: panel.running ? panel.cancel() : panel.analyze(Number(minimum.text))
        }
        ThemeButton {
            theme: panel.theme
            text: "SID JSON"
            enabled: !!panel.original.config
            onClicked: panel.save()
        }
    }
    component Cells: Row {
        required property var values
        property bool header: false
        Repeater {
            model: parent.values
            Label {
                required property int index
                required property string modelData
                width: parent.width * [0.18, 0.12, 0.12, 0.08, 0.08, 0.12, 0.17, 0.13][index]
                text: modelData
                font.pixelSize: 12
                font.bold: parent.header
                color: parent.header ? panel.theme.muted : panel.theme.text
                elide: Text.ElideRight
                leftPadding: 4
                ToolTip.visible: hover.hovered && truncated
                ToolTip.text: text
                HoverHandler { id: hover }
            }
        }
    }
    Cells {
        visible: results.visible
        Layout.fillWidth: true
        header: true
        values: ["Shape", "Start MHz", "End MHz", "First bin", "Last bin", "Δ dB", "Method", "Evidence"]
    }
    ListView {
        id: results
        visible: panel.showTable && count > 0
        Layout.fillWidth: true
        Layout.preferredHeight: Math.min(3, count) * 23
        clip: true
        model: panel.rows
        ScrollBar.vertical: ScrollBar {}
        delegate: ItemDelegate {
            required property var modelData
            required property int index
            readonly property var c: modelData.candidate
            readonly property var r: modelData.range
            width: results.width
            height: 23
            padding: 0
            background: Rectangle {
                color: panel.selected === index || parent.hovered ? panel.theme.accentSoft : panel.theme.panel
            }
            contentItem: Cells {
                values: [c.shape.replace(/_/g," "), (r.first_center_hz/1e6).toFixed(6),
                         (r.last_center_hz/1e6).toFixed(6), String(r.first_bin), String(r.last_bin),
                         c.change_db.toFixed(3), c.method.replace(/_/g," "), "Candidate"]
            }
            Accessible.name: c.shape + " bins " + r.first_bin + " to " + r.last_bin
            onClicked: { panel.selected = index; panel.showBands = true }
        }
    }
    Label {
        Layout.fillWidth: true
        visible: results.visible && !!panel.current && !!panel.current.limitation
        color: panel.theme.text
        textFormat: Text.PlainText
        font.pixelSize: 12
        wrapMode: Text.WordWrap
        text: {
            const c = panel.current
            if (!c || !c.limitation) return ""
            const metrics = [(c.width_hz / 1e6).toFixed(3) + " MHz wide"]
            if (c.depth_db !== null) metrics.push(c.depth_db.toFixed(2) + " dB deep")
            if (c.slope_db_per_mhz !== null) metrics.push(c.slope_db_per_mhz.toFixed(3) + " dB/MHz")
            if (c.periods_hz.length)
                metrics.push("Periods " + c.periods_hz.map(v => (v/1e6).toFixed(2)).join(", ") + " MHz")
            if (c.transitions.length)
                metrics.push("Edges " + c.transitions.map(v => (v.midpoint_hz/1e6).toFixed(3)).join(", ") + " MHz")
            return c.shape.replace(/_/g, " ") + " · " + metrics.join(" · ") + " · Possible " + c.alternatives
                   + "\n" + c.limitation + ". " + c.corroboration + "."
        }
    }
}
