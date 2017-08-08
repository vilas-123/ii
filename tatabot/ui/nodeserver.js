var fs = require("fs");
var redis = require("redis");
var extend = require('util')._extend;
var config = JSON.parse(fs.readFileSync('../config.json', 'utf8'));
var ui_config = JSON.parse(fs.readFileSync('ui_config.json', 'utf8'));
var redis_config = JSON.parse(fs.readFileSync('../db/redis_config.json', 'utf8'));
var serverIp = ui_config.serverip;
var serverPort = ui_config.serverport;
var redis_db_name = config.redis_db;
var agent_reply = config.agent_reply;
var gearmanip = config.gearmanip;
var gearmanport = config.gearmanport;
var chat_worker = config.chat_worker;
var bot_name = ui_config.bot_name;
var initial_msg_worker = config.initial_msg_worker;
var fb_worker_resp_agent = config.fb_worker_resp_agent;
var fb_worker_to_node = config.fb_worker_to_node;
var dashboard_socket_id = "";
var rdataObject = "";
const path = require('path');
var db_obj = {db:redis_db_name};
console.log("redis db: ", redis_db_name);
var redisclient = redis.createClient(db_obj);
console.log("Socket server started at: ", serverPort);
var http = require("http"),
send = require('send'),
url = require('url'),
_ = require('underscore');
var Gearman = require("node-gearman");
var gearman_client = new Gearman(gearmanip, gearmanport);
var fb_socket_id = ""

var mongoClient = require('mongodb').MongoClient;
var url = 'mongodb://localhost:27017/club_mahindra_db';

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

redisclient.on('connect', function() {
   console.log('connected to Redis');
   
});

function saveMongo(collection_name, mongo_data){
    
    mongoClient.connect(url, function(err, db){
        if(err) { return console.dir(err); }
        else{
            db.collection(collection_name).insert(mongo_data, function(err, records) {
                if (err) throw err;
            });
        }
        db.close();
    });
}

function getRedisData(socket_id){
    
    redisclient.get(socket_id, function(err, reply) {
        redis_data = reply;
        redis_data = JSON.parse(redis_data);
        if (redis_data !== null && redis_data !== undefined && redis_data.form_confirmation === undefined){
            mongo_data = {"_id":socket_id,"form_confirmation":0, "timestamp":redis_data.timestamp,"collected":redis_data.AUTH.collected,"collected_attributes":redis_data.collected_attributes,"channel":redis_data.channel,"chat_history":redis_data.chat_history};
            saveMongo("form",mongo_data);
        }
    });
}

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

function setSocketInRedis(socket_id, data){
    redis_data = redis_config;
    redisclient.set(socket_id, JSON.stringify(redis_data));
}

