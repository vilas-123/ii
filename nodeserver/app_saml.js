var config_node = require('./config');
var express = require('express');
var mysql = require('mysql');
var moment = require('moment-timezone');
var socket_fileUpload = require("socketio-file-upload");
var db_lib = require('./lib/db_lib');
var common = require('./lib/common');
var sockObj = require('./lib/socket');
var app = express();
var auto_req = require('request');
var auto_re = /[\s]?[^a-zA-Z0-9&]?[^a-zA-Z0-9&]+/g;
var cryo = require('cryo');
var session = require('express-session');
var bodyParser = require('body-parser');
var MySQLStore = require('express-mysql-session')(session);
var cookieParser = require('cookie-parser');
var Gearman = require("node-gearman");
var redis = require("redis");
var methodOverride = require('method-override');
var passport = require('passport');
var cookie_sign = require("cookie-signature");
var cookie = require("cookie");
var fs = require("fs");
var refresh = require('passport-oauth2-refresh');
var saml = require('passport-saml');
var cacheLib = require("./lib/cacheProvider").CacheProvider;
var outlook_config = require("./outlook-config");
var config = JSON.parse(fs.readFileSync('../web/config.json', 'utf8'));
var ui_config = JSON.parse(fs.readFileSync('../web/ui_config.json', 'utf8'));
var worker_config = JSON.parse(fs.readFileSync('../common/worker_name.config', 'utf8'));
var jwt = require('jsonwebtoken');
var allowedUsers = require("./allowedusers.json");
//var redis_config = JSON.parse(fs.readFileSync('../db/redis_config.json', 'utf8'));
var person_linkedin_ip = config.person_linkedin_ip;
var bot_feedback_data = config.bot_feedback_data_gearman;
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
// var socket_client = require('socket.io-client')("http://localhost:8054");
var redis_socket = require('socket.io-redis');
io.adapter(redis_socket({'host': 'localhost', 'port':6379}));

// var OIDCStrategy = require('passport-azure-ad').OIDCStrategy;
var AzureAdOAuth2Strategy = require('passport-azure-ad-oauth2');

var serverflag = false;
if (serverflag){
    var url_path = "https://thelightapp.com/tata_bot";
    var tata_bot_url = "/tata_bot";
}
else{
    var url_path = "";
    var tata_bot_url = "";
}

// add all middlewares


var secret  = "tata";
var default_redirection_path = "/ui/propensity"

/** render html with error msg**/
app.engine('html', require('ejs').renderFile);
app.set('view engine', 'html');
app.set('views', '../web/views');

app.use(methodOverride());
app.use(cookieParser());
app.use(bodyParser.json()); // support json encoded bodies
app.use(bodyParser.urlencoded({ extended: true })); // support encoded bodies

app.use(socket_fileUpload.router)
var connection = mysql.createPool(config_node.db);
var sessionStore = new MySQLStore({},connection);
var getStore =  new db_lib(connection);
var sessionMiddleware = session({


    secret: secret,
    store: sessionStore,
    resave: false,
    saveUninitialized: false,

});

var rf_token = '';


var samlStrategy = new saml.Strategy({
  // URL that goes from the Identity Provider -> Service Provider
  // callbackUrl: process.env.SERVER_URL + "/ui/propensity/assert",
  callbackUrl: "https://asmiuat.com/ui/propensity/assert",
  // URL that goes from the Service Provider -> Identity Provider
  // entryPoint: process.env.ENTRY_POINT,
  entryPoint: "https://nexus.tatacommunications.com/secureauth186",
  // Usually specified as `/shibboleth` from site root
  // issuer: process.env.ISSUER,
  issuer: "https://asmiuat.com",
 // decryptionPvk: fs.readFileSync('./asmiuatnew.pem', 'utf-8'),
  identifierFormat: process.env.IDN_FORMAT,
  // Service Provider private key
  // decryptionPvk: fs.readFileSync(__dirname + '/cert/key.pem', 'utf8'),
  // Service Provider Certificate
  // privateCert: fs.readFileSync(__dirname + '/cert/key.pem', 'utf8'),
  // Identity Provider's public key
  cert: `MIIFZDCCBEygAwIBAgIKfpnuEwAAAAAFPDANBgkqhkiG9w0BAQUFADCBxzELMAkGA1UEBhMCVVMxEzARBgNVBAgTCkNhbGlmb3JuaWExHzAdBgNVBAoTFlNlY3VyZUF1dGggQ29ycG9yYXRpb24xOzA5BgNVBAsTMihjKSAyMDEyIFNlY3VyZUF1dGggQ29ycCAtIEZvciBhdXRob3JpemVkIHVzZSBvbmx5MR0wGwYDVQQLExRDZXJ0aWZpY2F0ZSBTZXJ2aWNlczEmMCQGA1UEAxMdU2VjdXJlQXV0aCBJbnRlcm1lZGlhdGUgQ0EgMUEwHhcNMTMwODI3MTg1MTIxWhcNMjMwODI3MTg1MTIxWjCBnjELMAkGA1UEBhMCVVMxETAPBgNVBAgTCE5ldyBZb3JrMREwDwYDVQQHEwhOZXcgWW9yazEcMBoGA1UEChMTVGF0YSBDb21tdW5pY2F0aW9uczEaMBgGA1UECxMRU2VjdXJpdHkgRW5naW5lZXIxLzAtBgNVBAMTJlNlY3VyZUF1dGgwMWFWTS50YXRhY29tbXVuaWNhdGlvbnMuY29tMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAyk+5SZoaqcXVPw7tm1ZGB856T7zGHCiAwWyr8AK2XzGL6zuAmpfPhXsEH/5VAdh/YXX6bDt/vlpOa6dYXFLSLYrPf0qtGPuT5G0Z2jYIW8WW7dSxF6RQp++jndirW1JEIHBV8r40cMZp6u2mz1D7awn4A54YQziVqqTvpUMRvUekoELs7BNYoRf/bpU7XVqWm9jrAMgzgXM6kkCR6tN8wvSVi6YMIFaGXUIU5pbmoZCu+8XFjKh8+v3ieWuBdXOt/TOY0z8ynGt7pQWRyVNa+mpy3aCwV1uNrZo8gX0KnyNNTpWCiszuovWV4AzycEoTP+QI7pS9HV9LeBslzSHpNwIDAQABo4IBdzCCAXMwDgYDVR0PAQH/BAQDAgTwMCAGA1UdJQEB/wQWMBQGCCsGAQUFBwMBBggrBgEFBQcDAjAdBgNVHQ4EFgQUN92kQgCVSWyAe+rS7V5tKxqBDXowHwYDVR0jBBgwFoAUxgSdmPDKdjfM0WXV/LP7dSy5Fg0wYwYDVR0fBFwwWjBYoFagVIZSaHR0cDovL3g1MDkubXVsdGlmYWN0b3J0cnVzdDMuY29tL0NlcnRJbmZvL1NlY3VyZUF1dGglMjBJbnRlcm1lZGlhdGUlMjBDQSUyMDFBLmNybDCBmQYIKwYBBQUHAQEEgYwwgYkwgYYGCCsGAQUFBzAChnpodHRwOi8veDUwOS5tdWx0aWZhY3RvcnRydXN0My5jb20vQ2VydEluZm8vU0FJbnRDQS0xQS5iYW5uZXIubXVsdGlmYWN0b3J0cnVzdDMuY29tX1NlY3VyZUF1dGglMjBJbnRlcm1lZGlhdGUlMjBDQSUyMDFBLmNydDANBgkqhkiG9w0BAQUFAAOCAQEAbvS2qARLvLSatUQcBUzwkoT/52ELaf6KcGqPi7m+pvWJQihA8TeIWRNUbp/HCHu/Cp1R0cbDrCPWQxmf30sg3nIXDb9AbX4CwH/mCzUKgV0X4jSeB72KvZUD3zue9TRFvnSEEOfo2XY62Dz8Jue+fCK0vKg8RFYl4NGYEZ0ktNwddI2B+t/FYtWlhxdpB7O7PnCDlBQq47M2cTJ7uN/53WGHnHnbCK5OrX2Tntd5gGDualOS/ylzFThdenwpa+rO2FF3z9zvySqsUvq6tuH57Q/4TW5sktU464kFvFPqvdOp1LiwL1dCPv3v/+iX9nZ9m/AdKG75f+houciciRO/6g==`,
  validateInResponseTo: false,
  disableRequestedAuthnContext: true,
 signatureAlgorithm: 'sha256',
 cacheProvider: new cacheLib()
},
function(profile, done) {

  findByOid(profile.nameID, function(err, user) {
	if (err) {
	                 console.log("error in profile",err);
		            return done(err);
		            }
         if (!user) {

	           users.push(profile);
	             setUser(profile);

	         }

  });
  return done(null, profile);
});
function getUser(upn,cb){
	    redisclient.get(upn, function(err, reply) {
		            if (err) {
				                console.log("error in get profile");
						            cb(err,null);
							            } else {

									              if (reply && reply != "undefined") {

											                    reply = cryo.parse(reply)
														                  return cb(null, reply)
																            }
										                cb(null,null);
												        }
			        });
}
 var users =[];
function setUser(user){
	  var upn = user.nameID;

	    getUser(user.nameID,function(err, users){
		        if (err) {
				      console.log("error in save passport profile");
				          }
			    if (users && users != "undefined") {

				        } else {
						      users = [];
						          }

			        user = cryo.stringify(user);
				    redisclient.set(upn, user,function() {});
				      });

}


// function ensureAuthenticatedSaml(req, res, next) {
//   if (req.isAuthenticated())
//     return next();
//   else
//     return res.redirect('/ui/propensity');
// }


passport.use(samlStrategy);
//refresh.use(strategy);


// AzureAD: OIDC Passport Strategy
passport.serializeUser(function(user, done) {
  done(null, user);
});

passport.deserializeUser(function(user, done) {
  //findByOid(oid, function (err, user) {
  //done(err, user);
  //});
 done(null, user);
});

app.use(function(req, res, next) {
  res.header("Access-Control-Allow-Origin", "*");
  res.header("Access-Control-Allow-Headers", "Origin, X-Requested-With, Content-Type, Accept");
  next();
});

// array to hold logged in users
var users = [];

var findByOid = function(oid, fn) {
  // console.log(" innnnn find", oid);
  getUser(oid,function(err, users){
    if (err) {
        return fn(err, null);
    } else {
      // console.log(users);
      if (!common.isEmpty(users)) {
        // for (var i = 0, len = users.length; i < len; i++) {
        //   var user = users[i];
        // //  console.log('we are using user: ', user);
        //   if (user.upn === oid) {
        //     return fn(null, user);
        //   }
        // }
        return fn(null, users);

      }

    }
    return fn(null, null);
  });



};

// add session middleware to socket io
// io.use(function(socket, next) {
//   // console.log("-----------", socket.request.headers);
//   socket.request.originalUrl = socket.request.url;
//   sessionMiddleware(socket.request, socket.request.res, next);
// });
// var cookieParse = cookieParser();
//   io.use(function(socket, next){
//   cookieParse(socket.request, socket.request.res, next);
// });

app.use(sessionMiddleware);
app.use(passport.initialize());
app.use(passport.session());



app.use(express.static('../web'));
app.use('/css',express.static('../web/css'));
app.use('/js',express.static('../web/js'));


function ensureAuthenticated(req, res, next) {
    if (req.path.indexOf('/bot') !== -1 || req.path.indexOf('/platform') !== -1  || req.path.indexOf('/ui/v2') !== -1 || req.path.indexOf('/ui/propensity') !== -1){
      req.session.prev_path = req.originalUrl;
      if(req.query.tUrl) {
        req.session.prev_path = req.query.tUrl.replace('%23', '#');
      }
        console.log("Originated from:", req.session.prev_path);
    }
  if (req.query.companyId && req.query.tabName) {
      req.session.companyId = req.query.companyId;
      req.session.tabName = req.query.tabName;
  } else {
    req.session.companyId  = '';
    req.session.tabName = '';
  }
  // console.log("login flag ==>", config.production_server);
   if (config.production_server){                //explicity for server
      if (req.isAuthenticated()) {

        var invalid_user = checkUserValidation(req.session.passport.user);
        if (!invalid_user) {
            return res.redirect('/notaccess');
        } else {
            console.log("innnn next");
            return next();
        }

       }
      res.redirect('/');
   } else {
    return next();
   }
}

//used for send call to platform worker
function sendCallToPlatform(query_obj){
  var dataToSend = JSON.stringify(query_obj);

  var job = gearman_client.submitJob(chat_worker, dataToSend, background = true);
 job.on("error", function(error){
         console.log(error.message);
      });

}

//used for send call to platform worker
function sendCallToEmailer(query_obj){
  var dataToSend = JSON.stringify(query_obj);

  var job = gearman_client.submitJob("emailer_worker", dataToSend, background = true);
 job.on("error", function(error){
         console.log(error.message);
      });

}


//used for send call to heatmap worker
function sendCallToHeatmap(query_obj){
  var dataToSend = JSON.stringify(query_obj);

  var job = gearman_client.submitJob('heatmap_sfdc', dataToSend, background = true);
  console.log("gearman job submitted");

 job.on("error", function(error){
         console.log(error.message);
      });

}

//used for send call to heatmap worker
function sendCallToUserProfile(query_obj){
  var dataToSend = JSON.stringify(query_obj);

  var job = gearman_client.submitJob('update_user_profile', dataToSend, background = true);
  job.on("data", function(data){
          data = JSON.parse(data);
          console.log("call from update profile", data);
          if (data && data.user_id) {
            emitToAllSockets(null, data.user_id, 'normal', data, "profile_status");
          }
       });
 job.on("error", function(error){
         console.log(error.message);
         emitToAllSockets(null, query_obj.user_id, 'normal', {"status": false}, "profile_status");

      });

}


//used for send call to sync access token
function sendCallSyncAccessToken(accessToken, refreshToken, email, err){

  var query_obj = {"access_token":accessToken,"refresh_token":refreshToken, "email":email};
  if (err) {
      query_obj["error"] = "accessToken Not Found.";
  }
  var dataToSend = JSON.stringify(query_obj);

  var job = gearman_client.submitJob('tcs_calendar', dataToSend, background = true);

      job.on("error", function(error){
         console.log(error.message);
      });
}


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
                io.to("user_id"+id).emit(event_name, data);


          } else {
            if (sid) {
              console.log("user_id=====================");
                  io.to(sid).emit(event_name, data);
            }
          }
        }

    });
  }

}


function sendCallToPptMerger(data){
  // console.log("data--------------",data);
  data = JSON.stringify(data);
  var job = gearman_client.submitJob("ppt_merger", data, background = true);
      job.on("error", function(error){
         console.log(error.message);
      });
}


/*
* send msg to all sockets
*/

function emitToDevice(id, data, event_name){

  if (data && event_name) {
    // common.getOnlineDevice(id,redisclient,function(err, sdata){
    //     if (err) {
    //       console.log("errr in device sockets",err);
    //
    //     } else {
    //       if (!common.isEmpty(sdata)) {
    //           for (var id in sdata) {
    //             if (sdata[id]) {
    //                 io.to(sdata[id]).emit(event_name, data);
    //             }
    //           }
    //       }
    //     }
    //
    // });

    io.to("device"+id).emit(event_name, data);

  }

}

/*
* check allow users
 return boolean
*/
function checkUserValidation(oid){
    // if (allowedUsers.email.indexOf(oid)!== -1) {
    //     return true;
    // }
    return true;
}




// /*
// * Functionality for routing
// *
// */
//
// /*
// * added for user login
// */
//
//
app.get('/', function(req, res){
   if (config.production_server){                       //explicity for server
     req.session.did = req.params.id;
     passport.authenticate('azure_ad_oauth2',{
     })(req,res);
   }else {
    res.redirect(default_redirection_path);
   }
});

