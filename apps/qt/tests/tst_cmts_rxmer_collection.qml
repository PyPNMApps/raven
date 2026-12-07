/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls
import QtTest
import "../qml"
import "../qml/upstream/rxmer"
import "helpers"

RenderTestCase {
    id: testCase
    name: "CmtsRxMerCollection"
    width:1280;height:820;visible:true;when:windowShown
    Theme {id:appearance}
    QtObject {
        id:service
        property string rxmer_collection_catalog:"{}"
        property string rxmer_collection_view:"{}"
        property bool rxmer_collection_busy:false
        property int selectedGroup:-1
        property var range:[]
        property var frame:[]
        function select_rxmer_group(group){selectedGroup=group}
        function show_rxmer_collection_range(start,count){range=[start,count]}
        function show_rxmer_frame(group,index,start,count){frame=[group,index,start,count]}
        function cancel_rxmer_collection(){rxmer_collection_busy=false}
    }
    CmtsRxMerWorkspace {id:workspace;anchors.fill:parent;theme:appearance;service:service}
    SignalSpy {id:fileSelection;target:workspace;signalName:"chooseFile"}
    SignalSpy {id:exportSelection;target:workspace;signalName:"exportRequested"}
    function init() {
        workspace.closeDialogs()
        service.rxmer_collection_busy=false
        service.rxmer_collection_catalog="{}";service.rxmer_collection_view="{}"
        workspace.playbackMode=false
        service.selectedGroup=-1;service.range=[];service.frame=[]
        fileSelection.clear();exportSelection.clear()
    }
    function loadView() {
        const group={id:0,label:"Interface 4294967295",mac_address:"00:ca:00:00:00:01",if_index:4294967295,ccap_id:"<b>ccap.invalid</b>",zero_frequency_hz:10000000,first_active_subcarrier_index:148,spacing_hz:25000,sample_count:10,
            sources:[{name:"late-name",capture_time:1800000000},{name:"early-name",capture_time:1800000030}]}
        service.rxmer_collection_catalog=JSON.stringify({groups:[group]})
        workspace.closeDialogs()
        workspace.selectGroup(group.mac_address,0)
        const points=[{sample_index:2,frequency_hz:13750000,value:36},{sample_index:3,frequency_hz:13775000,value:36.5},{sample_index:4,frequency_hz:13800000,value:null},{sample_index:5,frequency_hz:13825000,value:35.5}]
        service.rxmer_collection_view=JSON.stringify({group:group,start:2,count:4,total:10,capture_count:2,first_epoch:1800000000,last_epoch:1800000030,points:points,rxmer_statistics:{minimum:points,maximum:points}})
    }
    function test_upstream_source_labels_are_plain_and_u32_interface_survives_data(){return [{tag:"dark",theme:1},{tag:"light",theme:2}]}
    function test_upstream_source_labels_are_plain_and_u32_interface_survives(data) {
        appearance.preference=data.theme
        loadView()
        const ccap=findChild(workspace,"rxmerCollectionCcap")
        const label=findChild(ccap,"metadataChipValue")
        compare(label.text,"<b>ccap.invalid</b>")
        compare(label.textFormat,Text.PlainText)
        compare(findChild(workspace,"rxmerCollectionInterface").title,"Interface")
        compare(findChild(workspace,"rxmerCollectionInterface").value,"4294967295")
        verify(waitForFrame(ccap))
        verify(grabImage(ccap).width>100)
    }
    function test_upstream_has_shared_traces_zoom_and_no_downstream_capacity_model() {
        loadView()
        const chart=findChild(workspace,"rxmerCollectionChart")
        verify(chart.rxmerEnabled)
        verify(!chart.modulationAnalysisEnabled)
        verify(!findChild(chart,"analyzeRxmerBitLoading").visible)
        const reset=findChild(workspace,"resetRxmerZoom")
        verify(waitForFrame(reset));mouseClick(reset)
        compare(service.range,[0,10])
        compare(service.selectedGroup,0)
    }
    function test_native_file_action_busy_guard_and_playback_full_export() {
        const button=findChild(workspace,"chooseRxmerFile")
        verify(waitForFrame(button));mouseClick(button);compare(fileSelection.count,1)
        loadView();workspace.playbackMode=true
        workspace.showFrame(1)
        compare(service.frame,[0,1,2,4])
        const exportButton=findChild(workspace,"exportRxmerCollection")
        verify(exportButton.visible)
        verify(waitForFrame(exportButton));mouseClick(exportButton);compare(exportSelection.count,1)
        service.rxmer_collection_busy=true
        verify(!button.enabled);verify(!exportButton.enabled)
    }
    function test_hidden_collection_import_does_not_open_a_foreign_selector() {
        workspace.visible=false
        loadView()
        verify(!workspace.popupVisible)
        workspace.visible=true
    }
}
