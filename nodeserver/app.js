var config_node = require('./config');
var express = require('express');
var mysql = require('mysql');
var db_lib = require('./lib/db_lib');
var common = require('./lib/common');
var app = module.exports = express();
var server = require('http').Server(app);
var session = require('express-session');
var bodyParser = require('body-parser');
var MySQLStore = require('express-mysql-session')(session);
var cookieParser = require('cookie-parser');
var Gearman = require("node-gearman");
var redis = require("redis");
var fs = require("fs");
var config = JSON.parse(fs.readFileSync('../web/config.json', 'utf8'));
var ui_config = JSON.parse(fs.readFileSync('../web/ui_config.json', 'utf8'));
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

//bot specific settings
var redis_db_name = config.redis_db;
var bot_chat_worker = config.bot_chat_worker;
var responder = config.bot_responder;
var bot_name = ui_config.bot_name;
var fb_socket_id = "";
var initial_msg_worker = config.initial_msg_worker;
var db_obj = {db:redis_db_name};
var redisclient = redis.createClient(db_obj);
var gearman_client = new Gearman(gearmanip, gearmanport);
var io = require('socket.io').listen(ui_config.serverport);





app.use(cookieParser());

/** render html with error msg**/
app.engine('html', require('ejs').renderFile);
app.set('view engine', 'html');
app.set('views', '../web/views')

var connection = mysql.createPool(config_node.db);

var sessionStore = new MySQLStore({},connection);
var getStore =  new db_lib(connection);
var sessionMiddleware = session({

    key: 'tata_login',
    secret: 'tata',
    store: sessionStore,
    resave: false,
    saveUninitialized: false,
    cookie: { secure: false,  }
});
app.use(sessionMiddleware);
app.use(bodyParser.json()); // support json encoded bodies
app.use(bodyParser.urlencoded({ extended: true })); // support encoded bodies
app.use(express.static('../web'));

/***Common functions need to move it in module**/
/*
* function for genrate query id
* params companyId companyName userId sessionId channel
* return id
*/
function getQueryIdForPlatform(companyId, companyName, userId, sessionId, channel){
  var id = 0;
  if (companyId && companyName && userId && sessionId) {
    var params = {"companyId":companyId, "company":companyName, "userId":userId,  "sessionId":sessionId, "channel":channel }
    getStore.queryDb.setQuery(params,"platformInsert",function(err, data){
        if(err){
          console.log("erro occured",err);
        } else {
          id = data;
        }
    });
  }
  return id;

}


/*
* function for genrate query id
* params query userId sessionId channel
* return id
*/
function getQueryIdForBot(query,userId, sessionId, channel){
  var id = 0;
  if (query && userId && sessionId) {
    console.log("innnnnnnnnnn query");
    var params = {"query":query, "userId":userId,  "sessionId":sessionId, "channel":channel }
    getStore.queryDb.setQuery(params,"botInsert",function(err, data){
        if(err){
          console.log("erro occured",err);
        } else {
          id = data;
        }
    });
  }
  return id;

}



/*
* function for genrate query id
* params userType
* return array of ids matched with type
*/
function getUserListBytype(userType, cb){

  if (userType) {
    getStore.userDb.getUserListBytype(userType,function(err, data){
        if(err){
          console.log("erro occured",err);
          return cb(err, null);
        } else {
          console.log("ids list", data);
          if (data) {
              var ids = [];
              for (var i = 0; i < data.length; i++) {
                ids.push(data[i].id);
              }
          }
          return cb(null, ids);
        }
    });
  }

}


