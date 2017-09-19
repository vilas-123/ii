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
var typingHtml = '<div class="row typing" style="float:right; clear:both; padding-right:20px;"><img src="image/typing.gif"></div>';

$.ajax({
    type: 'GET',
    url: '../../ui_config.json',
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

    remote_ip = headers.split("\n")[4].replace("access-control-allow-origin: ", "").trim().split(":");
    remote_ip = remote_ip[remote_ip.length -1];
    console.log(remote_ip)
}




function changeStats(stats) {
   console.log("status",status);
    var status = stats.status;
    console.log("going ot change status")
    if (status == true) {
        $(".communications_status").attr("src","images/status.png");
    } else {
        $(".communications_status").attr("src","images/red-dot.png");
    }
}

socket.on('connect', function(){
    var timestmp = new Date().getHours();
    // socket.emit('authenticate', {token: username , timestamp : timestmp , initial_flag : initial_flag});
    socket.emit("connected",{});
    initial_flag = 1;
});
 function patternClean(data){
    data = data.replace("/<[\s\w=\"\/]*>/",'')
    return data;
 }

socket.on('initial_msg', function(initial_msg){
    console.log("\n initial_msg = ", initial_msg);
    //$(".bot-welcome-text").append(initial_msg.response_text)
    messenger.recieve(initial_msg.response_text);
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
    console.log("asASAS",stats);
    changeStats(stats);
    myId = data.conId;
});

socket.on('disconnect', function(msg) { //disconnect event
    stats = {status: false};
    changeStats(stats);
});

function removeName(sid, context_name) {
    console.log("socket id removal happens: ", sid);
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
    console.log('adafdfadsffasfda sdf');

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

        // var date = new Date();
        // var time_stamp = date.getTime();
        // console.log("time stamp", time_stamp);
        //time_stamp = time_stamp /1000;
//<div class="time">2.00 PM</div>
  BuildHTML.prototype._build = function _build(text, who) {      
    return '<div class="' + this.messageWrapper + ' ' + this[who + 'Class'] + '">\n              <div class="' + this.circleWrapper + ' animated bounceIn"></div>\n              <div class="' + this.textWrapper + '"></div>\n            <div class="timing">afds</div></div>';
  };

  BuildHTML.prototype.me = function me(text) {
    return this._build(text, 'me');
  };

  BuildHTML.prototype.them = function them(text) {
    return this._build(text, 'them');
  };

  return BuildHTML;
}();

$(document).ready(function () {
  var messenger = new Messenger();
  var buildHTML = new BuildHTML();

  var $input = $('#input');
  var $send = $('#send');
  var $content = $('#content');
  var $inner = $('#inner');
  var myclick = $('#myclick');
  //var chatboxHeight = $('.text-wrapper').innerHeight();


  /******* mobile screen height calsulation*********/
  var WindowHeight = $(window).innerHeight();
  var Height =  WindowHeight;
  $(".outer-wrapper").css('height' , Height);
  $(".chat-window").css('height' , Height-110);
  $(".inner").css('height' , ($(".chat-window").innerHeight() - 150));
  $(".content").css('max-height' , ($(".chat-window").innerHeight() - 150));
  console.log("+++", Height);

  $(window).resize(function(){
    var WindowHeight = $(window).innerHeight();
    var Height =  WindowHeight;
    $(".outer-wrapper").css('height' , Height);
    $(".chat-window").css('height' , Height-110);
    $(".inner").css('height' , ($(".chat-window").innerHeight() - 150));
    $(".content").css('max-height' , ($(".chat-window").innerHeight() - 150));
    console.log("+++", Height);
  });


  function safeText(text) {
    $content.find('.message-wrapper').last().find('.text-wrapper').html(text);
  }

  function animateText() {
    setTimeout(function () {
      $content.find('.message-wrapper').last().find('.text-wrapper').addClass('animated fadeIn');
    }, 350);
  }

  function urlify(text) {

    console.log("\n urlify text = ",text);
    var urlRegex = /(https?:\/\/[^\s]+)/g;
    return text.replace(urlRegex, function(url) {
        return '<a href="' + url + '" target="_blank" style="color:blue;">' + 'Click Here' + '</a>';
    });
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

  function buildSent(message) {
    console.log('sending: ', message.text);

    $content.append(buildHTML.me(message.text));
    safeText(message.text);
    animateText();

    scrollBottom();
  }

  function buildRecieved(message) {
    console.log('recieving: ', message.text.length);

    var msgHtml = ''
    if(message.text.length < 1200) {
        if (message.text.trim()) {
            msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + message.text + '</div></div>';
            // if(owner === 'Bot'){
            // msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<span class="time-stamp">' + time_stamp + '</span></div></div>';
            // }
            // else{
            //     msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<span class="agent-name">'+owner+'</span><span class="time-stamp">' + time_stamp + '</span></div></div>';
            // }
        }
    }else{
        msgHtml = '<div id="mydiv" class="smallChat"> <p>' + message.text + '</p></div><a id="myclick" class="morelink" href="#">Click to read more</a>';
        myclick = $('#myclick');
    }
    message.text  = msgHtml

    $content.append(buildHTML.them(message.text));
    safeText(message.text);
    animateText();
    scrollBottom();
  }

  function sendMessage() {
    var text = $input.val();
    console.log(stats);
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
    if (received_obj.hasOwnProperty("suggestions")){
        messenger.recieve(received_obj.response_text);
    }else{
        messenger.recieve(urlify(received_obj.response_text));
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

  $input.on('keydown', function (e) {
    var key = e.which || e.keyCode;

    if (key === 13) {
      // enter key
      e.preventDefault();
      sendMessage();
    }
  });

  socket.on('resp_message_bot', function(data) {
    receiveMessage(data)
  });


  socket.on('contexts_name_to_ui', function(redis_obj, sid){
    console.log("test test", redis_obj);
    //var company_name = redis_obj.company_name
    var company_name = redis_obj.company_name_value
    var person_name = redis_obj.person_name

    console.log("\n company_name = ", show_person_name);
    console.log("\n person_name_val = ", person_name);

    if (company_name !== show_comp_name ) {
        show_comp_name = company_name

        $("#comp_btn_out").remove();
        if (company_name) {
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

  });

  $(document).on('click','#myclick', function(){
    if($(this).siblings('#mydiv').hasClass("smallChat")) {
        $(this).siblings('#mydiv').removeClass("smallChat");
        $(this).html("read less");
    } else {
        $(this).siblings('#mydiv').addClass("smallChat");
        $(this).html("Click to read more");
    }
  });

  $(document).on('click','#comp_btn_inner', function(){
        var val = $(this).attr('data-value');
        $("#comp_btn_out").remove();
        removeName(val, "company_name");
  });

  $(document).on('click','#prsn_btn_inner', function(){
        var val = $(this).attr('data-value');
        $("#prsn_btn_out").remove();
        removeName(val, "person_name");
  });

  $(document).on('click','.company_list', function(){
        //var comp_data = $(this).attr('comp-data');
        //var comp_name = $(this).attr('comp-name');
        var comp_data = $(this).attr('id');
        var comp_name = $(this).attr('value');
        var selection_type = $(this).attr('selection-type');

        console.log(comp_data, comp_name);
        var header_text = "";
        var date = new Date();
        var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
        date = new Date(timestamp);
        var time_stamp = date.getTime();
        time_stamp = time_stamp /1000;

        var dataTosSend = {'query': comp_data, 'timestamp': time_stamp,'channel':'ui', "remote_ip":remote_ip};
        socket.emit('message', dataTosSend);

        //var company_header_text = ["I'm really glad to know that you are looking for ","I'd be glad to help you for collecting information about "];
        //var classifier_header_text = ["I would be glad to answer your query related to ","Tata MI Bot will be glad to answer your question regarding the ","I will be glad to assist your query related to ","I'm really glad to know that you are looking for "];
        //
        // if (selection_type == "company") {
        //    header_text = company_header_text[Math.floor(Math.random()*company_header_text.length)];
        //    }
        //if (selection_type == "classifier") {
        //    header_text = classifier_header_text[Math.floor(Math.random()*classifier_header_text.length)];
        //    }
        //

        messenger.send(comp_name);
        $("input.company_list").attr("disabled", true);

  });

});
