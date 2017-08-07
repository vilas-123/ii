var serverIp = '';
var serverPort = '';
var username = '';
var initial_flag = 0;
var title_page = '';
var title_header = '';
var add_text = "";
var button_list = false;
var bot_id_name = "";
var show_comp_name = ""
var show_person_name = ""
var typingHtml = '<div class="row typing" style="float:right; clear:both; padding-right:20px;"><img src="image/typing.gif"></div>';

$.ajax({
    type: 'GET',
    url: '../ui_config.json',
    dataType: 'json',
    success: function(config) {
        serverIp = config.serverip;
        serverPort = config.serverport;
        username = config.bot_name;
        title_page = config.title_page;
        title_header = config.title_header;
    },
    async: false
});

var serverUrl = "http://" + serverIp + ":" + serverPort;
var socket = io.connect(serverUrl);

var stats = {status: false, nlpbot: 0, bot: 0 , light: 0};
var myId = '';

var req = new XMLHttpRequest();
req.open('GET', document.location, false);
req.send(null);
var headers = req.getAllResponseHeaders().toLowerCase();
var remote_ip = "default-user";
if (headers.split("\n").length > 4) {
   console.log(headers)
    remote_ip = headers.split("\n")[4].replace("access-control-allow-origin: ", "").trim().split(":");
    remote_ip = remote_ip[remote_ip.length -1];
    console.log(remote_ip)
}



function addTOoDB(ques_1_value, ques_2_value, ques_3_value, reason_value){
     $("#main_div, #cover").css("display", "none");
     socket.emit('feedback_dump', {"q1" : ques_1_value , "q2": ques_2_value, "q3": ques_3_value, "reason": reason_value });
     window.location.reload();
}


//function selectButton(btn_id, full_name) {
//    console.log("btn_id, full_name", btn_id, full_name);
//    var date = new Date();
//    var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
//    date = new Date(timestamp);
//    var time_stamp = date.getTime();
//    time_stamp = time_stamp /1000;
//    var dataTosSend = {'query': btn_id, 'timestamp': time_stamp,'channel':'ui', "remote_ip":remote_ip};
//    socket.emit('message', dataTosSend);
//    var dataTosAppend = {'query': full_name, 'timestamp': time_stamp,'channel':'ui'};
//    addMessage(dataTosAppend);
//    $("#input_text").val('');
//    $("input.company_list").attr("disabled", true);  
//}


function selectButton(btn_id, full_name) {
    console.log("btn_id, full_name", btn_id, full_name);
    var date = new Date();
    var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
    date = new Date(timestamp);
    var time_stamp = date.getTime();
    time_stamp = time_stamp /1000;
    var dataTosSend = {'query': btn_id, 'timestamp': time_stamp,'channel':'ui', "remote_ip":remote_ip};
    socket.emit('message', dataTosSend);
    var dataTosAppend = {'query': full_name, 'timestamp': time_stamp,'channel':'ui'};
    addMessage(dataTosAppend);
    $("#input_text").val('');
    $("input.company_list").attr("disabled", true);  
}


function getParameterByName(name, url) {
    if (!url) {
      url = window.location.href;
    }
    name = name.replace(/[\[\]]/g, "\\$&");
    var regex = new RegExp("[?&]" + name + "(=([^&#]*)|&|#|$)"),
        results = regex.exec(url);
    if (!results) return null;
    if (!results[2]) return '';
    return decodeURIComponent(results[2].replace(/\+/g, " "));
}

function urlify(text) {
    
    console.log("\n urlify text = ",text);
    var urlRegex = /(https?:\/\/[^\s]+)/g;
    return text.replace(urlRegex, function(url) {
        return '<a href="' + url + '" target="_blank" style="color:blue;">' + url + '</a>';
    });
}

