var serverIp = '';
var serverPort = '';
var username = '';
var lati = '0';
var longi = '0';
var initial_flag = 0;
var title_page = '';
var title_header = '';
var add_text = "";
var button_list = false;
var bot_id_name = "";
var all_zero = '';
function downloadFile(){
    console.log("###############")
    $(".dashboard_a").trigger("click")
    jQuery('.dashboard_a')[0].click();
}
$.ajax({
    type: 'GET',
    url: '../ui_config.json',
    dataType: 'json',
    success: function(config) {
        serverIp = config.serverip;
        serverPort = config.serverport;
        username = config.bot_name;
        title_page = config.title_page;
        title_header = config.dashboard_header;
    },
    async: false
});

var serverUrl = "http://" + serverIp + ":" + serverPort;
var socket = io.connect(serverUrl);

socket.on('connect', function(){
    console.log("\n on connect");
    socket.emit('vodafone_dashboard_initialized',{dashboard:'dashboard_initialized'});
    socket.emit("fetch_feedback_details");
});
socket.on('feedback_updater',function(){
	socket.emit('vodafone_dashboard_initialized',{dashboard:'dashboard_initialized'});
    socket.emit('fetch_feedback_details');
    socket.emit('dashboard_id',socket.id);
});

socket.on("send_feedback_details",function(items){
    addMoreRows(items);
});

socket.on("exported_file_ready",function(){
    console.log("in exported_file_ready");
    downloadFile()  
});

function addMoreRows(data) {
    var rowsAdded = data.length;
    for(var x=0; x<rowsAdded; x++) {
        var newRow = document.getElementById('feedback_table').insertRow();
        var newCell = newRow.insertCell();
        if(data[x].q1 === "select") {
            data[x].q1 = 0;
        }
        if(data[x].q2 === "select") {
            data[x].q2 = 0;
        }
        if(data[x].q3 === "select") {
            data[x].q3 = 0;
        }
        newCell.innerHTML="<td class = 'td_class'>"+x+"</td>";
        newCell = newRow.insertCell();
        newCell.innerHTML="<td class = 'td_class'>"+data[x].q1+"</td>";
        newCell = newRow.insertCell();
        newCell.innerHTML="<td class = 'td_class'>"+data[x].q2+"</td>";
        newCell = newRow.insertCell();
        newCell.innerHTML="<td class = 'td_class'>"+data[x].q3+"</td>";
        newCell = newRow.insertCell();
        newCell.innerHTML="<td class = 'td_class'>"+data[x].reason+"</td>";
    }
}

