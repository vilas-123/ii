var serverIp = '';
var serverPort = '';
var username = '';
var bot_id_name = "";


$.ajax({
    type: 'GET',
    url: '../ui_config.json',
    dataType: 'json',
    success: function(config) {
        serverIp = config.serverip;
        serverPort = config.serverport;
        username = config.bot_name;
    },
    async: false
});
console.log("serverIp", serverPort)
var serverUrl = "http://" + serverIp + ":" + serverPort;
var socket = io.connect(serverUrl);

var stats = {status: false, nlpbot: 0, bot: 0};
var myId = '';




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



socket.on('connect', function(){
    var timestmp = new Date().getHours();
     console.log("connect")
    socket.emit('authenticate', {token: username , timestamp : timestmp});
    initial_flag = 1;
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

socket.on('resp_company', function(data) { //connected event
    console.log(data);
    companySuggetions(data);

});



socket.on('ur_id', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
    myId = data.conId;
});

function changeStats(stats) {
    var status = stats.status;
}

function sendClickData(data){
    var dataTosSend = {"_id":data};
    socket.emit("message",dataTosSend);
}

function companySuggetions(data)
{
    html = "";
    for(row in data){
        if(data[row]._id &&  data[row].company_name) 
            html += '<li class="ui-li-select"  data-value="'+data[row]._id+'" >'+data[row].company_name+'</li>'; 
    }
    $(".ui-autocomplete").append(html);
    $(".ui-autocomplete").removeClass('ui-helper-hidden-accessible');
    $(".ui-li-select").on('click',function(){
        console.log($(this).attr('data-value'));
        sendClickData($(this).attr('data-value'))
        $(".ui-autocomplete").addClass('ui-helper-hidden-accessible');
    });
    
						
}

jQuery( document ).ready(function() {
    
    
    $(".ui-li-select").on('click',function(){
        console.log($(this).attr('data-value'));
    });
    
    function sendChat() {
        var chatMsg = $("#search_bar").val();
        if (stats.status === true) {
            if (chatMsg.trim() !== '') {

                var date = new Date();
                var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                date = new Date(timestamp);
                var time_stamp = date.getTime();
                time_stamp = time_stamp /1000;
                var dataTosSend = {'query': chatMsg, 'timestamp': time_stamp };
                
                socket.emit('message', dataTosSend);
                //$("#search_bar").val('');
            }
        } else {
            console.log("\n Communication status is offline!!!");
            //Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
        }
    }


    $('#search_bar').keypress(function(event) {
        var keycode = event.keyCode || event.which;
        if(keycode == '13') {
            sendChat();
        }
    });
    $('#search_button').click(function() {
        sendChat();
    });

});
