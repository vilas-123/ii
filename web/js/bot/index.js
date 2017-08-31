'use strict';

var serverIp = '';
var serverPort = '';
var username = '';
var initial_flag = 0;
var title_page = '';
var title_header = '';
var button_list = false;
var bot_id_name = "";
var show_comp_name = ""
var show_person_name = ""
var logo_path = "";
var typingHtml = '<div class="typing" style="float:left; clear:both; padding-right:20px;"><img src="images/bot/icon1.png"><img src="images/bot/typing.gif"></div>';
var data_json = "";
var replica_json = "";
var company_id = "";
$.ajax({
    type: 'GET',
    url: '../../tata_bot/ui_config_bot.json',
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
serverUrl = "wss://thelightapp.com"
var socket = io.connect(serverUrl);

var stats = {status: false, nlpbot: 0, bot: 0 , light: 0};
var myId = '';

var req = new XMLHttpRequest();
req.open('GET', document.location, false);
req.send(null);
var headers = req.getAllResponseHeaders().toLowerCase();
var remote_ip = "default-user";
if (headers.split("\n").length > 4) {

    remote_ip = headers.split("\n")[4].replace("access-control-allow-origin: ", "").trim().split(":");
    remote_ip = remote_ip[remote_ip.length -1];
    console.log(remote_ip)
}

function clearHtml() {
    $('#anual_financial').html('');
    $('#quarterly').html('');
    $('#byFunction').html('');
    $('#byChannel').html('');
    $('#bySegment').html('');
    $('#addText_byChannel').html('');
    $('#addText_byFunction').html('');
    $('#addText_bySegment').html('');
    //$('.logo_middle').html('');
    $('.source_links').html('');
  }
  
function changeStats(stats) {
    var status = stats.status;
    console.log("going ot change status")
    if (status == true) {
        $(".communications_status").attr("src","images/bot/status.png");
    } else {
        $(".communications_status").attr("src","images/bot/red-dot.png");
    }
}

socket.on('connect', function(){
    var timestmp = new Date().getHours();
    console.log("in connect event");
    socket.emit("connected",{});

    socket.emit('initial_msg_send', {token: username , timestamp : timestmp , initial_flag : initial_flag});
    initial_flag = 1;
});
 function patternClean(data){
    data = data.replace("/<[\s\w=\"\/]*>/",'')
    return data;
 }



function botFeedback(feedback_val){
    var choice = $('#feedback_text').attr('data-choice');
    var tab_name = $('#feedback_text').attr('data-sec');
    var key_name = $('#feedback_text').attr('data-key');

    console.log("feedback_val", feedback_val, "choice", choice, "key_name", key_name, "tab_name", tab_name);

    var data = { "operation_value":choice,  "tab_name": tab_name, "key_name": key_name,
                    "feedback_text": feedback_val, "user_id": "", "company_id": company_id,
                    "data_json": data_json, "replica_json": replica_json}

    console.log("data", data)
    socket.emit('bot_feedback_data_from_ui',data);

    $('.alert-success').fadeIn("slow");
    $(this).prop("disabled",true);
    setTimeout(function(){
        $('.alert-success').fadeOut();
        $('#feedback_submit').prop("disabled",false);
        //$('#feedback_modal').modal('hide');
        resetAttributes();
    },200);

}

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
    console.log("in urrrrrrrrrrrrr");
    changeStats(stats);
    myId = data.conId;
});

socket.on('disconnect', function(msg) { //disconnect event
    stats = {status: false};
    changeStats(stats);
});

function removeName(sid, context_name) {
    console.log("socket id removal  happens: ", sid,context_name);
    socket.emit('remove_context_name', sid, context_name);
}

function _classCallCheck(instance, Constructor) { if (!(instance instanceof Constructor)) { throw new TypeError("Cannot call a class as a function"); } }