app.get('/test', function(req, res){

    console.log("data============", req.params);
    // res.send("got an request");
    // var param = {name:"t", description:"test descriptions", id:1,limit:10,offset:0, link:"test link", status:"status",user_list:[4,5,3],comp_list:[1,2,"ff"] }
    // getStore.newsletterDb.getNewsletterCount(param,function(err, data){ console.log("herehre", data);});
    // res.send("got an request");

});


app.get(
    '/metadata',
    function(req, res) {
	var decryptionCert =  fs.readFileSync('new-cert.crt', 'utf-8');
	console.log("hhhhh", decryptionCert) 
        res.type('application/xml');
        res.send((samlStrategy.generateServiceProviderMetadata(decryptionCert)))
    }
);


app.get('/device',function(req, res){

  var status_value = '';
  var url_param = '';
  console.log("==========",req.query);
  // req.session.did = req.params.id;
  if (req.query.companyId && req.query.tabName) {
      req.session.companyId = req.query.companyId;
      req.session.tabName = req.query.tabName;
  }

  if(req.session.companyId && req.session.tabName){
     url_param = "?companyId="+encodeURIComponent(req.session.companyId)+"&tabName="+encodeURIComponent(req.session.tabName);
  }

  if (req.query.mappingId && !req.query.fcmId && !req.query.iOSFcmId) {
      // redisclient.set(req.query.mappingId, function(err, reply) {});
      status_value = "mapping@#@"+req.query.mappingId;
      req.session.deviceType = "mobile";
      req.session.status_value = status_value;
      res.redirect("/mobile"+url_param);

  } else if (req.query.iOSFcmId) {
      status_value = "mobileios@#@"+req.query.iOSFcmId;
      req.session.deviceType = "mobile";
      req.session.status_value = status_value;
      res.redirect("/mobile"+url_param);
  } else if (req.query.fcmId) {
      status_value = "mobile@#@"+req.query.fcmId;
      req.session.deviceType = "mobile";
      req.session.status_value = status_value;
      res.redirect("/mobile"+url_param);
  }

  else if (req.query.guid) {
      req.session.deviceType = "web";
      status_value = "web@#@"+req.query.guid;
      req.session.status_value = status_value;
      res.redirect("/bot"+url_param);
  }
  //req.session.status_value = status_value;

  // console.log("device id in request",status_value);
  /*passport.authenticate('azure_ad_oauth2',{
    state: status_value
  })(req,res)*/
});
// 'GET returnURL'
// `passport.authenticate` will try to authenticate the content returned in
// query (such as authorization code). If authentication fails, user will be
// redirected to '/' (home page); otherwise, it passes to the next middleware.
app.get('/auth/openid/return',
  passport.authenticate('azure_ad_oauth2', { failureRedirect: url_path + '/userlogin' }),
  function (req, res) {
      console.log("return form login and called ");
    // Successful authentication, redirect home.
    res.redirect(url_path + '/userlogin');
  }
);


// 'POST returnURL'
// `passport.authenticate` will try to authenticate the content returned in
// body (such as authorization code). If authentication fails, user will be
// redirected to '/' (home page); otherwise, it passes to the next middleware.
app.post('/auth/openid/return',

  passport.authenticate('azure_ad_oauth2', { failureRedirect: url_path + '/userlogin' }),
  function (req, res) {

    // Successful authentication, redirect home.
    res.redirect(url_path + '/userlogin');
  }
);

    app.get('/userlogin',ensureAuthenticated, function(req, res) {
        // console.log("user get",req.session.deviceType);

        if (req.session.passport && req.session.passport.user) {
          var oid = req.session.passport.user;
          if (oid) {
                var invalid_user = checkUserValidation(oid);
                if (!invalid_user) {
                    res.redirect("/notaccess");
                }
          }
          var urlParms = '';
          if (req.session.companyId && req.session.tabName) {
              urlParms = '?companyId='+encodeURIComponent(req.session.companyId)+'&tabName='+encodeURIComponent(req.session.tabName);
          }
          // console.log("session", req.session);
          findByOid(oid,function(err, data){
            //console.log("09999999999999999",data);
            if (err) {
                console.log("err in oid",err);
            } else if(data){

            if ((!req.session.user_id && !common.isEmpty(data)) || (!common.isEmpty(data) && !req.session.uid)) {
              var u_data = {"user":data.oid,"email":data.upn};
        	      if(data.displayName){
        		          u_data["displayName"] = data.displayName;
                }
        		    if(data.name){
        		          u_data["displayName"] = data.name;
                }
	      if (req.session.status_value) {
                  data.uid = req.session.status_value;
              }
              if (data.uid) {
                  console.log("uiiiid",data.uid);
                  u_data["uid"] = data.uid;
              }

                common.setOutlookUsers(u_data, getStore, function(err, sdata){
                    if (err) {
                      console.log("error in auth",err);
                    } else {
                      // console.log("sdata",sdata);
                        req.session.type = sdata.type;
                        req.session.username = sdata.name;
                        req.session.user_id = sdata.user_id;
						if(data.upn) {
							req.session.email = data.upn;
						}

                        req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);

                        // console.log("uid",uid);
                        if (data.uid) {
                            var uid = data.uid.split("@#@");
                            req.session.uid = uid[1];
                        }
                        if (data.uid && uid[0] == "mobile") {
                            req.session.fcmId = uid[1];
                        } else if(data.uid && uid[0] == "web"){
                            req.session.deviceId = uid[1];
                        } else if(data.uid && uid[0] == "mobileios"){
                            req.session.iosfcmId = uid[1];
                        }


                        // getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
                        if (req.session.type && req.session.type == "normal") {
                            if(req.session.deviceType && req.session.deviceType == "mobile"){
                                res.redirect(tata_bot_url + "/mobile"+ urlParms);
                            } else {


                                if (req.session.prev_path){
                                    res.redirect(tata_bot_url + req.session.prev_path + urlParms);
                                }
                                else {
                                    // res.redirect(tata_bot_url + "/bot" + urlParms);
                                    res.redirect(tata_bot_url + default_redirection_path + urlParms);
                                }
                            }

                        } else if (req.session.type && req.session.type == "analyst") {

                            if (req.session.prev_path){
                                res.redirect(tata_bot_url + req.session.prev_path + urlParms);
                            }
                            else {
                                res.redirect(tata_bot_url + default_redirection_path);
                            }
                        }
                    }

                });
              } else {
                if (!req.session.deviceType) {

                }
                if (req.session.type && req.session.type == "normal") {
                    if(req.session.deviceType && req.session.deviceType == "mobile"){
                        //var redirectUrl = "http://52.163.227.28:7054/device?fcmId=test&companyId=test&tabName=test"
                        //setTimeout(function(){common.sendAndroidNotification(req.session.fcmId, {"heading":"test","notification": "sample text" ,"redirectUrl": redirectUrl})}, 500);
                        res.redirect(tata_bot_url + "/mobile" + urlParms);
                    } else {

                        if (req.session.prev_path){
                            res.redirect(tata_bot_url + req.session.prev_path + urlParms);
                        }
                        else {
                            res.redirect(tata_bot_url + "/bot" + urlParms);
                        }
                    }

                } else if (req.session.type && req.session.type == "analyst") {

                    if (req.session.prev_path){
                        res.redirect(tata_bot_url + req.session.prev_path + urlParms);
                    }
                    else {
                        res.redirect(tata_bot_url + default_redirection_path);
                    }
                } else if(req.session.type && req.session.type == "normal" && (req.session.fcmId || data.mappingId)){
                    //setTimeout(function(){common.sendAndroidNotification(req.session.fcmId, {"heading":"test","notification": "sample text"})}, 500);
                    res.redirect(tata_bot_url + "/mobile" + urlParms);

                }
              }

            }
          });

        }

        });

        app.post('/userlogin',ensureAuthenticated, function(req, res) {
            // console.log("user",req.session.deviceType);
            if (req.session.passport && req.session.passport.user) {
              var oid = req.session.passport.user;
              if (oid) {
                    var invalid_user = checkUserValidation(oid);
                    if (!invalid_user) {
                        res.redirect("/notaccess");
                    }
              }
	        var urlParms = '';
          if (req.session.companyId && req.session.tabName) {
              urlParms = '?companyId='+encodeURIComponent(req.session.companyId)+'&tabName='+encodeURIComponent(req.session.tabName);
          }
              // console.log("session", req.session);
              findByOid(oid,function(err, data){


            if (err) {
                console.log("err in oid",err);
            } else if(data){

            if ((!req.session.user_id && !common.isEmpty(data)) || (!common.isEmpty(data) && !req.session.uid)) {
              var u_data = {"user":data.oid,"email":data.upn};
	              if(data.displayName){
		                 u_data["displayName"] = data.displayName;
               }
		           if(data.name){
		               u_data["displayName"] = data.name;
               }

               if (req.session.status_value) {
                  data.uid = req.session.status_value;
              }
              if (data.uid) {
                // console.log("uiiiid",data.uid);
                  u_data["uid"] = data.uid;
              }
                common.setOutlookUsers(u_data, getStore, function(err, sdata){
                    if (err) {
                      console.log("error in auth",err);
                    } else {
                    //   console.log("sdata",sdata);
                        req.session.type = sdata.type;
                        req.session.username = sdata.name;
                        req.session.user_id = sdata.user_id;
						if(data.upn) {
							req.session.email = data.upn;
						}
                        req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);

                        console.log("uid",uid);
                        if (data.uid) {
                            var uid = data.uid.split("@#@");
                            req.session.uid = uid[1];
                        }
                        if (data.uid && uid[0] == "mobile") {
                            req.session.fcmId = uid[1];
                        } else if(data.uid && uid[0] == "web"){
                            req.session.deviceId = uid[1];
                        } else if(data.uid && uid[0] == "mobileios"){
                            req.session.iosfcmId = uid[1];
                        }


                        // getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});

                         if (req.session.type && req.session.type == "normal") {
                            if(req.session.deviceType && req.session.deviceType == "mobile"){
                                // setTimeout(function(){common.sendAndroidNotification(req.session.fcmId, {"heading":"test","notification": "sample text"})}, 500);
                                res.redirect(tata_bot_url + "/mobile" + urlParms);
                            } else {
                                if (req.session.prev_path){
                                    res.redirect(tata_bot_url + req.session.prev_path + urlParms);
                                }
                                else {
                                    // res.redirect(tata_bot_url + "/bot" + urlParms);
                                    res.redirect(tata_bot_url + default_redirection_path + urlParms);
                                }
                            }

                        } else if (req.session.type && req.session.type == "analyst") {
                            if (req.session.prev_path){
                                res.redirect(tata_bot_url + req.session.prev_path + urlParms);
                            }
                            else {
                                res.redirect(tata_bot_url + default_redirection_path);
                            }
                        }
                    }

                });
              } else {
                 if (req.session.type && req.session.type == "normal") {
                    if(req.session.deviceType && req.session.deviceType == "mobile"){
                        // setTimeout(function(){common.sendAndroidNotification(req.session.fcmId, {"heading":"test","notification": "sample text"})}, 500);
                        res.redirect(tata_bot_url + "/mobile" + urlParms);
                    } else {
                        if (req.session.prev_path){
                            res.redirect(tata_bot_url + req.session.prev_path + urlParms);
                        }
                        else {

                            res.redirect(tata_bot_url + "/bot" + urlParms);
                        }
                    }

                } else if (req.session.type && req.session.type == "analyst") {
                    if (req.session.prev_path){
                        res.redirect(tata_bot_url + req.session.prev_path + urlParms);
                    }
                    else {
                        res.redirect(tata_bot_url + default_redirection_path);
                    }
                }

              }

            }
          });

        }

        });

        /*
        * redirect user to error page
        */
        app.get('/notaccess',  function(req,res){

            res.render('dontAccess', {message: ''});


        });


/*
* added for redirect to platform page with auth
*/
app.get('/loadhtml',  function(req,res){

     var filehtml = req.query.filehtml;
	 if(filehtml){
		res.render("tmp/"+filehtml, {});
	 }

});


/*
* added for redirect to platform page with auth
*/
app.get('/ui/v2', function(req,res){
      // TODO: add auth code here
          req.session.prev_path = "";
          req.session.prev_path = req.originalUrl;

          if(req.query.tUrl) {
            req.session.prev_path = req.query.tUrl.replace('%23', '#');
          }

       if (config.production_server){                //explicity for server
          if (req.isAuthenticated()) {

            var invalid_user = checkUserValidation(req.session.passport.user);
            if (!invalid_user) {
                return res.redirect('/notaccess');
            } else {
                    // redirect if only if tUrl is present, to preserve # values
                    if (req.query.tUrl) {
                        return  res.redirect(req.query.tUrl);
                    }
                    if (req.session.username && req.session.type ) {
                        getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
                        res.render('asmiv2', {message: ''});
                        return;
                     }
                }
         } else {
           res.redirect('/');
         }
        } else  {
            req.session.email = "sanjeev.nair2@tatacommunications.com"
            req.session.username = 'sanjeev';
            req.session.type = "analyst"
            req.session.user_id = 4;
            req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
            // if (req.session.email.toLowerCase() == "sanjeev.nair2@tatacommunications.com"){
            //    req.session.email = "vineet.anshuman@tatacommunications.com"
            // }
            // redirect if only if tUrl is present, to preserve # values
            if (req.query.tUrl) {
                return res.redirect(req.query.tUrl);
            }
            if (req.session.username && req.session.type ) {
                getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
                res.render('asmiv2', {message: ''});
                return;
             }
        }
});


/*
* added for redirect to platform page with auth
*/
app.get('/ui/propensity', function(req,res){
      // TODO: add auth code here
      req.session.prev_path = "";
      req.session.prev_path = req.originalUrl;
      if(req.query.tUrl) {
        req.session.prev_path = req.query.tUrl.replace('%23', '#');
      }

      if (req.isAuthenticated()) {
        var invalid_user = checkUserValidation(req.session.passport.user.Email);
        console.log("SAML ::", req.session.passport.user.Email, invalid_user, req.session.user_id, req.session.id, req.session.username, req.session.type);
        if (!invalid_user) {
            return res.redirect('/notaccess');
        } else {
          if (req.session.username && req.session.type) {
              getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
              res.render('asmiv2-propensity', {message: ''});
              return;
          }
        }
      } else {
          res.redirect('/saml_login');
      }
      //     req.session.prev_path = "";
      //     req.session.prev_path = req.originalUrl;
      //
      //     if(req.query.tUrl) {
      //       req.session.prev_path = req.query.tUrl.replace('%23', '#');
      //     }
      //
      //
      // // console.log("login flag ==>", config.production_server);
      //  if (config.production_server){                //explicity for server
      //     if (req.isAuthenticated()) {
      //
      //       var invalid_user = checkUserValidation(req.session.passport.user);
      //       if (!invalid_user) {
      //           return res.redirect('/notaccess');
      //       } else {
      //         if (req.session.username && req.session.type ) {
      //             //if (req.session.email.toLowerCase() == "sanjeev.nair2@tatacommunications.com"){
      //             //    req.session.email = "vineet.anshuman@tatacommunications.com"
      //             //}
      //             getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
      //             res.render('asmiv2-propensity', {message: ''});
      //             return;
      //         }
      //       }
      //    } else {
      //      res.redirect('/');
      //    }
      //   } else  {
      //       req.session.email = "sanjeev.nair2@tatacommunications.com"
      //       req.session.username = 'sanjeev';
      //       req.session.type = "analyst"
      //       req.session.user_id = 4;
      //       req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
      //   }
      //
      //   if (req.session.username && req.session.type ) {
      //   //   if (req.session.email.toLowerCase() == "sanjeev.nair2@tatacommunications.com"){
      //   //      req.session.email = "hemanathan.mani@tatacommunications.com"
      //   //   }
      //       getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
      //       res.render('asmiv2-propensity', {message: ''});
      //   }

});