function addMsg(msgText, owner) {
    
    console.log("\n msgText = ",msgText);
    var time_stamp = new Date().toLocaleTimeString();
    var msgHtml = '';
    if (owner == 'user-chat') {
        msgHtml = '<div class="user-chat"><div class="well inner-user-chat">' + msgText + '<span class="user-name">me</span><span class="time-stamp">' + time_stamp + '</span></div></div>';
    }
    else{
        if (owner == "bot-chat") {
            owner = "Bot";
        }else{
            owner = "Agent";
        }
        if (msgText.response_text.startsWith("COMPANY_OPTIONS")){
            msgText = msgText.response_text.replace("COMPANY_OPTIONS ","");
        }
        else {
            msgText = urlify(msgText.response_text);
        }
        if(msgText.length < 400) {
            if (msgText.trim()) {
                //code
            
                if(owner === 'Bot'){
                msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<div class="bot-name">'+'<img src="image/clubMahindra_ui_conversationbot.png">'+'</div><span class="time-stamp">' + time_stamp + '</span></div></div>';
                }
                else{
                    msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<span class="agent-name">'+owner+'</span><span class="time-stamp">' + time_stamp + '</span></div></div>';
                }
            }
        }else if (button_list) {
            console.log("=-=-=-=-=-=REACHED HERE");
            msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<div class="bot-name">'+'<img src="image/clubMahindra_ui_conversationbot.png">'+'</div><span class="time-stamp">' + time_stamp + '</span></div></div>';
            button_list = false;
        }else{
            msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat"><div class="wrapperChat"> <div class="smallChat"> <p>' + msgText + '</p></div><a href="#">Click to read more</a><a href="#">'+add_text+'</a></div><div class="bot-name">'+'<img src="image/clubMahindra_ui_conversationbot.png">'+'</div><span class="time-stamp">' + time_stamp + '</span></div></div>';
        }
    }

    $("#msgbox").append(msgHtml);
    var scrollDiv = $('#msgbox');
    scrollDiv.scrollTop(scrollDiv.prop("scrollHeight"));
}


function changeStats(stats) {
    var status = stats.status;
    if (status == true) {
        $('.com-status').removeClass('red');
        $('.com-status').addClass('green');
    } else {
        $('.com-status').removeClass('green');
        $('.com-status').addClass('red');
    }
}


socket.on('connect', function(){
    var timestmp = new Date().getHours();

    socket.emit('authenticate', {token: username , timestamp : timestmp , initial_flag : initial_flag});
    initial_flag = 1;
});
 function patternClean(data){
    data = data.replace("/<[\s\w=\"\/]*>/",'')
    return data;
 }

socket.on('initial_msg', function(initial_msg){
    console.log("\n initial_msg = ", initial_msg);
   addMsg(initial_msg, "bot-chat");
   //initial_msg = patternClean(initial_msg);
});
socket.on('initial_msg_new', function(initial_msg){
    console.log("\n initial_msg_new = ", initial_msg);
   addMsg(initial_msg, "bot-chat");
   //initial_msg = patternClean(initial_msg);
});

socket.on('agent_reply', function(agent_data){
console.log("\n agent_data in main = ", agent_data);
   addMsg(agent_data, "Agent-chat");
   //agent_data = patternClean(agent_data);
});


function removeName(sid, context_name) {
    console.log("socket id removal happens: ", sid);
    socket.emit('remove_context_name', sid, context_name);
}

socket.on('contexts_name_to_ui', function(redis_obj, sid){
    company_name = redis_obj.company_name
    person_name_val = redis_obj.person_name
    console.log("\n company_name = ", company_name);
    console.log("\n person_name_val = ", person_name_val);
    
    if (company_name != show_comp_name ) {
        show_comp_name = company_name
        $(".context_comp").html("");
        $(".context_person").html("")
        name_btn = '<input class="cmp_btn" data-value="'+sid+'" type="button" style="width:auto;" value="'+company_name+"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&times;"+'"/>'            
        $(".context_comp").append(name_btn)
    }
    
    if (person_name_val!= show_person_name) {
        show_person_name = person_name_val
        $(".context_person").html("")
        name_btn = '<input class="prsn_btn" data-value="'+sid+'" type="button" style="width:auto;" value="'+person_name_val+"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&times;"+'"/>'            
        $(".context_person").append(name_btn)
    }

});

socket.on('resp_message', function(data) {
    console.log("resp_message :::: ", data.result);
    var msg = "";
    if ("result" in data) {
        msg = data.result.fulfillment.speech;
        bot_id_name = "Agent";
    }else{
        msg = data.response_text;
        bot_id_name = "bot-chat";
    }
    $(".typing").remove();
    var msgHtml = '<div class="row typing" style="float:right; clear:both; padding-right:20px;"><img src="image/typing.gif"></div>';
    $("#msgbox").append(msgHtml);
    var scrollDiv = $('#msgbox');
    scrollDiv.scrollTop(scrollDiv.prop("scrollHeight"));
    setTimeout(function(){
        $(".typing").remove();
        addMsg(data, bot_id_name);
    }, 1000);
});


