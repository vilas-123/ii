'use_strict'
/*this is module for mysql operations*/
var mysql = require('mysql');
var debug_log = require('debug')('db_lib:log');
var debug_error = require('debug')('express-mysql-session:error');

module.exports = function(connection) {

      this.connection = connection;
      var getquery = function(sql, params, cbf, type){
        type = type || "";
        connection.query(sql, params, function(error, rows) {
          console.log("-----",sql,params);
          if (error) {
            // console.log('this.sql', this.sql); //command/query
            console.log("failed in db",error);
          }
          var session;
          try {
            if (type == "insert") {
                session = rows;
            } else{
                console.log(rows);
                var session = rows ? rows : null;
            }

          } catch (error) {
            debug_error(error);
            return cbf(new Error('Failed to parse data for session: '));
          }
          cbf(null, session);
      });
    };
    var getResult = function(sql, params, flag, cb){
      getquery(sql, params, function(err, data){
           if(err){
             cb(err,null);
           } else {
               try {
                    if (flag) {
                        cb(null,data[0]);
                    } else {
                        cb(null,data);
                    }

               } catch (e) {
                    console.log(e);
                    cb(new Error("no recoed found"),null);
               }

           }
      });
    };
      /*user related queries*/
      this.userDb = {
        getSession : function(session_id, cb) {

            var sql = 'SELECT ?? AS data FROM ?? WHERE ?? = ? LIMIT 1';

            var params = [
              "session_id",
              "sessions",
              "session_id",
              session_id
            ];

            getquery(sql, params, function(err, data){
                 if(err){
                   cb(err,null);
                 } else {
                     try {
                          var row = data[0] ? data[0] : null;
                          cb(null,row);
                     } catch (e) {
                          cb(new Error("failed to parse data"),null);
                     }

                 }
            });
          },
          // check authentication
          checkAuth : function(userId, password, cb) {

              var sql = 'SELECT ?? FROM ?? WHERE ?? = ? AND ?? = ? LIMIT 1';

              var params = [
                    "userId",
                    "AdminLoginDb",
                    "userId",
                    userId,
                    "password",
                    password,
              ];
              console.log(params);
              getResult(sql, params,1, cb);

            },
            // check authentication for user
            checkAuthUser : function(username, password, cb) {

                var sql = 'SELECT ??,?? FROM ?? WHERE ?? = ? AND ?? = ? LIMIT 1';

                var params = [
                      "id",
                      "type",
                      "userDb",
                      "username",
                      username,
                      "password",
                      password,
                ];


              getResult(sql, params, 1, cb);
              },


              // get user list by type
              getUserListBytype : function(type, cb) {

                  var sql = 'SELECT ?? FROM ?? WHERE ?? = ?';

                  var params = [
                        "id",
                        "userDb",
                        "type",
                        type,

                  ];
                  getResult(sql, params, 0, cb);

                },
                // get userDeatils by id
                getUserListById : function(Ids, cb) {

                    var sql = 'SELECT ??, CONCAT(userDb.firstName,\' \',userDb.lastName) as name FROM ?? WHERE ?? IN (?)';

                    var params = [
                          "id",
                          "userDb",
                          "id",
                          Ids,
                    ];
                    getResult(sql, params, 0, cb);

                  },


          /*store start timestamp to session*/
          setSessionLog : function(data, cb) {


              var starttime;
              starttime = Date.now() ;
              if (!(starttime instanceof Date)) {
                starttime = new Date(starttime);
              }
              starttime = Math.round(starttime.getTime() / 1000);

              var sql = 'INSERT INTO ?? (??, ??, ??, ??) VALUES (?, ?, ?, ?) ON DUPLICATE KEY UPDATE ?? = VALUES(??)';

              var params = [
                "user_session",
                "user_id",
                "session_id",
                "start_time",
                "end_time",
                data.user_id,
                data.session_id,
                starttime,
                starttime,
                "end_time",
                "end_time",

              ];
              getquery(sql, params, function(err, data){
                   if(err){
                      return cb && cb(error);
                   }
                   cb && cb();
              });

          },
          /*update session log*/
          updateSessionLog : function(data, cb) {

          		var end_time;
          		end_time = Date.now() ;
              if (!(end_time instanceof Date)) {
          			end_time = new Date(end_time);
          		}
              end_time = Math.round(end_time.getTime() / 1000);
              var sql = 'UPDATE ?? SET ?? = ? WHERE ?? = ? AND ?? = ? LIMIT 1';

          		var params = [
          			"user_session",
          			"end_time",
                end_time,
          			"session_id",
                data.session_id,
          			"user_id",
          			data.user_id,
          		];

              getquery(sql, params, function(err, data){
                   if(err){
                      return cb && cb(error);
                   }
                   cb && cb();
              });
        	},
          /*get top users on session*/
          getTopUsersOnSession : function(data, cb) {

            var sql = 'SELECT user_id,CONCAT(userDb.firstName,\' \',userDb.lastName) as name,max(end_time - start_time) as d FROM `user_session`, `userDb` WHERE `userDb.id` = `user_session.user_id` AND `userDb.type` = ? group by user_id order by d desc LIMIT ?';

            var params = [
                  data.type,
                  data.limit,
            ];
            console.log(params);

            getquery(sql, params, function(err, data){
                 if(err){
                   cb(err,null);
                 } else {
                     try {
                          cb(null,data);
                     } catch (e) {
                          cb(new Error("failed to authenticate"),null);
                     }
                 }
            });
          }
      }


      /**/
      this.queryDb = {
          setQuery: function(data,type,cb){
            switch (type) {
              case "platformInsert":
                  var sql = 'INSERT INTO ?? (??, ??, ??, ??) VALUES (?, ?, ?, ?)';
                  var params = [ "queryDb", "channel", "company", "sessionId", "userId", data.channel, data.company, data.sessionId, data.userId ];
                break;
              case "botInsert":
                    var sql = 'INSERT INTO ?? (??, ??, ??, ??) VALUES (?, ?, ?, ?)';
                    var params = [ "queryDb", "channel", "query", "sessionId", "userId", data.channel, data.query, data.sessionId, data.userId ];
                break;
              default:

            }
            getquery(sql, params, function(err, data){
                 if(err){
                    return cb && cb(error);
                 }
                 cb && cb(null, data.insertId);
            },"insert");
          },
          updateQuery: function(data,cb){

            var sql = 'UPDATE ?? SET ?? = ?, ?? = ?  WHERE ?? = ? AND ?? = ? LIMIT 1';

            var params = [
              "queryDb",
              "company",
              data.company,
              "flag",
              data.flag,
              "sessionId",
              data.session_id,
              "userId",
              data.user_id,
            ];

            getquery(sql, params, function(err, data){
                 if(err){
                    return cb && cb(error);
                 }
                 cb && cb();
            });

          }

      }


}
