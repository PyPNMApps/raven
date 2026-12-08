/*
 * Copyright 2026 RAVEN contributors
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
        property bool stopping:false
        property int runCount:0
        property int cancellations:0
        property var dropped: []
        property var selection:[]
        property bool ignored:false
        property var range:[]
        property var traffic: []
        function prepare(selected,ignore,amount,unit){selection=JSON.parse(selected);ignored=ignore;traffic=[amount,unit]}
        function run(){runCount++;busy=true;running=true}
        function cancel(){cancellations++;if(running) stopping=true}
        function choose_file(role,url){}
        function drop_files(urls,ignore){dropped=Array.from(urls, url => url.toString());ignored=ignore}
        function show_range(start,count){range=[start,count]}
        function export_results(url){}
    }
    IucPerformanceWorkspace {id:workspace;anchors.fill:parent;theme:appearance;service:service;demoFolder:"file:///tmp/raven-examples"}
    function init(){
        findChild(workspace,"iucInputDialog").close()
        workspace.closeReceiverSettings()
        findChild(workspace,"iucFecDialog").close()
        service.inputs_json="{}";service.chart_json="{}";service.result_json="{}";service.error_message=""
        service.prepared=false;service.busy=false;service.running=false;service.stopping=false;service.runCount=0;service.cancellations=0;service.selection=[];service.range=[]
        service.dropped=[]
        workspace.ignorePreEq=false;workspace.bitLoading=false;workspace.hiddenIucs=[]
    }
    function load(){
        service.inputs_json=JSON.stringify({setup:"explicit-setup.json",rxmer:"probe.bin",pre_eq:"current.bin",iucs:[12,13],modulations:{"12":"256QAM","13":"MixModulation"}})
        service.chart_json=JSON.stringify({start:0,count:3,total:3,receiver:{estimator:"Frame-flat LS",maximum_pilot_gap:64,pilot_gap_active:false,reference_variance:0.02,equalizer_power_floor:1e-12,ldpc_iterations:50},profiles:[{iuc:12,uniform_bits_per_symbol:8,uniform_shannon_mer_db:24.0654,points:[{frequency_hz:13700000,bits_per_symbol:8,shannon_mer_db:24.0654}]},{iuc:13,points:[{frequency_hz:13700000,bits_per_symbol:4,shannon_mer_db:11.7609}]}],points:[{sample_index:0,frequency_hz:13700000,value:36},{sample_index:1,frequency_hz:13725000,value:null},{sample_index:2,frequency_hz:13750000,value:36.25}]})
    }
    function test_dialog_accepts_only_local_file_copies_while_idle(){
        workspace.openInputs()
        const dialog=findChild(workspace,"iucInputDialog")
        tryCompare(dialog,"opened",true)
        const target=findChild(dialog.background,"iucFileDrop")
        const urls=["file:///tmp/pre%20eq.bin","file:///tmp/setup.json","file:///tmp/probe.bin"]
        function drop(files,actions) {
            const event={urls: files, hasUrls: files.length>0, supportedActions: actions,
                accepted:false, accept:function(action){this.accepted=true;compare(action,Qt.CopyAction)}}
            target.handleDrop(event)
            return event.accepted
        }
        verify(drop(urls,Qt.CopyAction | Qt.MoveAction))
        compare(service.dropped,urls)
        verify(drop([urls[0]],Qt.CopyAction));compare(service.dropped,[urls[0]])
        for (const bad of [[],urls.concat(urls[0]),[urls[1],"https://example.invalid/probe"]])
            verify(!drop(bad,Qt.CopyAction))
        verify(!drop(urls,Qt.MoveAction))
        service.busy=true;verify(!drop(urls,Qt.CopyAction))
        service.busy=false;dialog.close();tryCompare(dialog,"opened",false)
        verify(!drop(urls,Qt.CopyAction))
        compare(service.dropped,[urls[0]])
        compare(service.runCount,0)
    }
    function test_drop_compatibility_status_and_continue(){
        workspace.openInputs()
        const dialog=findChild(workspace,"iucInputDialog")
        tryCompare(dialog,"opened",true)
        const status=findChild(dialog.contentItem,"iucDropStatus")
        const next=findChild(dialog.footer,"iucContinue")
        service.inputs_json=JSON.stringify({rxmer:"probe.bin",iucs:[],drop_check:"awaiting_inputs"})
        verify(status.visible);verify(status.text.includes("Add the setup"));verify(!next.enabled)
        service.inputs_json=JSON.stringify({setup:"setup.json",rxmer:"probe.bin",iucs:[12,13],drop_check:"compatible"})
        verify(status.text.includes("Files compatible"));verify(next.enabled)
        compare(workspace.selectedIucs,[12,13]);compare(service.runCount,0)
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
    function test_traffic_is_per_iuc_and_preserves_exact_input() {
        load(); workspace.openInputs()
        const dialog=findChild(workspace, "iucInputDialog")
        tryCompare(dialog, "opened", true)
        const mode=findChild(dialog.contentItem, "iucTrafficMode")
        const amount=findChild(dialog.contentItem, "iucTrafficAmount")
        const unit=findChild(dialog.contentItem, "iucTrafficUnit")
        const next=findChild(dialog.footer, "iucContinue")
        function verifyLabelFits(combo) {
            verify(waitForFrame(combo))
            const label = combo.contentItem
            verify(label.contentWidth <= label.width - label.leftPadding - label.rightPadding,
                   combo.currentText + " exceeds its available width")
        }
        try {
            verifyLabelFits(mode)
            compare(mode.currentIndex, 0); verify(!amount.visible)
            mouseClick(next); compare(service.traffic, ["","allocation"])
            mode.currentIndex=1; verify(amount.visible)
            verifyLabelFits(mode)
            for (const invalid of ["", "0", "-1", "1.5"]) {
                amount.text=invalid; verify(!next.enabled)
            }
            amount.text="9007199254740993"
            for (let index=0; index<4; index++) {
                unit.currentIndex=index; verifyLabelFits(unit); verify(next.enabled); mouseClick(next)
                compare(service.traffic, [amount.text, unit.currentText])
                compare(service.selection,[12,13])
            }
            service.chart_json=JSON.stringify({requested_bits_per_iuc:"9007199254740993"})
            service.prepared=true
            verify(findChild(workspace,"iucAcceptedTraffic").text.includes("9007199254740993"))
            compare(service.runCount,0)
        } finally {mode.currentIndex=0;amount.text="1";unit.currentIndex=2}
    }
    function test_start_stop_follow_the_worker_lifecycle() {
        const start=findChild(workspace,"iucStart")
        const stop=findChild(workspace,"iucStop")
        const activity=findChild(workspace,"iucRunActivity")
        const status=findChild(workspace,"iucRunStatus")
        verify(start.visible && stop.visible)
        verify(!start.enabled && !stop.enabled && !status.visible && !activity.running)
        load()
        verify(!start.enabled && !stop.enabled)
        service.prepared=true; service.busy=true
        verify(!start.enabled && !stop.enabled && !status.visible)
        service.busy=false
        workspace.openInputs()
        tryCompare(findChild(workspace,"iucInputDialog"),"opened",true)
        verify(!start.enabled && !stop.enabled)
        workspace.closeInputs()
        tryVerify(() => start.enabled)
        verify(!stop.enabled && waitForFrame(start))
        mouseClick(start)
        compare(service.runCount,1)
        verify(!start.enabled && stop.enabled && activity.running)
        verify(status.visible);compare(status.text,"Running…")
        mouseClick(start);compare(service.runCount,1)
        verify(!findChild(workspace,"iucSelectInputs").enabled)
        mouseClick(stop);compare(service.cancellations,1)
        verify(!start.enabled && !stop.enabled && activity.running)
        compare(status.text,"Stopping…")
        mouseClick(stop);compare(service.cancellations,1)
        service.running=false;service.stopping=false;service.busy=false
        verify(start.enabled && !stop.enabled && !status.visible && !activity.running)
        service.prepared=false
        verify(!start.enabled && !stop.enabled)
    }
    function test_run_buttons_stay_at_the_right_edge_data() {
        return [
            {tag: "wide", width: 1180, largeText: false, stacked: false},
            {tag: "narrow", width: 520, largeText: false, stacked: true},
            {tag: "narrow-large-text", width: 520, largeText: true, stacked: true},
            {tag: "wrapped-results", width: 350, largeText: true, stacked: true}
        ]
    }
    function test_run_buttons_stay_at_the_right_edge(data) {
        const results = findChild(workspace, "iucFecResults")
        const start = findChild(workspace, "iucStart")
        const stop = findChild(workspace, "iucStop")
        const status = findChild(workspace, "iucRunStatus")
        const originalWidth = testCase.width
        const originalFont = results.font
        try {
            testCase.width = data.width
            if (data.largeText)
                results.font.pixelSize = 22
            service.prepared = true
            service.busy = true
            service.running = true
            const stopAtEdge = () => Math.abs(stop.mapToItem(workspace, stop.width, 0).x - workspace.width) < 2
            tryVerify(stopAtEdge, 5000, "Wait for the resized toolbar to reach the workspace edge")
            verify(waitForFrame(stop))
            const left = results.mapToItem(workspace, 0, 0)
            const right = stop.mapToItem(workspace, stop.width, 0)
            const statusEnd = status.mapToItem(workspace, status.width, status.height)
            verify(Math.abs(right.x - workspace.width) < 2,
                   "Stop right edge " + right.x + ", workspace width " + workspace.width)
            verify(left.x >= 0, "Results left edge " + left.x + ", workspace width " + workspace.width)
            verify(status.visible, "Run status must remain visible")
            if (data.tag === "wrapped-results") {
                verify(results.contentItem.lineCount > 1, "The full results label must wrap")
                verify(results.contentItem.contentHeight <= results.contentItem.height + 1,
                       "The button must accommodate every line of its label")
            }
            if (data.stacked) {
                verify(statusEnd.y <= left.y, "Run status must fit above the action row")
            } else {
                verify(statusEnd.x <= left.x && statusEnd.y > left.y)
            }
            compare(results.parent, start.parent)
            compare(start.parent, stop.parent)
            verify(results.x + results.width <= start.x)
            verify(start.x + start.width <= stop.x)
            compare(start.y, stop.y)
        } finally {
            testCase.width = originalWidth
            results.font = originalFont
        }
    }
    function test_probe_reuses_zoom_units_and_excludes_downstream_capacity(){
        load();service.prepared=true
        const chart=findChild(workspace,"iucProbeChart")
        compare(chart.unit,"dB");compare(chart.axisLabel,"Probe RxMER / ideal Shannon MER")
        verify(!chart.modulationAnalysisEnabled)
        const reset=findChild(workspace,"iucResetZoom")
        verify(waitForFrame(reset));mouseClick(reset);compare(service.range,[0,0])
    }
    function test_profile_modes_trace_controls_and_receiver_data(){return [{tag:"dark",theme:1},{tag:"light",theme:2}]}
    function test_profile_modes_trace_controls_and_receiver(data){
        appearance.preference=data.theme
        load();service.prepared=true
        const chart=findChild(workspace,"iucProbeChart")
        compare(chart.extraSeries.length,2);compare(chart.extraSeries[0].points[0].value,24.0654)
        const metric=findChild(workspace,"iucLoadingMode")
        verify(waitForFrame(metric));mouseClick(metric)
        tryCompare(chart,"unit","bits/symbol");verify(!chart.showPrimaryTrace)
        compare(chart.extraSeries[0].points[0].value,8)
        const toggle=findChild(workspace,"iucTrace12")
        compare(toggle.text,"IUC 12 · 8 bits/symbol")
        mouseClick(toggle);compare(chart.extraSeries.length,1);compare(chart.extraSeries[0].points[0].value,4)
        mouseClick(toggle);compare(chart.extraSeries.length,2)
        const button=findChild(workspace,"iucReceiverSettings")
        mouseClick(button)
        const dialog=findChild(workspace,"iucReceiverDialog")
        tryCompare(dialog,"opened",true);verify(workspace.popupVisible)
        compare(dialog.settings.estimator,"Frame-flat LS")
        verify(dialog.contentItem.height>60)
        dialog.close()
    }
    function test_modulation_hover_before_running_and_after_zoom(){
        load();workspace.openInputs()
        const dialog=findChild(workspace,"iucInputDialog")
        tryCompare(dialog,"opened",true)
        const choice=findChild(dialog.contentItem,"iucSelected_12")
        verify(waitForFrame(choice))
        mouseMove(choice,choice.width/2,choice.height/2)
        tryCompare(choice.ToolTip,"visible",true)
        compare(choice.ToolTip.text,"256QAM")
        workspace.closeInputs()
        tryCompare(dialog,"opened",false)
        // A zoom with just one loading must retain the setup-wide classification.
        service.chart_json=JSON.stringify({profiles:[{iuc:13,uniform_bits_per_symbol:4,uniform_shannon_mer_db:11.76,points:[]}]})
        const trace=findChild(workspace,"iucTrace13")
        verify(waitForFrame(trace))
        mouseMove(trace,trace.width/2,trace.height/2)
        tryCompare(trace.ToolTip,"visible",true)
        compare(trace.ToolTip.text,"MixModulation")
    }
    function openResults() {
        const button=findChild(workspace,"iucFecResults")
        verify(button.enabled && waitForFrame(button));mouseClick(button)
        const dialog=findChild(workspace,"iucFecDialog")
        tryCompare(dialog,"opened",true);verify(workspace.popupVisible)
        return dialog
    }
    function test_fec_popup_compares_every_iuc_and_hover_shows_its_modulation(){
        const button=findChild(workspace,"iucFecResults")
        compare(button.text, "IUC Performance Results")
        const start = findChild(workspace, "iucStart")
        verify(waitForFrame(start))
        compare(button.parent, start.parent)
        compare(button.x + button.width + start.parent.spacing, start.x)
        verify(!button.enabled)
        const chart=findChild(workspace,"iucProbeChart")
        verify(waitForFrame(chart))
        const chartHeight=chart.height
        service.inputs_json=JSON.stringify({modulations:{"5":"256QAM","9":"16QAM","12":"MixModulation","13":"No data loading"}})
        service.result_json=JSON.stringify({entries:[
            {iuc:5,status:"Completed",bit_errors:0},
            {iuc:9,error:{message:"Source rejected"}},
            {iuc:12,status:"Cancelled",compared_source_bits:2048,bit_errors:1},
            {iuc:13,started:false}
        ]})
        const dialog=openResults()
        compare(dialog.title, button.text)
        function control(name){return findChild(dialog.contentItem,name)}
        for(const [iuc,modulation] of [[5,"256QAM"],[9,"16QAM"],[12,"MixModulation"],[13,"No data loading"]]){
            const chip=control("iucFecChip"+iuc)
            verify(chip.visible && waitForFrame(chip))
            mouseMove(chip,chip.width/2,chip.height/2)
            tryCompare(chip.ToolTip,"visible",true);compare(chip.ToolTip.text,modulation)
        }
        compare(control("iucFecOutcome5").text,"Completed");compare(control("iucFecValue5_1").text,"0")
        compare(control("iucFecOutcome9").text,"Failed before execution")
        compare(control("iucFecError9").text,"Source rejected")
        compare(control("iucFecOutcome12").text,"Cancelled")
        compare(control("iucFecValue12_0").text,"2048");compare(control("iucFecValue12_1").text,"1")
        compare(control("iucFecOutcome13").text,"Not started");compare(control("iucFecValue13_1").text,"—")
        verify(!control("iucFecSelector") && !control("iucFecNext"))
        mouseClick(findChild(dialog.footer,"iucFecClose"));tryCompare(dialog,"opened",false)
        compare(chart.height,chartHeight)
    }
    function test_all_data_iucs_share_columns_without_scrolling_data(){
        return [{tag:"minimum-width-dark",width:828,theme:1},{tag:"wide-light",width:1100,theme:2}]
    }
    function test_all_data_iucs_share_columns_without_scrolling(data){
        appearance.preference=data.theme
        const ids=[5,6,9,10,11,12,13]
        service.result_json=JSON.stringify({entries:ids.map(iuc=>({
            iuc:iuc,status:"Completed",compared_source_bits:262144,bit_errors:1,ber:1/262144,
            fec:{total_cw:28,ccw:1,ufec:0,mean_iterations:2}
        }))})
        const dialog=openResults()
        try {
            dialog.width=data.width
            const scroll=dialog.contentItem
            verify(waitForFrame(scroll))
            tryVerify(()=>scroll.contentHeight<=scroll.availableHeight+1)
            verify(dialog.height<=648)
            const first=findChild(scroll,"iucFecValue5_0")
            const last=findChild(scroll,"iucFecValue13_6")
            verify(waitForFrame(last))
            verify(last.mapToItem(scroll,0,last.height).y<=scroll.availableHeight+1)
            verify(last.mapToItem(scroll,last.width,0).x<=scroll.availableWidth+1)
            for(const id of ids){
                const value=findChild(scroll,"iucFecValue"+id+"_0")
                compare(value.mapToItem(scroll,0,0).x,first.mapToItem(scroll,0,0).x)
                compare(value.width,first.width)
            }
        } finally {dialog.width=Qt.binding(()=>Math.min(1120,dialog.parent.width-32))}
    }
    function test_unstarted_result_is_available_for_export_without_fabricated_counters(){
        service.result_json=JSON.stringify({entries:[{iuc:12,status:null,started:false,compared_source_bits:null,bit_errors:null,ber:null,fec:null,error:null}]})
        verify(findChild(workspace,"iucExport").enabled)
        verify(waitForFrame(workspace))
        verify(grabImage(workspace).height>200)
    }
}