socket.on('vodafone_dashboard', function(data) {
    
    json_object = {};
    headings_dict = {'channel':'Users per channel', 'conversations_per_channel':'Conversations per channel', 'escalation':'Automation', 'response_time':'Bot response time', 'response_time_agent':'Agent response time', 'sentiments':'User sentiments', 'feedback_form':'Feedback form rating'};
    json_object = JSON.parse(data);
    console.log("\n data in vodafone_dashboard => ",json_object);
    for (var key in json_object) {
        if (json_object.hasOwnProperty(key) && key !== "feedback_form_table") {
            var counter = 0;
            var heading = '';
            var all_zero = false;
            var chart_type = "pie"
            var categories_sentiments = ["Positive", "Negative", "Neutral"]
            var categories_feedback = ["High","medium","low","little"]
            if (key in headings_dict){
                heading = headings_dict[key];
            }
            if (key.includes("sentiments") || key.includes("feedback_form"))
            {
                chart_type = 'bar'
            }else{
                chart_type = 'pie'
            }
            if(key.includes("sentiments")){
                var categories_chart = categories_sentiments
            }else if(key.includes("feedback_form")){
                var categories_chart = categories_feedback
            }
            for (var i in json_object[key][0].data){
                if ( json_object[key][0].data[i].y === 0){
                    counter = counter + 1;
                }
            }     
            if ( json_object[key][0].data.length === counter ){
                all_zero = true;
            }
            if (!all_zero){
                var charts = Highcharts.chart({
                chart: {
                    renderTo:key,
                    plotBackgroundColor: null,
                    plotBorderWidth: null,
                    plotShadow: false,
                    type: chart_type
                },
                colors: ['#D52C26', '#808080', '#FFBABA', '#DFDFDF','#FF7B7B'],
                xAxis: {
                    categories: categories_chart,
                    title: {
                        text: null
                    }
                },
                title: {
                    text:heading
                },
                credits: {
                    enabled: false
                },
                tooltip: {
                    pointFormat: '{series.name}: <b>{point.y:.1f}</b>'
                },
                plotOptions: {
                    pie: {
                        allowPointSelect: true,
                        cursor: 'pointer',
                        dataLabels: {
                            enabled: false
                        },
                        showInLegend: true
                    }
                },
                series: [
                          {  "name":key,
                             "data": json_object[key][0].data,
                              point:{
                                  events:{
                                      click: function (event_name, event) {
                                        $(".header_ttl").html(headings_dict[event_name.path[5].id])
                                        $("#cover").show();
                                        console.log("\n event_name = ",event_name)
                                        pie_data = {"key": event_name.path[5].id,"name":this.name}
                                        socket.emit('on_click_of_pie',JSON.stringify(pie_data))
										socket.on('dashboard_response_popup',function(data){
                                            console.log("======")
                                            data = JSON.parse(data)
                                            console.log("\ndata ==== ",data);
											$("#on_click, #pop_up_dashboard").css("display", "block");
											$('#on_click').find('table').empty();
											var table = document.getElementById('table_click');
                                            if (data !== null){
                                                for (var i =0,len = data.length; i <len; i++){
                                                    var row = table.insertRow();
                                                    for (var j =0; j <data[i].length; j++){
                                                        
                                                        if (event_name.path[5].id == "feedback_form"){
                                                            
                                                            if (i === 0){
                                                                data[i][j].q1 = "<b>" + data[i][j].q1 + "</b>";
                                                                data[i][j].q2 = "<b>" + data[i][j].q2 + "</b>";
                                                                data[i][j].q3 = "<b>" + data[i][j].q3 + "</b>";
                                                                data[i][j].reason = "<b>" + data[i][j].reason+ "</b>";
                                                            }
                                                            var cell = row.insertCell(j);
                                                            cell.innerHTML = data[i][j].q1;
                                                            var cell = row.insertCell(j);
                                                            cell.innerHTML = data[i][j].q2;
                                                            var cell = row.insertCell(j);
                                                            cell.innerHTML = data[i][j].q3;
                                                            var cell = row.insertCell(j);
                                                            cell.innerHTML = data[i][j].reason;
                                                        }
                                                        else{
                                                            if (i === 0){
                                                                data[i][j] = "<b>" + data[i][j] + "</b>";
                                                            }
                                                            var cell = row.insertCell(j);
                                                            cell.innerHTML = data[i][j];
                                                        }
                                                    }
                                                }
                                            }    
										});
                                      }
                                  }
                              }
                          }
                       ]
                });

            console.log("end") 
            } else {
                $("#" + key).hide()
            }
        }
    }
});

socket.on('reconnect', function() { //reconnect event
    //socket.emit('authenticate', {token: username , initial_flag : initial_flag });
});


