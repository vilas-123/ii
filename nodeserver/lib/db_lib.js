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
          // console.log("-----",sql,params);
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
                if (uid) {
                  var sql = 'INSERT INTO userDb (??, ??, ??, ??) VALUES (?, ?, ?, ?)';
                  if (type == "normal") {
                    var params = [
                          "firstName",
                          "emailId",
                          "type",
                          "fcmId",
                          name,
                          email,
                          type,
                          uid

                    ];
                  } else {
                    var params = [
                          "firstName",
                          "emailId",
                          "type",
                          "deviceId",
                          name,
                          email,
                          type,
                          uid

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
                  } else {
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

            var sql = 'SELECT userDb.id as id, CONCAT(userDb.firstName) as name , userDb.type as type, COUNT(queryDb.id) as qcount FROM `userDb`,`queryDb` WHERE queryDb.userId = userDb.id AND userDb.type = ? group by userDb.id order by qcount DESC LIMIT ? OFFSET ?';

            var params = [
                  data.type,
                  data.limit,
                  data.offset
            ];

            getResult(sql, params,0, cb);
          },

          /*get top users on query*/
          getTopUsersOnSession : function(data, cb) {

            var sql = 'SELECT ANY_VALUE(user_id) as id,session_id, ANY_VALUE(CONCAT(userDb.firstName)) as name, userDb.type as type ,ANY_VALUE(max(end_time - start_time)) as d,COUNT(queryDb.id) as qcount FROM `user_session`, `userDb`,`queryDb` WHERE userDb.id = user_session.user_id AND queryDb.sessionId = user_session.session_id AND userDb.type = ?  group by session_id order by qcount desc LIMIT ? OFFSET ?';

            var params = [
                  data.type,
                  data.limit,
                  data.offset
            ];

            getResult(sql, params,0, cb);
          },

          /*get top account searches */
          getTopAccountSearch : function(data, cb) {


            if (data.fromDate && data.toDate) {
                var from_ts = moment.utc(data.fromDate, "D/M/YYYY").unix();
                //get the timestamp till the day
                var to_ts = moment.utc(data.toDate + " 11.59 PM", "D/M/YYYY h.m a").unix();
                var sql = 'SELECT count(queryDb.id) as count, company FROM `queryDb`,`userDb` WHERE queryDb.userId = userDb.id AND company IS NOT NULL AND queryDb.createdOn BETWEEN ? AND ? AND userDb.type = ?  GROUP BY company ORDER BY count DESC LIMIT ? OFFSET ?';
                var params = [
                      from_ts,
                      to_ts,
                      data.type,
                      data.limit,
                      data.offset
                ];
                // console.log("params",params);
            } else {
              var params = [
                    data.type,
                    data.limit,
                    data.offset
              ];
              var sql = 'SELECT count(queryDb.id) as count, company FROM `queryDb`,`userDb` WHERE queryDb.userId = userDb.id AND company IS NOT NULL AND userDb.type = ?  GROUP BY company ORDER BY count DESC LIMIT ? OFFSET ?';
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

            if (data.company) {
              var params = [
                "queryDb",
                "company",
                data.company,
                "id",
                data.qid,

              ];
            }   else if (data.person_name) {
                var params = [
                  "queryDb",
                  "person_name",
                  data.person_name,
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
                var sql = 'SELECT queryDb.id as qid,CONCAT(userDb.firstName) as name, queryDb.createdOn as time FROM queryDb, userDb WHERE queryDb.userId = userDb.id  AND queryDb.flag = \'Y\' AND queryDb.createdOn BETWEEN ? AND ?  ORDER BY qid DESC LIMIT ? OFFSET ?';

                var params = [
                      //data.type,
                      from_ts,
                      to_ts,
                      data.limit,
                      data.offset
                ];
              } else {
                var sql = 'SELECT queryDb.id as qid,CONCAT(userDb.firstName) as name, queryDb.query as query, queryDb.createdOn as time FROM queryDb, userDb WHERE queryDb.userId = userDb.id AND queryDb.flag = \'Y\' ORDER BY qid DESC LIMIT ? OFFSET ?';

                var params = [
                      //data.type,
                      data.limit,
                      data.offset
                ];
              }

            } else {

              var sql = 'SELECT count(queryDb.id) as count  FROM queryDb, userDb WHERE queryDb.userId = userDb.id AND queryDb.flag = \'Y\' ';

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
              var sql = 'SELECT notification,notification_userDB.id as nid, notification_userDB.userId, notificationDB.createdOn, notificationDB.heading, notificationDB.companyId, notificationDB.image, notificationDB.tabName,  notification_userDB.send_flag    FROM `notificationDB`,`notification_userDB` WHERE notificationDB.id = notification_userDB.notificationId AND  notification_userDB.userId = ? AND (notification_userDB.send_flag = \'N\' OR notification_userDB.send_flag = \'D\') AND notificationDB.type = \'notification\' ORDER BY notificationDB.createdOn DESC  LIMIT ?  OFFSET ?';

              var params = [
                params_data.user_id,
                params_data.limit,
                params_data.offset,
              ];
              console.log("here in condition in notification22222",params_data);
          } else if(!params_data.tz_flag){
	    console.log("============ in tz condition")
            var sql = 'SELECT notification,notification_userDB.id as nid, notification_userDB.userId, notificationDB.createdOn, notificationDB.heading, notificationDB.companyId, notificationDB.image, notificationDB.tabName,  notification_userDB.send_flag  FROM `notificationDB`,`notification_userDB` WHERE notificationDB.id = notification_userDB.notificationId AND  notification_userDB.userId = ? AND  notification_userDB.send_flag = \'N\' ';

            var params = [
                  params_data.user_id,
            ];
          } else {
            console.log("here in condition in notification",params_data);
            var sql = 'SELECT notification,notification_userDB.id as nid, notification_userDB.userId, notificationDB.createdOn, notificationDB.heading, notificationDB.companyId, notificationDB.image, notificationDB.tabName,  notification_userDB.send_flag  FROM `notificationDB`,`notification_userDB` WHERE notificationDB.id = notification_userDB.notificationId AND  notification_userDB.userId = ? AND  (notification_userDB.send_flag = \'N\' OR notification_userDB.send_flag = \'D\') AND notificationDB.type = \'msg\'';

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

    }


}