var Messenger = function () {
  function Messenger() {
    _classCallCheck(this, Messenger);

    this.messageList = [];
    this.deletedList = [];

    this.me = 1; // completely arbitrary id
    this.them = 5; // and another one

    this.onRecieve = function (message) {
      return console.log('Recieved: ' + message.text);
    };
    this.onSend = function (message) {
      return console.log('Sent: ' + message.text);
    };
    this.onDelete = function (message) {
      return console.log('Deleted: ' + message.text);
    };
  }

  Messenger.prototype.send = function send() {
    var text = arguments.length <= 0 || arguments[0] === undefined ? '' : arguments[0];

    text = this.filter(text);

    if (this.validate(text)) {
      var message = {
        user: this.me,
        text: text,
        time: new Date().getTime()
      };

      this.messageList.push(message);

      this.onSend(message);
    }
  };

  Messenger.prototype.recieve = function recieve() {
    var text = arguments.length <= 0 || arguments[0] === undefined ? '' : arguments[0];

    text = this.filter(text);

    if (this.validate(text)) {
      var message = {
        user: this.them,
        text: text,
        time: new Date().getTime()
      };

      this.messageList.push(message);

      this.onRecieve(message);
    }
  };

  Messenger.prototype.delete = function _delete(index) {
    index = index || this.messageLength - 1;

    var deleted = this.messageLength.pop();

    this.deletedList.push(deleted);
    this.onDelete(deleted);
  };

  Messenger.prototype.filter = function filter(input) {
    var output = input.replace('bad input', 'good output'); // such amazing filter there right?
    return output;
  };

  Messenger.prototype.validate = function validate(input) {
    return !!input.length; // an amazing example of validation I swear.
  };

  return Messenger;
}();

var BuildHTML = function () {
  function BuildHTML() {
    _classCallCheck(this, BuildHTML);

    this.messageWrapper = 'message-wrapper';
    this.circleWrapper = 'circle-wrapper';
    this.textWrapper = 'text-wrapper';

    this.meClass = 'me';
    this.themClass = 'them';
  }
//<div class="time">2.00 PM</div>
  BuildHTML.prototype._build = function _build(text, who) {
    return '<div class="' + this.messageWrapper + ' ' + this[who + 'Class'] + '">\n              <div class="' + this.circleWrapper + ' animated bounceIn"></div>\n              <div class="' + this.textWrapper + '"></div>\n            </div><div class="clear"></div>';
  };

  BuildHTML.prototype.me = function me(text) {
    return this._build(text, 'me');
  };

  BuildHTML.prototype.them = function them(text) {
    return this._build(text, 'them');
  };

  return BuildHTML;
}();


  $(document).on("click", ".iframe_open", function(){
    clearHtml()
    $(".logo_middle").addClass("logoTop")
    var data_file = $(this).attr("data_file");
    $("#pdf_show").attr("src", "").html("");
    $("#pdf_show").show();
    setTimeout(function(){
        $("#pdf_show").attr("src", data_file);
    }, 1000);
  })
  


