var fs = require("fs");
var config = JSON.parse(fs.readFileSync('../common/config.json', 'utf8'));
var ui_config = JSON.parse(fs.readFileSync('../common/ui_config.json', 'utf8'));
//var redis_config = JSON.parse(fs.readFileSync('../db/redis_config.json', 'utf8'));
var serverIp = ui_config.serverip;
var serverPort = ui_config.serverport;
var gearmanip = config.gearmanip;
var gearmanport = config.gearmanport;
var chat_worker = config.chat_worker;
var bot_name = ui_config.bot_name;
const path = require('path');
var http = require("http");
send = require('send');
console.log("Socket server started at: ", serverPort);
url = require('url');
_ = require('underscore');
var Gearman = require("node-gearman");
var gearman_client = new Gearman(gearmanip, gearmanport);
var fb_socket_id = ""
//stats variable
var stats = {status: false, nlpbot: 0, bot: 0 , light: 0};
var iIds = {allId: [], nlpbotId: [], botId: [] , lightId: []};
var updateStats = function(username, connect_count, socket_id) {
    if (username == bot_name) {
        if (connect_count == 1) {
            iIds.nlpbotId.push(socket_id);
            iIds.allId.push(socket_id);
            stats.nlpbot = stats.nlpbot + 1;
        } else {
            stats.nlpbot = stats.nlpbot - 1;
            var index_SC = iIds.nlpbotId.indexOf(socket_id);
            iIds.nlpbotId.splice(index_SC, 1);
            var index_AC = iIds.allId.indexOf(socket_id);
            iIds.allId.splice(index_AC, 1);
        }
    } else if(username == "bot") {
        if (connect_count == 1) {
            stats.bot = stats.bot + 1;
            iIds.botId.push(socket_id);
            iIds.allId.push(socket_id);
        } else {
            stats.bot = stats.bot - 1;
            var index_SL = iIds.botId.indexOf(socket_id);
            iIds.botId.splice(index_SL, 1);
            var index_AL = iIds.allId.indexOf(socket_id);
            iIds.allId.splice(index_AL, 1);
        }
    } else if(username == "light") {
        if (connect_count == 1) {
            stats.light = stats.light + 1;
            iIds.lightId.push(socket_id);
            iIds.allId.push(socket_id);
        } else {
            stats.light = stats.light - 1;
            var index_L = iIds.lightId.indexOf(socket_id);
            iIds.lightId.splice(index_L, 1);
            var index_AL = iIds.allId.indexOf(socket_id);
            iIds.allId.splice(index_AL, 1);
        }
    }
    if (stats.nlpbot >= 1) {
        stats.status = true;
    } else {
        stats.status = false;
    }

    console.log("===== --- ===== --- UPDATE ===== --- ===== --- =====");
    console.log(bot_name + " : " + stats.nlpbot + " B : " + stats.bot + " L : " + stats.light + " S : " + stats.status + ", U : " + username );
    console.log("===== --- ===== ---        ===== --- ===== --- =====\n");
};

var checkAuthToken = function(token, callback){
    authenticate_this = false;
    if (token == bot_name) {
        authenticate_this = true;
    }
    if (token == "bot" || token == "light") {
        authenticate_this = true;
    }
    return callback(null, authenticate_this);
};
function getSocketID(data){
    var new_string = '';
    var flag = false;
    for(var i in data){
        if(data[i] == '_' && !flag){
            flag = true;
            continue;
        }
        if(flag){
            new_string = new_string + data[i];
        }
    }
    return new_string;
}

