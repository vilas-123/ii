var fs = require("fs");
var redis = require("redis");
var config = JSON.parse(fs.readFileSync('../config.json', 'utf8'));
var ui_config = JSON.parse(fs.readFileSync('ui_config.json', 'utf8'));
var serverPort = ui_config.serverport;
var redis_db_name = config.redis_db;
var gearmanip = config.gearmanip;
var gearmanport = config.gearmanport;
var chat_worker = config.chat_worker;
var responder = config.bot_responder;
var bot_feedback_data = config.bot_feedback_data_gearman;
var bot_name = ui_config.bot_name;
var initial_msg_worker = config.initial_msg_worker;
var db_obj = {db:redis_db_name};
var redisclient = redis.createClient(db_obj);
_ = require('underscore');
var Gearman = require("node-gearman");
var gearman_client = new Gearman(gearmanip, gearmanport);
var fb_socket_id = "";
var initial_msg_worker = config.initial_msg_worker;
var stats = {status: false, nlpbot: 0, bot: 0 , light: 0, sharepointbot: 0};
var iIds = {allId: [], nlpbotId: [], botId: [] , lightId: [], sharepointbotId: []};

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
    } else if(username == "sharepointbot") {
        if (connect_count == 1) {
            stats.sharepointbot = stats.sharepointbot + 1;
            iIds.sharepointbotId.push(socket_id);
            iIds.allId.push(socket_id);
        } else {
            stats.sharepointbot = stats.sharepointbot - 1;
            var index_SP = iIds.sharepointbotId.indexOf(socket_id);
            iIds.sharepointbotId.splice(index_SP, 1);
            var index_ASP = iIds.allId.indexOf(socket_id);
            iIds.allId.splice(index_ASP, 1);
        }
    }
    if (stats.nlpbot >= 1 || stats.sharepointbot >=1 ) {
        stats.status = true;
    } else {
        stats.status = false;
    }


    console.log("===== --- ===== --- UPDATE ===== --- ===== --- =====");
    console.log(bot_name + " : " + stats.nlpbot + " B : " + stats.bot + " L : " + stats.light + " S : " + stats.status + ", U : " + username + " Sharepoint : " + stats.sharepointbot );
    console.log("===== --- ===== ---        ===== --- ===== --- =====\n");
};

var checkAuthToken = function(token, callback){
    authenticate_this = false;
    if (token == bot_name) {
        authenticate_this = true;
    }
    if (token == "bot" || token == "light" || token == "sharepointbot") {
        authenticate_this = true;
    }
    return callback(null, authenticate_this);
};