app.get('/saml_login', function(req, res){
	var param = req.query.test;
	if(param) {
		req.session.param = param;
	     }
  passport.authenticate('saml', { failureRedirect: '/ui/propensity', failureFlash: true,successRedirect: "/ui/propensity", additionalParams: {"test":param} })
  (req, res);
  }
);

app.post('/ui/propensity/assert',
 bodyParser.urlencoded({ extended: false }),
 passport.authenticate('saml', { failureRedirect: '/ui/propensity', failureFlash: true }),
 function(req, res) {
   var param = "";
   if(req.session.param) {
       var param = '?test='+encodeURIComponent(req.session.param);
   }
   res.redirect('/userlogin_saml'+ param);
 }
);

app.get('/userlogin_saml', function(req, res) {
    if (req.session.passport && req.session.passport.user && req.session.passport.user.Email) {
      var oid = req.session.passport.user.Email;
      if (oid) {
            var invalid_user = checkUserValidation(oid);
            if (!invalid_user) {
                res.redirect("/notaccess");
            }
      }
      var urlParms = '';
      if (req.session.companyId && req.session.tabName) {
          urlParms = '?companyId='+encodeURIComponent(req.session.companyId)+'&tabName='+encodeURIComponent(req.session.tabName);
      }
      findByOid(oid,function(err, data){
        console.log("09999999999999999",data);
        if (err) {
            console.log("err in oid",err);
        } else if(data){

        if ((!req.session.user_id && !common.isEmpty(data)) || (!common.isEmpty(data) && !req.session.uid)) {
          var u_data = {"user":data.nameID,"email":data.Email, "displayName": ""};
            if(data.FirstName){
                u_data["displayName"] = data.FirstName;
            }
            if(data.LastName){
                u_data["displayName"] = u_data["displayName"] + " " +  data.LastName;
            }
          if (req.session.status_value) {
              data.uid = req.session.status_value;
          }
          if (data.uid) {
              console.log("uiiiid",data.uid);
              u_data["uid"] = data.uid;
          }
           console.log("====UDATA===>", u_data);
            common.setOutlookUsers(u_data, getStore, function(err, sdata){
                if (err) {
                  console.log("error in auth",err);
                } else {
                    req.session.type = sdata.type;
                    req.session.username = sdata.name;
                    req.session.user_id = sdata.user_id;
                    if(data.Email) {
                        req.session.email = data.Email;
                    }

                    req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);

                    // console.log("uid",uid);
                    if (data.uid) {
                        var uid = data.uid.split("@#@");
                        req.session.uid = uid[1];
                    }
                    if (data.uid && uid[0] == "mobile") {
                        req.session.fcmId = uid[1];
                    } else if(data.uid && uid[0] == "web"){
                        req.session.deviceId = uid[1];
                    } else if(data.uid && uid[0] == "mobileios"){
                        req.session.iosfcmId = uid[1];
                    }
                    // getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
                    res.redirect("/ui/propensity" + urlParms)
                }

            });
          } else {
            res.redirect("/ui/propensity" + urlParms)
          }

        }
      });

    }

    });

/*
* added for redirect to salesforce app page with auth
*/
app.get('/ui/salesforce', function(req,res){
    // TODO: add auth code here
        req.session.prev_path = "";
        req.session.prev_path = req.originalUrl;

        if(req.query.tUrl) {
          req.session.prev_path = req.query.tUrl.replace('%23', '#');
        }


    // console.log("login flag ==>", config.production_server);
    //  if (config.production_server){                //explicity for server
    if (false){
        if (req.isAuthenticated()) {

          var invalid_user = checkUserValidation(req.session.passport.user);
          if (!invalid_user) {
              return res.redirect('/notaccess');
          } else {
            if (req.session.username && req.session.type ) {
                //if (req.session.email.toLowerCase() == "sanjeev.nair2@tatacommunications.com"){
                //    req.session.email = "vineet.anshuman@tatacommunications.com"
                //}
                getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
                res.render('asmiv2-salesforce', {message: ''});
                return;
            }
          }
       } else {
         res.redirect('/');
       }
      } else  {
          req.session.email = "sanjeev.nair2@tatacommunications.com"
          req.session.username = 'sanjeev';
          req.session.type = "normal"
          req.session.user_id = 4;
          req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
      }
      if (req.session.username && req.session.type ) {
          getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
          res.render('asmiv2-salesforce', {message: ''});
      }

});

// app.get('/platform',ensureAuthenticated, function(req,res){
//
//       // TODO: add auth code here
//       req.session.prev_path = ""
//       if(!config.production_server) {
//         req.session.username = 'demouser';
//         req.session.type = "analyst"
//         req.session.user_id = 1;
//         req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
//     }
//       if (req.session.username && req.session.type ) {
//         //if (req.session.type == "analyst") {
//           getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
//           res.render('platform', {message: ''});
//         //} else if (req.session.type == "normal"){
//          // res.redirect("/bot");
//         //}
//
//       }
//
// });

/*
* added for bot page
*/
// app.get('/bot', ensureAuthenticated, function(req,res){
//       // TODO: add auth code here
//       req.session.prev_path = ""
//       if(!config.production_server) {
//
//         var min = Math.ceil(1);
//         var max = Math.floor(9999999);
//           req.session.username = 'normaluser';
//         req.session.type = "normal"
//         req.session.user_id = 2;
//           req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
//       }
//
//       if (req.session.username && req.session.type) {
//        // if (req.session.type == "normal") {
//           getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
//           res.render('bot', {message: ''});
//         //} else if(req.session.type == "analyst"){
//          //   res.redirect("/platform");
//         //}
//
//       }
//
//
// });


/*
* added for bot page
*/

app.get('/mobile',ensureAuthenticated,  function(req,res){

      // TODO: add auth code here
      if(!config.production_server) {


        var min = Math.ceil(1);
        var max = Math.floor(9999999);
          req.session.username = 'normaluser';
        req.session.type = "normal"
        req.session.user_id = 2;
          req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
      }


      if (req.session.username  && req.session.type) {
          // console.log(ureAuthenticatedsession",req.session);
          getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
          res.render('mobile', {message: ''});
      }


});


