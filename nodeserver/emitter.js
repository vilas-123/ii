var fs = require("fs");
var config_node = require('./config');
var express = require('express');
var app = express();
var mysql = require('mysql');
var redis = require("redis");
var Gearman = require("node-gearman");
var moment = require('moment');
var db_lib = require('./lib/db_lib');
var common = require('./lib/common');
var ui_config = JSON.parse(fs.readFileSync('../web/ui_config.json', 'utf8'));
var config = JSON.parse(fs.readFileSync('../web/config.json', 'utf8'));

var serverIp = ui_config.serverip;
var serverPort = ui_config.serverport;
//bot specific settings
var redis_db_name = config.redis_db;
var bot_chat_worker = config.bot_chat_worker;
var responder = config.bot_responder;
var bot_name = ui_config.bot_name;
var gearmanip = config.gearmanip;
var gearmanport = config.gearmanport;
var fb_socket_id = "";
var initial_msg_worker = config.initial_msg_worker;
var db_obj = {db:redis_db_name};
var redisclient = redis.createClient(db_obj);
var gearman_client = new Gearman(gearmanip, gearmanport);
var io = require('socket.io').listen(9054);
var io_redis = require('socket.io-emitter')({ host: '127.0.0.1', port: 6379 });


var connection = mysql.createPool(config_node.db);
var getStore =  new db_lib(connection);

// socket_client.on("time_test", function(data){
//     // console.log("===================",socket_client);
//     socket_client.emit('test_connected','test');
//
// });


/*
* send msg to all sockets
*/

function emitToAllSockets(sid, id, type, data, event_name){
  //console.log("=========***************",id, type, data, event_name);
  if (type && data && event_name) {
    common.getOnlineSockets(type,redisclient,id,function(err, sdata){
        if (err) {
          console.log("errr",err);
          if (sid) {
                io.to(sid).emit(event_name, data);
          }

        } else {
          if (!common.isEmpty(sdata)) {

              for (var id1 in sdata) {
                if (sdata[id1]) {

                    if (sdata[id1] != sid) {
                      //io.to("user_id"+id).emit(event_name, data);
                    }
                }
              }
              // emit to room
                io_redis.to("user_id"+id).emit(event_name, data);


          } else {
            if (sid) {
              console.log("user_id=====================");
                  io_redis.to(sid).emit(event_name, data);
            }
          }
        }

    });
  }

}




/*
* send msg to all sockets
*/

function emitToDevice(id, data, event_name){

  if (data && event_name) {

    io.to("device"+id).emit(event_name, data);

  }

}




io.sockets.on("connection", function(socket) {
    // socket.on('time', function(data){
    //     io_redis.emit('resp_message_bot', {answer_text: "hi", type: "bot", user_id: 2})
    // });

    socket.on("response_decider", function(data){
        console.log("received response from response_decider1111",data);
        //return;
        sid = data.sessionId;

        common.getOnlineIDs('normal',redisclient, data.user_id,data.response_text, getStore, function(err, sdata){
            if (err) {

            } else{
              //console.log("called here", sdata);
              if (!sdata) { // user is offline so no need to send msgs
                emitToAllSockets(sid, data.user_id, 'normal', data, "resp_message_bot");
                  //io.to(sid).emit('resp_message_bot', data);
              } else {
                  // send notification to bot
                  getStore.userDb.getUserListById([data.user_id],1, function(err, list){
                      if (err) {
                          console.log("error",err);
                          cb(err,null);
                      } else {
                          if (!common.isEmpty(list)) {
                              if (list.fcmId) {
                                  common.sendAndroidNotification(list.fcmId, {"heading":"New message","notificatio":data.response_text })
                              }
                              if (list.deviceId) {
                                  var final_obj = {};
                                  final_obj['nid'] = 0;//not inserted still, saved after database call
                                  final_obj['time'] = "";
                                  final_obj['notification'] = data.response_text;
                                  final_obj['heading'] = "New message";
                                  final_obj['flag'] = 'N';
                                  emitToDevice(id, {"notification_data":[final_obj]}, "device_notifications");
                              }
                          }

                      }
                  });
              }

            }

        });
        if (data.response_text) {
          //send updated answer to admin also
          data['type'] = "bot";
          emitToAllSockets(null, 0, 'admin', data, "resp_message_bot_to_admin");
        }



    });
});
// setInterval(function(){
//   console.log("---------");
//   io_redis.emit('time',  JSON.stringify(new Date));
// }, 5000);

io_redis.redis.on('error', onError);

function onError(err){
  console.log(err);
}
