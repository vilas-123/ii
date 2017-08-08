var restify = require('restify');
var builder = require('botbuilder');
var host = process.env.HOST || 'thelightapp';
var app = require('express')();
var http = require('http').Server(app);
var Gearman = require("node-gearman");
var gearman = new Gearman("localhost", "4730");
//SETTING UP SOCKET CLIENT
var serverIp = "52.187.40.235";
var serverPort = "8077";
var io = require('socket.io-client');
var serverUrl = "http://" + serverIp + ":" + serverPort;
var socket = io.connect(serverUrl);
var jsonfile = require("jsonfile");

var return_flag = "0";
// Setup Restify Server
var server = restify.createServer();
server.listen(process.env.port || process.env.PORT || 3980, host, function () {
   console.log('%s listening to %s', server.name, server.url); 
});


// Create chat connector for communicating with the Bot Framework Service
MICROSOFT_APP_ID = "fb9be9b3-4028-409c-96c1-cea8a65a15d9";
MICROSOFT_APP_PASSWORD = "4rHfhJDiGWdWgV23jN1PZ8s";
var connector = new builder.ChatConnector({
    appId: MICROSOFT_APP_ID,
    appPassword: MICROSOFT_APP_PASSWORD
});


// Listen for messages from users
var bot = new builder.UniversalBot(connector);
server.post('/', connector.listen());


//connecting to appServer
socket.io.reconnection = true;
socket.on('connection', function() {
   console.log('Connected!');
});
socket.on('connect_error', function(e) {
   console.log("connection error: ", e);
});
socket.on('reconnecting', function() {
   console.log("reconnecting");
});
socket.on('reconnect', function() {
   console.log("reconnected!!");
   socket.emit('authenticate', {'token': 'sfb'});
});
socket.emit('authenticate', {'token': 'sfb'});


// sending answer to skype
function botRes(botData) {
   //botData = JSON.parse(botData);
   //console.log("bot", botData);
   return_flag = botData.return_flag;
   var sess = botData.sessionId;
      var msg = new builder.Message()
         .address(sess)
         .text(botData.response_text);
      bot.send(msg);
   }
socket.on('resp_message', botRes);


bot.dialog('/', [
      function (session) {
         var username = 'tata_comm';
         var ChatMsg = session.message.text;
         var session_id = session.message.address;
         //console.log("session", session_id);
         var sendStr = '{"query": "'+ChatMsg+'",'+
                     '"type": "chat",'+
                     '"channel":"SFB",'+
                     '"uId":"'+session.message.user.id+'",'+
                     '"username":"'+username+'",'+
                     '"sessionId":'+JSON.stringify(session_id)+','+
                     '"return_flag": "' +return_flag+'",'+
                     '"timestamp":"'+session.message.timestamp+'"'+
         '}';

         var file = '../../calendar/sessions.json';
         var session_data = {};
         jsonfile.readFile(file, function(err, obj) {
           //console.log("ttttt",session_data);
           session_data = obj;
           var uid = session.message.user.id;
           uid.replace("sip:", "");
           save_session = {"uId": session.message.user.id , "sessionId" : session_id };
           //console.log(session_id.user.id);
           session_data[uid] = save_session;
           //console.log("-----",session_data);
           jsonfile.writeFile(file, session_data);
         });
         //console.log("session", session);
         //console.log("data :", sendStr);
         socket.emit('message',sendStr);
         //var msg =  "<HTML><Head><Head/><BODY><button type='button' form='form1' value='Submit' onclick=\"var xhr= window.XMLHttpRequest ? new XMLHttpRequest() : new ActiveXObject('Microsoft.XMLHTTP');xhr.open('POST', 'https://52.187.40.235:5656/');xhr.onreadystatechange= function() {if (xhr.readyState>3 &&xhr.status==200) { console.log(xhr.responseText); }};xhr.setRequestHeader('X-Requested-With','XMLHttpRequest');xhr.setRequestHeader('Content-Type','application/json');xhr.send({'name': 'gaurav'});return xhr;\">Submit</button><BODY/><HTML/>";
         //session.send('[[gittip_button username=foo]]');
      }
   ]
);

gearman.registerWorker("check_data_flag", function(payload, worker){
    if(!payload){
        worker.error();
        return;
    }
    var data_from_outlook = JSON.parse(payload);
    //console.log("outlook data : ",data_from_outlook);
    socket.emit('message',JSON.stringify(data_from_outlook));
      function response_outlook(response_outlook_flag) {
         return_flag = response_outlook_flag.return_flag;
         worker.end(JSON.stringify(response_outlook_flag)); 
       }
      socket.on('resp_message_outlook', response_outlook);
});

gearman.registerWorker("test_session", function(payload, worker){
    if(!payload){
        worker.error();
        return;
    }
    var reversed = JSON.parse(payload);
    //console.log("payload", reversed);
    var sess = reversed.sessionId.sessionId;
    //console.log("\n\n\n sess",sess);
      var msg = new builder.Message()
         .address(sess)
         .text(reversed.response_text);
      bot.send(msg);
   
    worker.end(reversed);
});