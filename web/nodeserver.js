var fs = require("fs");
var config = JSON.parse(fs.readFileSync('./config.json', 'utf8'));
var ui_config = JSON.parse(fs.readFileSync('./ui_config.json', 'utf8'));
var worker_config = JSON.parse(fs.readFileSync('../common/worker_name.config', 'utf8'));
//var redis_config = JSON.parse(fs.readFileSync('../db/redis_config.json', 'utf8'));
var person_linkedin_ip = config.person_linkedin_ip
var serverIp = ui_config.serverip;
var serverPort = ui_config.serverport;
var gearmanip = config.gearmanip;
var gearmanport = config.gearmanport;
var chat_worker = config.chat_worker;
var MongoClient = require('mongodb').MongoClient;
var bot_name = ui_config.bot_name;
var profile_worker = worker_config.person_2;
var send_to_aws = false;
//const path = require('path');
var http = require("http");
//send = require('send');
console.log("Socket server started at: ", serverPort);
url = require('url');
_ = require('underscore');
var Gearman = require("node-gearman");
var gearman_client = new Gearman(gearmanip, gearmanport);
var sfb_socket_id = ""
//stats variable

var stats = {status: false, nlpbot: 0, bot: 0};
var iIds = {allId: [], nlpbotId: [], botId: [] };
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
    } else if(username == "tata_comm") {
        if (connect_count == 1) {
            stats.bot = stats.bot + 1;
            iIds.botId.push(socket_id);
            iIds.allId.push(socket_id);
        } else {
            stats.bot = stats.bot - 1;
            var index_SSFB = iIds.botId.indexOf(socket_id);
            iIds.botId.splice(index_SSFB, 1);
            var index_ASFB = iIds.allId.indexOf(socket_id);
            iIds.allId.splice(index_ASFB, 1);
        }
    }
    if (stats.nlpbot >= 0) {
        stats.status = true;
    } else {
        stats.status = false;
    }

    console.log("===== --- ===== --- UPDATE ===== --- ===== --- =====");
    console.log(bot_name + " : " + stats.nlpbot + " B : " + stats.bot  + " S : " + stats.status + ", U : " + username );
    console.log("===== --- ===== ---        ===== --- ===== --- =====\n");
};