jQuery( document ).ready(function() {
    //$(".dashboard_a").click(function(e){
    //        console.log("click triggered")
    //        //e.preventDefault();
    //        
    //    });
    HTMLElement.prototype.click = function() {
        var evt = this.ownerDocument.createEvent('MouseEvents');
        evt.initMouseEvent('click', true, true, this.ownerDocument.defaultView, 1, 0, 0, 0, 0, false, false, false, false, 0, null); this.dispatchEvent(evt);
        }    
    $("#export").click(function(){
		socket.emit('export_dashboard_data')
		});
    $("#close_table").click(function(){
        $("#on_click, #cover").css("display", "none");
	});
    document.title = title_page;
	
    var aTag = document.createElement('a');
    aTag.href = ".";
    aTag.text = title_header;
    $("#main_heading").append(aTag);

    var isMobile = false; //initiate as false
    // device detection
    if(/(android|bb\d+|meego).+mobile|avantgo|bada\/|blackberry|blazer|compal|elaine|fennec|hiptop|iemobile|ip(hone|od)|iris|kindle|Android|Silk|lge |maemo|midp|mmp|netfront|opera m(ob|in)i|palm( os)?|phone|p(ixi|re)\/|plucker|pocket|psp|series(4|6)0|symbian|treo|up\.(browser|link)|vodafone|wap|windows (ce|phone)|xda|xiino/i.test(navigator.userAgent) || /1207|6310|6590|3gso|4thp|50[1-6]i|770s|802s|a wa|abac|ac(er|oo|s\-)|ai(ko|rn)|al(av|ca|co)|amoi|an(ex|ny|yw)|aptu|ar(ch|go)|as(te|us)|attw|au(di|\-m|r |s )|avan|be(ck|ll|nq)|bi(lb|rd)|bl(ac|az)|br(e|v)w|bumb|bw\-(n|u)|c55\/|capi|ccwa|cdm\-|cell|chtm|cldc|cmd\-|co(mp|nd)|craw|da(it|ll|ng)|dbte|dc\-s|devi|dica|dmob|do(c|p)o|ds(12|\-d)|el(49|ai)|em(l2|ul)|er(ic|k0)|esl8|ez([4-7]0|os|wa|ze)|fetc|fly(\-|_)|g1 u|g560|gene|gf\-5|g\-mo|go(\.w|od)|gr(ad|un)|haie|hcit|hd\-(m|p|t)|hei\-|hi(pt|ta)|hp( i|ip)|hs\-c|ht(c(\-| |_|a|g|p|s|t)|tp)|hu(aw|tc)|i\-(20|go|ma)|i230|iac( |\-|\/)|ibro|idea|ig01|ikom|im1k|inno|ipaq|iris|ja(t|v)a|jbro|jemu|jigs|kddi|keji|kgt( |\/)|klon|kpt |kwc\-|kyo(c|k)|le(no|xi)|lg( g|\/(k|l|u)|50|54|\-[a-w])|libw|lynx|m1\-w|m3ga|m50\/|ma(te|ui|xo)|mc(01|21|ca)|m\-cr|me(rc|ri)|mi(o8|oa|ts)|mmef|mo(01|02|bi|de|do|t(\-| |o|v)|zz)|mt(50|p1|v )|mwbp|mywa|n10[0-2]|n20[2-3]|n30(0|2)|n50(0|2|5)|n7(0(0|1)|10)|ne((c|m)\-|on|tf|wf|wg|wt)|nok(6|i)|nzph|o2im|op(ti|wv)|oran|owg1|p800|pan(a|d|t)|pdxg|pg(13|\-([1-8]|c))|phil|pire|pl(ay|uc)|pn\-2|po(ck|rt|se)|prox|psio|pt\-g|qa\-a|qc(07|12|21|32|60|\-[2-7]|i\-)|qtek|r380|r600|raks|rim9|ro(ve|zo)|s55\/|sa(ge|ma|mm|ms|ny|va)|sc(01|h\-|oo|p\-)|sdk\/|se(c(\-|0|1)|47|mc|nd|ri)|sgh\-|shar|sie(\-|m)|sk\-0|sl(45|id)|sm(al|ar|b3|it|t5)|so(ft|ny)|sp(01|h\-|v\-|v )|sy(01|mb)|t2(18|50)|t6(00|10|18)|ta(gt|lk)|tcl\-|tdg\-|tel(i|m)|tim\-|t\-mo|to(pl|sh)|ts(70|m\-|m3|m5)|tx\-9|up(\.b|g1|si)|utst|v400|v750|veri|vi(rg|te)|vk(40|5[0-3]|\-v)|vm40|voda|vulc|vx(52|53|60|61|70|80|81|83|85|98)|w3c(\-| )|webc|whit|wi(g |nc|nw)|wmlb|wonu|x700|yas\-|your|zeto|zte\-/i.test(navigator.userAgent.substr(0,4))) isMobile = true;
    if(isMobile){
        $(window).bind('orientationchange', function(){
            if (window.orientation % 180 != 0){
                    if ( window.orientation > 0) {
                            //clockwise
                            alert("For better user experience use portrait mode.");
                        } else {
                                alert("For better user experience use portrait mode.");
                            }
                }
            }) .trigger('orientationchange');
    }

});
