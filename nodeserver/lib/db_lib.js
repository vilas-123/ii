'use_strict'
/*this is module for mysql operations*/
var mysql = require('mysql');
var debug_log = require('debug')('db_lib:log');
var debug_error = require('debug')('express-mysql-session:error');

module.exports = function(connection) {

      this.connection = connection;
      var getquery = function(sql, params, cbf){
        connection.query(sql, params, function(error, rows) {
          console.log("-----",sql,params);
          if (error) {
            // console.log('this.sql', this.sql); //command/query
            console.log("failed in db",error);
          }

          try {

            var session = rows[0] ? rows[0] : null;
          } catch (error) {
            debug_error(error);
            return cbf(new Error('Failed to parse data for session: '));
          }
          cbf(null, session);
      });
    };
      /*user related queries*/
      this.userDb = {
        getSession : function(session_id, cb) {

            var sql = 'SELECT ?? AS data FROM ?? LIMIT 1';

            var params = [
              "data",
              "sessions",
            ];

            getquery(sql, params, function(err, data){
                 if(err){
                   cb(err,null);
                 } else {
                     try {
                          data = JSON.parse(data);
                          cb(null,data);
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
            },
          /*store start timestamp to session*/
          setSessionLog : function(data, cb) {

              var starttime;
              starttime = Date.now() ;
              if (!(starttime instanceof Date)) {
                starttime = new Date(starttime);
              }
              starttime = Math.round(starttime.getTime() / 1000);
              var sql = 'INSERT INTO ?? (??, ??, ??, ??) VALUES (?, ?, ?, ?)';

              var params = [
                "user_session",
                "user_id",
                "session_id",
                "start_time",
                "end_time",
                data.user_id,
                data.session_id,
                starttime,
                starttime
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
          /*update session log*/
          getTopUsersOnSession : function(data, cb) {


            var sql = 'SELECT ??,  FROM ?? WHERE ?? = ? AND ?? = ? LIMIT 1';
            // SELECT user_id,max(end_time - start_time) as d FROM `user_session` group by user_id order by d desc

            var params = [
                  "userId",
                  "AdminLoginDb",
                  "userId",
                  userId,
                  "password",
                  password,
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
          setQuery: function(data,cb){

            var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??, ??) VALUES (?, ?, ?, ?, ?, ?)';

            var params = [
              "queryDb",
              "query",
              "channel",
              "company",
              "sessionId",
              "userId",
              data.query,
              data.channel,
              data.company,
              data.session_id,
              data.user_id
            ];
            getquery(sql, params, function(err, data){
                 if(err){
                    return cb && cb(error);
                 }
                 cb && cb(null, data.insertId);
            });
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