function setSNKeys(data){
    sId = data.uId;
    redisclient.get(sId, function(err, reply) {
        redis_data = reply;
        redis_obj = JSON.parse(redis_data);
        if (redis_data === undefined || redis_data === null){
            redis_data = redis_config;
            redisclient.set(sId, JSON.stringify(redis_data));
        }
    });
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
                setSocketInRedis(socket.id, data);
                io.to(socket.id).emit('ur_id', {"connected": data.token, "stats": stats, "conId": socket.id, nlpbotId: iIds.nlpbotId, lightId: iIds.lightId});
                console.log('connected');
                socket.broadcast.emit('cli_connected', {"connected": data.token, "stats": stats, "conId": socket.id, nlpbotId: iIds.nlpbotId, lightId: iIds.lightId});
            }
        });
        console.log("authenticate - " , socket.id);
    
        if (data.initial_flag === 0) {
            user_data = {'timestamp':data.timestamp};
            user_data = JSON.stringify( user_data );
            var job_first_msg = gearman_client.submitJob(initial_msg_worker, user_data);
            job_first_msg.on("data", function(data){
                var jsonContent = JSON.parse(data);
                var greeting = jsonContent.response_text;
                var buttons = jsonContent.buttons;
                //var auth_question = "Please choose one of the following options to authenticate and begin the claim registration process:";
                // Send the greeting to the UI
                response_greeting = {
                    "response_text":greeting,
                    "buttons":[]
                    };
                //response_auth_question = {
                //    "response_text":auth_question,
                //    "buttons":buttons
                //    };
                io.to(socket.id).emit('initial_msg', response_greeting);
                //var initial_bot_msg = data
                //io.to(socket.id).emit('initial_msg', response_auth_question);
                //var initial_data = {"chat_text": jsonContent.response_text , "username": "bot" , "escpSendId": socket.id};
                //if (iIds.lightId.length !== 0 ){
                //    io.to(iIds.lightId[0]).emit('initial_msg', initial_data);
                //}
            });
            job_first_msg.on("end", function(){
                console.log("Job completed!");
            });
            job_first_msg.on("error", function(error){
                console.log(error.message);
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
        var fb_socket_id = '';
        var dataToSend = '';
        var intercom_socket_id = "";
        var cust_chat_data = {"chat_text": data.query , "username": "customer" , "escpSendId": socket.id};
        if (iIds.lightId.length !== 0 ){ // user message to agent
            console.log("\n\n user message to agent = ",cust_chat_data);
            io.to(iIds.lightId[0]).emit('to_agent', cust_chat_data);
        }
        var date = new Date();
        var input_timestamp = date.getTime();
        
        if(data.channel === "ui"){
            var cust_info = {'firstName':'', 'lastName':''};
            var query_obj = {'customer_info':cust_info, 'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "SFB", "sessionId": socket.id,"remote_ip":data.remote_ip};
            
        }else{
            var query_obj = JSON.parse(data);
            query_obj["remote_ip"] = "sfb";
        }
         dataToSend = JSON.stringify(query_obj);
         var job = gearman_client.submitJob(chat_worker, dataToSend);
         job.on("data", function(data){
            var jsonContent = JSON.parse(data);
            console.log("\n data from chat worker = ",jsonContent);
            var socket_id = getSocketID(jsonContent.sessionId);
            job.on("end", function(){
                value = JSON.parse(data);
                sId = value["sessionId"];
                redisclient.get(sId, function(err, reply) {
                    redis_data = reply;
                    redis_obj = JSON.parse(redis_data);
                    socket.emit("contexts_name_to_ui", redis_obj, sId)
                });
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
                            if (jsonContent.channel == "Calendar"){
                                io.to(socket.id).emit('resp_message_outlook', jsonContent);    
                            }else{
                                io.to(socket.id).emit('resp_message', jsonContent);        
                            }                            
                        }
                    }
                    if(fwd_to_agent === true){
                        jsonContent.response_text = "Please wait, our agent will be with you in a moment.";
                        io.to(socket.id).emit('resp_message', jsonContent);
                    }
                    if (iIds.lightId.length !== 0 ){ // user message to agent
                        jsonContent["username"] = "bot";
                        jsonContent["escpSendId"] = jsonContent.sessionId;
                        if(jsonContent.escalated !== 1){
                            io.to(iIds.lightId[0]).emit('to_agent', jsonContent);
                        }
                    }
                    //io.to(iIds.lightId[0]).emit('resp_message', jsonContent);
                    
                    //if (jsonContent.response_text == "escalate") {
                    //   var cust_chat_data = {"chat_text": "Customer chat has been escalated to you." , "username": "customer" , "escpSendId": socket.id};
                    //   if (iIds.lightId.length !== 0 ){
                    //       io.to(iIds.lightId[0]).emit('resp_message', cust_chat_data);
                    //   }
                    //   io.to(socket.id).emit('resp_message', {"response_text" : '<font color="red">Your query is forwarded to agent. He will get back to you within few minutes. </font>'});
                    //}
                    //else if (jsonContent.response_text !== "Forwarded to Agent") {
                    //   io.to(socket.id).emit('resp_message', jsonContent);
                    //   var resp_cust_chat_data = {"chat_text": jsonContent.response_text , "username": "bot" , "escpSendId": socket.id};
                    //   if (iIds.lightId.length !== 0 ){
                    //        io.to(iIds.lightId[0]).emit('resp_message', resp_cust_chat_data);
                    //        console.log("EMITTING MSG:  "+JSON.stringify(jsonContent));
                    //   }
                    //}
                    //else if (err_status === true){
                    //    jsonContent = {'status':'Error','message':'Submission failed'};
                    //    io.to(socket.id).emit('resp_message', jsonContent);
                    //}
                    //else if (success_status === true){
                    //    jsonContent = {'status':'success','message':'Submission successfull'};
                    //    if(sId !== ''){
                    //        jsonContent.channel = 'fb';
                    //        //io.to(iIds.lightId[0]).emit('resp_message', jsonContent);
                    //        io.to(sId).emit('resp_message', jsonContent);
                    //        io.to(fb_socket_id).emit('resp_message', jsonContent);
                    //    }
                    //}
                    //else{
                    //    console.log("\n i am in else eeeeeeeeeeeeeeeeee",jsonContent);
                    //    io.to(iIds.lightId[0]).emit('resp_message', jsonContent);
                    //}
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
        io.to(socket_id).emit('resp_message', jsonContent);
        });
    // feedback form data
    socket.on('feedback_dump', feedbackDump);
    
    function feedbackDump(feedback_data) {
        console.log("\nfeedback_data => ", feedback_data);
        saveMongo("feedback_form",feedback_data);
    }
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

    socket.on('fetch_user_details', function(data){
        console.log("fetch_user_details: ", data);
        
    });
    
    socket.on("send_prsn_ppt_to_ui", function(data){
        console.log("send_prsn_ppt_to_ui", data);
        sid = data["sId"]
        io.to(sid).emit('resp_message', data);
    });
    
    socket.on('remove_context_name', function(sId, context_name){
        console.log("remove_context_name: ", sId);
        redisclient.get(sId, function(err, reply) {
            redis_data = reply;
            redis_obj = JSON.parse(redis_data);
            if (redis_obj.hasOwnProperty(context_name)) {
                redis_obj.context_name = ""
            }
            if ( redis_obj.hasOwnProperty("company_name") && context_name == "company_name_value") {
                redis_obj.company_name = []
            }
            redisclient.set(sId, JSON.stringify(redis_obj));    
                
        });
    });
    
    socket.on('get_confirm_data', function(data){
        console.log("data: ",data.data);
        
       
        
         redisclient.multi().keys('*').execAsync().then(function(res) {
            console.log(res);
             if (res && res.length) {
                res[0].forEach(function (reply, i) {
                    
                    if (data.data.indexOf(reply) > -1) {
                        uid = reply;
                       redisclient.getAsync(data.data).then(function(res) {
                            if (res && res.length) {
                                res = JSON.parse(res);
                                console.log(res.collected_attributes);
                                socket.emit('return_confirm_data',res.collected_attributes)
                            }
                            
                            
                        });
                    }
             });
             } 
        });
       
        
    });
    
        //response from agent (from ui )
    socket.on('light_message', function(data){
        var jsonContent = data;
        var socket_id = jsonContent.escpSendId;
        var date = new Date();
        var time_stamp = date.getTime();
        redisclient.get(socket_id,function(err,reply){
                redis_data = JSON.parse(reply);
                if(redis_data.chat_history !== undefined) {
                    if (redis_data.chat_history.length > 0){
                        redis_data["chat_history"][redis_data["chat_history"].length-1]["output_timestamp"] = time_stamp;
                        redis_data["chat_history"][redis_data["chat_history"].length-1]["time_taken"] = redis_data["chat_history"][redis_data["chat_history"].length-1]["output_timestamp"] - redis_data["chat_history"][redis_data["chat_history"].length-1]["input_timestamp"];
                        redis_data["chat_history"][redis_data["chat_history"].length - 1]["time_taken"] = redis_data["chat_history"][redis_data["chat_history"].length - 1]["time_taken"]/1000;
                        redis_data["chat_history"][redis_data["chat_history"].length - 1]["source"] = "agent"
                        redisclient.set(socket_id, JSON.stringify(redis_data));
                    }
                }
                console.log("Job completed!!", jsonContent, socket_id);
                // from agent to ui
                
                var light_data = {"result": {"fulfillment": {"speech": data.chat_text}}};
                console.log("agent data: ",data);
    
                io.to(socket_id).emit("agent_reply", {"response_text" : data.chat_text });
    
                var agentData = {"agent_ans" : data.chat_text };
                agentdataToSend = JSON.stringify( agentData);
    
                console.log(agentdataToSend);
                var job = gearman_client.submitJob(agent_reply, agentdataToSend);
    
                job.on("data", function(data){
                    job.on("end", function(){
                        console.log("Job completed!");
                    });
                    job.on("error", function(error){
                       console.log(error.message);
                    });
                 });
    
                //io.to(data.escpSendId).emit('resp_message', light_data);
            });
    });
    

});