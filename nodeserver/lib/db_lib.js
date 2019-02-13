'use_strict'
/*this is module for mysql operations*/
var mysql = require('mysql');
var moment = require('moment');
var debug_log = require('debug')('db_lib:log');
var debug_error = require('debug')('express-mysql-session:error');

module.exports = function(connection) {

      this.connection = connection;
      var getquery = function(sql, params, cbf, type){
        type = type || "";
        connection.query(sql, params, function(error, rows) {
          // console.log("-----",this.sql);
          if (error) {
            // console.log('this.sql', this.sql); //command/query
            console.log("failed in db",error, this.sql);
          }
          var session;
          try {
            if (type == "insert") {
                session = rows;
            } else{
                // console.log(rows);
                var session = rows ? rows : null;
            }

          } catch (error) {
            debug_error(error);
            return cbf(new Error('Failed to parse data for session: '));
          }
          cbf(null, session);
      });
    };

    // insert newsletter userdb mapping
    function insertMapping(){
      db.query(del_user_sql,[params_data.id],function(err) {
        var values = [];
        // add users to newsletter
        for (var i = 0; i < data.user_list.length; i++) {
               values.push([rows, parseInt(data.user_list[i])]);
        }
        var sub_sql = 'INSERT INTO newsletter_userDb (newsletterId, userId) VALUES ?';

        db.query(sub_sql, values ,function(err) {
            return next(err);
        });
      });
    }


    /**
     * Convenience wrapper for database connection in a transaction
    */
    function inTransaction(pool, body, callback) {
        withConnection(pool, function(db, done) {

            db.beginTransaction(function(err) {
                debug_log(err);
                if (err) return done(err);

                body(db, finished)
            })

            // Commit or rollback transaction, then proxy callback
            function finished(err) {
                var context = this;
                var args = arguments;

                if (err) {
                  debug_log("innnn",err)
                    if (err == 'rollback') {
                        args[0] = err = null;
                    }
                    db.rollback(function() { done.apply(context, args) });
                } else {
                    db.commit(function(err) {
                        args[0] = err;
                        done.apply(context, args)
                    })
                }
            }
        }, callback)
    }

    /**
     * Convenience wrapper for database connection from pool
     */
    function withConnection(pool, body, callback) {
        pool.getConnection(function(err, db) {
          debug_log("===============",err);

            if (err) return callback(err);

            body(db, finished);

            function finished() {
                //db.release();

                callback.apply(this, arguments);
            }
        })
    }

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
            console.log("params=========",session_id);
            if (!session_id) {
                return  cb(null,0);
            }
            var params = [
              "data",
              "sessions",
              "session_id",
              session_id
            ];

            connection.query(sql, params, function(err, rows){
                 if(err){
                   cb(err,null);
                 } else {
                   if (rows) {
                     try {
                          //console.log("roowwws",JSON.parse(rows[0].data));
                          var session = rows[0] ? JSON.parse(rows[0].data) : null;
                          cb(null,session);
                     } catch (e) {
                          cb(new Error("failed to parse data"),null);
                     }
                   }


                 }
            });
          },
          // check authentication
          checkAuth : function(userId, password, cb) {

              var sql = 'SELECT ??, ?? FROM ?? WHERE ?? = ? AND ?? = ? LIMIT 1';

              var params = [
                    "userId",
                    "id",
                    "AdminLoginDb",
                    "userId",
                    userId,
                    "password",
                    password,
              ];
              // console.log(params);
              getResult(sql, params,1, cb);

            },

            // check authentication
            checktype : function(email, cb) {

                var sql = 'SELECT ?? FROM analystMappingDb WHERE ?? = ? LIMIT 1';

                var params = [
                      "Emailid",
                      "Emailid",
                      email,
                ];
                // console.log(params);
                getResult(sql, params,1, cb);

              },

              // check authentication
              setUser : function(type, email, name , uid, cb) {
                // added for register device for user
                if (uid && uid.length) {
                  var sql = 'INSERT INTO userDb (??, ??, ??, ??) VALUES (?, ?, ?, ?)';
                  if (type == "normal") {
                   	if(uid[0] == 'mobile')
			{
			 var params = [
                          "firstName",
                          "emailId",
                          "type",
                          "fcmId",
                          name,
                          email,
                          type,
                          uid[1]

                        ];
                     } else if(uid[0] == 'mobileios') {
			var params = [
                          "firstName",
                          "emailId",
                          "type",
                          "iosfcmId",
                          name,
                          email,
                          type,
                          uid[1]

                        ];

		     } else if(uid[0] == "web"){
				 var params = [
                          "firstName",
                          "emailId",
                          "type",
                          "deviceId",
                          name,
                          email,
                          type,
                          uid[1]

                    ];

			}
                  } else {
                    var params = [
                          "firstName",
                          "emailId",
                          "type",
                          "deviceId",
                          name,
                          email,
                          type,
                          uid[1]

                    ];
                  }

                } else {
                  var sql = 'INSERT INTO userDb (??, ??, ??) VALUES (?, ?, ?)';

                  var params = [
                        "firstName",
                        "emailId",
                        "type",
                        name,
                        email,
                        type
                  ];
                }

                  // console.log(params);
                  getquery(sql, params, function(err, data){
                       if(err){
                          return cb && cb(error);
                       }
                       cb && cb(null, data.insertId);
                  },"insert");

                },
            // check authentication for user
            checkAuthUser : function(email, cb) {

                var sql = 'SELECT ??,??,?? FROM ?? WHERE ?? = ? LIMIT 1';

                var params = [
                      "id",
                      "type",
                      "firstName",
                      "userDb",
                      "emailId",
                      email,

                ];
              getResult(sql, params, 1, cb);
              },
              updateUser : function(data, cb) {


                  end_time = moment().utc().unix();
                  var sql = 'UPDATE ?? SET ?? = ? WHERE ?? = ? LIMIT 1';
                  if (data.uid[0] == "mobile") {
                    var params = [
                      "userDb",
                      "fcmId",
                      data.uid[1],
                      "id",
                      data.id

                    ];
                  } else if (data.uid[0] == "mobileios") {
                    var params = [
                      "userDb",
                      "iosfcmId",
                      data.uid[1],
                      "id",
                      data.id

                    ];
                  } else {
                     if(data.uid[0] == 'mapping') {
		        data.uid[1] = '';
		     }
                    var params = [
                      "userDb",
                      "deviceId",
                      data.uid[1],
                      "id",
                      data.id

                    ];
                  }


                getResult(sql, params,0, cb);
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

                getActiveUserCount : function(type, cb) {

                    var sql = 'select COUNT(*) as cnt from (select COUNT(id) FROM user_session WHERE start_time >= ? AND start_time <= ?  GROUP BY user_id HAVING COUNT(user_id)>1) AS X ';
                      var from_ts = moment.utc(moment().utc().startOf('month').format("D/M/YYYY"), "D/M/YYYY").unix();
                    //get the timestamp till the day
                    var to_ts = moment.utc(moment().utc().endOf('month').format("D/M/YYYY") + " 11.59 PM", "D/M/YYYY h.m a").unix();
                    var params = [
                          from_ts,
                          to_ts
                    ];
                    getResult(sql, params, 1, cb);

                },
                getTotalUserCount : function(type, cb) {

                    var sql = 'SELECT COUNT(DISTINCT(user_id)) as cnt FROM user_session where start_time >= ? and start_time <= ?';
                      var from_ts = moment.utc(moment().utc().startOf('month').format("D/M/YYYY"), "D/M/YYYY").unix();
                    //get the timestamp till the day
                    var to_ts = moment.utc(moment().utc().endOf('month').format("D/M/YYYY") + " 11.59 PM", "D/M/YYYY h.m a").unix();
                    var params = [
                          from_ts,
                          to_ts
                    ];
                    getResult(sql, params, 1, cb);

                  },

                  getUniqueUserCount : function(type, cb) {

                      var sql = ' SELECT COUNT(id) as cnt FROM `userDb` WHERE UNIX_TIMESTAMP(insert_time) >= ? AND UNIX_TIMESTAMP(insert_time) <= ?';
                        var from_ts = moment.utc(moment().utc().startOf('month').format("D/M/YYYY"), "D/M/YYYY").unix();
                      //get the timestamp till the day
                      var to_ts = moment.utc(moment().utc().endOf('month').format("D/M/YYYY") + " 11.59 PM", "D/M/YYYY h.m a").unix();
                      var params = [
                            from_ts,
                            to_ts
                      ];
                      getResult(sql, params, 1, cb);

                    },

                // get userDeatils by id
                getUserListById : function(Ids,flag, cb) {

                      var sql = 'SELECT ??, CONCAT(userDb.firstName) as name, type, deviceId, fcmId FROM ?? WHERE ?? IN (?)';
                      var params = [
                            "id",
                            "userDb",
                            "id",
                            Ids,
                      ];

                    getResult(sql, params, 0, cb);

                  },

                  // get userDeatils by id
                  getUserListByEmail : function(email, cb) {

                        var sql = 'SELECT ??, CONCAT(userDb.firstName) as name, type, emailId, deviceId, fcmId FROM ?? WHERE ?? IN(?)';
                        var params = [
                              "id",
                              "userDb",
                              "emailId",
                              email,
                        ];

                      getResult(sql, params, 0, cb);

                    },

                  // get userDeatils by id
                  getUserList : function(data, cb) {

                      var sql = 'SELECT ??, CONCAT(userDb.firstName) as name, type FROM ?? WHERE type = ?';
                      var params = ["id", "userDb", data.type ];
                      if (data.name) {
                          sql += ' AND (firstName LIKE ? OR lastName LIKE ?) ';
                          params.push('%'+data.name+'%');
                          params.push('%'+data.name+'%');
                      }
                      sql += ' LIMIT ? OFFSET ?';
                      params.push(data.limit);
                      params.push(data.offset);

                      getResult(sql, params, 0, cb);

                  },
                  // get userDeatils by id
                  getUserListByDevice : function(Ids,flag, cb) {

                        var sql = 'SELECT ??, CONCAT(userDb.firstName) as name, type, deviceId, fcmId FROM ?? WHERE ?? = ? LIMIT 1';
                        if (flag) { // if true then get user by desktop device
                          var params = [
                                "id",
                                "userDb",
                                "deviceId",
                                Ids,
                          ];
                        } else { // get device by fcm id
                          var params = [
                                "id",
                                "userDb",
                                "fcmId",
                                Ids,
                          ];
                        }


                      getResult(sql, params, 0, cb);

                    },


          /*store start timestamp to session*/
          setSessionLog : function(data, cb) {


              var starttime;

              starttime = moment().utc().unix();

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

              getResult(sql, params,0, cb);

          },
          setTrackingLog : function(data, cb) {
              var starttime;
              starttime = moment().utc().unix();
              var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??, ??, ??, ??) VALUES (?, ?, ?, ?, ?, ?, ?, ?)';

              var params = [
                "trackv2_logs",
                "user_id",
                "tabname",
                "opportunityId",
                "accountId",
                "source",
                "page",
                "emailerId",
                "createdOn",
                data.userId,
                data.tabname,
                data.opportunityId,
                data.accountId,
                data.source,
                data.page,
                data.emailerId,
                starttime,

              ];
              getResult(sql, params,0, cb);
              if (data.source == "email" && data.emailerId){
                  data.channel = "redirection"
                  data.starttime = starttime
                  this.updateEmailTracker(data, cb)
              }


          },

        /* to track mail receipts and redirection from email */
        updateEmailTracker: function(data, cb){
            var email_open_sql = "UPDATE emailTracker SET status = 'yes', timeStamp = from_unixtime(?), channel = ? WHERE id = ? AND status = 'no'"
            email_open_params = [data.starttime, data.channel, data.emailerId]
            getResult(email_open_sql, email_open_params,0, cb);

        },

          /*update session log*/
          updateSessionLog : function(data, cb) {

          		// var end_time;
          		// end_time = Date.now() ;
              // if (!(end_time instanceof Date)) {
          		// 	end_time = new Date(end_time);
          		// }
              end_time = moment().utc().unix();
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

            getResult(sql, params,0, cb);
        	},

          /*get top users on session*/
          getTopUsersOnQuery : function(data, cb) {

            var sql = 'SELECT userDb.id as id, CONCAT(userDb.firstName) as name , userDb.type as type, COUNT(queryDb.id) as qcount FROM `userDb`,`queryDb` WHERE queryDb.userId = userDb.id AND userDb.type = ? AND queryDb.channel = ? group by userDb.id order by qcount DESC LIMIT ? OFFSET ?';

            var params = [
                  data.type,
                  data.channel,
                  data.limit,
                  data.offset
            ];

            getResult(sql, params,0, cb);
          },

          /*get top users on query*/
        //   getTopUsersOnSession : function(data, cb) {
          //
        //     var sql = 'SELECT ANY_VALUE(user_id) as id,session_id, ANY_VALUE(CONCAT(userDb.firstName)) as name, userDb.type as type ,ANY_VALUE(max(end_time - start_time)) as d,COUNT(queryDb.id) as qcount FROM `user_session`, `userDb`,`queryDb` WHERE userDb.id = user_session.user_id AND queryDb.sessionId = user_session.session_id AND userDb.type = ?  group by session_id order by qcount desc LIMIT ? OFFSET ?';
          //
        //     var params = [
        //           data.type,
        //           data.limit,
        //           data.offset
        //     ];
          //
        //     getResult(sql, params,0, cb);
        //   },

          /*get top account searches */
          getTopAccountSearch : function(data, cb) {


            if (data.fromDate && data.toDate) {
                var from_ts = moment.utc(data.fromDate, "D/M/YYYY").unix();
                //get the timestamp till the day
                var to_ts = moment.utc(data.toDate + " 11.59 PM", "D/M/YYYY h.m a").unix();
                var sql = 'SELECT count(queryDb.id) as count, company FROM `queryDb`,`userDb` WHERE queryDb.userId = userDb.id AND company IS NOT NULL AND queryDb.createdOn BETWEEN ? AND ? AND userDb.type = ? AND queryDb.channel = ? GROUP BY company ORDER BY count DESC LIMIT ? OFFSET ?';
                var params = [
                      from_ts,
                      to_ts,
                      data.type,
                      data.channel,
                      data.limit,
                      data.offset
                ];
                // console.log("params",params);
            } else {
              var params = [
                    data.type,
                    data.channel,
                    data.limit,
                    data.offset
              ];
              var sql = 'SELECT count(queryDb.id) as count, company FROM `queryDb`,`userDb` WHERE queryDb.userId = userDb.id AND company IS NOT NULL AND userDb.type = ?   AND queryDb.channel = ? GROUP BY company ORDER BY count DESC LIMIT ? OFFSET ?';
            }




            getResult(sql, params,0, cb);
          }
      }


      /**/
      this.queryDb = {
          setQuery: function(data,type,cb){
            var ins_time;

            ins_time = moment().utc().unix();
            switch (type) {
              case "platformInsert":
                  var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??) VALUES (?, ?, ?, ?, ?)';
                  var params = [ "queryDb", "channel", "query", "sessionId", "userId", "createdOn" , data.channel, data.query, data.sessionId, data.userId, ins_time ];
                break;
              case "botInsert":
                    var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??) VALUES (?, ?, ?, ?, ?)';
                    var params = [ "queryDb", "channel", "query", "sessionId", "userId", "createdOn" , data.channel, data.query, data.sessionId, data.userId, ins_time ];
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
            var sql = 'UPDATE ?? SET ?? = ?  WHERE ?? = ?  LIMIT 1';
            if (data.person_name && data.company) {
                 var sql = 'UPDATE ?? SET ?? = ?, ?? = ?  WHERE ?? = ?  LIMIT 1';
                 var params = [
                   "queryDb",
                   "company",
                   data.company,
                   "person_name",
                   data.person_name,
                   "id",
                   data.qid,
                 ];
             }
            else if (data.company) {
              var params = [
                "queryDb",
                "company",
                data.company,
                "id",
                data.qid,

              ];
            } else {
              var params = [
                "queryDb",
                "flag",
                data.flag,
                "id",
                data.qid,

              ];
            }

            getResult(sql, params,0, cb);

          },
          getFailedQuery: function(data, cb){
            if (data.flag) {

              if (data.fromDate && data.toDate) {
                var from_ts = moment.utc(data.fromDate, "D/M/YYYY").unix();
                //get the timestamp till the day
                var to_ts = moment.utc(data.toDate + " 11.59 PM", "D/M/YYYY h.m a").unix();
                var sql = 'SELECT queryDb.id as qid,CONCAT(userDb.firstName) as name, queryDb.query as query, queryDb.channel as channel, queryDb.createdOn as time FROM queryDb, userDb WHERE queryDb.userId = userDb.id AND NOT queryDb.userId = 4 AND queryDb.flag = \'Y\' AND queryDb.createdOn BETWEEN ? AND ?  ORDER BY qid DESC LIMIT ? OFFSET ?';

                var params = [
                      //data.type,
                      from_ts,
                      to_ts,
                      data.limit,
                      data.offset
                ];
              } else {
                var sql = 'SELECT queryDb.id as qid,CONCAT(userDb.firstName) as name, queryDb.query as query, queryDb.channel as channel, queryDb.createdOn as time FROM queryDb, userDb WHERE queryDb.userId = userDb.id AND NOT queryDb.userId = 4 AND queryDb.flag = \'Y\' ORDER BY qid DESC LIMIT ? OFFSET ?';

                var params = [
                      //data.type,
                      data.limit,
                      data.offset
                ];
              }

            } else {
              var sql = 'SELECT count(queryDb.id) as count, sum(case when queryDb.channel = "bot" then 1 else 0 end) bot, sum(case when queryDb.channel = "platform" then 1 else 0 end) platform FROM queryDb, userDb WHERE queryDb.userId = userDb.id AND NOT queryDb.userId = 4 AND queryDb.flag = \'Y\' ';

              var params = [
                    //data.type,
              ];
            }


            getResult(sql, params,0, cb);

          },
           setOverallFeedback: function(data,type,cb){
           var ins_time;

           ins_time = moment().utc().unix();
           var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??) VALUES (?, ?, ?, ?, ?)';
           var params = [ "feedbackDb", "channel", "feedback", "sessionId", "userId", "createdOn" , data.channel, data.feedback, data.sessionId, data.userId, ins_time ];
           getquery(sql, params, function(err, data){
                if(err){
                   return cb && cb(error);
                }
                cb && cb(null, data.insertId);
           },"insert");
         },

         getOverallFeedback: function(data,cb){
           if (data.fromDate && data.toDate) {
             var from_ts = moment.utc(data.fromDate, "D/M/YYYY").unix();
             //get the timestamp till the day
             var to_ts = moment.utc(data.toDate + " 11.59 PM", "D/M/YYYY h.m a").unix();
             var sql = 'SELECT  feedbackDb.id as fid, feedbackDb.feedback, CONCAT(userDb.firstName) as name, feedbackDb.createdOn as time, feedbackDb.channel FROM feedbackDb, userDb WHERE feedbackDb.userId = userDb.id AND userDb.id IN(?) AND feedbackDb.createdOn BETWEEN ? AND ?  ORDER BY fid DESC LIMIT ? OFFSET ?';

             var params = [
                   //data.type,
                   data.userIds,
                   from_ts,
                   to_ts,
                   data.limit,
                   data.offset
             ];
           } else {
             var sql = 'SELECT  feedbackDb.id as fid, feedbackDb.feedback, CONCAT(userDb.firstName) as name, feedbackDb.createdOn as time, feedbackDb.channel FROM feedbackDb, userDb WHERE feedbackDb.userId = userDb.id AND userDb.id IN(?)  ORDER BY fid DESC LIMIT ? OFFSET ?';
console.log(sql);
             var params = [
                   //data.type,
                   data.userIds,
                   data.limit,
                   data.offset
             ];
           }
           getResult(sql, params,0, cb);
         },

           getTotalFailedQuery : function(type, flag, cb) {
              if (flag == 'Y') {
                   var sql = 'SELECT COUNT(id) as cnt FROM `queryDb` WHERE NOT userId = 4 AND flag = ?  and createdOn >= ? AND createdOn <= ?';
                   var from_ts = moment.utc(moment().utc().startOf('month').format("D/M/YYYY"), "D/M/YYYY").unix();
                 //get the timestamp till the day
                 var to_ts = moment.utc(moment().utc().endOf('month').format("D/M/YYYY") + " 11.59 PM", "D/M/YYYY h.m a").unix();
                 var params = [
		       flag,
                       from_ts,
                       to_ts
                 ];
              } else {
                    var sql = 'SELECT COUNT(id) as cnt FROM `queryDb` WHERE NOT userId = 4 AND createdOn >= ? AND createdOn <= ?';
                    var from_ts = moment.utc(moment().utc().startOf('month').format("D/M/YYYY"), "D/M/YYYY").unix();
                  //get the timestamp till the day
                  var to_ts = moment.utc(moment().utc().endOf('month').format("D/M/YYYY") + " 11.59 PM", "D/M/YYYY h.m a").unix();
                  var params = [
                        from_ts,
                        to_ts
                  ];
              }


               getResult(sql, params, 1, cb);

             },




      }

      /*
      *used to store logs (answers from bot)
      */
      this.logDb = {
        setLog: function(data, cb) {

          var starttime;
          starttime = moment().utc().unix();

          var sql = 'INSERT INTO ?? (??, ??, ??, ??) VALUES (?, ?, ?, ?)';

          var params = [
            "logDb",
            "qid",
            "answer",
            "source",
            "createdOn",
            data.qid,
            data.answer,
            data.source,
            starttime,

          ];

          getResult(sql, params,0, cb);
        },
        setDownloadLog: function(data, cb) {

          var starttime;
          starttime = moment().utc().unix();

          var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??) VALUES (?, ?, ?, ?,?)';

          var params = [
            "downloadDb",
            "link",
            "userId",
            "sessionId",
            "createdOn",
            "page",
            data.link,
            data.userId,
            data.sessionId,
            starttime,
            data.page
          ];

          getResult(sql, params,0, cb);
        },
        setAnalystPointOfView: function(data, cb) {

          var starttime;
          starttime = moment().utc().unix();

          var sql = 'INSERT INTO ?? (??, ??, ??, ??) VALUES (?, ?, ?, ?)';

          var params = [
            "analystPointOfviewDb",
            "userId",
            "view",
            "companyId",
            "createdOn",
            data.userId,
            data.comment,
            data.companyId,
            starttime
          ];
          getResult(sql, params,0, cb);
        },
        UpdateAnalystPointOfView: function(data, cb) {
          //console.log("---------------------",data);
          var sql = 'UPDATE ?? SET ?? = ?, ?? = ?   WHERE ?? = ?';
            var params = [
              "analystPointOfviewDb",
              "userId",
              data.userId,
              "view",
              data.comment,
              "companyId",
              data.companyId
            ];
          getResult(sql, params,0, cb);
        },


        /*get top users on query*/
        getAnalystPointOfView : function(data, cb) {



            var sql = 'SELECT analystPointOfviewDb.view , analystPointOfviewDb.createdOn as time, userDb.firstname as name FROM `analystPointOfviewDb`, `userDb` WHERE userDb.id = analystPointOfviewDb.userId AND analystPointOfviewDb.companyId = ?';

            var params = [
                  data.companyId
            ]
             getResult(sql, params,1, cb);
          },
        getDownloadLog: function(data, cb){
          // console.log(data);
          if (data.flag) {

            if (data.fromDate && data.toDate) {
              var from_ts = moment.utc(data.fromDate, "D/M/YYYY").unix();
              //get the timestamp till the day
              var to_ts = moment.utc(data.toDate + " 11.59 PM", "D/M/YYYY h.m a").unix();
              var sql = 'SELECT downloadDb.id as did,CONCAT(userDb.firstName) as name, downloadDb.link as download, downloadDb.createdOn as time FROM downloadDb, userDb WHERE downloadDb.userId = userDb.id  AND downloadDb.createdOn BETWEEN ? AND ?  LIMIT ? OFFSET ?';

              var params = [
                    //data.type,
                    from_ts,
                    to_ts,
                    data.limit,
                    data.offset
              ];
            } else {
              var sql = 'SELECT downloadDb.id as did,CONCAT(userDb.firstName) as name, downloadDb.createdOn as time, downloadDb.link as download FROM downloadDb, userDb WHERE downloadDb.userId = userDb.id  LIMIT ? OFFSET ?';

              var params = [
                    //data.type,
                    data.limit,
                    data.offset
              ];
            }

          } else {
            if (data.user_id) {
              var sql = 'SELECT COUNT(downloadDb.id) as count  FROM downloadDb, userDb WHERE downloadDb.userId = userDb.id AND userDb.id = ?';

              var params = [
                    data.user_id
              ];
            } else {
              var sql = 'SELECT count(downloadDb.id) as count  FROM downloadDb, userDb WHERE downloadDb.userId = userDb.id ';

              var params = [
                    //data.type
              ];
            }

          }


          getResult(sql, params,0, cb);

        },
        /*get top users on query*/
        getChatLog : function(data, cb) {

          if (data.time_stamp) {

            var sql = 'SELECT queryDb.query as query, queryDb.id as qid, queryDb.createdOn as querytime, logDb.id as aid, logDb.answer as answer, logDb.createdOn as answertime FROM `logDb`, `queryDb` WHERE logDb.qid = queryDb.id AND queryDb.flag = \'N\' AND queryDb.userId = ? AND logDb.createdOn < ? ORDER BY logDb.createdOn DESC LIMIT ?';

            var params = [
                  data.user_id,
                  data.time_stamp,
                  data.limit
            ];
            // console.log("here----------",data);
          } else {
            var sql = 'SELECT queryDb.query as query, queryDb.id as qid, queryDb.createdOn as querytime, logDb.id as aid, logDb.answer as answer, logDb.createdOn as answertime FROM `logDb`, `queryDb` WHERE logDb.qid = queryDb.id AND queryDb.flag = \'N\' AND queryDb.userId = ? ORDER BY logDb.createdOn DESC LIMIT ?';

            var params = [
                  data.user_id,
                  data.limit,
            ];
            // console.log("here",data);

          }


          getResult(sql, params,0, cb);
        },
        /*get top users on query*/
        setNotificationLog : function(data,flag, cb) {


          var starttime;
          starttime = moment().utc().unix();
          var companyId = data.companyId ? data.companyId : '';
          var tabName = data.tabName ? data.tabName : '';
          var image = data.imageUrl ? data.imageUrl : '';
          if (data.heading) {
            var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??, ??, ??, ??) VALUES (?, ?, ?, ?, ?, ?, ?, ?)';

            var params = [
              "notificationDB",
              "notification",
              "heading",
              "userId",
              "createdOn",
              "companyId",
              "tabName",
              "image",
              "type",
              data.comment,
              data.heading,
              data.id,
              starttime,
              companyId,
              tabName,
              image,
              data.type

            ];
          } else {
            var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??, ??, ??) VALUES (?, ?, ?, ?, ?, ?, ?)';

            var params = [
              "notificationDB",
              "notification",
              "userId",
              "createdOn",
              "companyId",
              "tabName",
              "image",
              "type",
              data.comment,
              data.id,
              starttime,
              companyId,
              tabName,
              image,
              data.type
            ];
          }



          getquery(sql, params, function(err, sdata){
               if(err){
                  return cb && cb(error);
               } else{
                 if (sdata && sdata.insertId) {
                    var nid = sdata.insertId;
                    var sub_sql = 'INSERT INTO notification_userDB (notificationId, userId, send_flag) VALUES ?';
                    var values = [];
                    for (var i = 0; i < data.user_list.length; i++) {
                        if (flag) {
                           values.push([nid, parseInt(data.user_list[i]), 'N']);
                        } else {
                           values.push([nid, parseInt(data.user_list[i]), 'Y']);
                        }

                    }

                    getResult(sub_sql, [values],0, function(err, data){
                      if (err) {
                        console.log("error in notification",err);
                        cb(err, null);
                      }
                      // console.log("inserted===========");
                      cb(null, data);
                    });

                 }

               }

          },"insert");

        },
        getNotificationforUser: function(params_data, cb){
          if (params_data.limit && !params_data.redirect_url) {
              var sql = 'SELECT notification,notificationDB.id as nid, notification_userDB.userId, notificationDB.createdOn, notificationDB.heading, notificationDB.companyId, notificationDB.image, notificationDB.tabName,  notification_userDB.send_flag    FROM `notificationDB`,`notification_userDB` WHERE notificationDB.id = notification_userDB.notificationId AND  notification_userDB.userId = ? AND (notification_userDB.send_flag = \'N\' OR notification_userDB.send_flag = \'D\') AND notificationDB.type = \'notification\' ORDER BY notificationDB.createdOn DESC  LIMIT ?  OFFSET ?';

              var params = [
                params_data.user_id,
                params_data.limit,
                params_data.offset,
              ];
              console.log("here in condition in notification22222",params_data);
          } else if(!params_data.tz_flag){
	    console.log("============ in tz condition")
            var sql = 'SELECT notification,notificationDB.id as nid, notification_userDB.userId, notificationDB.createdOn, notificationDB.heading, notificationDB.companyId, notificationDB.image, notificationDB.tabName,  notification_userDB.send_flag  FROM `notificationDB`,`notification_userDB` WHERE notificationDB.id = notification_userDB.notificationId AND  notification_userDB.userId = ? AND  notification_userDB.send_flag = \'N\' ';

            var params = [
                  params_data.user_id,
            ];
          } else {
            console.log("here in condition in notification",params_data);
            var sql = 'SELECT notification,notificationDB.id as nid, notification_userDB.userId, notificationDB.createdOn, notificationDB.heading, notificationDB.companyId, notificationDB.image, notificationDB.tabName,  notification_userDB.send_flag  FROM `notificationDB`,`notification_userDB` WHERE notificationDB.id = notification_userDB.notificationId AND  notification_userDB.userId = ? AND  (notification_userDB.send_flag = \'N\' OR notification_userDB.send_flag = \'D\') AND notificationDB.type = \'msg\'';

            var params = [
                  params_data.user_id,
            ];
            // console.log("===",params);
          }

        getResult(sql, params,0, function(err, data){
            if (err) {
              console.log("err",err);
              return cb && cb(err, null);
            }
            var nids = [];
            // console.log("herere------------",data);
            if (data) {
              // for(row in data){
              //     nids.push(data[row].nid);
              // }
              // if (nids && nids.length) {
              //     var sql = 'UPDATE ?? SET ?? = ?  WHERE ?? IN (?)';
              //       var params = [
              //         "notification_userDB",
              //         "send_flag",
              //         "Y",
              //         "id",
              //         nids,
              //       ];
              //     getResult(sql, params,0, function(err, sdata){
              //         if (err) {
              //             console.log("Errrr",err);
              //             return cb && cb(err, null);
              //         } else{
              //             cb(null, data);
              //         }
              //
              //     });
              //
              //   }
            }
            return cb(null, data);

        });
        },


        updateNotificationforUser: function(params, cb){
	console.log("=============", params);
          if (params.nid) { // if only on notification need to be mark as read
            var sql = 'UPDATE ?? SET ?? = ?  WHERE ?? IN (?) AND notificationId = ?';
                  var params = [
                    "notification_userDB",
                    "send_flag",
                    params.flag,
                    "userId",
                    params.uids,
                    params.nid
                  ];
          } else { // for all notification for user marked as read
            var sql = 'UPDATE ?? SET ?? = ?  WHERE ?? IN (?)';
                  var params = [
                    "notification_userDB",
                    "send_flag",
                    params.flag,
                    "userId",
                    params.uids,
                  ];
          }

              getResult(sql, params,0, cb);

        },



    },
    /*
    *used to store logs (answers from bot)
    */
    this.newsletterDb = {
      setNewsletter: function(params_data, cb){
        // added for execute queries in transaction rollback all if one fails
        inTransaction(connection, function(db, next) {
          var starttime = moment().utc().unix();
          var sql = 'INSERT INTO ?? (??, ??, ??, ??, ??, ??) VALUES (?, ?, ?, ?, ?, ?)';
          var params = [
                "newsLetterDb",
                "name",
                "time",
                "timezone",
                "frequency",
                "createdOn",
                "updatedOn",
                params_data.name,
                params_data.time,
                params_data.timezone,
                params_data.frequency,
                starttime,
                starttime

          ];
          debug_log("here params ", params_data);
            var q = db.query(sql,params,function(err, rows) {
                debug_log("after query", err, rows);

                var values = [];
                // add users to newsletter
                for (var i = 0; i < params_data.user_list.length; i++) {
                       values.push([rows.insertId, params_data.user_list[i]]);
                }
                var sub_sql = 'INSERT INTO newsLetter_userDb (newsletterId, userId) VALUES ?';

                db.query(sub_sql, [values] ,function(err) {
                    if (err) return next(err);
                    var comp_values = [];
                    // add companies to newsletter
                   for (var i = 0; i < params_data.comp_list.length; i++) {
                          comp_values.push([rows.insertId, params_data.comp_list[i].id, params_data.comp_list[i].name]);
                   }
                   var sub_sql = 'INSERT INTO newsLetter_companyDb (newsletterId, companyId, companyName) VALUES ?';
                   db.query(sub_sql, [comp_values]  ,function(err) {
                       return next(err, rows.insertId);

                   });
                });


            });
            //debug_log("--------",q);
          }, function(err, id) {

            debug_log("All done, transaction ended and connection released");

            return cb(err,id);

          });
      },
      updateNewsletterStatus: function(params_data, cb){
        var starttime = moment().utc().unix();
        var sql = 'UPDATE ?? SET ?? = ? WHERE id = ?';
        if(params_data.status){
            var params = [
              "newsLetterDb",
              "activeStatus",
              params_data.status,
              params_data.id
            ];
        } else {
            var params = [
              "newsLetterDb",
              "status",
              "Y",
              params_data.id
          ];
        }

        getResult(sql, params,0, cb);
      },


      updateNewsletterFreshCount: function(params_data, cb){
        var starttime = moment().utc().unix();
        var sql = 'UPDATE ?? SET ?? = ? WHERE id = ?';
        var params = [
          "newsLetterDb",
          "fresh_news_count",
          0,
          params_data.id
        ];
        getResult(sql, params,0, cb);
      },


      updateNewsletter: function(params_data, cb){
        console.log("params",params_data);
        // added for execute queries in transaction rollback all if one fails
        inTransaction(connection, function(db, next) {
          var starttime = moment().utc().unix();
          var sql = 'UPDATE ?? SET ?? = ?, ?? = ?, ?? = ?, ?? = ?, ?? = ? WHERE id = ?';
          var params = [
                "newsLetterDb",
                "name",
                params_data.name,
                "time",
                params_data.time,
                "timezone",
                params_data.timezone,
                "frequency",
                params_data.frequency,
                "updatedOn",
                starttime,
                params_data.id

          ];

            db.query(sql,params,function(err) {
                if (err) return next(err);

                var del_user_sql = "DELETE FROM newsLetter_userDb WHERE newsletterId = ?";

                db.query(del_user_sql,[params_data.id],function(err) {
                    if (err) return next(err);
                   var values = [];
                   // add companies to newsletter
                  for (var i = 0; i < params_data.user_list.length; i++) {
                         values.push([params_data.id, params_data.user_list[i]]);
                  }
                  var sub_sql = 'INSERT INTO newsLetter_userDb (newsletterId, userId) VALUES ?';
                  db.query(sub_sql, [values] ,function(err) {
                      if (err) return next(err);
                      var del_comp_sql = "DELETE FROM newsLetter_companyDb WHERE newsletterId = ?";
                      db.query(del_comp_sql,[params_data.id],function(err) {
                            if (err) return next(err);
                           var comp_values = [];
                           // add companies to newsletter
                          for (var i = 0; i < params_data.comp_list.length; i++) {
                                 comp_values.push([params_data.id, params_data.comp_list[i].id, params_data.comp_list[i].name]);
                          }
                          var sub_sql = 'INSERT INTO newsLetter_companyDb (newsletterId, companyId, companyName) VALUES ?';
                          db.query(sub_sql, [comp_values] ,function(err) {
                              return next(err);
                          });
                      });
                  });
                });
            });
          }, function(err) {

            debug_log("All done, transaction ended and connection released in update");
              return cb(err, {});
          });

      },
      deleteNewsletter: function(params_data, cb){
        // added for execute queries in transaction rollback all if one fails
        inTransaction(connection, function(db, next) {
          var starttime = moment().utc().unix();
          var sql = 'DELETE FROM newsLetterDb WHERE id = ?';


            db.query(sql,[params_data.id],function(err) {
                if (err) return next(err);

                var del_user_sql = "DELETE FROM newsLetter_userDb WHERE newsletterId = ?";

                db.query(del_user_sql,[params_data.id],function(err) {
                    if (err) return next(err);
                    var del_comp_sql = "DELETE FROM newsLetter_companyDb WHERE newsletterId = ?";
                    db.query(del_comp_sql,[params_data.id],function(err) {
                          return next(err);
                    });

                });



            });
          }, function(err) {

            debug_log("All done, transaction ended and connection released in update");
            return cb(err, {});
          });

      },
      getNewsletter: function(data,cb){
        console.log("data", data);
        if (data.name) {
          var sql = 'SELECT * FROM newsLetterDb WHERE name LIKE ? ORDER BY id DESC LIMIT ? OFFSET ?';

          var params = [
                //data.type,
                // data.userIds,
                '%'+data.name+'%',
                data.limit,
                data.offset
          ];


        }  else if (data.id) {
            var sql = 'SELECT * FROM newsLetterDb WHERE id = ?';

            var params = [
                  data.id
            ];


          } else {
          var sql = 'SELECT * FROM newsLetterDb ORDER BY id DESC LIMIT ? OFFSET ?';

          var params = [
                //data.type,
                // data.userIds,
                data.limit,
                data.offset
          ];
        }


        getResult(sql, params,0, cb);
      },
      getNewsletterCount: function(data,cb){
        if (data.name) {
          var sql = 'SELECT COUNT(id) AS count FROM newsLetterDb WHERE name LIKE ? ORDER BY id DESC ';

          var params = [

          ];
          params.push('%'+data.name+'%');
        } else {
          var sql = 'SELECT count(id) AS count FROM newsLetterDb ORDER BY id DESC';

          var params = [

          ];
        }

        getResult(sql, params,1, cb);
      },


      resetNewsletterFreshCount: function(data,cb){
        if (data.name) {
          var sql = "UPDATE newsLetterDb SET fresh_news_count = 0 WHERE id = data.newsletter_id";

          var params = [

          ];
          params.push('%'+data.name+'%');
        } else {
          var sql = 'SELECT count(id) AS count FROM newsLetterDb ORDER BY id DESC';

          var params = [

          ];
        }

        getResult(sql, params,1, cb);
      },







      getUserForNotification : function(param, cb) {
        var sql = 'SELECT newsLetter_userDb.userId as emailid from newsLetter_userDb  WHERE newsLetter_userDb.newsletterId = ?';

        var params = [
            param.id
        ];
        getResult(sql, params,0, cb);
      },
      getCompanyForNotification : function(param, cb) {
        var sql = 'SELECT companyId as id, companyName as company_name FROM newsLetter_companyDb  WHERE newsLetter_companyDb.newsletterId = ?';

        var params = [
            param.id
        ];
        getResult(sql, params,0, cb);
      },

    }

    this.salesforceAuth = {
        setUser : function(data, cb) {
            var sql = 'INSERT INTO salesforceAuth (??, ??, ??) VALUES (?, ?, ?)';
            var params = [
                  "email_id",
                  "access_token",
                  "subscription_days",
                  data.email_id,
                  data.access_token,
                  data.subscription_days,
            ];
            getResult(sql, params,0, cb);
        },
        getUser : function(data, cb) {
            var sql = 'SELECT * FROM salesforceAuth WHERE ?? = ?';
            if (data.access_token){
                var params = ["access_token", data.access_token]
            } else{
                var params = ["email_id", data.email_id]
            }

            getResult(sql, params,0, cb);
        },
    }


}