app.post('/login', function(req, res) {
    var user_id = req.body.username;
    var token = req.body.password;

    getStore.userDb.checkAuth(user_id,  token ,function(err, data){
        if (err) {
            console.log("error in auth",err);
              res.render('login', { message: '#error' });
        } else {
          if (!common.isEmpty(data)) {
            req.session.admin_name = user_id;
            req.session.user_id = data.id;
            req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
            // getStore.userDb.setSessionLog({user_id:user_id, session_id:req.session.id},function(err){});
            req.session.save(function(err) {
		if(req.session.prev_path) {
		   res.redirect(req.session.prev_path);
		} else {
		   res.redirect("/admin");
		}
            });
          } else {
              res.render('login', {message: '#error'});
          }

        }
    });

});
// for admin user login
app.get('/admin', function(req, res) {
    if (req.session.admin_name) {
	req.session.prev_path = "";
        res.render('admin', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
	req.session.prev_path = "/admin";
      // console.log("lognnnn",req.session);
      res.render('login', {message: ''});
    }
});

// for feedback pagemitToAllSocketse
app.get('/feedback', function(req, res) {
    if (req.session.admin_name) {
        res.render('feedback', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
    res.redirect("/admin");
    }
});

// for feedback pagemitToAllSocketse
app.get('/newsletter', function(req, res) {

   if(req.session.admin_name){
	req.session.prev_path = "";
	res.render('newsletter', {username:req.session.admin_name,  host: serverIp, port: serverPort});
   } else {
	req.session.prev_path = "/newsletter";
	res.render("login", {message:""});
   }

});


// for top_account_searches page
app.get('/topaccount', function(req, res) {
    if (req.session.admin_name) {
        res.render('top_account_searches', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.redirect("/admin");
    }
});

// for failedDownload page
app.get('/download', function(req, res) {
    if (req.session.admin_name) {
        res.render('failedDownload', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.redirect("/admin");
    }
});

// for failedDownload page
app.get('/failedqueries', function(req, res) {
    if (req.session.admin_name) {
        res.render('failedQueries', {username:req.session.admin_name,  host: serverIp, port: serverPort});
    } else{
      res.redirect("/admin");
    }
});


// for communication(chat) page
app.get('/chats/:id?', function(req, res) {
    var user_id = 0;
    if (req.params.id) {
      user_id = req.params.id;
    }

    if (req.session.admin_name) {
        res.render('communication', {username:req.session.admin_name,  host: serverIp, port: serverPort, user_id:user_id});
    } else{
      res.redirect("/admin");
    }
});


// for auto suggestions

function autocomplete(query, cb){
    // query = auto_re[Symbol.replace](query, ' ');
    var suggestions = [];
    auto_req('http://localhost:8983/solr/asmi_v2/select?q=' +query+ '&qt=dismax_ac&indent=true&rows=100&sort=Count_Opportunity__c+desc&sort=Total_TCV_Closed__c+desc&wt=json', function (error, status,response ) {
        if(error) {
          return cb(error, null);
        }
        if (!error && status.statusCode == 200) {
            response = JSON.parse(response);
            if ((response.hasOwnProperty("response")) && (response["response"].hasOwnProperty("numFound")) && (response["response"]["numFound"] >0)){
                for (comp in response["response"]["docs"]){
                    suggest_name = response["response"]["docs"][comp]["Name"];
                    if (suggestions.indexOf(suggest_name) == -1){
                        suggestions.push(suggest_name)
                    }
                }
                //console.log("|||---YES---->>>" ,suggestions);
                cb(null,suggestions);
            }else{
          //console.log("|||---NO----->>>" ,suggestions);
          cb(null,suggestions);
         }
         }else{
          //console.log("|||---NO----->>>" ,suggestions);
          cb(null,suggestions);
         }
    });
}

function research_autocomplete(query, cb){
    // query = auto_re[Symbol.replace](query, ' ');
    var suggestions = [];
    auto_req('http://localhost:8983/solr/asmi_v2/select?q=' +query+ '&qt=dismax_ac&indent=true&rows=100&sort=Total_TCV_Closed__c+desc&wt=json', function (error, status,response ) {
        if(error) {
          return cb(error, null);
        }
        if (!error && status.statusCode == 200) {
            response = JSON.parse(response);
            if ((response.hasOwnProperty("response")) && (response["response"].hasOwnProperty("numFound")) && (response["response"]["numFound"] >0)){
                suggestions = response["response"]["docs"]
                // for (comp in response["response"]["docs"]){
                //     suggest_name = response["response"]["docs"][comp]["Name"];
                //     if (suggestions.indexOf(suggest_name) == -1){
                //         suggestions.push(suggest_name)
                //     }
                // }
                //console.log("|||---YES---->>>" ,suggestions);
                cb(null,suggestions);
            }else{
          //console.log("|||---NO----->>>" ,suggestions);
          cb(null,suggestions);
         }
         }else{
          //console.log("|||---NO----->>>" ,suggestions);
          cb(null,suggestions);
         }
    });
}


function autocomplete_asmi_into_competitors(query, cb){
    // query = auto_re[Symbol.replace](query, ' ');
    var suggestions = [];
    auto_req('http://localhost:8983/solr/autocomplete_asmi_into_competitors/select?q=' +query+ '&qt=dismax_ac&indent=true&rows=100&wt=json', function (error, status,response ) {
        if(error) {
          return cb(error, null);
        }
        if (!error && status.statusCode == 200) {
            response = JSON.parse(response);
            if ((response.hasOwnProperty("response")) && (response["response"].hasOwnProperty("numFound")) && (response["response"]["numFound"] >0)){
                for (comp in response["response"]["docs"]){
                    suggest_name = response["response"]["docs"][comp]["company_name"];
                    if (suggestions.indexOf(suggest_name) == -1){
                        suggestions.push(suggest_name)
                    }
                }
                //console.log("|||---YES---->>>" ,suggestions);
                cb(null,suggestions);
            }else{
          //console.log("|||---NO----->>>" ,suggestions);
          cb(null,suggestions);
         }
         }else{
          //console.log("|||---NO----->>>" ,suggestions);
          cb(null,suggestions);
         }
    });
}




function autocomplete_with_account_id(query, cb){
    // query = auto_re[Symbol.replace](query, ' ');
    var suggestions_name_list = [];
    var suggestions = [];
    auto_req('http://localhost:8983/solr/asmi_v2/select?q=' +query+ '&qt=dismax_ac&indent=true&rows=100&sort=Count_Opportunity__c+desc&sort=Total_TCV_Closed__c+desc&wt=json', function (error, status,response ) {
        if(error) {
          return cb(error, null);
        }
        if (!error && status.statusCode == 200) {
            response = JSON.parse(response);
            if ((response.hasOwnProperty("response")) && (response["response"].hasOwnProperty("numFound")) && (response["response"]["numFound"] >0)){
                for (comp in response["response"]["docs"]){
                    suggest_name = response["response"]["docs"][comp]["Name"];
                    suggest_name_id = response["response"]["docs"][comp]["Id"];
                    if (suggestions_name_list.indexOf(suggest_name) == -1){
                        suggestions_name_list.push(suggest_name)
                        suggestions.push({
                          "account_name" : suggest_name,
                          "account_id" : suggest_name_id
                        })
                    }
                }
                //console.log("|||---YES---->>>" ,suggestions);
                cb(null,suggestions);
            }else{
          //console.log("|||---NO----->>>" ,suggestions);
          cb(null,suggestions);
         }
         }else{
          //console.log("|||---NO----->>>" ,suggestions);
          cb(null,suggestions);
         }
    });
}

app.get('/open_mail_tracker', function(req, res) {
    console.log("---open_mail_tracker-->", req.query);
    if (req.query.emailerId) {
        var date = new Date();
        var mail_open_timestamp = parseInt(date.getTime()/1000);
        data = {"starttime":mail_open_timestamp,"channel":"mail","emailerId":req.query.emailerId}
        getStore.userDb.updateEmailTracker(data, function(){});
    }
    res.end();
});


app.get('/autocomplete', function(req, res) {
    if (req.query.query) {
     autocomplete(req.query.query, function(err, data){
        if(err){
          console.log("error in get query suggestions");
          res.send([]);
         } else {
            if(data) {
              res.send(JSON.stringify(data));
            } else {
               res.send(JSON.stringify([]));
            }
         }
      });
    }


});


app.get('/research_company_names', function(req, res) {
    if (req.query.query) {
     research_autocomplete(req.query.query, function(err, data){
        if(err){
          console.log("error in get query suggestions");
          res.send([]);
         } else {
            if(data) {
              res.send(JSON.stringify(data));
            } else {
               res.send(JSON.stringify([]));
            }
         }
      });
    }


});

app.get('/autocompletecompany', function(req, res) {
 // console.log(req.query);
    if (req.query.query) {
     common.autocompletenewslettercompany(req.query.query, function(err, data){
        if(err){
          console.log("error in get query suggestions");
          res.send([]);
         } else {
            if(data) {
              res.send(JSON.stringify(data));
            } else {
               res.send(JSON.stringify([]));
            }
         }
      });
    }


});

app.get('/autocompleteuser', function(req, res) {
 // console.log(req.query);
    if (req.query.query) {
     common.autocompletenewsletteruser(req.query.query, function(err, data){
        if(err){
          console.log("error in get query suggestions");
          res.send([]);
         } else {
            if(data) {
              res.send(JSON.stringify(data));
            } else {
               res.send(JSON.stringify([]));
            }
         }
      });
    }


});


app.get('/autocomplete_asmi_into_competitors', function(req, res) {
    if (req.query.query) {
     autocomplete_asmi_into_competitors(req.query.query, function(err, data){
        if(err){
          console.log("error in get query suggestions");
          res.send([]);
         } else {
            if(data) {
              res.send(JSON.stringify(data));
            } else {
               res.send(JSON.stringify([]));
            }
         }
      });
    }


});


app.get('/autocomplete_with_account_id', function(req, res) {
    if (req.query.query) {
     autocomplete_with_account_id(req.query.query, function(err, data){
        if(err){
          console.log("error in get query suggestions");
          res.send([]);
         } else {
            if(data) {
              res.send(JSON.stringify(data));
            } else {
               res.send(JSON.stringify([]));
            }
         }
      });
    }


});

/*
* added for people page
*/
app.get('/people',function(req,res){
      // TODO: add auth code here
      res.render('people', {message: ''});
      // if (req.session.username && req.session.type == "analyst") {
      //     res.render('people', {message: ''});
      // } else {
      //     res.render('userlogin', {message: ''});
      // }


});



/*
* added for share point page
*/
app.get('/sharepoint',function(req,res){
      // TODO: add auth code here
      res.render('index_sharepoint', {message: ''});
      // if (req.session.username && req.session.type == "analyst") {
      //     res.render('people', {message: ''});
      // } else {
      //     res.render('userlogin', {message: ''});
      // }


});
/*
* added for share point page
*/
app.get('/connection_test',function(req,res){
      // TODO: add auth code here
      res.render('connection_test', {message: ''});
      // if (req.session.username && req.session.type == "analyst") {
      //     res.render('people', {message: ''});
      // } else {
      //     res.render('userlogin', {message: ''});
      // }


});

// for testing link
app.get('/company/:company/:id/:sid', function(req, res) {
    var user_id = 0;
    if (req.params.company && req.params.id && req.params.sid) {
        var dataToSend = '';
      var date = new Date();
      var input_timestamp = date.getTime();
      var query_obj = {'company':req.params.company,"socket_id": req.params.sid, "channel": "ui", "remote_ip":"localhost", "_id":req.params.id,"timestamp":input_timestamp,"url_id":req.params.sid};
       dataToSend = JSON.stringify(query_obj);

       var job = gearman_client.submitJob('refill_tabs', dataToSend, background = true);
           job.on("error", function(error){
              console.log(error.message);
           });
    }
     req.session.username = 'demouser';
      req.session.type = "analyst"
      req.session.user_id = 1;
      req.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
      if (req.session.username == 'demouser' && req.session.type == "analyst") {
          getStore.userDb.setSessionLog({user_id:req.session.user_id, session_id:req.session.id},function(err){});
          res.render('platform', {message: ''});
      }

});

app.post('/api/set_user', function (req, res) {
    try {
        var date = new Date();
        var input_timestamp = date.getTime();
        payload = req.query
        if (!common.isEmpty(payload) && payload.email_id && payload.subscription_days){
            getStore.salesforceAuth.getUser(payload, function(err, data){
                if(!common.isEmpty(data) && data[0].access_token){
                    res.status(200).send(JSON.stringify({"access_token": data[0].access_token}));
                } else {
                    var buff = Buffer.from(payload.email_id + "_" + input_timestamp.toString());
                    payload['access_token'] = buff.toString('base64');
                    getStore.salesforceAuth.setUser(payload, function(){err, data});
                    res.status(200).send(JSON.stringify({"access_token": payload['access_token']}));
                }
            });
        } else {
            res.status(400).send();
        }
    } catch(error) {
        console.log("Error in /api/create_user", error);
        res.status(500).send()
    }
})

app.get('/api/get_user', function (req, res) {
    try {
        var oneDay = 24*60*60*1000; // hours*minutes*seconds*milliseconds
        var current_timestamp = new Date().getTime();
        payload = req.query
        if (!common.isEmpty(payload) && payload.access_token){
            getStore.salesforceAuth.getUser(payload, function(err, data){
                if(!common.isEmpty(data)){
                    sub_days = data[0].subscription_days
                    insert_timestamp = new Date(data[0].insert_time).getTime();
                    diffDays = Math.round(Math.abs((current_timestamp - insert_timestamp)/(oneDay)));
                    if (diffDays <= sub_days){
                        res.status(200).send(JSON.stringify({"access": true, "user_exists":true}));
                    } else {
                        res.status(200).send(JSON.stringify({"access": false, "user_exists":true}));
                    }
                } else {
                    res.status(200).send(JSON.stringify({"access": false, "user_exists":false}));
                }
            });
        } else {
            res.status(400).send();
        }
    } catch(error) {
        console.log("Error in /api/get_user", error);
        res.status(500).send()
    }
})

app.get('/api/get_access_token', function (req, res) {
    try {

        var date = new Date();
        var input_timestamp = date.getTime();
        var random_str = [...Array(10)].map(i=>(~~(Math.random()*36)).toString(36)).join('')
        var buff = Buffer.from(random_str + "_" + input_timestamp.toString());
        var access_token = buff.toString('base64')
        var salesforce_redis = redis.createClient({db:"3"});
        salesforce_redis.set(access_token, 'salesforce_access_token_to_retrive_company_id', 'EX', 60*5)
        salesforce_redis.quit()
        res.status(200).send(JSON.stringify({"access_token":access_token}));
    } catch(error) {
        console.log("Error in /api/get_access_token", error);
        res.status(500).send()
    }
})

app.get('/api/get_company_id', function (req, res) {
    var company_id = "NOT FOUND";
    try {
        payload = req.query
        var date = new Date();
        var input_timestamp = date.getTime();


        if (!common.isEmpty(payload) && payload.query){
            if (payload.access_token){
                var salesforce_redis = redis.createClient({db:"3"});
                salesforce_redis.exists(payload.access_token, function(err, reply) {
                    if (reply === 1) {
                        var query_obj = {
                            'query':payload.query,
                            "uId": "salesforce_call",
                            "channel": "ui",
                            'user_id': 1,
                            'email_id': "",
                            'timestamp':input_timestamp,
                            'user_type': "analyst",
                            'username': "demouser"
                        };
                        var job = gearman_client.submitJob(chat_worker, JSON.stringify(query_obj));
                        job.on("data", function(data){
                            job.on("end", function(){
                                data = JSON.parse(data);
                                if (!common.isEmpty(data) && data[0] && data[0].hasOwnProperty('SFAccounts_Id')){
                                    company_id = data[0]['SFAccounts_Id'];
                                }
                                res.status(200).send(JSON.stringify({"company_id":company_id}));
                           });
                        });
                        job.on("error", function(error){
                            console.log("Error in /api/get_company_id", error.message);
                            res.status(500).send()
                        })
                    } else {
                        res.status(403).send();
                    }
                });
                salesforce_redis.quit()
            } else {
                res.status(401).send();
            }
        } else {
            res.status(400).send();
        }
    } catch(error) {
        console.log("Error in /api/get_company_id", error);
        res.status(500).send()
    }
})

/*
* End Fucntionality for routing ------------------------------------------------------------
*
*/





// io.set('authorization',function(hdata,accept){
//   console.log("hdata",hdata.session.id);
//   if (hdata.session.user_id) {
//       accept(null,true);
//   } else {
//       accept('session not founnd',false);
//   }
//
// });

function sendNotificationBot(sdata, comment){
  if (!common.isEmpty(sdata)) {

      var send_data = {"response_text":comment, "type":"bot", "notification": true}
      for (var i = 0; i < sdata.length; i++) {
        if (sdata[i]) {
            emitToAllSockets(null, sdata[i], 'normal', send_data, "resp_message_bot");
        }

      }
  }
}


/*
* funtion for get new accessToken after expire
* param refresh_token string
* returns accessToken, refreshToken
*/
function getRefershToken(rf_token, cb){
  refresh.requestNewAccessToken('azure_ad_oauth2', rf_token, function(err, accessToken, refreshToken){
      if (err) {
          console.log("error in refreshToken",err);
          cb(err, null, null);
      } else {
        if (refreshToken) {
            rf_token = refreshToken;
        }
        cb(null, accessToken, refreshToken)
      }
  });
}

/*
* funtion for save news after
* param refresh_token string
* returns accessToken, refreshToken
*/
function saveNews(data){
   console.log("========================", data);

  var job = gearman_client.submitJob("tata_analyst_newsletter", JSON.stringify(data), background = true);

 job.on("error", function(error){
         console.log(error.message);
      });
}


io.sockets.on("connection", function(socket) {

  // Parse the cookies
            //
            var sid2 = 0;
            if (socket.request.headers.cookie) {
              var cookie_string = socket.request.headers.cookie;
              cookies = cookie.parse(cookie_string);
              //
              // Grab the SID and remove the leading "s:"
              //
              var sid = cookies["connect.sid"];
              if (sid) {
                sid = sid.slice(2);
                sid2 = cookie_sign.unsign(sid, secret);
              }
            }

            socket.request["session"] = {};
            getStore.userDb.getSession(sid2, function(err, sessionData){
              if (err) {
                  console.log("error in get session for socket", err);
              } else {
                  if (sessionData){

                    socket.request["session"] = sessionData;
                    socket.request["session"]["id"] = sid2;
                  }

              }

              var uploader = new socket_fileUpload();
                 uploader.dir = "../web/news_images";
                 uploader.listen(socket);
                 uploader.on("saved", function(event){
                        // console.log(event.file);
                        if (event.file.meta) {
                          var serverPort_redirect = "";
                              // path for asmi
                          if(ui_config.serverip.indexOf("asmi") === -1){
                              serverPort_redirect = ":"+config.serverport;
                          }
                          var image_path = "/news_images/"+event.file.name;
                          var data_to_send = {"operation":"add_edit_news", "newsletter_id":event.file.meta.newsletter_id, socket_id: socket.id};
                          data_to_send["company_news"] = [{
                            "category":event.file.meta.category,
                            "news_id":event.file.meta.id,
                            "headline":event.file.meta.heading,
                            "snippet":event.file.meta.description,
                            "link":event.file.meta.news_link,
                            "company_domain": image_path
                          }];
                          saveNews(data_to_send);
			  io.to(socket.id).emit("status_msg", {"type": "news_insert", "status": true});

                        }

                    });

socket.on("test_connected", function(data) {
  console.log("here heree=============", data);
});
socket.on("connected", function(data) {
  console.log('socket.io connect',"user_id"+socket.request.session.user_id,"socket", socket.id);

  if (socket.request.session.user_id) {
    console.log("connected------------------", socket.request.session.admin_name);
    // add all admin in one roomi
     var starttime = socket.request.session.time_for_login;
    if(socket.request.session.admin_name)
    {
	socket.join("user_id0");
	common.setOnlineUsers('admin',socket.request.session.user_id, socket.id, starttime, 0, redisclient, function(err,data){});
    }
    if(socket.request.session.type){
    console.log("connected------------------","user_id"+socket.request.session.user_id);
    socket.join("user_id"+socket.request.session.user_id);
    var starttime = socket.request.session.time_for_login;
    common.setOnlineUsers(socket.request.session.type,socket.request.session.user_id,socket.id, starttime ,0, redisclient, function(err,data){

    });
    }

  }
});

  socket.on("disconnect", function() {
    console.log('socket.io disconnect',socket.id);
    if (socket.request.session.admin_name && socket.request.session.user_id) {
        common.setOnlineUsers('admin',socket.request.session.user_id,socket.id,0,1, redisclient, function(err,data){});
    } else {
      var session_id = socket.request.session.id;
      if (socket.request.session.id && socket.request.session.user_id) {
          getStore.userDb.updateSessionLog({user_id:socket.request.session.user_id, session_id:session_id},function(err){});
            common.setOnlineUsers(socket.request.session.type,socket.request.session.user_id,socket.id, 0,1, redisclient, function(err,data){});
      }
      if (socket.request.session.uid) {

        common.setOnlineDevices(socket.request.session.uid,socket.id ,1, redisclient, function(err,data){
            if (err) {
                console.log("error in device socket delete");
            }
        });
      }
    }
    // THIS CODE SECTION IS TO DELETE REDIS KEYS AND FILES AFTER DISCONNECTING
    var redis_del_obj = redis.createClient({db:5});
    redis_del_obj.keys("*" + socket.id + "*",function(err, delkeys){
        for (var i = 0; i < delkeys.length; i++) {
           redis_del_obj.del(delkeys[i])
            // var delkey = delkeys[i]
            // redis_del_obj.del(delkey, function(err, reply) {
            //     if (reply == 1) {
            //         console.log("\tDeleted Successfully!", delkey)
            //     } else{
            //         console.log("\tCannot delete", delkey)
            //     }
            // });
        }
    })
    // redis_del_obj.quit()
    // DISCONNECTING SECTION ENDS


  });

  // io.to(socket.id).emit('server_connected', {"stats": {status:true}, "conId": socket.id});
  io.to(socket.id).emit('ur_id', { "stats": {status:true}, "conId": socket.id });


  /*
  * event for get notifications
  */
  socket.on("get_notifications", function(data) {
      if (!common.isEmpty(data)) {
          if (socket.request.session.user_id) {
            var t_zone = data.t_zone;
            var offset = data.offset ? data.offset : 0;
            var limit = data.limit ? data.limit : 10;
            if (socket.request.session.type == 'normal') {
              // only for notification sent by admin i.e msgs
              common.getNotificationforUser(socket.request.session.type, getStore, socket.request.session.user_id, t_zone, limit, offset,true, 'addtime',function(err, andata){
                if (err) {
                    console.log("error in get notification", err);
                } else{
                   //console.log("here re not1111111111111", socket.request.session.user_id, andata);
                    if (!common.isEmpty(andata)) {
                      if (!common.isEmpty(andata.data)) {

                            var send_data = {"notification_data":andata.data, "type":"bot", user_id:socket.request.session.user_id }
                            emitToAllSockets(null, socket.request.session.user_id, socket.request.session.type, send_data, "resp_message_bot");

                          for (var i = 0; i < andata.data.length; i++) {
                            getStore.logDb.updateNotificationforUser({flag:'Y',uids:[socket.request.session.user_id],nid:andata.data[i].nid },function(err, data){
                               if (err) {
                                   console.log("error in read reciept");
                               } else {

                               }
                            });
                          }

                    }
                }
              }
              });
            }
            // send notification if any to conected user
            common.getNotificationforUser(socket.request.session.type, getStore, socket.request.session.user_id, t_zone, limit, offset,true, '',function(err, ndata){
                if (err) {
                    console.log("error in get notification", err);
                } else{
                    // console.log("here re not",  ndata,socket.request.session.user_id);
                    if (!common.isEmpty(ndata)) {
                      if (!common.isEmpty(ndata.data)) {
                          console.log("called here");

                          // for (var i = 0; i < ndata.data.length; i++) {
                            // var flag = false;
                            // if (i==0) {
                            //     flag = false;
                            // } else {
                            //     flag = true;
                            // }
                            if (socket.request.session.type == 'normal') {
                              // if (!ndata.data[i].companyId) {
                              //   // var send_data = {"notification_data":[ndata.data[i]], "type":"bot", user_id:socket.request.session.user_id }
                              //   // emitToAllSockets(null, socket.request.session.user_id, socket.request.session.type, send_data, "resp_message_bot");
                              // } else {
                                  // add list event on bot page
                                  var send_data = {"notification_data":{"data":ndata.data},user_id:socket.request.session.user_id, flag:false }
                                  emitToAllSockets(null, socket.request.session.user_id, socket.request.session.type, send_data, "bot_notifications");
                              // }

                              // if device id exists
                              if (socket.request.session.fcmId) {
                                  //common.sendAndroidNotification(socket.request.session.fcmId, ndata.data);
                              }
                            } else {

                              var send_data = {"notification_data":{"data":ndata.data}, user_id:socket.request.session.user_id, flag:false }
                              emitToAllSockets(null, socket.request.session.user_id, socket.request.session.type, send_data, "platform_notifications");
                              // if device id exists
                              if (socket.request.session.deviceId) {
                                  var device_data = [];
                                  // send only new notifications


                                          // if (ndata.data[i].flag == "N") {
                                          //     device_data.push(ndata.data[i]);
                                          //
                                          //   }

                                  //emitToDevice(socket.request.session.deviceId, {"notification_data":device_data}, "device_notifications");
                              }


                            }
                        // }
                        for (var i = 0; i < ndata.data.length; i++) {
                        getStore.logDb.updateNotificationforUser({flag:'D',uids:[socket.request.session.user_id], nid:ndata.data[i].nid},function(err, data){
                           if (err) {
                               console.log("error in read reciept");
                           } else {

                           }
                        });
                      }

                    }
                }
              }
            });
        }
      }
  });

  /*
  * event for log downloads
  */
  socket.on("log_download", function(data) {
      if (!common.isEmpty(data)) {
          if (socket.request.session.user_id) {
              data['userId'] = socket.request.session.user_id;
              data['sessionId'] = socket.request.session.id;
              common.setDownloadLog(data, getStore);
          }
      }
  });


  socket.on("platform_return_data", function(data){

        var socket_id = data.sessionId;
        if (!data.select_req) {
            io.to(socket_id).emit('resp_company', data.returnvalue)
        }
    })

  /** paltform events started here* --------------------------------------------------------------*/
  socket.on("download_ppt_person", function(data){
      data = JSON.parse(data);
      console.log("got socket call to download person ppt..");
      //MongoClient.connect("mongodb://localhost:27017/tata_company_data", function (err, db) {
      MongoClient.connect("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@localhost:27017/tata_company_data?authSource=users_db", function (err, db) {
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


  //platform research comment
  socket.on("search_comment", function(data){

  });

  socket.on('send_query', function(data){
      var dataToSend = '';
      var date = new Date();
      var input_timestamp = date.getTime();
      if (socket.request.session.user_id && socket.request.session.email) {
            var query_obj = {'query':data.query, "uId": socket.id, "channel": "ui", user_id:socket.request.session.user_id,'email_id':socket.request.session.email.toLowerCase() , 'timestamp':input_timestamp, 'user_type':socket.request.session.type, 'username': socket.request.session.username};
            if (data.account_id){
                query_obj["account_id"] = data.account_id
            }
            if (data.opportunity_flag){
                query_obj["opportunity_flag"] = data.opportunity_flag
            }
            if (data.opportunity_id){
                query_obj["opportunity_id"] = data.opportunity_id
            }
            if (data.selected_lob){
                query_obj["selected_lob"] = data.selected_lob
            }
            if (data.page){
                query_obj["page"] = data.page
            }
            sendCallToPlatform(query_obj);

      } else {
			io.to(socket.id).emit("initial_data", data); // check event name here and  send fail session response
	  }
  });

  socket.on('send_query_salesforce', function(data){
      var dataToSend = '';
      var date = new Date();
      var input_timestamp = date.getTime();
      if (!socket.request.session.user_id){
          socket.request.session.email = "sanjeev.nair2@tatacommunications.com"
          socket.request.session.username = 'sanjeev';
          socket.request.session.type = "analyst"
          socket.request.session.user_id = 4;
          socket.request.session.time_for_login = Math.floor((new Date()).getTime() / 1000);
      }
      if (socket.request.session.user_id && socket.request.session.email) {
            var query_obj = {'query':data.query, "uId": socket.id, "channel": "ui", user_id:socket.request.session.user_id,'email_id':socket.request.session.email.toLowerCase() , 'timestamp':input_timestamp, 'user_type':socket.request.session.type, 'username': socket.request.session.username, 'page':'salesforce'};
            if (data.account_id){
                query_obj["account_id"] = data.account_id
            }
            sendCallToPlatform(query_obj);

      } else {
			io.to(socket.id).emit("initial_data", data); // check event name here and  send fail session response
	  }
  });

  socket.on('initial_call', function(data){
      var dataToSend = '';
      var date = new Date();
      var input_timestamp = date.getTime();
       if (socket.request.session.user_id && socket.request.session.email) {
            var query_obj =  {"uId": socket.id, "channel": "ui", user_id:socket.request.session.user_id, 'email_id':socket.request.session.email.toLowerCase(), 'timestamp':input_timestamp, 'user_type':socket.request.session.type, 'username': socket.request.session.username.toLowerCase()};
            if (data.filters){
                query_obj["filters"] = data["filters"]
            }
            if (data.page){
                query_obj["page"] = data["page"]
            }
            dataToSend = JSON.stringify(query_obj);
            var job = gearman_client.submitJob('landing_page_data', dataToSend, background = true);
                job.on("error", function(error){
                       console.log(error.message);
                    });
	   } else {
			io.to(socket.id).emit("initial_data", data); // check event name here and  send fail session response
	  }

  });
  
  //Asmi Introduction to the user data
    socket.on('asmi_intro_data', function(data){

    data['socket_id'] = socket.id;
    data['user_id'] = socket.request.session.user_id;
    data['email_id'] = socket.request.session.email;
    data['username'] = socket.request.session.username;
    var date = new Date();
    var input_timestamp = date.getTime()
    data["timestamp"] = input_timestamp.toString();
    dataToSend = JSON.stringify(data);
    //console.log("asmi intro data--------------",dataToSend);
    var job = gearman_client.submitJob("asmi_intro_data", dataToSend, background = true);
        job.on("error", function(error){
           console.log(error.message);
        });
  });
    
  //Asmi Introduction to the user data
   socket.on('update_asmi_intro_data', function(data){

   data['socket_id'] = socket.id;
   data['user_id'] = socket.request.session.user_id;
   data['email_id'] = socket.request.session.email;
   data['username'] = socket.request.session.username;
   var date = new Date();
   var input_timestamp = date.getTime()
   data["timestamp"] = input_timestamp.toString();
   dataToSend = JSON.stringify(data);
   //console.log("USER FORM asmi intro data--------------",dataToSend);
   var job = gearman_client.submitJob("update_asmi_intro_data", dataToSend, background = true);
       job.on("error", function(error){
          console.log(error.message);
       });
 });
   
 //Asmi Generated Report
   socket.on('asmi_generated_report_data', function(data){
   //console.log("asmi_generated_report_data node --------------");
   data['socket_id'] = socket.id;
   data['user_id'] = socket.request.session.user_id;
   data['email_id'] = socket.request.session.email;
   data['username'] = socket.request.session.username;
   var date = new Date();
   var input_timestamp = date.getTime()
   data["timestamp"] = input_timestamp.toString();
   dataToSend = JSON.stringify(data);
   //console.log("asmi_generated_report_data node --------------",dataToSend);
   var job = gearman_client.submitJob("asmi_generated_report_data", dataToSend, background = true);
       job.on("error", function(error){
          console.log(error.message);
       });
 });


  // asmi v2 event end
  //check login
  socket.on('check_login', function(received_data){
      var data = {};
    //   console.log("login session", socket.request.session);
      if (socket.request.session.user_id) {
             data = {
                "usertype" : socket.request.session.type,
                "email" : socket.request.session.email,
                "username": socket.request.session.username,
                "login" : true
            };

      } else if (received_data.salesforce) {
          data = {"login": true}
      } else {
          data = { "login" : false };
      }
      io.to(socket.id).emit("get_login" , data);
  });

    // excel_interface
    // this event added for feedback funtionality
    socket.on("asmi_data_request", function(data){
        //console.log("DATA REQUEST ------- :",data);
        data['socket_id'] = socket.id;
        data['user_id'] = socket.request.session.user_id;
        data['email'] = socket.request.session.email;
        data['username'] = socket.request.session.username;
        var date = new Date();
        var input_timestamp = date.getTime()
        data["timestamp"] = input_timestamp.toString();
        dataToSend = JSON.stringify(data);
        //console.log(dataToSend)
        gearman_client.submitJob("asmi_data_request", dataToSend, background=true);

    });
    // excel interface end
    
    socket.on("icp_product_content_from_ui", function(data){
     //console.log("icp_product_content_from_ui")
       data['socket_id'] = socket.id;
       data['user_id'] = socket.request.session.user_id;
       data['email'] = socket.request.session.email;
       data['username'] = socket.request.session.username;
       data['ui_operation'] = 'icp_product_content_ui';
       data["account_id"] = data["accountId"]
       delete data["accountId"]
       var date = new Date();
       var input_timestamp = date.getTime()
       data["timestamp"] = input_timestamp.toString();
       dataToSend = JSON.stringify(data);
       //console.log(dataToSend)
       gearman_client.submitJob("icp_prediction_receiver", dataToSend, background=true);
  
    });

  // emailer events
  // send call to emailer worker
  socket.on('get_emailer_data', function(data){
    if(data) {
      var query_obj = {"uId": socket.id, "channel": "ui", user_id:socket.request.session.user_id, email : socket.request.session.email, opportunityId: data.opportunityId, 'username': socket.request.session.username};
       query_obj["emailer_data"] = true
      sendCallToEmailer(query_obj);
    }
  });
  // get emailer preview
  socket.on('get_emailer_preview', function(data){
    if(data) {
      var query_obj = {"uId": socket.id, "channel": "ui", user_id:socket.request.session.user_id, email : socket.request.session.email, opportunityId: data.opportunityId, emailer_id : data.emailer_id, 'username': socket.request.session.username};
      query_obj["emailer_preview"] = true
      sendCallToEmailer(query_obj);
    }
  });

  // send call to emailer worker
  socket.on('get_emailer_list', function(data){
    if(data) {
      var query_obj = {"uId": socket.id, "channel": "ui", user_id:socket.request.session.user_id, email : socket.request.session.email, opportunityId: data.opportunityId, 'username': socket.request.session.username};
      query_obj["emailer_list"] = true
      sendCallToEmailer(query_obj);
    }
  });


  // event for save email data
  socket.on('save_emailer', function(data){
    if(data) {
      data['uId'] = socket.id;
      data['userId'] = socket.request.session.user_id;
      data['email'] = socket.request.session.email;
      data['username'] = socket.request.session.username
      data['user_type'] = socket.request.session.type
      data['save_emailer'] = true
      sendCallToEmailer(data);
    }
  });

    // event to record user inputs such as analyst recommendations, data requests
    socket.on('save_user_inputs', function(data){
      var date = new Date();
      if(data) {
        data['uId'] = socket.id;
        data['userId'] = socket.request.session.user_id;
        data['email'] = socket.request.session.email;
        data['username'] = socket.request.session.username
        data['user_type'] = socket.request.session.type
        data['input_timestamp'] = date.getTime();
        sendCallToEmailer(data);
      }
    });

    // event to record user inputs such as analyst recommendations, data requests
    socket.on('save_tracking_info', function(data){
      if(data && socket.request.session.user_id) {
        data['userId'] = socket.request.session.user_id;
        getStore.userDb.setTrackingLog(data, function(){});
      }
    });

    // event to handle filters on relationship_analysis widget at backend
    socket.on('get_relationship_filter_data', function(data){
        if(data) {
          data['uId'] = socket.id;
          data['userId'] = socket.request.session.user_id;
          data['email'] = socket.request.session.email;
          data['username'] = socket.request.session.username
        }
        var dataToSend = JSON.stringify(data);
        var job = gearman_client.submitJob("geography_insights_filters", dataToSend, background = true);
       job.on("error", function(error){
               console.log(error.message);
            });
    });

    // event to handle filters on relationship_analysis widget at backend
    socket.on('get_propensity_filter_data', function(data){

        if(data) {
          data['uId'] = socket.id;
          data['userId'] = socket.request.session.user_id;
          data['email'] = socket.request.session.email;
          data['username'] = socket.request.session.username
        }
        var dataToSend = JSON.stringify(data);
        var job = gearman_client.submitJob("propensity_filters", dataToSend, background = true);
        job.on("error", function(error){
               console.log(error.message);
            });
    });

    // event to handle filters on relationship_analysis widget at backend
    socket.on('get_marketing_view_data', function(data){
        if(data) {
          data['uId'] = socket.id;
          data['userId'] = socket.request.session.user_id;
          data['email'] = socket.request.session.email.toLowerCase();
          data['username'] = socket.request.session.username
        }
        var dataToSend = JSON.stringify(data);
        var job = gearman_client.submitJob("propensity_marketing_view", dataToSend, background = true);
        job.on("error", function(error){
               console.log(error.message);
            });
    });
    // event to handle filters on campaign_analyzer widget at backend
    socket.on('get_campaign_analyzer_data', function(data){
        if(data) {
          data['uId'] = socket.id;
          data['userId'] = socket.request.session.user_id;
          data['email'] = socket.request.session.email;
          data['username'] = socket.request.session.username
        }
        var dataToSend = JSON.stringify(data);
        var job = gearman_client.submitJob("campaign_analyzer", dataToSend, background = true);
        job.on("error", function(error){
               console.log(error.message);
            });
    });
    // event to handle filters on campaign_analyzer widget at backend
    socket.on('get_competition_view_dashboard_data', function(data){
        if(data) {
          data['socket_id'] = socket.id;
          data['userId'] = socket.request.session.user_id;
          data['email'] = socket.request.session.email;
          data['username'] = socket.request.session.username
        }
        var dataToSend = JSON.stringify(data);
        var job = gearman_client.submitJob("competition_view_dashboard", dataToSend, background = true);
        job.on("error", function(error){
               console.log(error.message);
            });
    });
    
    // event to handle tweets data
    socket.on('get_twitter_view_dashboard_data', function(data){
       console.log("inside competition tweets view")
       if(data) {
         data['socket_id'] = socket.id;
         data['userId'] = socket.request.session.user_id;
         data['email'] = socket.request.session.email;
         data['username'] = socket.request.session.username;
         data["get_tweets_data"] = true
       }
       var dataToSend = JSON.stringify(data);
       var job = gearman_client.submitJob("competition_view_dashboard", dataToSend, background = true);
       job.on("error", function(error){
              console.log(error.message);
           });
   });
    //marketing dependency call
    socket.on('marketing_dependency_call', function(data){
        //console.log("data====>", data);
          if(data) {
            data['socket_id'] = socket.id;
            data['userId'] = socket.request.session.user_id;
            data['email'] = socket.request.session.email;
            data['username'] = socket.request.session.username
          }
          var dataToSend = JSON.stringify(data);
          var job = gearman_client.submitJob("marketing_dependency_call", dataToSend, background = true);
          job.on("error", function(error){
                 console.log(error.message);
              });
      });

    //competition_view_correction call to train model
    socket.on('competition_view_correction', function(data){
        //console.log("data====>", data);
          if(data) {
            data['socket_id'] = socket.id;
            data['userId'] = socket.request.session.user_id;
            data['email'] = socket.request.session.email;
            data['username'] = socket.request.session.username
          }
          var dataToSend = JSON.stringify(data);
          var job = gearman_client.submitJob("competition_view_correction", dataToSend, background = true);
          job.on("error", function(error){
                 console.log(error.message);
              });
      });

    // event to handle filters on campaign_analyzer widget at backend
    socket.on('get_campaign_analyzer_data', function(data){
        if(data) {
          data['uId'] = socket.id;
          data['userId'] = socket.request.session.user_id;
          data['email'] = socket.request.session.email;
          data['username'] = socket.request.session.username
        }
        var dataToSend = JSON.stringify(data);
        var job = gearman_client.submitJob("campaign_analyzer", dataToSend, background = true);
        job.on("error", function(error){
               console.log(error.message);
            });
    });

    // event to handle ppt call on company page
    socket.on('generate_ppt_call', function(data){
        if(data) {
          data['socket_id'] = socket.id;
          data['userId'] = socket.request.session.user_id;
          data['email'] = socket.request.session.email;
          data['username'] = socket.request.session.username
        }
        // console.log("pppppppppp",data);
        var dataToSend = JSON.stringify(data);
        var job = gearman_client.submitJob("tata_ppt", dataToSend, background = true);
        job.on("error", function(error){
               console.log(error.message);
            });
    });

  //alexa call to generate OTP
  socket.on('alexa_otp_call', function(data){
        var data = {
          'socket_id': socket.id,
          'userId':  socket.request.session.user_id,
          'email': socket.request.session.email,
          'username': socket.request.session.username
        }
        var dataToSend = JSON.stringify(data);
        var job = gearman_client.submitJob("alexa_response_page", dataToSend, background = true);
        job.on("error", function(error){
               console.log(error.message);
            });
    });

  //Message Event
  socket.on('message', function(data){
      var dataToSend = '';

      var date = new Date();
      var input_timestamp = date.getTime();
      console.log("v1 data", data);
      if (socket.request.session.user_id) {
             if(!data.query){
              var query_obj = {'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "ui","_id":data._id, "remote_ip":data.remote_ip, user_id:socket.request.session.user_id};
              if (data.resolved_company) { // to save selected company in mongo after selected from list
                  query_obj['resolved_company_name'] = data.resolved_company;
                }
                if (data.company_suggestions && data.comp_id) {
                  query_obj['company_suggestions'] = true;
                    query_obj['company_id'] = data.comp_id;
                    // used for sending resolve company name after not this company
                    query_obj['resolved_company_name'] = data.resolved_company_name;
                }
                query_obj["email_id"] = "asmiv1@test.com"
                sendCallToPlatform(query_obj);
              }  else {
                  common.getQueryIdForPlatform(data.query, socket.request.session.user_id, socket.request.session.id, "platform", getStore, function(err, qid){
                  console.log("errr",err);
                  var query_obj = {'query':data.query, 'user': 'customer', 'timestamp':input_timestamp, "uId": socket.id, "channel": "ui","_id":data._id, "remote_ip":data.remote_ip, "qid":qid, user_id:socket.request.session.user_id};
                  // console.log("innnnn conditions",query_obj);
                       if (data.resolved_company) { // to save selected company in mongo after selected from list
                  query_obj['resolved_company_name'] = data.resolved_company;
                }
                if (data.company_suggestions && data.comp_id) {
                  query_obj['company_suggestions'] = true;
                    query_obj['company_id'] = data.comp_id;
                    // used for sending resolve company name after not this company
                    query_obj['resolved_company_name'] = data.resolved_company_name;
                }
                query_obj["email_id"] = "asmiv1@test.com"
                sendCallToPlatform(query_obj);
                 });
              }
           }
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
      if(socket.request.session.user_id){
         var input_timestamp = date.getTime();
      var query_obj = {'company':data.company,"socket_id": socket.id, "channel": "ui", "remote_ip":data.remote_ip, "_id":data._id,"timestamp":input_timestamp,"url_id":data.url_id, "user_id":socket.request.session.user_id};
       dataToSend = JSON.stringify(query_obj);
       console.log("refill call", dataToSend);
       var job = gearman_client.submitJob('refill_tabs', dataToSend, background = true);
           job.on("error", function(error){
              console.log(error.message);
           });

      }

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

      var dataToSend = {};

      var date = new Date();
      var input_timestamp = date.getTime();
      if (socket.request.session.user_id) {

        var query_obj = {'data':data["data"],"socket_id": socket.id,"channel": "ui","_id":data["_id"],"remote_ip": data["remote_ip"],"timestamp":data["timestamp"], "user_id": socket.request.session.user_id};
        // console.log("after feedback", query_obj);
        dataToSend = JSON.stringify(query_obj);

        var job = gearman_client.submitJob('feedback_new', dataToSend, background = true);
           job.on("error", function(error){
              console.log(error.message);
           });
        }

  });

  socket.on('get_tab_feedback', function(dataToSend){
      console.log('feedback platform',dataToSend);
    if (socket.request.session.user_id) {
      dataToSend["user_id"] =  socket.request.session.user_id;
       dataToSend = JSON.stringify(dataToSend);

       var job = gearman_client.submitJob('feedback_new', dataToSend, background = true);
           job.on("error", function(error){
              console.log(error.message);
           });
    }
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
      // console.log("\n\t path", data.path);
      socket_id = data.sId;
      io.to(socket_id).emit("tata_download_link_to_ui", {"link_str":data.path});
  });
  socket.on('tata_profile', function(data){
      // console.log("\n\t profile", data);
      socket_id = data.sId;
      delete data.sId;
      io.to(socket_id).emit("tata_profile_socket_to_ui", data);
      console.log("got socket call to download person ppt..");
      if (data && data.profile_data && data.profile_data.name) {
          // console.log(data.profile_data);
          //MongoClient.connect("mongodb://localhost:27017/tata_company_data", function (err, db) {
          MongoClient.connect("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@localhost:27017/tata_company_data?authSource=users_db", function (err, db) {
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

  socket.on('tata_vendor_data_to_node', function(data){

      socket_id = data.sId;
      io.to(socket_id).emit("tata_vendor_data_to_ui", data);
  });


  socket.on('get_country_data_ict', function(data){


    // console.log("data on profile = ",data);
    var dataToSend = '';

    var date = new Date();
    var input_timestamp = date.getTime();

    var query_obj = data;
    var job;
     dataToSend = JSON.stringify(query_obj);

    job = gearman_client.submitJob("tata_ict_country", dataToSend, background = true);
         job.on("error", function(error){
            console.log(error.message);
         });

  });


  /** paltform events ends here*-------------------------------------------------------------------------------------------*/

// =============================================================

  /** bot events starts here*-------------------------------------------------------------------------------------------*/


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
        console.log("test test test test");
        if (data) {
            try {
                data.user_id = socket.request.session.user_id;
                data['uId'] = socket.id;
                data['sessionId'] = socket.id;
                data['channel'] = "SFB";
                user_data = JSON.stringify(data);
                // console.log("====!!!=====>",user_data)
                var job_first_msg = gearman_client.submitJob(initial_msg_worker, user_data);
                job_first_msg.on("data", function(data){
                    var jsonContent = JSON.parse(data);
                    if (!common.isEmpty(jsonContent)){
                        io.to(socket.id).emit('initial_msg', jsonContent);
                    }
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
        if (socket.request.session.user_id) {
          // console.log("data on message = ",data);
          var dataToSend = '';
          if(socket.request.session.user_id && socket.request.session.user_id == 4 && data.query == "mahesh")
	  {
		var fcm = 'e7fnjcftr-I:APA91bHbnvHQ0Kx_1xJ9m_Qzmcx_RPY-8UGt6Ah-mJ0J1kmUBmx4PTtm4PWHyHNnaq9sW1h-xceVOLpTVjp98MOaLJbSgBOq4H548BNYtj_mUhl1JL8LpcKkpkP7mLZ2mMYSn-6YuEzl';
		var dt = { heading: 'Light Information Systems',
  notification: "Hi! I see that you have a meeting coming up at 09:30 PM (UTC) on 12-March with Light Information Systems. You can try searching for Light Information Systems to get more details.",
data: {"redirectionUrl":"https://asmiuat.com/device?iosfcmId=cojf2h0L3hs:APA91bFHM1KrDzYK9VSK83e0jHB655TW9qA2y3f9IioP5cPOA2q9Sbk5eYAHAsbTNwL5WWr_1RjhMnCA-NXjhiqJP1EhhX3rRV3ceeBOcv1rBLZK0qeELFgq5gGfy_eXWOHoAi_RLgET&companyId=bGlnaHQgaW5mb3JtYXRpb24gc3lzdGVtcyBwcml2YXRlIGxpbWl0ZWRfXw%3D%3D&tabName=overview"}};
		common.sendAndroidNotification(fcm, dt, false)
		return;
	  }
          var date = new Date();
          var input_timestamp = date.getTime();
          var is_query = true;

        // This commented section is not being used as per the current flow (19 july 2018)
        //   if (data.button_click) {
        //       if (data.button_click == 'classifier' && data.channel === "sharepointbot") {
        //         is_query = true;
        //       } else {
        //         is_query = false;
        //       }
        //   }

          if (data.radio_options) {
            //   is_query = false;   // made changes to log every query in mysql db
              data['query'] = JSON.stringify(data.radio_options);
              data['flag'] = 'radio';
          }

            var send_data = {"answer_text":data.query, "type":"user", user_id:socket.request.session.user_id }

            //to send mapping text selected proactive question
            if (data.selection_type == "proactive_question" && data.mapping_value){
                send_data['answer_text'] = data.mapping_value
            }
            if (send_data && send_data.answer_text && !data.flag) {
                console.log("------------->>>>>", send_data);
                emitToAllSockets(socket.id, socket.request.session.user_id, socket.request.session.type, send_data, "resp_message_bot");
                emitToAllSockets(null, 0, 'admin', send_data, "resp_message_bot_to_admin");
            }
            //  if btn is clicked
          if (data.btn_data) {
                data['query'] = data.btn_data;
                data['flag'] = 'btn';
          }


          common.getQueryIdForBot(data.query,socket.request.session.user_id, socket.request.session.id, "bot", is_query ,getStore,function(err, qid){
            if (err) {
              console.log("===========error in qid gen bot",err)
              return;
            }


            if(data.channel === "ui"){
                var cust_info = {'firstName':'', 'lastName':''};


              var query_obj = {'customer_info':cust_info, 'query':data.query, 'user': 'customer', "qid":qid, 'timestamp':input_timestamp, "uId": socket.id, "channel": "SFB", "sessionId": socket.id,"remote_ip":data.remote_ip ,"user_id":socket.request.session.user_id};

            } else if (data.channel === "sharepointbot") {
                // console.log("share point", data.query);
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

            //when sending json as query in case of company suggestions and city-comp radio buttons
            if (data.flag) {
                query_obj.flag = data.flag
            }
            // get timezone of user for newsletter
            if (data.time_zone) {
                query_obj["time_zone"] = data.time_zone;
            }
            if (socket.request.session.type) {
                query_obj["user_type"] = socket.request.session.type;
            }

            console.log("dataToSend dataToSend dataToSend \n\n" , query_obj);

             dataToSend = JSON.stringify(query_obj);
             console.log("===call for query :",qid);
             var job = gearman_client.submitJob(bot_chat_worker, dataToSend, background = true);


                 job.on("error", function(error){
                    console.log(error.message);
                 });


          });
        }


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
          console.log("received response from response_decider",data);
          //return;
          sid = data.sessionId;

          common.getOnlineIDs('normal',redisclient, data.user_id,data.response_text, getStore, function(err, sdata){
              if (err) {

              } else{
                console.log("called here", sdata);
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
                                    var notification = JSON.stringify({'msg' : data.response_text , 'redirectUrl' : ""});
                                    common.sendAndroidNotification(list.fcmId, {"heading":"New message","notification":notification }, false)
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

    socket.on("contexts_name_to_ui_processor", function(redis_data, session_id){
         //console.log("contexts=======>",redis_data.query_details.user_id, session_id)
		//io.to(session_id).emit("contexts_name_to_ui", {redis_data:redis_data, session_id:session_id});
        emitToAllSockets(session_id, redis_data.query_details.user_id, 'normal', {redis_data:redis_data, session_id:session_id}, "contexts_name_to_ui");

    });

      socket.on('remove_context_name', function(sId, context_name){
           //console.log("remove_context_name: ", sId);
          redisclient.get(sId, function(err, reply) {
              redis_data = reply;
              //console.log("====contexts: ", context_name)
              var redis_obj = JSON.parse(redis_data);
              if (redis_obj.hasOwnProperty(context_name)) {
                  redis_obj[context_name] = "";
              }
              if ( redis_obj.hasOwnProperty("company_name") && context_name == "company_name") {
				  //console.log("====contexts company removal:-=-=-=-=-=- ", context_name)
                  redis_obj.company_name = "";
                  redis_obj.company_dict = [];
                  redis_obj.fetched_data.person_profile = {};
                  redis_obj.fetched_data.key_people_dict = {};
                  redis_obj.person_name = "";
                  redis_obj.proactive_selected = [];
                  redis_obj.proactive_selected_person = [];
                  redis_obj.proactive_questions = {};

				  //console.log("redis_obj.company_name", redis_obj.company_name)
              }
              if ( redis_obj.hasOwnProperty("person_name") && context_name == "person_name") {
                  redis_obj.fetched_data.person_profile = {};
                  redis_obj.person_name = "";
                //   to delete person related proactive question
                  Object.keys(redis_obj.proactive_questions).map(function(key){
                      if (redis_obj.proactive_questions[key].attributes.json_type =="person_profile"){
                          delete redis_obj.proactive_questions[key]
                      }
                  })
                  redis_obj.proactive_selected_person = [];
              }

			  //console.log("\n\n\n after:::::::", redis_obj)
              redisclient.set(sId, JSON.stringify(redis_obj));
              emitToAllSockets(sId, redis_obj.query_details.user_id, 'normal', {redis_data:redis_obj, session_id:sId}, "contexts_name_to_ui");
          });
      });


      socket.on("platform_tab_data_bot", function(data){
          //  console.log("platform_tab_data_bot",data);
          dataToSend = JSON.stringify(data);
          gearman_client.submitJob(responder, dataToSend, background=true);

      });

      socket.on("bot_feedback_data_from_ui", function(data){
          // console.log("bot_feedback_data_from_ui",data);
		  if (socket.request.session.user_id){
			data['user_id'] = socket.request.session.user_id;
			data['socket_id'] = socket.id;
			dataToSend = JSON.stringify(data);
			gearman_client.submitJob(bot_feedback_data, dataToSend, background=true);
		  }

      });

      socket.on("responder_data", function(jsonContent){
          // console.log("responder_data",jsonContent);
          dataToSend = JSON.parse(jsonContent);
          sid = dataToSend.socket_id;
          io.to(sid).emit('resp_message_bot', dataToSend);

      });

      /*
      * this event added for update quary information from bot
      */
      socket.on("update_query_bot", function(data){
          // console.log("received response from response_decider" + data);
          if (!common.isEmpty(data)) {
            common.updateQuaryBot(data, getStore);
          }

      });


      /*
      * this event added for update log (answer) information from bot
      */
      socket.on("update_answer_bot", function(data){
          // console.log("received response from response_decider" + data);
          if (!common.isEmpty(data)) {
            common.updateAnswerLog(data, getStore);
          }

      });


  /** dashboard events starts here*-------------------------------------------------------------------------------------------*/
  socket.on('get_feedback_dashboard', function(data){
      var user_ids = [];

      common.getUserListBytype(data['type'],getStore,function(err, ids){
          if (err) {
			console.log("dashboard feedback error: ", err)
          } else {
              if (!common.isEmpty(ids)) {
                  data['userIds'] = ids;
                  data['socketId'] = socket.id;
                  if (data["feedbackOf"] && data["feedbackOf"] == "overall_feedback") {
                    console.log("filter2222" ,ids);
                     common.getOverallFeedback(getStore, data, function(err, fdata){
                         if (err) {
                             console.log("error in get overall feedback");
                         } else {

                             io.to(socket.id).emit("receive_feedback_dashboard",fdata);
                         }
                     });
                 } else {
                  var time_zone = data.timezone;
                  dataToSend = JSON.stringify(data);
                  var job = gearman_client.submitJob('feedback_dashboard', dataToSend, background = false);
                  job.on("data", function(data){
                     job.on("end", function(){
                       try {
                          data = JSON.parse(data);
                           //console.log("reply from feedback",data);
                          if (!common.isEmpty(data)) {
                              var socketId = data.socketId;
                              if (!common.isEmpty(data.data)) {
                                common.processFeedback(data,time_zone, getStore,function(err, final_obj){
                                    if (err) {
                                        console.log("error in feedback", err);
                                    } else{
                                        // console.log("final",final_obj);
                                        io.to(socketId).emit("receive_feedback_dashboard",final_obj);
                                    }
                                });
                              } else {
                                io.to(socketId).emit("receive_feedback_dashboard",{});
                              }

                              // console.log("data from feedback search",data);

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
                }
              } else {
                  io.to(socket.id).emit("receive_feedback_dashboard",{});
              }


          }
      });




  });
  socket.on('get_init_admin', function(data){
      var final_data  = {};
      var type = data.type;
      var t_zone = data.t_zone;
      //limit offset for start page
      console.log("===============",data);
      getStore.userDb.getActiveUserCount(type, function(err,data2){
          if (err) {
              console.log("error",err);
          } else{
              final_data['active_users'] = 0;
              if (data) {
                getStore.userDb.getTotalUserCount(type, function(err,data1){

                  if (data2.cnt && data1.cnt) {
		    var d = (parseInt(data2.cnt)/parseInt(data1.cnt)) * 100;
                    final_data['active_users'] = Math.round(d);
                  }
                  io.to(socket.id).emit("send_data_admin", final_data);
                })

              }

          }

      });
      getStore.userDb.getUniqueUserCount(type, function(err,data1){
          if (err) {
              console.log("error",err);
          } else{
              final_data['unique_users'] = 0;
              if (data1 && data1.cnt) {

                final_data['unique_users'] = data1.cnt;

              }
              io.to(socket.id).emit("send_data_admin", final_data);
          }

      });

      getStore.queryDb.getTotalFailedQuery(type,'Y', function(err,data2){
          if (err) {
              console.log("error",err);
          } else{
              final_data['failed_per'] = 0;
              if (data2) {
                getStore.queryDb.getTotalFailedQuery(type,'N', function(err,data1){

                  if (data2.cnt && data1.cnt) {
		    var d = 100 - ((parseInt(data2.cnt) / parseInt(data1.cnt)) * 100);
                    final_data['failed_per'] =  Math.round(d);
                  }
                  io.to(socket.id).emit("send_data_admin", final_data);
                });
              }

          }

      });
      common.getTopUsers(type, "bot", getStore,6,0, function(err,data){
          if (err) {
              console.log("error",err);
          } else{
              final_data['top_users_bot'] = {};
              if (!common.isEmpty(data)) {
                final_data['top_users_bot'] = data;
              }
                io.to(socket.id).emit("send_data_admin", final_data);

          }

      });

      common.getTopUsers(type,"platform", getStore,6,0, function(err,data){
          if (err) {
              console.log("error",err);
          } else{
              final_data['top_users_platform'] = {};
              if (!common.isEmpty(data)) {
                final_data['top_users_platform'] = data;
              }
                io.to(socket.id).emit("send_data_admin", final_data);

          }

      });

    //   common.getTopUsersSession(type, getStore,6,0, function(err,data){
    //       if (err) {
    //           console.log("error",err);
    //       } else{
      //
    //           if (!common.isEmpty(data)) {
    //               io.to(socket.id).emit("send_data_admin", {'top_users_based_session':data});
    //           } else {
    //             io.to(socket.id).emit("send_data_admin", {'top_users_based_session':{}});
    //           }
      //
    //       }
      //
    //   });
      common.getTopAccountSearch(type, "bot", getStore,6,0,'','','page', function(err,data){
          if (err) {
              console.log("error",err);
          } else{
              var final_account_data = {};
              if (!common.isEmpty(data)) {
                  final_account_data = data;
              }
              io.to(socket.id).emit("send_data_admin", {'top_account_searches_bot':final_account_data});
          }

      });

      common.getTopAccountSearch(type, "platform", getStore,6,0,'','','page', function(err,data){
          if (err) {
              console.log("error",err);
          } else{
              var final_account_data = {};
              if (!common.isEmpty(data)) {
                  final_account_data = data;
              }
              io.to(socket.id).emit("send_data_admin", {'top_account_searches_platform':final_account_data});
          }

      });

      common.getOnlineUsers("normal", getStore ,6,0,redisclient,t_zone, function(err,data){
          if (err) {
              console.log("error",err);
          } else{
            var final_online_data = {};
            // console.log("user datadatadata",data);
              if (!common.isEmpty(data)) {
                // console.log("+++++",data);
                final_online_data = data;
              }
              io.to(socket.id).emit("send_data_admin", {'online_users':final_online_data});

          }

      });
      common.getFailedQuery(type, getStore ,6,0,'','',t_zone,0 ,function(err,data){
          if (err) {
              console.log("error",err);
          } else{
            var final_failed_queries_data = {};
            final_failed_queries_data['failed_queries'] = {};
              if (!common.isEmpty(data)) {
                // console.log("+++++ffff",data);
                final_failed_queries_data['failed_queries'] = data;
              }
              io.to(socket.id).emit("send_data_admin", final_failed_queries_data);

          }

      });
      common.getDownloadLog(type, getStore ,6,0,'','',t_zone,0 ,function(err,data){
          if (err) {
              console.log("error",err);
          } else{
              var final_download_data = {};
              final_download_data['file_download'] = {};
              if (!common.isEmpty(data)) {
                // console.log("+++++ffff",data);
                final_download_data['file_download'] = data;
              }
              io.to(socket.id).emit("send_data_admin", final_download_data);

          }

      });


  });

  // event for get data for to account searches pages
  socket.on('get_topaccount_dashboard', function(filter){
    // console.log("filter",filter);
    common.getTopAccountSearch(filter.type, "bot", getStore,filter.limit,filter.offset,filter.fromDate,filter.toDate,"account", function(err,data){
        if (err) {
            console.log("error",err);
        } else{
            io.to(socket.id).emit("send_topaccount_dashboard", data);
        }

    });
  });



  // event for get data for to account searches pages
  socket.on('init_chat_page', function(data){

    var limit = data.limit ? data.limit : 10;
    var offset = data.offset ? data.offset : 0;
    var user_id = data.user_id;
    var t_zone = data.t_zone;
    var flag = data.flag;
    var name = data.name ? data.name : '';
    var time_stamp = data.time_stamp ? data.time_stamp : 0;
    console.log("============",data)
    // TODO: add selected user on top
    if (flag == "online") {
      common.getOnlineUsers("normal", getStore ,limit,offset,redisclient,t_zone, function(err,data){
          if (err) {
              console.log("error",err);
          } else{

                console.log("+++++online",data);
                 io.to(socket.id).emit("send_data_chat", {'online_users':data});

          }

      });
    } else if(flag == "all") {
      common.getAllUsers("normal", getStore,  name, limit,offset,redisclient,t_zone, function(err,data){
          if (err) {
              console.log("error",err);
          } else{

                console.log("+++++",data);
                 io.to(socket.id).emit("send_data_chat", {'online_users':data});

          }

      });
    }
    // if user_id present then get profile and chats
    if (user_id > 0) {
      console.log();
      if (time_stamp <= 0) {
        var input = {"userId":user_id,"socketId": socket.id,"flag":"by_userid"}
        dataToSend = JSON.stringify(input);
        var job = gearman_client.submitJob('feedback_dashboard', dataToSend, background = false);
        job.on("data", function(data){
           job.on("end", function(){
             try {
                data = JSON.parse(data);
                // console.log("reply from feedback dddd",data);
                if (!common.isEmpty(data)) {
                    var socketId = data.socketId;
                    if (!common.isEmpty(data.data)) {
                      common.processUserProfile(data,t_zone,user_id, getStore,function(err, final_obj){
                          if (err) {
                              console.log("error in profile", err);
                          } else{
                              console.log("final",final_obj);
                              io.to(socketId).emit("send_data_profile",{"profile_info":final_obj});
                          }
                      });
                    } else {
                      io.to(socketId).emit("send_data_profile",{"profile_info":{}});
                    }

                    // console.log("data from feedback search",data);

                } else {
                    io.to(socketId).emit("send_data_profile",{"profile_info":{}});
                }

             } catch (e) {
                console.log("error in parsing", e);
             }




         });
       });
        job.on("error", function(error){
           console.log(error.message);
        });
      }




      common.getChatLog('normal', getStore ,user_id,limit,time_stamp,t_zone, function(err,data){
          if (err) {
              console.log("error",err);
          } else{

                io.to(socket.id).emit("send_data_user_chat", {"user_chat":data});

          }

      });

    }

  });

  // event for get data for to failed_quries page
  socket.on('get_failed_query', function(filter){
    common.getFailedQuery('normal', getStore ,filter.limit,filter.offset,filter.fromDate,filter.toDate,filter.timezone,1 ,function(err,data){
        if (err) {
            console.log("error",err);
        } else{

              io.to(socket.id).emit("failed_query", data);


        }

    });
  });

  // event for get data for to download page
  socket.on('get_download_log', function(filter){
    common.getDownloadLog('normal', getStore ,filter.limit,filter.offset,filter.fromDate,filter.toDate,filter.timezone,1 ,function(err,data){
        if (err) {
            console.log("error",err);
        } else{

              io.to(socket.id).emit("download_log", data);

        }

    });
  });

  // event for get data for to download page
  socket.on('get_chat_log', function(filter){
     //console.log("filter",filter);
    var time_stamp = filter.timestamp ? filter.timestamp : 0;
    var limit = filter.limit ? filter.limit : 10;
    var offset = filter.offset ? filter.offset : 0;
    var t_zone = filter.timezone;
    if (socket.request.session.user_id) {
      var user_id = socket.request.session.user_id;
      common.getChatLog('normal', getStore ,user_id, limit, time_stamp, t_zone, function(err,data){
          if (err) {
              console.log("error",err);
          } else{

                io.to(socket.id).emit("send_chat_log", {"user_chat":data});
                 //console.log('++--', data);

          }

      });
    }

  });

  // event for get data for to download page
  socket.on('send_msg_to_bot_from_admin', function(data){
    var user_list = data.user_id ? data.user_id : 0;
    var qid = data.qid ? data.qid : 0;
    var t_zone = data.t_zone ? data.t_zone : 0;
    var comment = data.comment ? data.comment : 0;
    var params = {};
    if (qid > 0) {
        params = {"qid":qid, "answer":comment , "source": "admin"}
        common.updateAnswerLog(params, getStore);
    }
    var id = 0;
    if (socket.request.session.user_id) {
        id = socket.request.session.user_id;
    }
    //console.log("here only for user");
    var params = {"user_list":user_list, t_zone:t_zone, comment:comment, id: id, company_id: "", tab_name:"", type:"msg"}
    common.sendComments(params, getStore, redisclient,'normal',0,function(err, sdata){
      if (err) {
          console.log("error in sending notification", err);
      }
          sendNotificationBot(sdata, comment);
    });

  });

  //get profile Event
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
  // get calender event from outlook
  socket.on('tata_calender_resp', function(data){
    // console.log("from events",data);
    var email_ids = [];
    if (!common.isEmpty(data)) {
      for (var row in data) {
          email_ids.push(row);
      }
      getStore.userDb.getUserListByEmail(email_ids,function(err, udata){
        if (err) {
            console.log("error in get user email", err);
        } else {
          //console.log("udata ",udata);
          if(!common.isEmpty(udata)){
            var user_list = [];
            // for(var user in udata){
            //     user_list.push(user.id);
            // }
            for(var row in udata){
              //get heading and text
            var params = {comment:data[udata[row].emailId][0].response_text, id: 0, user_list:[udata[row].id], heading:data[udata[row].emailId][0].company_name }
            common.sendComments(params, getStore, redisclient, udata[row].type, 1,function(err, sdata){
                if (err) {
                    console.log("error in get user notification", err);
                } else {

                        // send notification to all users for wich notifiation is recieved

                          var final_list = [];
                          // if (!common.isEmpty(data[udata[row].emailId])) {
                          //     for (var i = 0; i < data[udata[row].emailId].length; i++) {
                          //       var final_obj = {};
                          //       final_obj['nid'] = 0;//not inserted still, saved after database call
                          //       final_obj['time'] = 0;
                          //       final_obj['notification'] = data[udata[row].emailId][i].response_text;
                          //       final_obj['heading'] = data[udata[row].emailId][i].company_name;
                          //       final_obj['flag'] = 'N';
                          //       final_list.push(final_obj);
                          //     }
                          common.getNotificationforUser(udata[row].type, getStore, udata[row].id, "Asia/Kolkata", 0, 0, true, function(err, ndata){

                            if (err) {
                                console.log("error in get notification", err);
                            } else{
                                   //console.log("data",ndata);
                              if (!common.isEmpty(ndata)) {

                                if (udata[row].type == 'normal') {
				                          for (var i = 0; i < ndata.data.length; i++) {
                                    if (udata[row].fcmId) {
                                      var notification = JSON.stringify({'msg' : ndata.data[i].notification , 'redirectUrl' : ""});
                                        //common.sendAndroidNotification(udata[row].fcmId, {"heading":ndata.data[i].heading,"notification": notification})
                                    }
                                    var send_data = {"notification_data":ndata.data[i], "type":"bot", user_id:udata[row].id }
                                    emitToAllSockets(null, udata[row].id, "normal", send_data, "resp_message_bot");
                                  }
                                } else {
                                  var send_data = {"notification_data":{"data":ndata.data}, user_id:udata[row].id, flag:1 }
                                  emitToAllSockets(null, udata[row].id, "analyst", send_data, "platform_notifications");

                                }
                                if (udata[row].deviceId) {
					console.log("=========device",ndata);
                                    emitToDevice(udata[row].deviceId, {"notification_data":ndata.data}, "device_notifications");
                                }

                                 //common.sendAndroidNotification(udata[row].fcmId, {"heading":"New message","notification":"test" })
                              }
                            }

                          });// function end




                } // end else

            }); // end sendcomments function
          }// end for

          } // end if

        } // end else

      }); // end getUserListByEmail function


    }

  });

  // get calender event from outlook
  socket.on('set_default_company', function(data){
      var socket_id = data.socket_id;
      // console.log("========>",data)
      delete data.socket_id
      io.to(socket_id).emit("set_company_platform", data);
  });
  // get calender event from outlook
  socket.on('tata_calender_renew_access_token', function(data){
      if (!common.isEmpty(data)) {
          if (data.refresh_token && data.access_token) {
              getRefershToken(data.refresh_token, function(err, refresh_token, access_token){
                 var error = false;
                  if (err) {
                      error = true;

                  } else {
                      error = false;
                  }
                  sendCallSyncAccessToken(data.access_token, data.refresh_token, data.email, err);
              });
          }
      }

  });

  socket.on('analyst_comment', function(data){
    //console.log("sasasasasas",socket.request.session.user_id);
    if (data && socket.request.session.user_id) {
      data['userId'] = socket.request.session.user_id;
      getStore.logDb.getAnalystPointOfView(data, function(err,vdata){
          if (err) {
            console.log("error in get analyst point of view",err);
          } else {
              if (!common.isEmpty(vdata)) {
                  getStore.logDb.UpdateAnalystPointOfView(data, function(err, data){});
              } else {
                  getStore.logDb.setAnalystPointOfView(data, function(err, data){});
              }
          }
      });
    }
  });


 // send call to merge ppts
  socket.on("download_selected_ppt", function(data) {
    // console.log("----------------", data);
    if (socket.request.session.user_id) {
        var user_id = socket.request.session.user_id;
        var final_data = {};
        final_data['user_id'] = user_id;
        final_data['file_name'] = "test";// TODO: get it from user i.e. user
        final_data['data'] = [];
        if (!common.isEmpty(data)) {

            for (var row in data) {
                for (var sub_row in data[row]) {
                  var tmp_obj = {};
                  tmp_obj["file_path"] = sub_row;
                  tmp_obj["s_no"] = data[row][sub_row];
                  final_data['data'].push(tmp_obj);
                }


            }
            sendCallToPptMerger(final_data);
        }
    }
  });

  // send call to merge ppts
   socket.on("download_merged_ppt", function(data) {
     if (!common.isEmpty(data)) {
        emitToAllSockets(null, data.user_id, "normal", data, "download_selected_ppt_bot");
     }
   });

 //send sharepoint feedback data
  socket.on('get_sharepoint_feedbak_bot', function(data){
      console.log("in get ppt platform")
      // console.log("data on profile = ",data);
      if(socket.request.session.user_id){
        var date = new Date();
        var input_timestamp = date.getTime();
        var user_id = socket.request.session.user_id;
        data['user_id'] = user_id;
        var job;
        dataToSend = JSON.stringify(data);
        console.log("Gearman Call to Bot feebback at ",bot_feedback_data, " with data ",dataToSend);
        job = gearman_client.submitJob(bot_feedback_data, dataToSend, background = true);
             job.on("error", function(error){
                console.log(error.message);
             });
      }
  });

  /* ==================================== Device events started ===============*/
// get connected event of divice
  socket.on("connect_device", function(data) {

    data  = JSON.parse(data);
    console.log('socket.io device connect',data.GUID);
    socket.join("device"+data.GUID);

      common.setOnlineDevices(data.GUID,socket.id,0, redisclient, function(err,sdata){
          if (err) {
              console.log("error in device socket store");
          } else {
            io.to(socket.id).emit("device_ack",{"status":"recieved"});
           //setInterval(function(){ sendRandomNot(data.GUID) }, 10000);
          }
      });

  });

  socket.on("requset_ramdom_notification", function(data) {
      setTimeout(function(){ sendRandomNot(data.GUID) }, 500);

  });

  socket.on("web_notification_readreceipt", function(data) {
      var user_id = socket.request.session.user_id;
      if (data.nid && user_id) {
        getStore.logDb.updateNotificationforUser({flag:'Y',uids:[user_id], nid:data.nid},function(err, data){
           if (err) {
               console.log("error in read reciept");
           } else {

           }
        });
      }
  });


  socket.on("device_readreceipt", function(data) {
      // common.setOnlineDevices(data.GUID,socket.id,0, redisclient, function(err,data){
      //     if (err) {
      //         console.log("error in device socket store");
      //     }
      // });
      console.log("read rrrr");
     if (data.guid && data.nid) {
       getStore.userDb.getUserListByDevice(data.guid, true,function(err,udata){
           if (err) {
               console.log("error in device socket store");
           } else {
               if (!common.isEmpty(udata)) {
                   for (var i = 0; i < udata.length; i++) {
                        var id = udata[i].id;
                        getStore.logDb.updateNotificationforUser({flag:'Y',uids:[id], nid:data.nid},function(err, data){
                           if (err) {
                               console.log("error in read reciept");
                           } else {

                           }
                        });
                   }
               }
           }
       });
     }


  });


  //set overall feedback
 socket.on('set_ovarall_feedback', function(data){
     if (socket.request.session && socket.request.session.user_id) {
       data['userId'] = socket.request.session.user_id;
       data['sessionId'] = socket.request.session.id;
       getStore.queryDb.setOverallFeedback(data,function(err, sdata) {
           if (err) {
               console.log("error in set overall feedback");
           }
       });
     }
 });

 socket.on('company_details_accenture', function(dataToNode){
   if (dataToNode) {
	  dataToNode = JSON.parse(dataToNode);
     var socket_id = dataToNode.sId;
     if (dataToNode['company_id']) {
          getStore.logDb.getAnalystPointOfView(dataToNode['company_id'], function(err, vdata){
                  if (err) {
                      console.log("error in get view");

                  } else {
                      if (vdata) {
                          dataToNode['point_of_view'] = vdata;
                      }
                  }
                  io.to(socket_id).emit("tata_company_overview_crisil", dataToNode);
          });
     }

   }
 });

 socket.on('platform_sharepont', function(dataToNode){
   if (dataToNode && dataToNode.data) {
     var socket_id = dataToNode.sId;
      io.to(socket_id).emit("tata_sharepoint_to_platform",dataToNode);
   }

 });
 socket.on('get_newsletter', function(data){
    var param = {name:data.name, limit:data.limit, offset:data.offset, timezone: data.timezone};
    common.getnewsleterwithuser(param, getStore, function(err, ndata){
        if (err) {
            console.log("error in get newsletter", err);
        } else {
            // console.log("nnnnn", ndata);
          if (!common.isEmpty(ndata)) {
              getStore.newsletterDb.getNewsletterCount(param, function(err, count){
                if (err) {
                    console.log("error in get newsletter", err);
                } else {
                    var send_data = {data:ndata, count:count.count}
                    io.to(socket.id).emit('newsletter_list', send_data);
               }
            });
          } else {
            var send_data = {data:ndata, count:0}
            io.to(socket.id).emit('newsletter_list', send_data);
          }
        }
    });
 });


 socket.on('setfreshcount_newsletter', function(data){
    var param = {};
    param['id'] = data.news_id;
    getStore.newsletterDb.updateNewsletterFreshCount(param, function(err, udata){
         if (err) {
            console.log("error in set Fresh Count Newsletter", err);
        }
    });

 });


 socket.on("get_news_by_id",function(data){
   var param = {name:"", id: data.id};
   var final_data = {};
   getStore.newsletterDb.getNewsletter(param, function(err, ndata){
       if (err) {
           console.log("error in get newsletter", err);
       } else {
          if (!common.isEmpty(ndata)) {
            getStore.newsletterDb.getUserForNotification({id:data.id}, function(err, udata){
              if (err) {
                  console.log("error in get newsletter", err);
              } else {
                  if (!common.isEmpty(udata)) {
                    getStore.newsletterDb.getCompanyForNotification({id:data.id}, function(err, cdata){
                      if (err) {
                          console.log("error in get newsletter", err);
                      } else {

                          if (!common.isEmpty(udata)) {
                            console.log("==========",udata);
                            final_data['newsletter'] = ndata[0];
                            final_data['udata'] = udata;
                            final_data['cdata'] = cdata;

                            io.to(socket.id).emit("send_news_by_id",final_data);
                          }
                      }
                  });


              }
            }
            });
          }
       }
    });
 });
 socket.on('send_addrs_list', function(dataToNode){
   if (dataToNode) {
     dataToNode = JSON.stringify(dataToNode);
      job = gearman_client.submitJob("tata_geographic_address", dataToNode, background = true);


           job.on("end", function(){

           job.on("error", function(error){
              console.log(error.message);
           });

         });
   }

 });

 socket.on("set_newsletter", function(data){
   if (!common.isEmpty(data)) {
     var company_list = [];
     var company_ids = [];
     var user_list = [];
     for (var i = 0; i < data.company_list.length; i++) {
       company_list.push({id: data.company_list[i].id, name:  data.company_list[i].company_name});
       company_ids.push(data.company_list[i].id);
     }
     // for (var i = 0; i < data.user_list.length; i++) {
     //   user_list.push(data.user_list[i].emailid);
     // }
     user_list = data.user_list;
      var param = {"time": data.time, "name":data.title, comp_list: company_list, user_list:user_list, timezone : data.timezone, frequency : data.frequency};
       getStore.newsletterDb.setNewsletter(param, function(err, ndata){
          if (err) {
              console.log("error in set Newsletter", err);
              io.to(socket.id).emit("status_msg", {"type": "insert", "status": false});
          } else {
            var data_to_send = {"operation":"create_newsletter","company_ids":company_ids,"recipient_id":user_list ,"channel" : ["analyst_newsletter"], "newsletter_id":ndata,timezone: data.timezone, "frequency": data.frequency, "time": data.time, socket_id: socket.id};
            saveNews(data_to_send);
            io.to(socket.id).emit("status_msg", {"type": "insert", "status": true});
          }
       });
  }
 });

 socket.on("save_news", function(data){
   var data_to_send = {"operation":data.operation, "newsletter_id":data.newsletter_id, socket_id: socket.id};
   data_to_send["company_news"] = [{
     "category":data.category,
     "news_id":data.id,
     "headline":data.heading,
     "snippet":data.description,
     "link":data.link,
     "company_domain":data.image_url
   }];

   saveNews(data_to_send);
   if (data.id) {
     io.to(socket.id).emit("status_msg", {"type": "news_insert", "status": false});
   } else {
     io.to(socket.id).emit("status_msg", {"type": "news_insert", "status": true});

   }
 });

 socket.on("get_newslist", function(data){
   var data_to_send = {"operation":"fetch_news", "newsletter_id":data.newsletter_id, category : data.category, limit:data.limit, offset:data.offset, socket_id: socket.id, search_by: data.name};
   saveNews(data_to_send);
 });
 socket.on("preview_newsletter", function(data){
   var data_to_send = {"operation":data.operation, "newsletter_id":data.newsletter_id, category : data.category,news_ids: data.news_ids, socket_id: socket.id};
   saveNews(data_to_send);
 });
 socket.on("send_final_news", function(data){
   var param = {name:"", id: data.newsletter_id};
   getStore.newsletterDb.getNewsletter(param, function(err, ndata){
       if (err) {
           console.log("error in get newsletter", err);
       } else {
          if (!common.isEmpty(ndata)) {
              var data_to_send = {"operation":"send_news", "newsletter_id":data.newsletter_id, "time": ndata[0].time, socket_id: socket.id};
              saveNews(data_to_send);
          }
       }
    });
 });

 socket.on("update_newsletter", function(data){
    if (!common.isEmpty(data)) {
      // console.log("===============", data);
        if (data.flag && data.flag == 'delete') {
          // console.log("fdghfghfgfgfghfh");
          getStore.newsletterDb.deleteNewsletter({id:data.id}, function(err, ddata){
             if (err) {
                 console.log("error in set Newsletter", err);
                 io.to(socket.id).emit("status_msg", {"type": "delete", "status": false});
             } else {
                var data_to_send = {"operation":"newsletter_status", "newsletter_id":data.id, socket_id: socket.id, status:"delete"};
            saveNews(data_to_send);
               io.to(socket.id).emit("status_msg", {"type": "delete", "status": true});
             }
          });
        } else if (data.flag && data.flag == 'update') {

               if (!common.isEmpty(data)) {
                 var company_list = [];
                 var user_list = [];
                 var company_ids = [];
                 for (var i = 0; i < data.company_list.length; i++) {
                   company_list.push({id: data.company_list[i].id, name:  data.company_list[i].company_name});
                   company_ids.push(data.company_list[i].id);
                 }

                 user_list = data.user_list;
                  var param = {"time": data.time, "name":data.title, comp_list: company_list, user_list:user_list, id:data.id, timezone : data.timezone, frequency: data.frequency};
                   getStore.newsletterDb.updateNewsletter(param, function(err, udata){
                      if (err) {
                          console.log("error in set Newsletter", err);
                          io.to(socket.id).emit("status_msg", {"type": "update", "status": false});
                      } else {
                        var data_to_send = {"operation":"create_newsletter","company_ids":company_ids,"recipient_id":user_list, timezone : data.timezone, frequency: data.frequency ,"time": data.time, "channel" : ["analyst_newsletter"], "newsletter_id":data.id, socket_id: socket.id};
                        saveNews(data_to_send);
                        io.to(socket.id).emit("status_msg", {"type": "update", "status": true});
                      }
                   });
              }


        }
    }
 });

 socket.on("activeDeactive_newsletter", function(data){
    var param = {};
    param['id'] = data.newsletter_id;
    param['status'] = data.status == 'active' ? 'Y' : 'N';
    getStore.newsletterDb.updateNewsletterStatus(param, function(err, udata){

         if (err) {
            console.log("error in set Newsletter", err);
            io.to(socket.id).emit("status_msg", {"type": "update", "status": false});
        } else {
          var data_to_send = {"operation":"newsletter_status", "newsletter_id":data.newsletter_id, socket_id: socket.id, status : data.status};
            saveNews(data_to_send);
          io.to(socket.id).emit("status_msg", {"type": "update", "status": true});
        }

    });

 });

 socket.on("preview_last_newsletter", function(data){
   var data_to_send = {"operation":"preview_last_newsletter", "newsletter_id":data.newsletter_id, socket_id: socket.id};
   saveNews(data_to_send);
 });
 socket.on("get_newslist_refresh", function(data){
   var data_to_send = {"operation":"create_fetch_newsletter", "newsletter_id":data.newsletter_id, socket_id: socket.id};
   saveNews(data_to_send);
 });
  socket.on("moveNewsToCategory", function(data){

    var data_to_send = {"operation":"move_news", "newsletter_id":data.newsletter_id, "news_id":data.newsId, category : data.categoryName, socket_id: socket.id};
    saveNews(data_to_send);
  });

  socket.on('display_help', function(data){
   if (data.help_flag && socket.request.session.user_id) {
   emitToAllSockets(null, socket.request.session.user_id, socket.request.session.type, data, "help_show");
   }

 });

socket.on('main_category_change', function(data){

  console.log("called here", data);
   if (data.selected_val && data.ID) {
   data['socket_id'] = socket.id;

    sendCallToHeatmap(data);
   }

 });


 socket.on('updated_subscribed_companies', function(data){
    console.log("here for profile", data);
    if (data.subscribed_company_ids && data.user_id) {
     sendCallToUserProfile(data);
    }
  });

});
});

function sendRandomNot(id){
  var final_list = [];
  for (var i = 0; i < 3; i++) {
        var final_obj = {};
        final_obj['nid'] = 0;//not inserted still, saved after database call
        final_obj['time'] = "1:00 PM";
        final_obj['notification'] = "Hi! I see that you have a meeting coming up at 05:30 PM on 27-September with Rediff.com India. \r\n\r\n Would you like some information on the same?";
        final_obj['heading'] = "Rediff.com India";
        final_obj['flag'] = 'N';
	var image_array = ['https://logo.clearbit.com/inmarsat.com', 'https://logo.clearbit.com/paytm.com', 'https://logo.clearbit.com/accenture.com', 'https://logo.clearbit.com/alibaba.com', 'https://logo.clearbit.com/apple.com', 'https://logo-core.clearbit.com/tcs.com', 'https://logo-core.clearbit.com/hp.com']
var item = image_array[Math.floor(Math.random()*image_array.length)];
var comp = ["YWNjZW50dXJlIHBsY19faXJlbGFuZA%3D%3D","b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E%3D","dGF0YSBzdGVlbCBncm91cF9tdW1iYWlfaW5kaWE%3D", "c3ltZW50ZWMgbGltaXRlZF9f"]
var comp_id = comp[Math.floor(Math.random()*comp.length)];
        final_obj['image_url'] = item;
	final_obj['redirect_url'] = 'http://35.230.19.148:7054/device?guid='+id+'&companyId='+comp_id+'&tabName=overview'; final_list.push(final_obj);
	emitToDevice(id, {"notification_data":[final_obj]}, "device_notifications");
        //console.log("==========================",final_obj)
      }
   //console.log("yyyyyyyy", final_list);
}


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