//Socket Handler
io = require('socket.io').listen(serverPort).sockets.on('connection', function (socket)  {
    socket.auth = false;
    //save socket id
    //check the auth data sent by the client
    socket.on('authenticate', function(data){
        
        checkAuthToken(data.token, function(err, success){
            console.log("\ndata on authentication :: ", data);
            if (!err && success){
                console.log("Authenticated socket ", socket.id);
            
                socket.auth = true;
                _.each(io.nsps, function(nsp) {
                    if(_.findWhere(nsp.sockets, {id: socket.id})) {
                        console.log("restoring socket to", nsp.name);
                        nsp.connected[socket.id] = socket;
                    }
                });
                updateStats(data.token, 1, socket.id);
                io.to(socket.id).emit('ur_id', {"connected": data.token, "stats": stats, "conId": socket.id, nlpbotId: iIds.nlpbotId, lightId: iIds.lightId});
                console.log('connected');
                socket.broadcast.emit('cli_connected', {"connected": data.token, "stats": stats, "conId": socket.id, nlpbotId: iIds.nlpbotId, lightId: iIds.lightId});
            }
        });
        console.log("authenticate - " , socket.id);
    });

    //Disconnect Event
    socket.on('disconnect', function() {
        console.log("Disconnect - " , socket.id);
        disconnectType = "";       
        //getRedisData(socket.id);
        disconnectType = "";
        console.log("iIds.allId - " ,  iIds.allId);
        console.log("iIds.nlpbot. - " ,  iIds.nlpbotId);
        indAid = iIds.allId.indexOf(socket.id);
        indSAid = iIds.nlpbotId.indexOf(socket.id);
        indBid = iIds.botId.indexOf(socket.id);
        indLid = iIds.lightId.indexOf(socket.id);
    
        if (indSAid != -1) {
            disconnectType = bot_name;
        } else if (indBid != -1) {
            disconnectType = "bot";
        } else if (indLid != -1) {
            disconnectType = "light";
        } 
        if (disconnectType !== "") {
            console.log("disconnect Type " + disconnectType);
            updateStats(disconnectType, -1, socket.id);
            socket.broadcast.emit('disc_count', {"stats": stats, "disconId": socket.id, "disconnectType": disconnectType});
        }
    });
    
    //Message Event
    socket.on('message', function(data){
        console.log("data on message = ",data);
        var dataToSend = '';
        var cust_chat_data = {"chat_text": data.query , "username": "customer" , "escpSendId": socket.id};
        if (iIds.lightId.length !== 0 ){ // user message to agent
            console.log("\n\n user message to agent = ",cust_chat_data);
            io.to(iIds.lightId[0]).emit('to_agent', cust_chat_data);
        }
        var date = new Date();
        var input_timestamp = date.getTime();
        if(data.channel === "ui"){
            var cust_info = {'firstName':'', 'lastName':''};
            var query_obj = {'customer_info':cust_info, 'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "ui"};
        }
         dataToSend = JSON.stringify(query_obj);
         redisclient.get(sId, function(err, reply) {
                    redis_data = reply;
                    redis_obj = JSON.parse(redis_data);
                });
         if (redis_obj.context !== undefined){
            
         }
         dataToSend.context = redis_obj.context;
         var job = gearman_client.submitJob(chat_worker, dataToSend, background = true);
         job.on("data", function(data){
            var jsonContent = JSON.parse(data);
            console.log("\n data from chat worker = ",jsonContent);
            var socket_id = getSocketID(jsonContent.sessionId);
            job.on("end", function(){
                value = JSON.parse(data);
                sId = value["sessionId"];
                console.log("ui entered");
                if(jsonContent !== undefined && 'response_text' in jsonContent){
                    var fwd_to_agent = jsonContent.response_text.lastIndexOf('Forwarded to agent 1', 0) === 0;
                    var membersbeta = jsonContent.response_text.indexOf('membersbeta.clubmahindra.com') !== -1;
                    var br_tag = jsonContent.response_text.indexOf('<br>') !== -1;
                    console.log("\n membersbeta = ",membersbeta, "\n br_tag = ",br_tag);
                    if(jsonContent.escalated !== 1){
                        if (membersbeta === true && br_tag === true){
                            modified_message = jsonContent.response_text.split("<br>");
                            jsonContent.response_text = modified_message[0];
                            io.to(socket.id).emit('resp_message', jsonContent);
                            setTimeout(function(){
                                jsonContent.response_text = modified_message[1];
                                io.to(socket.id).emit('resp_message', jsonContent);
                            }, 1000);
                            
                        }
                        else{
                            io.to(socket.id).emit('resp_message', jsonContent);    
                        }
                    }
                }
             });

             job.on("error", function(error){
                console.log(error.message);
             });
        });
    });
    // response from chat_worker should come here
    socket.on('response_to_node', function(data){
        console.log("\n data in response_to_node => ",data);
        var socket_id = getSocketID(data.sessionId);
        var bot_chat_data = {"chat_text": data.response_text , "username": "bot" , "escpSendId": socket_id};
        if (iIds.lightId.length !== 0 ){
            //io.to(iIds.lightId[0]).emit('resp_message', bot_chat_data);
        }
        io.to(socket_id).emit('resp_message', jsonContent);
        console.log("Job completed!");
    });
});