/*
* this function checks if object or array is empty
* params object or array
* return boolean false if empty otherwise false
*/
function isEmpty(obj) {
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

/*
* this finds name mapping for id
* params object or array
* return string name
*/
function getName(data, id) {
  var name = '';
    for (var i = 0; i < data.length; i++) {
        if (data[i].id == id) {
            name = data[i].name;
            return name;
        }
    }
  return name;
}



/*
* this function checks if object or array is empty
* params object or array
* return boolean false if empty otherwise false
*/
function processFeedback(data, cb){


  var final_list = [];
  var ids = [];
  var socketId = data.socketId;
  //create list of ids for name mapping
  if (!isEmpty(data.data)) {
    for (var i = 0; i <data.data.length; i++) {
        if (data.data[i].user_id) {
          ids.push(data.data[i].user_id)
        }
    }
  }
  if (!isEmpty(ids)) {
    getStore.userDb.getUserListById(ids, function(err, list){
        if (err) {
            console.log("error",err);
            cb(err,null);
        } else {

              for (var j = 0; j < data.data.length; j++) {
                    var final_data = {};
                    final_data['feedback'] = data.data[j].feedback_text[0];
                    final_data['user'] = getName(list, data.data[j].user_id);
                    final_data['company_name'] = data.data[j].company_name + ', ' +data.data[j].tab_name;
                    final_data['sentiment'] = data.data[j].net_result > 0 ? "1" : "0";
                    final_list.push(final_data);
                }

            console.log("list",final_list);
            cb(null,final_list);
        }
    });
  }
}






/*
* Fucntionality for routing
*
*/

/*
* added for user login
*/
app.post('/userlogin', function(req, res) {
    var user_id = req.body.username;
    var token = req.body.password;

    getStore.userDb.checkAuthUser(user_id,  token ,function(err, data){
        if (err) {
              console.log("error",err);
              res.render('userlogin', { message: '#error' });

        } else {
          req.session.username = user_id;
          req.session.type = data.type;
          req.session.user_id = data.id;
          getStore.userDb.setSessionLog({user_id:data.id, session_id:req.session.id},function(err){});
          if (req.session.type == "analyst") {
              res.redirect("/");
          } else {
            res.redirect("/bot");
          }

        }
      });
    });
/*
* added for redirect to platform page with auth
*/
app.get('/',function(req,res){
      // TODO: add auth code here

      if (req.session.username) {
          getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
          res.render('platform', {message: ''});
      } else {
          res.render('userlogin', {message: ''});
      }

});

/*
* added for bot page
*/
app.get('/bot',function(req,res){
      // TODO: add auth code here

      if (req.session.username) {
          getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
          res.render('bot', {message: ''});
      } else {
          res.render('userlogin', {message: ''});
      }


});


app.post('/login', function(req, res) {
    var user_id = req.body.username;
    var token = req.body.password;

    getStore.userDb.checkAuth(user_id,  token ,function(err, data){
        if (err) {
              res.render('login', { message: '#error' });
        } else {
          if (data) {
            req.session.admin_name = user_id;
            getStore.userDb.setSessionLog({user_id:user_id, session_id:req.session.id},function(err){});
            res.redirect("/admin");
          } else {
              res.render('login', {message: '#error'});
          }

        }
    });

});
// for admin user login
app.get('/admin', function(req, res) {
    if (req.session.admin_name) {
        res.render('admin', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.render('login', {message: ''});
    }
});

// for feedback page
app.get('/feedback', function(req, res) {
    if (req.session.admin_name) {
        res.render('feedback', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.render('login', {message: ''});
    }
});

// for top_account_searches page
app.get('/top_account_searches', function(req, res) {
    if (req.session.admin_name) {
        res.render('top_account_searches', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.render('login', {message: ''});
    }
});

// for failedDownload page
app.get('/failed_Download', function(req, res) {
    if (req.session.admin_name) {
        res.render('failedDownload', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.render('login', {message: ''});
    }
});

// for failedDownload page
app.get('/failed_queries', function(req, res) {
    if (req.session.admin_name) {
        res.render('failedQueries', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.render('login', {message: ''});
    }
});


// for communication(chat) page
app.get('/communication', function(req, res) {
    if (req.session.admin_name) {
        res.render('communication', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.render('login', {message: ''});
    }
});



/*
* End Fucntionality for routing ------------------------------------------------------------
*
*/


// add session middleware to socket io
io.use(function(socket, next) {
  sessionMiddleware(socket.request, socket.request.res, next);
});

// io.set('authorization',function(hdata,accept){
//   console.log("hdata",hdata.session.id);
//   if (hdata.session.user_id) {
//       accept(null,true);
//   } else {
//       accept('session not founnd',false);
//   }
//
// });

io.sockets.on("connection", function(socket) {

  socket.on("disconnect", function() {
    console.log('socket.io disconnect');
    var user_id = socket.request.session.userId;
    var session_id = socket.request.session.id;
    if (socket.request.session.id && socket.request.session.username) {
        getStore.userDb.updateSessionLog({user_id:user_id, session_id:session_id},function(err){});
    }
  });
  // io.to(socket.id).emit('server_connected', {"stats": {status:true}, "conId": socket.id});
  io.to(socket.id).emit('ur_id', { "stats": {status:true}, "conId": socket.id });


  /** paltform events started here* --------------------------------------------------------------*/
  socket.on("download_ppt_person", function(data){
      data = JSON.parse(data);
      console.log("got socket call to download person ppt..");
      MongoClient.connect("mongodb://localhost:27017/tata_company_data", function (err, db) {

              db.collection('person_ppt', function (err, collection) {
                  // console.log({name:data.name, company:data.company});
                   collection.find({name:data.name, company:data.company}).toArray(function(err, items) {
                      if(err) throw err;
                      // console.log(items);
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
      if (!data._id && !data.company){
          var query_obj = {'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "ui", "remote_ip":data.remote_ip};
      }else{
        console.log("innnnn conditions");
          var qid = getQueryIdForPlatform(data._id, data.company, socket.request.session.user_id, socket.request.session.id, "platform");
          var query_obj = {'query':"", 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "ui","_id":data._id, "remote_ip":data.remote_ip, "qid":qid};
      }
       dataToSend = JSON.stringify(query_obj);

       var job = gearman_client.submitJob(chat_worker, dataToSend, background = false);
       job.on("data", function(data){
          var jsonContent = JSON.parse(data);
          //console.log("\n data from chat worker = ",jsonContent);
          var socket_id = jsonContent.sessionId;
          if (!jsonContent.select_req) {
              io.to(jsonContent.sessionId).emit('resp_company', jsonContent.returnvalue)
          }

          job.on("end", function(){
              value = JSON.parse(data);
              sId = value["sessionId"];
              console.log("ui entered");
              console.log("ui entered 2");

           });

           job.on("error", function(error){
              console.log(error.message);
           });
      });
  });

  //get profile Event
  socket.on('get_profile', function(data){
      console.log("in get profile")
      // console.log("data on profile = ",data);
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
      // console.log("data on company = ",data);
      var dataToSend = '';
      var date = new Date();
      var input_timestamp = date.getTime();
      var query_obj = {'company':data.company,"socket_id": socket.id, "channel": "ui", "remote_ip":data.remote_ip, "_id":data._id,"timestamp":input_timestamp,"url_id":data.url_id};
       dataToSend = JSON.stringify(query_obj);

       var job = gearman_client.submitJob('refill_tabs', dataToSend, background = true);
           job.on("error", function(error){
              console.log(error.message);
           });

  });

  //get get_feedback Event
  socket.on('get_feedback', function(data){
      // console.log("data on feedback = ",data);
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
      // console.log('dattaaaa',data);
      var dataToSend = {};

      var date = new Date();
      var input_timestamp = date.getTime();

      var query_obj = {'data':data["data"],"socket_id": socket.id,"channel": "ui","_id":data["_id"],"remote_ip": data["remote_ip"],"timestamp":data["timestamp"], "user_id": socket.request.session.user_id};
      // console.log("after feedback", query_obj);
       dataToSend = JSON.stringify(query_obj);

       var job = gearman_client.submitJob('feedback_new', dataToSend, background = true);
           job.on("error", function(error){
              console.log(error.message);
           });

  });

  socket.on('get_tab_feedback', function(data){
      // console.log('dattaaaa',data);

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
      // console.log("\n\noverview_data", data)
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
      // console.log("\n\t tata_people", people_data);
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
      // console.log("\n\t geographic_data", geographic_data);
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
      // console.log("\n\t client_relation_data", client_relation_data);
      socket_id = client_relation_data.sId
      delete client_relation_data.sId
      io.to(socket_id).emit("tata_client_relation_socket_to_ui", client_relation_data);
  });
  socket.on('tata_ppt', function(data){
      console.log("\n\t path", data.path);
      socket_id = data.sId;
      io.to(socket_id).emit("tata_download_link_to_ui", data.path);
  });
  socket.on('tata_profile', function(data){
      // console.log("\n\t profile", data);
      socket_id = data.sId;
      delete data.sId;
      io.to(socket_id).emit("tata_profile_socket_to_ui", data);
      console.log("got socket call to download person ppt..");
      if (data && data.profile_data && data.profile_data.name) {
          // console.log(data.profile_data);
          MongoClient.connect("mongodb://localhost:27017/tata_company_data", function (err, db) {
              db.collection('person_ppt', function (err, collection) {
                  var name_value = data.profile_data.name.replace(/[^A-Za-z0-9]/g,"");
                  var company_value = data.profile_data.company.replace(/[^A-Za-z0-9]/g,"");
                  // console.log(name_value, company_value);
                  collection.find({name:name_value, company:company_value}).toArray(function(err, items) {
                      if(err) throw err;
                      // console.log(items);
                      if (items[0] !== undefined){
                          my_link = items[0].link.replace("web/","");
                          io.to(socket_id).emit("tata_download_link_to_ui",items[0].link);
                      }
                  });
              });
          });
      }


  });

  //get company names for autocomplete Event
  socket.on('get_company_names', function(data){
      // console.log("data on company = ",data);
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
  /** paltform events ends here*-------------------------------------------------------------------------------------------*/


      // save socket Id
      socket.on("send_socket_id",function(data){
          if(data.channel == "fb"){
              fb_socket_id = socket.id;
          }else if(data.channel == "intercom"){
              intercom_socket_id = socket.id;
          }
      });
      // to send intial msg to client bot
      socket.on("initial_msg_send", function(data){
        if (data) {
            try {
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
            } catch (e) {
              console.log("exception in intial event",e);
            }
        }

      });

      //Message Event
      socket.on('message_bot', function(data){
          // console.log("data on message = ",data);
          var dataToSend = '';
          var cust_chat_data = {"chat_text": data.query , "username": "customer" , "escpSendId": socket.id};
          var date = new Date();
          var input_timestamp = date.getTime();

          var qid = getQueryIdForBot(data.query,socket.request.session.user_id, socket.request.session.id, "bot");

          if(data.channel === "ui"){
              var cust_info = {'firstName':'', 'lastName':''};

              var query_obj = {'customer_info':cust_info, 'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "SFB", "sessionId": socket.id,"remote_ip":data.remote_ip};

          }else{
              var query_obj = JSON.parse(data);
              query_obj.remote_ip = "sfb";
          }

           dataToSend = JSON.stringify(query_obj);
           var job = gearman_client.submitJob(bot_chat_worker, dataToSend);
           job.on("data", function(data){
              var jsonContent = JSON.parse(data);
              // console.log("\n data from chat worker = ",jsonContent);
              var socket_id = getSocketID(jsonContent.sessionId);
              job.on("end", function(){
                  value = JSON.parse(data);
                  sId = value.sessionId;
                  redisclient.get(sId, function(err, reply) {
                      var redis_data = reply;
                      var redis_obj = JSON.parse(redis_data);
                      // console.log("redis_obj ::: ", redis_obj);
                      socket.emit("contexts_name_to_ui", redis_obj, sId);
                  });
                  // console.log("ui entered");

                  // console.log("-----------",jsonContent);

                  if(jsonContent !== undefined && 'response_text' in jsonContent){
                    // console.log(">>>>>!>>>>>>>>>>>>>>>");
                      var br_tag = jsonContent.response_text.indexOf('<br>') !== -1;
                      if(jsonContent.escalated !== 1){
                        // console.log(">>>>>2>>>>>>>>>>>>>>>");
                          if (jsonContent.channel == "Calendar"){
                              io.to(socket.id).emit('resp_message_outlook', jsonContent);
                          }else{
                            // console.log(">>>>>3>>>>>>>>>>>>>>>");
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
                                  // console.log(">>>>>4>>>>>>>>>>>>>>>");
                                  // console.log("Submitting job to response_decider");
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
          // console.log("received ppt link", socket_id);
          io.to(socket_id).emit('resp_message_bot', jsonContent);
          });

      socket.on("send_prsn_ppt_to_ui", function(data){
          // console.log("send_prsn_ppt_to_ui", data);
          sid = data.sId;
          io.to(sid).emit('resp_message_bot', data);
      });

      socket.on("response_decider", function(data){
          // console.log("received response from response_decider" + data);
          sid = data.sessionId;
          io.to(sid).emit('resp_message_bot', data);

      });

      socket.on('remove_context_name', function(sId, context_name){
          // console.log("remove_context_name: ", sId);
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
          // console.log("platform_tab_data_bot",data);
          dataToSend = JSON.stringify(data);
          gearman_client.submitJob(responder, dataToSend, background=true);

      });

      socket.on("responder_data", function(jsonContent){
          // console.log("responder_data",jsonContent);
          dataToSend = JSON.parse(jsonContent);
          sid = dataToSend.socket_id;
          io.to(sid).emit('resp_message_bot', dataToSend);

      });



  /** dashboard events starts here*-------------------------------------------------------------------------------------------*/
  socket.on('get_feedback_dashboard', function(data){
      var user_ids = [];

      getUserListBytype(data['type'], function(err, ids){
          if (err) {

          } else {
              if (!isEmpty(ids)) {
                  data['userIds'] = ids;
                  data['socketId'] = socket.id;
                  dataToSend = JSON.stringify(data);
                  var job = gearman_client.submitJob('feedback_dashboard', dataToSend, background = false);
                  job.on("data", function(data){
                     job.on("end", function(){
                       try {
                          data = JSON.parse(data);
                          if (!isEmpty(data)) {
                              var socketId = data.socketId;
                              if (!isEmpty(data.data)) {
                                processFeedback(data,function(err, final_obj){
                                    if (err) {
                                        console.log("error in feedback", err);
                                    } else{
                                        console.log("final",final_obj);
                                        io.to(socketId).emit("receive_feedback_dashboard",final_obj);
                                    }
                                });
                              } else {
                                io.to(socketId).emit("receive_feedback_dashboard",{});
                              }

                              console.log("data from feedback search",data);

                          } else {
                              io.to(socketId).emit("receive_feedback_dashboard",{});
                          }

                       } catch (e) {
                          console.log("error in parsing", e);
                       }




                   });
                 });
                  job.on("error", function(error){
                     console.log(error.message);
                  });
              } else {
                  io.to(socket.id).emit("receive_feedback_dashboard",{});
              }


          }
      });



  });

});



//tatabot functions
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




app.listen(config.serverport);
