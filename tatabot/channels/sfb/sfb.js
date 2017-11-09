var fs = require("fs");
var restify = require('restify');
var builder = require('botbuilder');
var sfb_config = JSON.parse(fs.readFileSync('./sfb_config.json', 'utf8'));
var Gearman = require("node-gearman");
var gearmanip = sfb_config.gearmanip;
var gearmanport = sfb_config.gearmanport;
var serverIp = sfb_config.serverip;
var serverPort = sfb_config.serverport;
var app_id = sfb_config.app_id;
var app_password = sfb_config.app_password;
var gearman_client = new Gearman(gearmanip, gearmanport);
var server = restify.createServer();
var connector = new builder.ChatConnector({appId: app_id,appPassword: app_password});
var mysql = require('mysql');
var db_lib = require('../../../nodeserver/lib/db_lib');
var common = require('../../../nodeserver/lib/common');
var config_node = require('../../../nodeserver/config');
var connection = mysql.createPool(config_node.db);
var getMysqlData =  new db_lib(connection);
var query_id_count = 0;
server.post('/api/messages', connector.listen());
var bot = new builder.UniversalBot(connector);
var session_id_mapper = {};

bot.dialog('/', [
    function (session) {
        var username = session.message.user.name;
        var ChatMsg = session.message.text;
        var user_id = session.message.user.id;
        user_id = user_id.trim().replace(/^sip:/, "");
        var session_address = session.message.address;
        //var session_id_arr = session.message.address.id.split("|");
        //var session_id = session_id_arr[0];
        //var session_id = session.message.address.id.split("|").map(function (val) { return val; }).join("_");
        session_id_mapper[user_id] = session_address;
        //session_id_mapper[user_id] = session_address;
        var timestamp = session.message.timestamp;
        console.log("session address : ", session_address);
        //console.log("session timestamp : ",session.message.timestamp);
        //console.log("session message : ",session.message);
        console.log("user query : ", ChatMsg);
        query_id_count =  query_id_count+1;
        
        //query_id = user_id + "_" + query_id_count;
        var query_id = session.message.address.id.split("|").pop();
        var sendStr = {
            "query": ChatMsg,
            "email_id" : user_id,
            "channel":"sfb_online",
            "selection_type":"",
            "uId":user_id,
            "username":username,
            "sessionId":user_id,
            "user":"customer",
            "qid":query_id,
            "timestamp": Math.floor(new Date(timestamp).getTime()) //session.message.timestamp
        };
        botRequest(sendStr);
        }
   ]
);


function inspectIsEmpty (obj) {
   // null and undefined are "empty"
   if (obj == null) return true;
   // Assume if it has a length property with a non-zero value
   // that that property is correct.
   if (obj.length && obj.length > 0)    return false;
   if (obj.length === 0)  return true;
   // Otherwise, does it have any properties of its own?
   // Note that this doesn't handle
   // toString and toValue enumeration bugs in IE < 9
   for (var key in obj) {
       if (hasOwnProperty.call(obj, key)) return false;
   }
   return true;
}


function botRequest(nodeData){
   getMysqlData.userDb.checkAuthUser(nodeData.email_id,function(err, data){
      var type = "normal";
      if (err) {
          console.log("error",err);
      }
      else {
         if (!inspectIsEmpty(data)) {
            console.log("USER EXISTS");
            nodeData.user_id = data.id;
            nodeData.type = data.type;
            botemit(nodeData);
         } else {
               getMysqlData.userDb.setUser(type, nodeData.email_id, nodeData.username, nodeData.sessionId,function(err, udata){
                  if (err) {
                     console.log("error",err);
                  }
                  else{
                     console.log("NEW USER");
                     nodeData.user_id = udata;
                     nodeData.type = type;
                     botemit(nodeData);
                 }
               });
            }
      }
   });
   
}


function botemit(nodeData){
   common.getQueryIdForBot(nodeData.query,nodeData.user_id, nodeData.sessionId, "bot", true ,getMysqlData,function(err, qid){
        if (err) {
          console.log("ERROR WHILE GENERATING QUERY ID",err);
          return;
        }
        console.log("QUERY ID :: ",qid);
        nodeData.qid = qid;
        console.log("DATA TO CHATWORKER",nodeData);
        var job = gearman_client.submitJob("tatacomms_chatworker", JSON.stringify(nodeData), background = true);
         job.on("error", function(error){
            console.log(error.message);
         });
   
      });
}


function botResponse(botData) {
    var sess = botData.sessionId;
    var msg = new builder.Message().address(sess).text(botData.response_text);
    bot.send(msg);
    return {};
   }

gearman_client.registerWorker("skype_response_decider", function(payload, worker){
   if(!payload){
       worker.error();
       return;
   }
   var data_to_node = JSON.parse(payload);
   console.log("DATA TO NODE", data_to_node);
   //console.log("SESSION MAPPER",session_id_mapper);
   if (data_to_node.sessionId in session_id_mapper){
      data_to_node.sessionId = session_id_mapper[data_to_node.sessionId];
      worker.end(botResponse(data_to_node));
   }
   else{
      console.log("+++++++++++ MISS SESSION ID MATCH ++++++++++++++");
      worker.end();
   }
   
});

server.listen(serverPort, serverIp, function () {
   console.log('%s listening to %s', server.name, server.url); 
});