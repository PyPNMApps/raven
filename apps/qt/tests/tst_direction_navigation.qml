/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls
import QtTest
import "../qml"
import "helpers"

RenderTestCase {
    id: testCase
    name: "DirectionNavigation"
    width: 420; height: 1800; visible: true; when: windowShown
    Theme { id: appearance }
    DirectionNavigation {id: navigation; width: 400; theme: appearance}
    SignalSpy {id: single; target: navigation; signalName: "singleRequested"}
    SignalSpy {id: workspace; target: navigation; signalName: "workspaceRequested"}
    SignalSpy {id: fec; target: navigation; signalName: "fecRequested"}
    function init() {
        navigation.busy = false
        for (const name of ["toggleDownstream", "toggleUpstream", "toggleSharedMeasurements", "toggleRxmerTools", "togglePreEqTools", "toggleCmtsRxmerTools"])
            findChild(navigation,name).checked = false
        single.clear(); workspace.clear(); fec.clear()
    }
    function click(name) {
        const control = findChild(navigation,name)
        verify(control !== null)
        verify(waitForFrame(control))
        mouseClick(control)
    }
    function test_folders_start_collapsed_and_do_not_load_files() {
        compare(findChild(navigation,"toggleDownstream").checked,false)
        compare(findChild(navigation,"toggleUpstream").checked,false)
        click("toggleDownstream")
        click("toggleUpstream")
        compare(single.count,0); compare(workspace.count,0)
        verify(findChild(navigation,"toggleDownstream").checked)
    }
    function test_rust_route_reveals_expected_folder_and_preserves_other_folder() {
        navigation.reveal("upstream")
        verify(findChild(navigation,"toggleUpstream").checked)
        navigation.reveal("downstream")
        verify(findChild(navigation,"toggleDownstream").checked)
        verify(findChild(navigation,"toggleUpstream").checked)
        navigation.reveal("neutral")
        verify(findChild(navigation,"toggleSharedMeasurements").checked)
    }
    function test_fec_is_a_downstream_action() {
        navigation.reveal("downstream")
        click("showDownstreamFecPerformance")
        compare(fec.count,1)
        compare(workspace.count,0)
    }
    function test_collection_and_single_routes_and_busy_guard() {
        navigation.reveal("downstream")
        click("toggleRxmerTools")
        click("showRxmerPlayback")
        compare(workspace.signalArguments[0][0],"rxmer")
        compare(workspace.signalArguments[0][1],true)
        navigation.reveal("upstream")
        click("showCmtsRxmerSingle")
        compare(single.count,1)
        navigation.busy = true
        verify(!findChild(navigation,"showCmtsRxmerSingle").enabled)
        verify(!findChild(navigation,"showDownstreamFecPerformance").enabled)
        click("showCmtsRxmerSingle")
        compare(single.count,1)
    }
    function test_upstream_collection_actions_have_separate_routes() {
        navigation.showCmtsCollections()
        click("showCmtsRxmerMinAvgMax")
        compare(workspace.signalArguments[0][0],"cmts-rxmer")
        compare(workspace.signalArguments[0][1],false)
        click("showCmtsRxmerPlayback")
        compare(workspace.signalArguments[1][0],"cmts-rxmer")
        compare(workspace.signalArguments[1][1],true)
    }
    function test_iuc_action_retains_its_upstream_owner_and_busy_guard() {
        navigation.showIucPerformance()
        verify(findChild(navigation,"toggleUpstream").checked)
        verify(!findChild(navigation,"toggleDownstream").checked)
        click("showIucPerformance")
        compare(workspace.signalArguments[0][0],"iuc")
        compare(workspace.signalArguments[0][1],false)
        navigation.busy=true
        verify(!findChild(navigation,"showIucPerformance").enabled)
    }
    function test_both_theme_controls_have_readable_foreground() {
        navigation.reveal("upstream")
        for (const preference of [1,2]) {
            appearance.preference = preference
            const button = findChild(navigation,"showCmtsRxmerSingle")
            verify(waitForFrame(button))
            verify(button.visible)
            verify(button.palette.buttonText !== button.palette.button)
        }
    }
}
