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

function getQueryIdForPlatform(companyId, companyName, userId, sessionId, channel){
  var id = 0;
  if (companyId && companyName && userId && sessionId) {
    var params = {"companyId":companyId, "company":companyName, "userId":userId,  "sessionId":sessionId, "channel":channel }
    getStore.queryDb.setQuery(params,function(err, data){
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
* Fucntionality for routing
*
*/

app.get('/',function(req,res){
  if (req.session.name) {
      getStore.userDb.getSession(req.session.id,function(err, data){
          if(err){
            console.log("erro occured",err);
          } else {
            console.log("-------",data);
          }
      });
      res.render('test', {message: ''});

  } else {
      res.render('login', {message: ''});
  }

});
/*
* added for redirect to platform page with auth
*/
app.get('/platform',function(req,res){
      // TODO: add auth code here
      if (!req.session.username) {
        req.session.username = "demo_user";
        req.session.type = "analyst";
        req.session.userId = "demo_user";

        getStore.userDb.setSessionLog({user_id:"demo_user", session_id:req.session.id},function(err){});
      }
      res.render('platform', {message: ''});
});
app.post('/login', function(req, res) {
    var user_id = req.body.username;
    var token = req.body.password;

    getStore.userDb.checkAuth(user_id,  token ,function(err, data){
        if (err) {
          console.log("sdsdsdsdsd");
              res.render('login', { message: '#error' });

        } else {
          req.session.admin_name = user_id;
          getStore.userDb.setSessionLog({user_id:user_id, session_id:req.session.id},function(err){});
          res.redirect("/admin");
        }
    });

});
// for admin user login
app.get('/admin', function(req, res) {
    if (req.session.admin_name) {
        res.render('feedback', {username:req.session.admin_name,  host: serverIp, port: serverPort});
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

/*
* End Fucntionality for routing ------------------------------------------------------------
*
*/



io.use(function(socket, next) {
  sessionMiddleware(socket.request, socket.request.res, next);
});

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
      if (!data._id && !data.company){
          var query_obj = {'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "ui", "remote_ip":data.remote_ip};
      }else{
        console.log("innnnn conditions");
          var qid = getQueryIdForPlatform(data._id, data.company, socket.request.session.userId, socket.request.session.id, "platform");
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

      var query_obj = {'data':data["data"],"socket_id": socket.id,"channel": "ui","_id":data["_id"],"remote_ip": data["remote_ip"],"timestamp":data["timestamp"]};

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
          console.log(data.profile_data);
          MongoClient.connect("mongodb://localhost:27017/tata_company_data", function (err, db) {
              db.collection('person_ppt', function (err, collection) {
                  var name_value = data.profile_data.name.replace(/[^A-Za-z0-9]/g,"");
                  var company_value = data.profile_data.company.replace(/[^A-Za-z0-9]/g,"");
                  console.log(name_value, company_value);
                  collection.find({name:name_value, company:company_value}).toArray(function(err, items) {
                      if(err) throw err;
                      console.log(items);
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
  /** paltform events ends here*-------------------------------------------------------------------------------------------*/


  /** dashboard events starts here*-------------------------------------------------------------------------------------------*/
  socket.on('get_feedback_dashboard', function(data){
      console.log("\n\t feedback request", data);

  });

});


app.listen(config.serverport);