redisclient.on('connect', function() {
   console.log('connected to Redis');
   
});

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
    socket.on("send_socket_id",function(data){
        if(data.channel == "fb"){
            fb_socket_id = socket.id;
        }else if(data.channel == "intercom"){
            intercom_socket_id = socket.id;
        }
        });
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
                
                io.to(socket.id).emit('ur_id', {"connected": data.token, "stats": stats, "conId": socket.id, nlpbotId: iIds.nlpbotId, lightId: iIds.lightId, sharepointbotId: iIds.sharepointbotId});
                console.log('connected');
                socket.broadcast.emit('cli_connected', {"connected": data.token, "stats": stats, "conId": socket.id, nlpbotId: iIds.nlpbotId, lightId: iIds.lightId, sharepointbotId: iIds.sharepointbotId});
            }
        });
        console.log("authenticate - " , socket.id, data.initial_flag);
        
        if (data.initial_flag === 0) {
            
            user_data = JSON.stringify(data);
            
            var job_first_msg = gearman_client.submitJob(initial_msg_worker, user_data);
            job_first_msg.on("data", function(data){
                var jsonContent = JSON.parse(data);
                io.to(socket.id).emit('initial_msg', jsonContent);    
            });
            job_first_msg.on("end", function(){
                console.log("Job intial msg completed!");
            });
            job_first_msg.on("error", function(error){
                console.log("Initial msg error: ",error.message);
            });
        }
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
        indSPid = iIds.sharepointbotId.indexOf(socket.id);
    
        if (indSAid != -1) {
            disconnectType = bot_name;
        } else if (indBid != -1) {
            disconnectType = "bot";
        } else if (indLid != -1) {
            disconnectType = "light";
        } else if (indSPid != -1) {
            disconnectType = "sharepointbot";
        } 
        if (disconnectType !== "") {
            console.log("disconnect Type " + disconnectType);
            updateStats(disconnectType, -1, socket.id);
            socket.broadcast.emit('disc_count', {"stats": stats, "disconId": socket.id, "disconnectType": disconnectType});
        }
    });
    
    //Message Event
    socket.on('message_bot', function(data){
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
            
            
            var query_obj = {'customer_info':cust_info, 'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "SFB",
            "sessionId": socket.id,"remote_ip":data.remote_ip};
            
        } else if (data.channel === "sharepointbot") {
            console.log("share point", data.query);
            var cust_info = {'firstName':'', 'lastName':''};
            var query_obj = {'customer_info':cust_info, 'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": data.channel, "sessionId": socket.id,"remote_ip":data.remote_ip};
            
        } else{
            var query_obj = JSON.parse(data);
            query_obj.remote_ip = "sfb";
        }
        
        query_obj.selection_type = data.selection_type;
        if (data.selection_type == undefined) {
            query_obj.selection_type = "";
        }
        
        
        
        console.log("dataToSend dataToSend dataToSend \n\n" , query_obj);
        
         dataToSend = JSON.stringify(query_obj);
         var job = gearman_client.submitJob(chat_worker, dataToSend);
         job.on("data", function(data){
            var jsonContent = JSON.parse(data);
            console.log("\n data from chat worker = ",jsonContent);
            var socket_id = getSocketID(jsonContent.sessionId);
            job.on("end", function(){
                value = JSON.parse(data);
                sId = value.sessionId;
                redisclient.get(sId, function(err, reply) {
                    var redis_data = reply;
                    var redis_obj = JSON.parse(redis_data);
                    console.log("redis_obj", redis_obj);
                    socket.emit("contexts_name_to_ui", redis_obj, sId);
                });
                console.log("ui entered");
                
                if(jsonContent !== undefined && 'response_text' in jsonContent){
                    var br_tag = jsonContent.response_text.indexOf('<br>') !== -1;
                    if(jsonContent.escalated !== 1){
                        if (jsonContent.channel == "Calendar"){
                            io.to(socket.id).emit('resp_message_outlook', jsonContent);    
                        }else{
                            if (jsonContent.response_text == "DONT_SEND_RESPONSE"){
                                    //socket.on("platform_tab_data_bot", function(data){
                                    //    data.user_query = jsonContent.user_query;
                                    //    data.comp_data = jsonContent.comp_data;
                                    //    dataToSend = JSON.stringify(data);
                                    //    gearman_client.submitJob(responder, dataToSend, background=true);
                                    //});
                                    //
                                    //socket.on("responder_data", function(jsonContent){
                                    //    sid = jsonContent.socket_id;
                                    //    io.to(sid).emit('resp_message', jsonContent);
                                    //});
                            }
                            else{
//                              original command
                                //io.to(socket.id).emit('resp_message', jsonContent)
                                //console.log("DATA ===> " + JSON.stringify(jsonContent));
                                console.log("Submitting job to response_decider");
                                var gjob = gearman_client.submitJob("tatabot_response_decider", JSON.stringify(jsonContent), background=true);
                                gjob.on("error", function(error){
                                    console.log(error.message);
                                 });
                            }
                        }                        
                    }
                }
             });

             job.on("error", function(error){
                console.log(error.message);
             });
        });
    });
    socket.on("ppt_created",function(valz){
        jsonContent = JSON.parse(valz);
        socket_id = jsonContent.socket_id;
        console.log("received ppt link", socket_id);
        io.to(socket_id).emit('resp_message_bot', jsonContent);
        });

    socket.on("send_prsn_ppt_to_ui", function(data){
        console.log("send_prsn_ppt_to_ui", data);
        sid = data.sId;
        io.to(sid).emit('resp_message_bot', data);
    });
    
    //socket.on("send_prsn_answer", function(data){
    //    console.log("received person features from get_peopledata.py");
    //    sid = data.sessionId;
    //    io.to(sid).emit('resp_message_bot', data);
    //});
    
    
    socket.on("response_decider", function(data){
        console.log("received response from response_decider" + data);
        sid = data.sessionId;
        io.to(sid).emit('resp_message_bot', data);
        
    });
    
    socket.on('remove_context_name', function(sId, context_name){
        console.log("remove_context_name: ", sId);
        redisclient.get(sId, function(err, reply) {
            redis_data = reply;
            var redis_obj = JSON.parse(redis_data);
            if (redis_obj.hasOwnProperty(context_name)) {
                redis_obj[context_name] = "";
            }
            if ( redis_obj.hasOwnProperty("company_name") && context_name == "company_name_value") {
                redis_obj.company_name = [];
            }
            redisclient.set(sId, JSON.stringify(redis_obj));    
                
        });
    });
    
    
    socket.on("platform_tab_data_bot", function(data){
        console.log("platform_tab_data_bot",data);
        dataToSend = JSON.stringify(data);
        gearman_client.submitJob(responder, dataToSend, background=true);
         
    });
    
    
    socket.on("bot_feedback_data_from_ui", function(data){
        console.log("bot_feedback_data_from_ui",data);
        dataToSend = JSON.stringify(data);
        gearman_client.submitJob(bot_feedback_data, dataToSend, background=true);
         
    });
  
});