socket.on('disc_count', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
});

socket.on('reconnect', function() { //reconnect event
    //socket.emit('authenticate', {token: username , initial_flag : initial_flag });
});

socket.on('cli_connected', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);

});

socket.on('ur_id', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
    myId = data.conId;
});

function addMessage(data) { //connected event
    addMsg(data.query, 'user-chat');
}

//socket.on('send_user_details', function(data) {
//    $('.user_details').show();
//    if (data.length>0) {
//        data = data[0]
//
//tr_html = '<div class="rowD"><div class="labelD">Name:</div><div class="fieldD">' +data.name.first +" "+ data.name.last+'</div></div>'
//tr_html = tr_html + '<div class="rowD"><div class="labelD">Phone No.:</div><div class="fieldD">' +data.phone_no+'</div></div>'
//tr_html = tr_html + '<div class="rowD"><div class="labelD">Alternate Phone No.:</div><div class="fieldD">' +data.alt_phone+'</div></div>'
//tr_html = tr_html + '<div class="rowD"><div class="labelD">D.O.B:</div><div class="fieldD">' +data.dob+'</div></div>'
//tr_html = tr_html + '<div class="rowD"><div class="labelD">Email:</div><div class="fieldD" style="text-transform: none;">' +data.email+'</div></div>'
//tr_html = tr_html + '<div class="rowD"><div class="labelD">Suspension Status:</div><div class="fieldD">' +data.suspension_status+'</div></div>'
//tr_html = tr_html + '<div class="rowD"><div class="labelD">Last Bill Amount:</div><div class="fieldD">' +data.billing_details.last_bill_amount +'</div></div>'
//tr_html = tr_html + '<div class="rowD"><div class="labelD">Address:</div><div class="fieldD">' +data.address.line +",<br>"+data.address.locality+", "+data.address.city+", <br>"+data.address.state+", "+data.address.pin_code+'</div></div>'
//
//        $("#user_table").append(tr_html)
//    }
//});


