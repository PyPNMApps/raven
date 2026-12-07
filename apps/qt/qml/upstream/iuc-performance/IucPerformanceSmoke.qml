/*
 * Copyright 2026 PNM Viewer contributors
 * SPDX-License-Identifier: GPL-3.0-only
 */
import QtQuick
import QtQuick.Controls

// Explicit offline check: setup, RxMER, current bank, DS control, new export, PNG prefix.
Timer {
    id:smoke
    required property var service
    required property var downstreamService
    required property var collectionService
    required property var workspace
    required property var navigation
    required property var applicationWindow
    required property var reportDialog
    required property var errorDialog
    required property var theme
    required property Item surface
    readonly property int argumentIndex:Qt.application.arguments.indexOf("--iuc-smoke")
    property int stage:0
    property int ticks:0
    property string savedDownstream:""
    property string savedCollection:""
    property string savedInputs:""
    property string savedResults:""
    interval:100;repeat:true;running:argumentIndex>=0
    function fail(message){console.error("IUC_SMOKE_FAILED: "+message);stop();Qt.exit(1)}
    function findControl(item, name) {
        if (item.objectName === name) return item
        for (const child of item.children || []) {
            const match = findControl(child, name)
            if (match) return match
        }
        return null
    }
    function snapshot(suffix,next){
        stop()
        if(!surface.grabToImage(function(frame){
            if(!frame.saveToFile(Qt.application.arguments[argumentIndex+6]+suffix)){smoke.fail("Could not save native frame");return}
            stage=next;start()
        }))fail("Could not request native frame")
    }
    onTriggered:{
        ticks++
        if(ticks>1200){fail("Timed out");return}
        if(stage!==17 && stage!==31 && service.error_message.length>0){fail(service.error_message);return}
        const args=Qt.application.arguments
        if(stage===0){
            if(args.length<argumentIndex+7){fail("Missing arguments");return}
            downstreamService.open_file(args[argumentIndex+4])
            collectionService.import_cmts_rxmer_collection(args[argumentIndex+2])
            stage=1
        }else if(stage===1 && downstreamService.loaded && !downstreamService.busy && !collectionService.rxmer_collection_busy){
            if(JSON.parse(collectionService.rxmer_collection_catalog).accepted_count!==1){fail("No collection control session");return}
            collectionService.select_rxmer_group(0);stage=2
        }else if(stage===2 && !collectionService.rxmer_collection_busy && JSON.parse(collectionService.rxmer_collection_view).group){
            savedDownstream=downstreamService.metadata_json
            savedCollection=collectionService.rxmer_collection_view
            applicationWindow.selectWorkspace("iuc")
            navigation.showIucPerformance()
            service.drop_files([args[argumentIndex+3],args[argumentIndex+1],args[argumentIndex+2]],false)
            stage=5
        }else if(stage===5 && !service.busy && JSON.parse(service.inputs_json).pre_eq){
            if(JSON.parse(service.inputs_json).drop_check!=="compatible"){fail("Drop compatibility did not pass");return}
            theme.preference=1;workspace.openInputs();stage=6
        }else if(stage===6){
            if(!workspace.popupVisible){fail("Input chooser did not open");return}
            const mode=findControl(workspace.Overlay.overlay,"iucTrafficMode")
            const amount=findControl(workspace.Overlay.overlay,"iucTrafficAmount")
            if(!mode || !amount){fail("Traffic controls are missing");return}
            mode.currentIndex=1;amount.text="32"
            stage=29
        }else if(stage===29){snapshot("-inputs-dark.png",7)
        }else if(stage===7){theme.preference=2;stage=8
        }else if(stage===8){snapshot("-inputs-light.png",9)
        }else if(stage===9){
            workspace.prepareTraffic()
            stage=10
        }else if(stage===10 && !service.busy && service.prepared){
            const chart=JSON.parse(service.chart_json)
            if(chart.requested_bits_per_iuc!=="262144"){fail("Wrong payload target");return}
            if(chart.total!==3800 || chart.points.length>1024){fail("Incorrect original probe projection");return}
            service.show_range(50,101)
            if(JSON.parse(service.chart_json).start!==50){fail("Source-index zoom failed");return}
            service.show_range(0,0)
            const start=findControl(workspace,"iucStart")
            const stop=findControl(workspace,"iucStop")
            if(!start.enabled || stop.enabled){fail("Prepared controls are incorrect");return}
            start.click();stage=11
        }else if(stage===11 && !service.busy && JSON.parse(service.result_json).entries){
            const entries=JSON.parse(service.result_json).entries
            if(entries.length!==2 || !entries.every(function(row){return row.started && row.status==="Completed" && row.compared_source_bits===262144 && row.bit_errors===0 && row.fec && row.fec.total_cw>0})){fail("Native IUC outcomes are incomplete");return}
            theme.preference=1;stage=12
        }else if(stage===12){snapshot("-results-dark.png",13)
        }else if(stage===13){theme.preference=2;stage=14
        }else if(stage===14){snapshot("-results-light.png",36)
        }else if(stage===36){findControl(workspace,"iucFecResults").click();stage=37
        }else if(stage===37){
            const chip12=findControl(workspace.Overlay.overlay,"iucFecChip12")
            const chip13=findControl(workspace.Overlay.overlay,"iucFecChip13")
            if(!chip12 || !chip13 || !chip12.visible || !chip13.visible
                    || chip12.Accessible.description!=="256QAM" || chip13.Accessible.description!=="16QAM"){
                fail("Missing native IUC comparison or configured modulation");return
            }
            stage=38
        }else if(stage===38){snapshot("-fec-light.png",39)
        }else if(stage===39){theme.preference=1;stage=40
        }else if(stage===40){snapshot("-fec-dark.png",41)
        }else if(stage===41){findControl(workspace.Overlay.overlay,"iucFecClose").click();stage=20
        }else if(stage===20){workspace.bitLoading=true;theme.preference=1;stage=21
        }else if(stage===21){snapshot("-loading-dark.png",22)
        }else if(stage===22){theme.preference=2;stage=23
        }else if(stage===23){snapshot("-loading-light.png",24)
        }else if(stage===24){workspace.openReceiverSettings();stage=25
        }else if(stage===25){snapshot("-receiver-light.png",26)
        }else if(stage===26){theme.preference=1;stage=27
        }else if(stage===27){snapshot("-receiver-dark.png",28)
        }else if(stage===28){workspace.closeReceiverSettings();workspace.bitLoading=false;stage=15
        }else if(stage===15){
            applicationWindow.openEngineeringReport()
            if(!reportDialog.visible){fail("Offline report did not open");return}
            const report=JSON.parse(service.engineering_report())
            if(report.prepared_question_id!=="upstream-iuc-performance" || report.prepared_question_version!=="1.0"){fail("Missing versioned upstream report");return}
            reportDialog.close()
            service.export_results(args[argumentIndex+5]);stage=16
        }else if(stage===16 && !service.busy){
            savedInputs=service.inputs_json;savedResults=service.result_json
            service.choose_file("rxmer",args[argumentIndex+3]);stage=17
        }else if(stage===17 && !service.busy && service.error_message.length>0){
            if(service.inputs_json!==savedInputs || service.result_json!==savedResults || !service.prepared){fail("Bad source discarded prior state");return}
            errorDialog.close();service.error_message=""
            service.prepare("[12,13]",false,"18446744073709551615","MiB");stage=31
        }else if(stage===31 && !service.busy){
            if(!service.error_message || service.result_json!==savedResults || JSON.parse(service.chart_json).requested_bits_per_iuc!=="262144"){fail("Rejected traffic replaced a valid run");return}
            errorDialog.close();service.error_message=""
            service.prepare("[12,13]",false,"","allocation");service.cancel();service.prepare("[12,13]",false,"4","MiB")
            stage=18
        }else if(stage===18 && !service.busy && service.prepared){
            theme.preference=1
            findControl(workspace,"iucStart").click()
            stage=32
        }else if(stage===32 || stage===33){
            const status=findControl(workspace,"iucRunStatus")
            if(!service.running || !status.visible || status.text!=="Running…" || !findControl(workspace,"iucStop").enabled){fail("Missing active run controls");return}
            if(stage===32)snapshot("-running-dark.png",34)
            else snapshot("-running-light.png",35)
        }else if(stage===34){theme.preference=2;stage=33
        }else if(stage===35){
            const stop=findControl(workspace,"iucStop")
            stop.click()
            if(!service.stopping || stop.enabled || findControl(workspace,"iucStart").enabled){fail("Stop was not acknowledged");return}
            stage=19
        }else if(stage===19 && !service.busy && JSON.parse(service.result_json).entries){
            const entries=JSON.parse(service.result_json).entries
            if(entries.length!==2 || entries.some(function(row){return !row.started && (row.fec!==null || row.ber!==null)})){fail("Cancelled work fabricated outcomes");return}
            if(service.running || service.stopping || !findControl(workspace,"iucStart").enabled || findControl(workspace,"iucStop").enabled){fail("Run controls did not return to ready");return}
            if(downstreamService.metadata_json!==savedDownstream || collectionService.rxmer_collection_view!==savedCollection){fail("IUC work changed another workspace");return}
            console.log("IUC_SMOKE_OK");stop();Qt.quit()
        }
    }
}