$(document).ready(function () {
  var messenger = new Messenger();
  var buildHTML = new BuildHTML();

  var $input = $('#input');
  var $send = $('#send');
  var $content = $('#content');
  var $inner = $('#inner');
  var myclick = $('#myclick');

  function safeText(text) {
    $content.find('.message-wrapper').last().find('.text-wrapper').html(text);
  }

  function animateText() {
    //setTimeout(function () {
    //  $content.find('.message-wrapper').last().find('.text-wrapper').addClass('animated fadeIn');
    //}, 350);
  }

  function urlify(text) {

    console.log("\n urlify text = ",text);
    var urlRegex = /(https?:\/\/[^\s]+)/g;
    if ( text.includes("<img src=")){
        return text;
    }else{
        console.log("3423423423");
        return text.replace(urlRegex, function(url) {
            if (url.indexOf("tatacommunications.sharepoint.com") !== -1) {
                return '<a href="' + url + '" target="_blank" style="color:blue;">' + 'Go to sharepoint' + '</a>';
            }else if (url.indexOf("get the Report") !== -1) {
                return '<a class = "dwnld-btn" href="' + url + '" target="_blank" style="color:blue;">' + 'Click here to download report' + '</a>';
            }
            else {
                return '<a href="' + url + '" target="_blank" style="color:blue;">' + 'Click Here' + '</a>';       
            }
        
        });
    }
  }

  function scrollBottom() {
    $($inner).animate({

      scrollTop: $content.scrollTop($content.prop("scrollHeight"))
      //scrollTop: $($content).offset().top + $($content).outerHeight(true)
    }, {
      queue: false,
      duration: 'ease'
    });
  }
  socket.on('initial_msg', function(initial_msg){
      console.log("\n initial_msg = ", initial_msg);
      messenger.recieve(initial_msg.response_text);
  });
  function buildSent(message) {
    console.log('sending: ', message.text);

    $content.append(buildHTML.me(message.text));
    safeText(message.text);
    animateText();


    $(".typing").remove();
    $content.append(typingHtml);
    scrollBottom();
  }

  function buildRecieved(message) {
    $(".typing").remove();
    console.log('recieving: ', message.text.length);

    var msgHtml = ''
    //if(message.text.length < 400) {
        if (message.text.trim()) {
            msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + message.text + '</div></div>';
            // if(owner === 'Bot'){
            // msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<span class="time-stamp">' + time_stamp + '</span></div></div>';
            // }
            // else{
            //     msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<span class="agent-name">'+owner+'</span><span class="time-stamp">' + time_stamp + '</span></div></div>';
            // }
        }
    //}else{
    //    msgHtml = '<div id="mydiv" class="smallChat"> <p>' + message.text + '</p></div><a id="myclick" class="morelink" href="#">read more</a>';
        myclick = $('#myclick');
    //}
    message.text  = msgHtml

    $content.append(buildHTML.them(message.text));
    safeText(message.text);
    animateText();
    scrollBottom();
  }



  
  function sendMessage() {
    var text = $input.val();
    if (stats.status === true) {

      if (text.trim() !== '') {

        var date = new Date();
        var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
        date = new Date(timestamp);
        var time_stamp = date.getTime();
        time_stamp = time_stamp /1000;

        var dataTosSend = {'query': text, 'timestamp': time_stamp, 'channel':'ui', "remote_ip":remote_ip};

        socket.emit('message_bot', dataTosSend);
        messenger.send(text);
        $input.val('');
        $input.focus();
        $("input.company_list").attr("disabled", true);
        //$("#msgbox").append(typingHtml);
      }
    } else {
      console.log("\n Communication status is offline!!!");
      //Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
    }
  }

  messenger.onSend = buildSent;
  messenger.onRecieve = buildRecieved;

  function receiveMessage(received_obj) {
    if (received_obj.answer_text) { // added for append multiple tabs query
        messenger.send(received_obj.answer_text);
    } else {
      if (received_obj.hasOwnProperty("suggestions") && received_obj.suggestions === true){
          messenger.recieve(received_obj.response_text);
      }else{
          messenger.recieve(urlify(received_obj.response_text));
      }
    }

  }

  function sendChatVoice(chat_text) {
        console.log("send-chat");
        var text = chat_text;
        if (stats.status === true) {

          if (text.trim() !== '') {

            var date = new Date();
            var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
            date = new Date(timestamp);
            var time_stamp = date.getTime();
            time_stamp = time_stamp /1000;

            var dataTosSend = {'query': text, 'timestamp': time_stamp, 'channel':'ui', "remote_ip":remote_ip};

            socket.emit('message_bot', dataTosSend);
            messenger.send(text);
            $input.val('');
            $input.focus();
            $("input.company_list").attr("disabled", true);
            //$("#msgbox").append(typingHtml);
          }
        } else {
          console.log("\n Communication status is offline!!!");
          //Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
        }
    }
     //for voice conversion to text
    function startConverting () {
        if('webkitSpeechRecognition' in window){
            var speechRecognizer = new webkitSpeechRecognition();
            speechRecognizer.continuous = true;
            speechRecognizer.interimResults = true;
            speechRecognizer.lang = 'en-IN';
            speechRecognizer.start();

            var finalTranscripts = '';

            speechRecognizer.onresult = function(event){
                var interimTranscripts = '';
                for(var i = event.resultIndex; i < event.results.length; i++){
                    var transcript = event.results[i][0].transcript;
                    transcript.replace("\n", "<br>");
                    if(event.results[i].isFinal){
                        finalTranscripts += transcript;
                    }else{
                        interimTranscripts += transcript;
                    }
                }
                //r.innerHTML = finalTranscripts + '<span style="color:#999">' + interimTranscripts + '</span>';
                console.log("====="+finalTranscripts);
                //document.getElementById("input_text").value = finalTranscripts;
                if(finalTranscripts.length !== 0){
                sendChatVoice(finalTranscripts);
                console.log(finalTranscripts);
                finalTranscripts = '';
                }
            };
            speechRecognizer.onspeechend = function() {
                console.log('Speech has stopped being detected');

            };
            speechRecognizer.onerror = function (event) {
                console.log("error: ",event.error);
            };


        }else{
            //r.innerHTML = 'Your browser is not supported. If google chrome, please upgrade!';
            console.log("Your browser is not supported. If google chrome, please upgrade!");
        }

    }


 //  setTimeout(function () {
 //   ////messenger.recieve('Lorem Ipsum is simply dummy text of the printing and typesetting industry.');
 //   messenger.recieve(`Profile details :  ([(br)])Position: Senior Vice President/CIO at Oracle<br>Name: Mark Sunday<br>Executive Summary: Mark Sunday is chief information officer and senior vice president at Oracle. He is responsible for providing the global communications, computing, and security infrastructure that enables Oracle's internal business operations; as well as a variety of hosting and education services for Oracle customers.and education services for Oracle customers.and education services for Oracle customers.and education services for Oracle customers.<br>kjbhjkb kjbhjkhbkjgkjh kjkjhkjh kjh kjhjkh jkhkj hkjh kjhkjh kj hjkh jkh kjhjk hjk`);
 // }, 2000);

  //setTimeout(function () {
  //  messenger.recieve('Or maybe just give it a like!');
  //}, 7500);

  $input.focus();

  $send.on('click', function (e) {
    sendMessage();
  });

  $('.mic').on('click', function (e) {
    startConverting();
  });

  $input.on('keydown', function (e) {
    var key = e.which || e.keyCode;

    if (key === 13) {
      // enter key
      e.preventDefault();
      sendMessage();
    }
  });

  function callYearly(data, tab_data) {
        if(data.quarterly && !$.isEmptyObject(data.quarterly)){
            var div_class = "col-lg-6 col-md-6 col-sm-6";
        } else {
            var div_class = "col-lg-12 col-md-12 col-sm-12";
        }
        createHtmlForFinancial('Annual Reports', tab_data.yearly, 'anual_financial', 'annual', div_class);
        createFinancialData(tab_data.yearly, "annual");
  }

  function callQuarterly(data, tab_data) {
        if(data.yearly && !$.isEmptyObject(data.yearly)){
            var div_class = "col-lg-6 col-md-6 col-sm-6";
        } else {
            var div_class = "col-lg-12 col-md-12 col-sm-12";
        }
        createHtmlForFinancial('Quarterly Reports', tab_data.yearly, 'quarterly', 'quarterly', div_class);
        createFinancialData(tab_data.quarterly, "quarterly");
  }

  function checkObject(object){
        if(object){
            if(object instanceof Object){
                return $.isEmptyObject(object) ? false : true;
            }
            else if(object instanceof Array)
                return object.length > 0 ? true : false;
        } else {

            return false;
        }
    }

  

    function converPercentageFormat(data_to_convert) {
        if (data_to_convert instanceof Array){
            var final_sum = 0;
            for (var ind in data_to_convert){
                if (data_to_convert[ind].name == "Total ICT Expenditure") { continue }
                final_sum += parseInt(data_to_convert[ind].value);
            }

            if (final_sum) {
                for(var index in data_to_convert){
                    if (data_to_convert[ind].name == "Total ICT Expenditure") { continue }
                    data_to_convert[index].value = (parseInt(data_to_convert[index].value)/final_sum)*100;
                }
            }
        }else{
            data_to_convert = []
        }
        return data_to_convert
    }


  socket.on('resp_message_bot', function(data) {
    
    $("#pdf_show").attr("src", "").html("");
    $("#pdf_show").hide();
    receiveMessage(data)
    console.log("-**-*-*-*-*-*-*-*-*-*-*-*-**-*-*-*", data)

    clearHtml()

    if (data.hasOwnProperty("data_json")) {
        data_json = data.data_json;
    }else{
        data_json = "";
    }

    if (data.hasOwnProperty("replica_json")) {
        replica_json = data.replica_json;
    }else{
        replica_json = "";
    }

    if (data.hasOwnProperty("company_id")) {
        company_id = data.company_id;
    }else{
        company_id = "";
    }

    if (data.hasOwnProperty("attributes") && checkObject(data.attributes) && data.attributes.json_type !== "undefined") {


        $(".logo_middle").addClass("logoTop")
        //if (logo_path){ $(".right-logo-section").append("<img src='"+logo_path+"' style='width:70px;height:70px;'></img>")     }

        console.log("inside graph");
        var outer_keys = data.attributes.attributes_data.outer_keys;
        var inner_keys = data.attributes.attributes_data.inner_keys;
        var tab_data = data.data_json;

        if (data.attributes.json_type == "finance") {
            if (tab_data.source_link !== "undefined"){
                console.log("tab_data", tab_data);
                var source_links = "Source Link(s): ";
                for (var link_index in tab_data.source_link){
                    var source_number = parseInt(link_index)+1;
                    source_links += `<a href="` +(tab_data.source_link)[link_index]+ `" target="_blank" style="color:#fff;"> source`+ source_number +`</a>&nbsp;&nbsp;&nbsp;`;
                }

                $(".source_links").append(source_links);
            }

            if(outer_keys.length > 0 ){
                if (outer_keys[0] == "yearly"){
                    for (var k in tab_data.yearly){
                        if (inner_keys.indexOf(k) == -1) {
                            delete tab_data.yearly[k]
                        }
                    }
                    callYearly(data, tab_data);
                }else if (outer_keys[0] == "quarterly") {
                    for (var k in tab_data.quarterly){
                        if (!inner_keys.indexOf(k) == -1) {
                            delete tab_data.yearly[k]
                        }
                    }

                    callQuarterly(data, tab_data);
                }else{
                    for (var k in tab_data.yearly){
                        if (!inner_keys.indexOf(k) == -1) {
                            delete tab_data.yearly[k]
                        }
                    }

                    callYearly(data, tab_data);
                }
            }else{

                for (var k in tab_data.yearly){
                    if (!inner_keys.indexOf(k) == -1) {
                        delete tab_data.yearly[k]
                    }
                }

                callYearly(data, tab_data);
            }

        }

        else if (data.attributes.json_type == "ict") {

            if (outer_keys.length > 0) {
                if (outer_keys.indexOf("bySegment") != -1) {
                    var chart_created = false;

                    for (var k in tab_data.bySegment){

                        if (inner_keys.indexOf(k) != -1) {

                            if (checkObject(tab_data.bySegment[k].subSegment)){
                                console.log("===>>", tab_data.bySegment[k].subSegment);
                                var returned_data = converPercentageFormat(tab_data.bySegment[k].subSegment)
                                createICTchart('bySegment', returned_data, '');
                                chart_created = true;
                            }

                        }
                    }
                    if (!chart_created) {
                        if (checkObject(tab_data.byFunction)){
                            createICTchart('byFunction', tab_data.byFunction, '');
                        }
                        if (checkObject(tab_data.byChannel)){
                            createICTchart('byChannel', tab_data.byChannel, '');
                        }


                    }
                }else{
                    if (outer_keys.indexOf("byFunction") != -1 && checkObject(tab_data.byFunction)) {
                        createICTchart('byFunction', tab_data.byFunction, '');
                    }

                    if (outer_keys.indexOf("byChannel") != -1 && checkObject(tab_data.byChannel) ) {
                        createICTchart('byChannel', tab_data.byChannel, '');
                    }
                }
            }else{
                if (checkObject(tab_data.byFunction)) {
                    createICTchart('byFunction', tab_data.byFunction, '');
                }

            }

        }
    }else{
        clearHtml()

        $(".logo_middle").removeClass("logoTop");
    }


  });


  socket.on('contexts_name_to_ui', function(redis_obj, sid){
    var company_name = redis_obj.company_name
    var person_name = redis_obj.person_name
    logo_path = redis_obj.logo_path;

    console.log("\n company_name = ", show_person_name);
    console.log("\n person_name_val = ", person_name);

    if (!company_name){
        $(".logo_middle").html("");
    }
    if (company_name !== show_comp_name ) {
        show_comp_name = company_name

        $("#comp_btn_out").remove();
        if (company_name) {
            console.log("comp context: ", logo_path);
            $(".logo_middle").html("")
            if (logo_path){  $(".logo_middle").append("<img src='"+logo_path+"' style='margin;auto;width:150px;height:150px;position: fixed;'></img>") }

          $(".filter-wrap").append('<div class="btn-flat2" id="comp_btn_out" ><span>'+company_name+'</span><span  id="comp_btn_inner" data-value="'+sid+'" class="close"><a href="javascript:void(0);">&#215;</a></span></div>');
        }
    }


    if (person_name !== show_person_name) {
        show_person_name = person_name
        $("#prsn_btn_out").remove();
        if (person_name) {

            $(".filter-wrap").append('<div class="btn-flat2" id="prsn_btn_out" ><span>'+person_name+'</span><span  id="prsn_btn_inner" data-value="'+sid+'" class="close"><a href="javascript:void(0);">&#215;</a></span></div>')
        }

    }

    console.log("\n contexts_name_to_ui part over ");

  });

  $(document).on('click','#myclick', function(){
    if($(this).siblings('#mydiv').hasClass("smallChat")) {
        $(this).siblings('#mydiv').removeClass("smallChat");
        $(this).html("read less");
    } else {
        $(this).siblings('#mydiv').addClass("smallChat");
        $(this).html("read more");
    }
  });

  $(document).on('click','#comp_btn_inner', function(){
        var val = $(this).attr('data-value');
        $("#comp_btn_out").remove();
        logo_path = "";
        clearHtml()
        removeName(val, "company_name");

  });

  $(document).on('click','#prsn_btn_inner', function(){
        var val = $(this).attr('data-value');
        $("#prsn_btn_out").remove();
        removeName(val, "person_name");
  });
  
  $('.dwnld-btn').on('click',function(e){

     var source = window.location.href;
     var link = $(this).attr('href');
     socket.emit('log_download',{"page":source, "link": link});

   });

  $(document).on('click','.company_list', function(){
        var comp_data = $(this).attr('comp-data');
        var comp_name = $(this).attr('comp-name');
        var selection_type = $(this).attr('selection-type');

        console.log(comp_data, comp_name,selection_type);
        var header_text = "";
        var date = new Date();
        var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
        date = new Date(timestamp);
        var time_stamp = date.getTime();
        time_stamp = time_stamp /1000;
        clearHtml()
        var dataTosSend = {'query': comp_data, 'timestamp': time_stamp,'channel':'ui', "remote_ip":remote_ip, "selection_type" : selection_type};
        socket.emit('message_bot', dataTosSend);

        var company_header_text = ["I'm really glad to know that you are looking for ","I'd be glad to help you for collecting information about "];
        var classifier_header_text = ["I would be glad to answer your query related to ","Tata MI Bot will be glad to answer your question regarding the ","I will be glad to assist your query related to ","I'm really glad to know that you are looking for "];

        if (selection_type == "company") {
            header_text = company_header_text[Math.floor(Math.random()*company_header_text.length)];
            }
        if (selection_type == "classifier") {
            header_text = classifier_header_text[Math.floor(Math.random()*classifier_header_text.length)];
            }

        messenger.send(comp_name);
        $("input.company_list").attr("disabled", true);
        //$(".typing").remove();
        //$content.append(typingHtml);

  });

});
