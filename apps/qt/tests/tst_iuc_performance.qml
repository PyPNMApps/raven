/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls
import QtTest
import "../qml"
import "../qml/upstream/iuc-performance"
import "helpers"

RenderTestCase {
    id:testCase;name:"UpstreamIucPerformance"
    width:1280;height:850;visible:true;when:windowShown
    Theme {id:appearance}
    QtObject {
        id:service
        property string inputs_json:"{}"
        property string chart_json:"{}"
        property string result_json:"{}"
        property string error_message:""
        property bool prepared:false
        property bool busy:false
        property bool running:false
        property int runCount:0
        property int cancellations:0
        property var selection:[]
        property bool ignored:false
        property var range:[]
        function prepare(selected,ignore){selection=JSON.parse(selected);ignored=ignore}
        function run(){runCount++}
        function cancel(){cancellations++}
        function choose_file(role,url){}
        function show_range(start,count){range=[start,count]}
        function export_results(url){}
    }
    IucPerformanceWorkspace {id:workspace;anchors.fill:parent;theme:appearance;service:service;demoFolder:"file:///tmp/raven-examples"}
    function init(){
        findChild(workspace,"iucInputDialog").close()
        service.inputs_json="{}";service.chart_json="{}";service.result_json="{}";service.error_message=""
        service.prepared=false;service.busy=false;service.running=false;service.runCount=0;service.cancellations=0;service.selection=[];service.range=[]
        workspace.ignorePreEq=false
    }
    function load(){
        service.inputs_json=JSON.stringify({setup:"explicit-setup.json",rxmer:"probe.bin",pre_eq:"current.bin",iucs:[12,13]})
        service.chart_json=JSON.stringify({start:0,count:3,total:3,points:[{sample_index:0,frequency_hz:13700000,value:36},{sample_index:1,frequency_hz:13725000,value:null},{sample_index:2,frequency_hz:13750000,value:36.25}]})
    }
    function test_native_selection_and_explicit_iuc_apply_data(){return[{tag:"dark",theme:1},{tag:"light",theme:2}]}
    function test_native_selection_and_explicit_iuc_apply(data){
        appearance.preference=data.theme
        load();workspace.openInputs()
        const dialog=findChild(workspace,"iucInputDialog")
        tryVerify(function(){return !!findChild(dialog.contentItem,"iucSelected_13")})
        const choice=findChild(dialog.contentItem,"iucSelected_13")
        tryCompare(dialog,"opened",true)
        verify(dialog.height>200);verify(choice.visible && choice.width>0 && choice.height>0)
        verify(waitForFrame(choice));mouseClick(choice,choice.width/2,choice.height/2)
        compare(workspace.selectedIucs,[12])
        const ignore=findChild(dialog.contentItem,"iucIgnorePreEq")
        verify(ignore.enabled);mouseClick(ignore,ignore.width/2,ignore.height/2)
        const next=findChild(dialog.footer,"iucContinue")
        verify(waitForFrame(next));mouseClick(next)
        compare(service.selection,[12]);verify(service.ignored)
        compare(workspace.capturePicker.currentFolder.toString(),"file:///tmp/raven-examples")
    }
    function test_busy_state_and_missing_sources_cannot_start_run(){
        const run=findChild(workspace,"iucRun")
        verify(!run.enabled)
        load();service.prepared=true
        verify(waitForFrame(run));mouseClick(run);compare(service.runCount,1)
        service.busy=true
        verify(!run.enabled);verify(!findChild(workspace,"iucSelectInputs").enabled)
        const cancel=findChild(workspace,"iucCancel")
        verify(waitForFrame(cancel));mouseClick(cancel);compare(service.cancellations,1)
    }
    function test_probe_reuses_zoom_units_and_excludes_downstream_capacity(){
        load();service.prepared=true
        const chart=findChild(workspace,"iucProbeChart")
        compare(chart.unit,"dB");compare(chart.axisLabel,"Probe RxMER")
        verify(!chart.modulationAnalysisEnabled)
        const reset=findChild(workspace,"iucResetZoom")
        verify(waitForFrame(reset));mouseClick(reset);compare(service.range,[0,0])
    }
    function test_unstarted_result_is_available_for_export_without_fabricated_counters(){
        service.result_json=JSON.stringify({entries:[{iuc:12,status:null,started:false,compared_source_bits:null,bit_errors:null,ber:null,fec:null,error:null}]})
        verify(findChild(workspace,"iucExport").enabled)
        verify(waitForFrame(workspace))
        verify(grabImage(workspace).height>200)
    }
}
