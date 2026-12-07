/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtTest
import "../qml" as Legacy
import "../qml/common/controls" as Controls
import "../qml/common/charts" as Charts
import "../qml/shell" as Shell

TestCase {
    id: testCase
    name: "DirectionalOwnership"
    width: 900; height: 600
    when: windowShown
    Component { id: legacyTheme; Legacy.Theme {} }
    Component { id: canonicalTheme; Controls.Theme {} }
    Component { id: legacyChart; Legacy.MeasurementChart {} }
    Component { id: canonicalChart; Charts.MeasurementChart {} }
    Component { id: legacyNavigation; Legacy.DirectionNavigation {} }
    Component { id: canonicalNavigation; Shell.DirectionNavigation {} }

    function test_canonical_themes_are_accepted_by_old_file_imports_data() {
        return [{tag:"dark",preference:1},{tag:"light",preference:2}]
    }
    function test_canonical_themes_are_accepted_by_old_file_imports(data) {
        const theme=createTemporaryObject(canonicalTheme,testCase,{preference:data.preference})
        verify(theme)
        const chart=createTemporaryObject(legacyChart,testCase,{theme:theme,width:700,height:300})
        verify(chart)
        compare(chart.theme,theme)
        const nav=createTemporaryObject(legacyNavigation,testCase,{theme:theme})
        verify(nav)
        compare(nav.activeDirection,"neutral")
        nav.reveal("upstream")
        verify(findChild(nav,"toggleUpstream").checked)
    }
    function test_legacy_theme_subclasses_work_with_canonical_components_data() {
        return [{tag:"dark",preference:1},{tag:"light",preference:2}]
    }
    function test_legacy_theme_subclasses_work_with_canonical_components(data) {
        const theme=createTemporaryObject(legacyTheme,testCase,{preference:data.preference})
        verify(theme)
        const chart=createTemporaryObject(canonicalChart,testCase,{theme:theme,width:700,height:300})
        verify(chart)
        compare(chart.theme,theme)
        const nav=createTemporaryObject(canonicalNavigation,testCase,{theme:theme})
        verify(nav)
        nav.showIucPerformance()
        verify(findChild(nav,"toggleUpstream").checked)
        verify(!findChild(nav,"toggleDownstream").checked)
    }
}