var checkAuthToken = function(token, callback){
    authenticate_this = false;
    if (token == bot_name) {
        authenticate_this = true;
    }
    if (token == "bot" || token == "light" || token == "sfb") {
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
                console.log("data.token", data.token)
                updateStats(data.token, 1, socket.id);
                io.to(socket.id).emit('ur_id', {"connected": data.token, "stats": stats, "conId": socket.id, nlpbotId: iIds.nlpbotId, });
                console.log('connected');
                socket.broadcast.emit('cli_connected', {"connected": data.token, "stats": stats, "conId": socket.id, nlpbotId: iIds.nlpbotId});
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

        if (indSAid != -1) {
            disconnectType = bot_name;
        } else if (indBid != -1) {
            disconnectType = "bot";
        }
        if (disconnectType !== "") {
            console.log("disconnect Type " + disconnectType);
            updateStats(disconnectType, -1, socket.id);
            socket.broadcast.emit('disc_count', {"stats": stats, "disconId": socket.id, "disconnectType": disconnectType});
        }
    });

    socket.on("download_ppt_person", function(data){
        data = JSON.parse(data);
        console.log("got socket call to download person ppt..");
        //MongoClient.connect("mongodb://localhost:27017/tata_company_data", function (err, db) {
        MongoClient.connect("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@localhost:27017/tata_company_data?authSource=users_db", function (err, db) {
                db.collection('person_ppt', function (err, collection) {
                    console.log({name:data.name, company:data.company});
                     collection.find({name:data.name, company:data.company}).toArray(function(err, items) {
                        if(err) throw err;
                        console.log(items);
                        socket.emit("download_link",items.link);
                    });

                });

        });
    });



    //Message Event
    socket.on('message', function(data){
        console.log("data on message = ",data);
        var dataToSend = '';

        var date = new Date();
        var input_timestamp = date.getTime();
        if (data._id === undefined){
            var query_obj = {'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "ui", "remote_ip":data.remote_ip};
        }else{
            var query_obj = {'query':"", 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "ui","_id":data._id, "remote_ip":data.remote_ip};
        }
         dataToSend = JSON.stringify(query_obj);
        //backgrnd_val = false
        //if (!query_obj.query){
        //    console.log("backgrnd_val = true");
        //    backgrnd_val = true
        //}
         var job = gearman_client.submitJob(chat_worker, dataToSend, background = false);
         job.on("data", function(data){
            var jsonContent = JSON.parse(data);
            //console.log("\n data from chat worker = ",jsonContent);
            var socket_id = getSocketID(jsonContent.sessionId);
            if (!jsonContent.select_req) {
                io.to(jsonContent.sessionId).emit('resp_company', jsonContent.returnvalue)
            }

            job.on("end", function(){
                value = JSON.parse(data);
                sId = value["sessionId"];
                console.log("ui entered");

             });

             job.on("error", function(error){
                console.log(error.message);
             });
        });
    });

    //get profile Event
    socket.on('get_profile', function(data){
        console.log("in get profile")
        console.log("data on profile = ",data);
        var dataToSend = '';

        var date = new Date();
        var input_timestamp = date.getTime();

        var query_obj = {'name':data.name, 'linkedIn_handle':"", 'company': data.company, 'timestamp':input_timestamp, "socket_id": socket.id, "channel": "ui_p", "company_id" :  data.company_id};
        var job;
         dataToSend = JSON.stringify(query_obj);
         if (send_to_aws) {
            client = new Gearman(person_linkedin_ip, gearmanport);
            //client = new Gearman("49.248.96.29", gearmanport);
            job = client.submitJob(profile_worker, dataToSend, background = false);
         }else{
            job = gearman_client.submitJob(profile_worker, dataToSend, background = false);
         }


             job.on("error", function(error){
                console.log(error.message);
             });

    });


    //get profile Event
    socket.on('get_company', function(data){
        console.log("data on company = ",data);
        var dataToSend = '';
        var date = new Date();
        var input_timestamp = date.getTime();
        // old var query_obj = {'company':data.company,"socket_id": socket.id, "channel": "ui_p", "remote_ip":data.remote_ip};
        var query_obj = {'company':data.company,"socket_id": socket.id, "channel": "ui", "remote_ip":data.remote_ip, "_id":data._id,"timestamp":input_timestamp,"url_id":data.url_id};
         dataToSend = JSON.stringify(query_obj);

         var job = gearman_client.submitJob('refill_tabs', dataToSend, background = true);
             job.on("error", function(error){
                console.log(error.message);
             });

    });

    //get get_feedback Event
    socket.on('get_feedback', function(data){
        console.log("data on feedback = ",data);
        var dataToSend = '';

        var date = new Date();
        var input_timestamp = date.getTime();

        var query_obj = {'data':data,"socket_id": socket.id, "channel": "ui"};

         dataToSend = JSON.stringify(query_obj);

         var job = gearman_client.submitJob('push_feedback', dataToSend, background = true);
             job.on("error", function(error){
                console.log(error.message);
             });

    });
    //get get_feedback Event new
    socket.on('get_feedback_new', function(data){
        console.log('dattaaaa',data);
        var dataToSend = {};

        var date = new Date();
        var input_timestamp = date.getTime();

        var query_obj = {'data':data["data"],"socket_id": socket.id,"channel": "ui","_id":data["_id"],"remote_ip": data["remote_ip"],"timestamp":data["timestamp"]};

         dataToSend = JSON.stringify(query_obj);

         var job = gearman_client.submitJob('feedback_new', dataToSend, background = true);
             job.on("error", function(error){
                console.log(error.message);
             });

    });

    socket.on('get_tab_feedback', function(data){
        console.log('dattaaaa',data);

         dataToSend = JSON.stringify(data);

         var job = gearman_client.submitJob('feedback_new', dataToSend, background = true);
             job.on("error", function(error){
                console.log(error.message);
             });

    });


    socket.on("sfb_message", function(sfb_data){
        sfb_data = JSON.parse(sfb_data);
        //console.log("data on message = ",sfb_data);
        data_to_send = '{"session_id" : '+ JSON.stringify(sfb_data.session_id) +', "chat_text" : "' + sfb_data.chat_text + ' from node" }';
        //sfb_bot_response
        io.to(socket.id).emit("sfb_bot_response" , data_to_send);
    });

    socket.on('tata_overview', function(overview_data){
        //console.log("\n\noverview_data", overview_data)
        socket_id = overview_data.sId
        delete overview_data.sId
        io.to(socket_id).emit("tata_overview_to_ui", overview_data);

    });

     socket.on('data_not_found', function(data){
        console.log("\n\noverview_data", data)
        socket_id = data.sId
        delete data.sId
        io.to(socket_id).emit("tata_not_found_to_ui", data);

    });
    socket.on('tata_swot', function(swot_data){
        //console.log("\n\t tata_swot", swot_data)
        socket_id = swot_data.sId
        delete swot_data.sId
        io.to(socket_id).emit("tata_swot_to_ui", swot_data);
    });
    socket.on('tata_finance', function(finance_data){
        //console.log("\n\t tata_finance", finance_data);
        socket_id = finance_data.sId
        delete finance_data.sId
        io.to(socket_id).emit("tata_finance_to_ui", finance_data);
    });

    socket.on('tata_ict', function(ict_data){

        socket_id = ict_data.sId;
        delete ict_data.sId;
         console.log("\n\t tata_ict", JSON.stringify(ict_data));
        io.to(socket_id).emit("tata_ict_to_ui", ict_data);
    });

    socket.on('tata_people', function(people_data){
        console.log("\n\t tata_people", people_data);
       if (people_data) {


        people_data = JSON.parse(people_data);
        socket_id = people_data.sId
        delete people_data.sId
        io.to(socket_id).emit("tata_people_to_ui", JSON.stringify(people_data));
       }
    });

    socket.on('tata_strategy', function(strategy_data){
        //console.log("\n\t tata_people", strategy_data);
        socket_id = strategy_data.sId
        delete strategy_data.sId
        io.to(socket_id).emit("tata_strategy_to_ui", strategy_data);
    });

    socket.on('tata_geographic_presence', function(geographic_data){
        console.log("\n\t geographic_data", geographic_data);
        socket_id = geographic_data.sId
        delete geographic_data.sId
        io.to(socket_id).emit("tata_geographic_presence_to_ui", geographic_data);
    });

    socket.on('tata_recent_development', function(recent_development_data){
        //console.log("\n\t tata_recent_development", recent_development_data);
        socket_id = recent_development_data.sId
        delete recent_development_data.sId
        io.to(socket_id).emit("tata_recent_development_data_to_ui", recent_development_data);
    });

    socket.on('tata_client_relation_socket', function(client_relation_data){
        console.log("\n\t client_relation_data", client_relation_data);
        socket_id = client_relation_data.sId
        delete client_relation_data.sId
        io.to(socket_id).emit("tata_client_relation_socket_to_ui", client_relation_data);
    });
    socket.on('tata_ppt', function(data){
        console.log("\n\t path--------------", data.path);
        socket_id = data.sId;
        var send_data = {};
        send_data['link_str'] = data.path;
        io.to(socket_id).emit("tata_download_link_to_ui", send_data);
    });
    socket.on('tata_profile', function(data){
        console.log("\n\t profile", data);
        socket_id = data.sId;
        delete data.sId;
        io.to(socket_id).emit("tata_profile_socket_to_ui", data);
        console.log("got socket call to download person ppt..");
        //if (data && data.profile_data && data.profile_data.name) {
        //    console.log(data.profile_data);
        ////    MongoClient.connect("mongodb://localhost:27017/tata_company_data", function (err, db) {
        //    MongoClient.connect("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@localhost:27017/tata_company_data?authSource=users_db", function (err, db) {
        //        db.collection('person_ppt', function (err, collection) {
        //            var name_value = data.profile_data.name.replace(/[^A-Za-z0-9]/g,"");
        //            var company_value = data.profile_data.company_id;
        //            console.log(name_value, company_value);
        //            collection.find({name:name_value, company_id:company_value}).toArray(function(err, items) {
        //                if(err) throw err;
        //                console.log(items);
        //                if (items[0] !== undefined){
        //                    my_link = items[0].link.replace("web/","");
        //                    io.to(socket_id).emit("tata_download_link_to_ui",items[0].link);
        //                }
        //            });
        //        });
        //    });
        //}
        if (data && data.profile_data && data.profile_data.ppt_link){
            link = data.profile_data.ppt_link;
            io.to(socket_id).emit("tata_download_link_to_ui",link);
        }


    });

    //get company names for autocomplete Event
    socket.on('get_company_names', function(data){
        console.log("data on company = ",data);
        var dataToSend = '';

        var date = new Date();
        var input_timestamp = date.getTime();

        var query_obj = {'data':data,"socket_id": socket.id, "channel": "ui"};

         dataToSend = JSON.stringify(query_obj);

         var job = gearman_client.submitJob('autoCompleteTata', dataToSend, background = false);
         job.on("data", function(data){
            job.on("end", function(){
              data = JSON.parse(data);
                io.to(socket.id).emit("tata_autocomplete",data);
          });
        });
             job.on("error", function(error){
                console.log(error.message);
             });

    });

    //get ppt for selected tabs (sections)
  socket.on('get_selected_ppt_platform', function(data){
      console.log("in get ppt platform")
      // console.log("data on profile = ",data);
      var dataToSend = '';

      var date = new Date();
      var input_timestamp = date.getTime();

      var query_obj = data;
      var job;
       dataToSend = JSON.stringify(query_obj);

      job = gearman_client.submitJob("tata_ppt", dataToSend, background = false);

          job.on("data", function(data){
           job.on("end", function(){
            if (data) {

              data = JSON.parse(data);
              var final_data = {};
              final_data['link_str'] = data.link;
              final_data['flag'] = "selected";

              socket.emit("tata_download_link_to_ui", final_data);
            }

           job.on("error", function(error){
              console.log(error.message);
           });

         });
        });

  });



    // response from chat_worker should come here
        //socket.on('response_to_node', function(data){
        //    console.log("\n data in response_to_node => ",data);
        //    var socket_id = getSocketID(data.sessionId);
        //    var bot_chat_data = {"chat_text": data.response_text , "username": "bot" , "escpSendId": socket_id};
        //
        //    io.to(socket_id).emit('resp_message', jsonContent);
        //    console.log("Job completed!");
        //});
});