jQuery( document ).ready(function() {

    document.title = title_page;
    $('.user_details').hide();
    var aTag = document.createElement('a');
    aTag.href = ".";
    aTag.text = title_header;
    console.log("\n aTag.text = ",aTag.text);
    $("#main_heading").append(aTag);

    $(document).on('click','.cmp_btn', function(){
        var val = $(this).attr('data-value');
        $(".context_comp").html("");
        removeName(val, "company_name_value");
    });
    
    $(document).on('click','.prsn_btn', function(){
        var val = $(this).attr('data-value');
        $(".context_person").html("");
        removeName(val, "person_name");
    });

    function sendChat() {
        console.log("send-chat");
        var chatMsg = $("#input_text").val();
        if (stats.status === true) {
            if (chatMsg.trim() !== '') {

                var date = new Date();
                var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                date = new Date(timestamp);
                var time_stamp = date.getTime();
                time_stamp = time_stamp /1000;
                var dataTosSend = {'query': chatMsg, 'timestamp': time_stamp,'channel':'ui',"remote_ip":remote_ip};
                console.log("dataTosSenddataTosSend", dataTosSend)
                socket.emit('message', dataTosSend);
                addMessage(dataTosSend);
                $("#input_text").val('');
                $("#msgbox").append(typingHtml);
            }
        } else {
            console.log("\n Communication status is offline!!!");
            Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
        }
    }
    
    //socket.emit("fetch_user_details", {"pid": pid})

    $('#input_text').keypress(function(event) {
        var keycode = event.keyCode || event.which;
        if(keycode == '13') {
            sendChat();
        }
    });
    $('.send-button').click(function() {
        sendChat();
    });
    
    $('body').on('click','#refresh',function(){
        location.reload();
        //window.location.reload(); 
    });    

    $(".bot-img-only").click(function()
	{
		$("#msgWindow").show();// body...
		$(".drop_overlay").show();
		$(".bot-img-only").hide();
        $("#main_div").css("display", "none");
	});
	$(".drop_overlay, .bot-img").click(function() {
		$(".bot-img-only").show();
		$("#msgWindow").hide();
		$(".drop_overlay").hide();
	});
    $('.mic').click(function() {
        startConverting();  
    });

  $(document).on('click', '.wrapperChat a', function (e) {
        if($(this).attr("href") == "#") {
            e.preventDefault();
            $(this).closest('.wrapperChat').find('.smallChat').toggleClass('smallChat bigChat');
            $(this).hide();
            var scrollDiv = $('#msgbox');
            scrollDiv.scrollTop(scrollDiv.prop("scrollHeight"));
        }
    });
    var isMobile = false; //initiate as false
    // device detection
    if(/(android|bb\d+|meego).+mobile|avantgo|bada\/|blackberry|blazer|compal|elaine|fennec|hiptop|iemobile|ip(hone|od)|iris|kindle|Android|Silk|lge |maemo|midp|mmp|netfront|opera m(ob|in)i|palm( os)?|phone|p(ixi|re)\/|plucker|pocket|psp|series(4|6)0|symbian|treo|up\.(browser|link)|clubmahindra|wap|windows (ce|phone)|xda|xiino/i.test(navigator.userAgent) || /1207|6310|6590|3gso|4thp|50[1-6]i|770s|802s|a wa|abac|ac(er|oo|s\-)|ai(ko|rn)|al(av|ca|co)|amoi|an(ex|ny|yw)|aptu|ar(ch|go)|as(te|us)|attw|au(di|\-m|r |s )|avan|be(ck|ll|nq)|bi(lb|rd)|bl(ac|az)|br(e|v)w|bumb|bw\-(n|u)|c55\/|capi|ccwa|cdm\-|cell|chtm|cldc|cmd\-|co(mp|nd)|craw|da(it|ll|ng)|dbte|dc\-s|devi|dica|dmob|do(c|p)o|ds(12|\-d)|el(49|ai)|em(l2|ul)|er(ic|k0)|esl8|ez([4-7]0|os|wa|ze)|fetc|fly(\-|_)|g1 u|g560|gene|gf\-5|g\-mo|go(\.w|od)|gr(ad|un)|haie|hcit|hd\-(m|p|t)|hei\-|hi(pt|ta)|hp( i|ip)|hs\-c|ht(c(\-| |_|a|g|p|s|t)|tp)|hu(aw|tc)|i\-(20|go|ma)|i230|iac( |\-|\/)|ibro|idea|ig01|ikom|im1k|inno|ipaq|iris|ja(t|v)a|jbro|jemu|jigs|kddi|keji|kgt( |\/)|klon|kpt |kwc\-|kyo(c|k)|le(no|xi)|lg( g|\/(k|l|u)|50|54|\-[a-w])|libw|lynx|m1\-w|m3ga|m50\/|ma(te|ui|xo)|mc(01|21|ca)|m\-cr|me(rc|ri)|mi(o8|oa|ts)|mmef|mo(01|02|bi|de|do|t(\-| |o|v)|zz)|mt(50|p1|v )|mwbp|mywa|n10[0-2]|n20[2-3]|n30(0|2)|n50(0|2|5)|n7(0(0|1)|10)|ne((c|m)\-|on|tf|wf|wg|wt)|nok(6|i)|nzph|o2im|op(ti|wv)|oran|owg1|p800|pan(a|d|t)|pdxg|pg(13|\-([1-8]|c))|phil|pire|pl(ay|uc)|pn\-2|po(ck|rt|se)|prox|psio|pt\-g|qa\-a|qc(07|12|21|32|60|\-[2-7]|i\-)|qtek|r380|r600|raks|rim9|ro(ve|zo)|s55\/|sa(ge|ma|mm|ms|ny|va)|sc(01|h\-|oo|p\-)|sdk\/|se(c(\-|0|1)|47|mc|nd|ri)|sgh\-|shar|sie(\-|m)|sk\-0|sl(45|id)|sm(al|ar|b3|it|t5)|so(ft|ny)|sp(01|h\-|v\-|v )|sy(01|mb)|t2(18|50)|t6(00|10|18)|ta(gt|lk)|tcl\-|tdg\-|tel(i|m)|tim\-|t\-mo|to(pl|sh)|ts(70|m\-|m3|m5)|tx\-9|up(\.b|g1|si)|utst|v400|v750|veri|vi(rg|te)|vk(40|5[0-3]|\-v)|vm40|voda|vulc|vx(52|53|60|61|70|80|81|83|85|98)|w3c(\-| )|webc|whit|wi(g |nc|nw)|wmlb|wonu|x700|yas\-|your|zeto|zte\-/i.test(navigator.userAgent.substr(0,4))) isMobile = true;
    if(isMobile){
        $(window).bind('orientationchange', function(){
            if (window.orientation % 180 !== 0){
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
