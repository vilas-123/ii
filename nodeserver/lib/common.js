var moment = require('moment-timezone');
var firebase = require("firebase-admin");
var asyncLoop = require('node-async-loop');
// var serviceAccount = require("../serviceAccountKey.json");
var req = require('request');
const regex_newsletter_comp = /([^A-Za-z0-9&\-\.' ])/g;

// Initialize the app with a service account, granting admin privileges
// firebase.initializeApp({
//   credential: firebase.credential.cert(serviceAccount),
//   databaseURL: "https://projects04-78fff.firebaseio.com"
// });

console.log("Firebase initialization passed");


var Common = function () {};

    Common.prototype.log = function () {
      console.log('buz!');
    };

    /*
    * function for genrate query id
    * params companyId companyName userId sessionId channel
    * return id
    */
    Common.prototype.getQueryIdForPlatform = function (query, userId, sessionId, channel, getStore, cb){
      var id = 0;
      if (query && userId && sessionId) {
        var params = {"query":query, "userId":userId,  "sessionId":sessionId, "channel":channel }
        getStore.queryDb.setQuery(params,"platformInsert",function(err, data){
            if(err){
              console.log("erro occured",err);
              cb(err,null);
            } else {
              id = data;
              cb(null,data);
            }
        });
      }


    };

    /*
    * function for genrate query id
    * params query userId sessionId channel
    * return id
    */
     Common.prototype.getQueryIdForBot = function(query,userId, sessionId, channel, flag, getStore,cb){
      var id = 0;
      if (query && userId && sessionId && flag) {
        var params = {"query":query, "userId":userId,  "sessionId":sessionId, "channel":channel }
        getStore.queryDb.setQuery(params,"botInsert",function(err, data){
            if(err){
              console.log("erro occured",err);
              cb(err,null);
            } else {
              // console.log("qdata",data);
              id = data;
              cb(null,data);
            }
        });
      } else {
        cb(null,id);
      }


    };

    /*
    * function for genrate query id
    * params userType
    * return array of ids matched with type
    */
    Common.prototype.getUserListBytype = function(userType,getStore ,cb){

        if (userType) {
          getStore.userDb.getUserListBytype(userType,function(err, data){
              if(err){
                console.log("erro occured",err);
                return cb(err, null);
              } else {
                // console.log("ids list", data);
                if (data) {
                    var ids = [];
                    for (var i = 0; i < data.length; i++) {
                      if (data[i].id != 4) {
                          ids.push(data[i].id);
                      }
                }
                return cb(null, ids);
              }
          }
          });
        }

    };

    /*
    * this function checks if object or array is empty
    * params object or array
    * return boolean false if empty otherwise false
    */
     Common.prototype.isEmpty = function(obj) {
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
    };

    /* for internal use
    * this function checks if object or array is empty
    * params object or array
    * return boolean false if empty otherwise false
    */
     var isEmpty = function(obj) {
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
    };



    /*
    * this finds name mapping for id
    * params object or array
    * return string name
    */
    var getName = function(data, id) {
      var name = '';
        for (var i = 0; i < data.length; i++) {
            if (data[i].id == id) {
                name = data[i].name;
                return name;
            }
        }
      return name;
    };

    /*
    * this function converts string into capitalize also replce '_' with ' '
    * params string
    * return string
    */
    function heading_processor(key){
       split_list = [];
       split_list = key.split("_");
       final_key = "";
       if(split_list){
            for (var i in split_list){
               f= split_list[i].charAt(0).toUpperCase() + split_list[i].slice(1);
               final_key += f + " ";
            }
       }
       return final_key;
    }


    /*
    * this function checks if object or array is empty
    * params object or array
    * return boolean false if empty otherwise false
    */
    Common.prototype.processFeedback = function(data,time_zone, getStore, cb){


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
        getStore.userDb.getUserListById(ids,1, function(err, list){
            if (err) {
                console.log("error",err);
                cb(err,null);
            } else {
                // console.log(data);
                  for (var j = 0; j < data.data.length; j++) {
                        var final_data = {};
                        final_data['feedback'] = data.data[j].feedback_text;
                        final_data['analyst'] = getName(list, data.data[j].user_id);
                        if (data.data[j].source) {
                            final_data['source'] = data.data[j].source;
                        } else {
                            final_data['source'] = "-";
                        }
                        if (data.data[j].key_points) {
                            final_data['key_points'] = data.data[j].key_points;
                        } else {
                            final_data['key_points']  = "-";
                        }

                        final_data['company_name'] = data.data[j].company_name + ', ' +heading_processor(data.data[j].tab_name);
                        var time_login = moment.unix(Math.round(data.data[j].created_at)).tz(time_zone).format('D-M-YYYY hh:mm A');
                        var timestr = time_login.split(' ');
                        final_data['date'] = timestr[0];;
                        final_data['time'] = timestr[1]+' '+timestr[2];
                        final_data['sentiment'] = data.data[j].net_result > 0 ? "1" : "0";
                        final_list.push(final_data);
                    }

                // console.log("list",final_list);
                cb(null,final_list);
            }
        });
      }
    };

    /*
    * this function checks if object or array is empty
    * params object or array
    * return boolean false if empty otherwise false
    */
    Common.prototype.processUserProfile = function(data,time_zone,user_id, getStore, cb){


      var final_list = [];
      var ids = [user_id];
      // console.log("idsss",ids);
      var params = {  "user_id":user_id }
      var final_data = [];
       getStore.logDb.getDownloadLog(params,function(err, count){
          getStore.userDb.getUserListById(ids,1, function(err, list){
              if (err) {
                  console.log("error",err);
                  cb(err,null);
              } else {


                          var final_data = {};
                          final_data['username'] = getName(list, user_id);
                          final_data['userId'] = user_id;
                          final_data['no_feedback'] = data.data.total_no_of_feedback;
                          final_data['positiveFeedback'] = data.data.no_of_positive;
                          final_data['negativeFeedback'] = data.data.no_of_negative;
                          final_data['no_of_downloads'] = count[0].count;





                  // console.log("list",final_list);
                   cb(null,final_data);
              }
          });
        });


    };

    /*
    * this function used for get top users based on query
    * params type, limit, offset
    * return boolean false if empty otherwise false
    */
    Common.prototype.getTopUsers = function(type,channel, getStore,limit,offset ,cb){


        var final_list = [];
        var param = {"type":type,"limit":limit,"offset":offset,"flag":0, "channel":channel}
        getStore.userDb.getTopUsersOnQuery(param,function(err, data){
            if (err) {
                console.log("error",err);
                cb(err,null);
            } else {
                if (!isEmpty(data)) {
                  for (var j = 0; j < data.length; j++) {
                        var final_data = {};
                        final_data['id'] = data[j].id;
                        final_data['name'] = data[j].name;
                        final_data['cnt'] = data[j].qcount;
                        final_data['type'] = data[j].type;
                        final_list.push(final_data);
                    }
                }

                // console.log("list",final_list);
                cb(null,final_list);
            }
        });

    };

    /*
    * this function used for get top users based on session
    * params type, limit, offset
    * return boolean false if empty otherwise false
    */
    // Common.prototype.getTopUsersSession = function(type,getStore,limit,offset ,cb){
    //
    //
    //     var final_list = [];
    //     var param = {"type":type,"limit":limit,"offset":offset,"flag":0}
    //     getStore.userDb.getTopUsersOnSession(param,function(err, data){
    //         if (err) {
    //             console.log("error",err);
    //             cb(err,null);
    //         } else {
    //             if (!isEmpty(data)) {
    //               for (var j = 0; j < data.length; j++) {
    //                     var final_data = {};
    //                     final_data['id'] = data[j].id;
    //                     final_data['name'] = data[j].name;
    //                     final_data['cnt'] = data[j].qcount;
    //                     final_data['type'] = data[j].type;
    //                     final_list.push(final_data);
    //                 }
    //             }
    //             cb(null,final_list);
    //         }
    //     });
    //
    // };

    /*
    * this function used for get top account searches
    * params type, limit, offset
    * return object
    */
    Common.prototype.getTopAccountSearch = function(type,channel,getStore,limit,offset, fromDate, toDate, search_type, cb){


        var final_list = [];
        var param = {"type":type,"limit":limit,"offset":offset,"flag":0, fromDate:fromDate, toDate:toDate, "channel":channel}
        getStore.userDb.getTopAccountSearch(param,function(err, data){
            if (err) {
                console.log("error",err);
                cb(err,null);
            } else {
                if (!isEmpty(data)) {
                  for (var j = 0; j < data.length; j++) {
                        var final_data = {};
                        if (search_type=="page") {
                          final_data['name'] = data[j].company;
                          final_data['cnt'] = data[j].count;
                        } else {
                          final_data['company_name'] = data[j].company;
                          final_data['count'] = data[j].count;
                        }

                        final_list.push(final_data);
                    }
                    //console.log("account",final_list);
                }
                cb(null,final_list);
            }
        });

    };

    /*
    * this function used for get online users ids
    * params typ
    * return list of online users ids
    */
    // function getUserOnlineUserIds(type, redisclient, ){
    //
    // }

    /*
    * this function used for sort array of object with given property
    * params object, key
    * return soretd array
    */
    function sortObject(data, key){
      data.sort(function(a, b) {
        return parseFloat(a[key]) - parseFloat(b[key]);
      });
      return data;
    }

    /*
    * this function used for get all users info
    * params type, getStore, limit, offset ,redisclient, t_zone
    * return list of all users
    */
    Common.prototype.getAllUsers = function(type,getStore,name,limit,offset,redisclient,t_zone,cb){

          var ids = [];
          var final_list = [];


              var params = {"limit":limit, "offset":offset, "type":type, "name":name};
              getStore.userDb.getUserList(params, function(err, list){
                  if (err) {
                      console.log("error",err);
                      cb(err,null);
                  } else {
                      if (!isEmpty(list)) {
                        redisclient.get(type, function(err, reply) {
                          if (err) {
                              console.log("error",err);
                              cb(err,null);
                          } else {
                            if (reply) {
                                reply = JSON.parse(reply);
                                if (!isEmpty(reply)) {
                                  //create list of ids for name mapping
                                    for (var i in reply) {

                                        if (i) {
                                          ids.push(parseInt(i));
                                        }
                                    }
                                }

                            }
                            for (var row in list) {
                                  var final_data = {};
                                  final_data['name'] = list[row].name;
                                  if (ids.indexOf(list[row].id) !== -1) {
                                      final_data['status'] = "online";
                                  } else {
                                      final_data['status'] = "offline";
                                  }
                                  final_data["id"] = list[row].id;

                                  final_list.push(final_data);
                              }
                              // console.log("list",final_list);
                              cb(null,{"data":final_list});
                          }
                      });



                  }else{
                    cb(null,{"data":final_list});
                  }
              }
            });

    };


    /*
    * this function used for get and set online socket list
    * params type, data
    * return list of online sockets
    */
    Common.prototype.getOnlineSockets = function(type,redisclient,id,cb){
      var socket_list = [];
      redisclient.get(type, function(err, reply) {
        if (err) {
            console.log("error",err);
            cb(err,null);
        } else {

              if (!isEmpty(reply)) {
                  try {
                      reply = JSON.parse(reply);
                      for (var ids in reply) {
                          if (id !=0 && id == ids) {
                              socket_list = reply[ids]['socket'];
                              break;
                          } else if (id == 0){
                            socket_list.push.apply(socket_list, reply[ids]['socket']);
                          }
                      }
                      // console.log("found sockets",socket_list, type);
                      cb(null,socket_list);
                  } catch (e) {
                     console.log("error in parsing online users",e);
                  }
            } else {
              cb(null,socket_list);
            }
        }
      });
    };


    /*
    * this function used for get online user ids
    * params type
    * return list of online users
    */
    Common.prototype.getOnlineIDs = function(type, redisclient, id, msg, getStore, cb){
      var id_list = [];
      var flag = false;
      redisclient.get(type, function(err, reply) {
        if (err) {
            console.log("error",err);
            cb(err,null);
        } else {
          if (reply) {
            try {
              reply = JSON.parse(reply);
              for (var row in reply) {
                if (row) {
                    id_list.push(parseInt(row));
                }
              }
              // console.log("also here",id_list, id);
              if (id_list.indexOf(id) === -1) {
                  flag = true;
                  getStore.logDb.setNotificationLog({user_list: [id], id:0, comment:msg, type:"msg"},true, function(){});
              }

          }
          catch (e) {
              console.log("error",e);
          }
          cb(null,flag);
        }
      }
      });
    };




    /*
    * this function used for get and set online users info
    * params type, data
    * return list of online users
    */
    Common.prototype.getOnlineUsers = function(type,getStore,limit,offset,redisclient,t_zone,cb){

          var ids = [];
          var final_list = [];
          var total_count = 0;
          redisclient.get(type, function(err, reply) {
            if (err) {
                console.log("error",err);
                cb(err,null);
            } else {
                if (!isEmpty(reply)) {
                  try {
                    reply = JSON.parse(reply);

                      // created for sorting
                      var reply_array = [];
                      for (var id in reply) {
                        reply_array.push({"id":id,"scoket":reply[id]['socket'],"time":reply[id]["time"]});
                      }
                      // sort array
                      reply = sortObject(reply_array);
                      total_count = reply.length;
                      // apply limit offset
                      reply = reply.slice(offset, limit+1);
                      //create list of ids for name mapping
                        for (var i in reply) {

                            if (reply[i].id) {
                              ids.push(reply[i].id);
                            }
                        }

                    if (!isEmpty(ids)) {


                      getStore.userDb.getUserListById(ids,1, function(err, list){
                          if (err) {
                              console.log("error",err);
                              cb(err,null);
                          } else {

                                for (var row in reply) {
                                      var final_data = {};
                                      final_data['name'] = getName(list, reply[row].id);
                                      final_data['status'] = "online";
                                      var time_login = moment.unix(reply[row].time).tz(t_zone).calendar(null,{
                                        sameDay: '[Today] LT',
                                        nextDay: '[Tomorrow]',
                                        nextWeek: 'dddd MMM DD',
                                        lastDay: '[Yesterday] LT',
                                        lastWeek: '[Last] dddd LT',
                                        sameElse: 'D/M/YYYY LT'});
                                      final_data['time'] = time_login;
                                      final_data["id"] = reply[row].id;

                                      final_list.push(final_data);
                                  }
                              // console.log("list",final_list);

                          }
                          cb(null,{"data":final_list,"total":total_count});
                      });
                    }  else {
                        cb(null,{});
                    }

                  } catch (e) {
                      console.log("error",e);
                  }
                }

            }

          });


    };

    /*
    * this function used for set online users info
    * params type, data
    * return list of online users
    */
    Common.prototype.setOnlineUsers = function(type,id,socket_id,timestamp,flag,redisclient,cb){

      redisclient.get(type, function(err, data) {
        if (err) {
            console.log("error",err);
            cb(err,null);
        } else {
            if (data) {
              try {
                var reply = JSON.parse(data);
                if (!isEmpty(reply[id])) {
                    // reply = reply[id]
                  } else {
                    reply[id] = {};
                    reply[id]['socket'] = [];
                  }

                    if (flag) {
                        var index = reply[id]['socket'].indexOf(socket_id);
                        if (index!=-1) {
                              reply[id]['socket'].splice(index, 1);
                              if (!reply[id]['socket'].length) {
                                delete reply[id];
                              }
                        }
                    } else {

                      reply[id]['socket'].push(socket_id);
                      reply[id]['time'] = timestamp;
                    }


                  redisclient.set(type, JSON.stringify(reply));
              } catch (e) {
                  console.log("error",e);
              }
            } else {
              if (!flag) {
                // console.log("-------");
                var reply = {};
                reply[id] = {};
                reply[id]['socket'] = [];
                reply[id]['socket'].push(socket_id);
                reply[id]['time'] = timestamp;
                redisclient.set(type, JSON.stringify(reply));
              }
            }
            cb(null,reply);
        }
      });



    };


    /*
    * this function used for update query information for bot
    * params data object
    * return null
    */
    Common.prototype.updateQuaryBot = function(data, getStore){
        var final_list = [];
        var params ={};
        var sub_name = '';
        if (data.company) {
          if(data.city){
            sub_name += data.city.charAt(0).toUpperCase() + data.city.slice(1) +',';
          }
          if(data.country){
            sub_name += ' '+data.country.charAt(0).toUpperCase() + data.country.slice(1);
          }
          params['company'] = data.company +" "+sub_name;
        }
        if (data.flag) {
          params['flag'] = 'Y';
      } else {
          params['flag'] = 'N';
      }
        if (data.person_name) {
            params['person_name'] = data.person_name;
        }
        params['qid'] = data.qid;
        getStore.queryDb.updateQuery(params,function(err, data){
            if (err) {
                console.log("error",err);
            } else {

            }
        });

    };

    /*
    * this function used for update query information for bot
    * params data object
    * return null
    */
    Common.prototype.updateAnswerLog = function(data, getStore){
        var final_list = [];
        var params ={};

        params['qid'] = data.qid;
        params['answer'] = data.answer;
        params['source'] = data.source ? data.source : '';
        getStore.logDb.setLog(params,function(err, data){
            if (err) {
                console.log("error",err);
            } else {

            }
        });

    };

    /*
    * this function used for update query information for bot
    * params data object
    * return null
    */
    Common.prototype.setDownloadLog = function(data, getStore){

        getStore.logDb.setDownloadLog(data,function(err, data){
            if (err) {
                console.log("error",err);
            } else {

            }
        });

    };
    /*
    * this function used for get failedQueryData
    * return null
    */
    Common.prototype.getFailedQuery = function(type, getStore, limit, offset, fromDate, toDate, t_zone, flag,cb){
       var params = {"type":type,  "limit":limit, "offset":offset, "fromDate":fromDate, "toDate":toDate, "flag":flag}
       var final_data = [];
        getStore.queryDb.getFailedQuery(params,function(err, data){
            if (err) {
                console.log("error",err);
            } else {
              if (!isEmpty(data)) {
                  if (flag) {
                    // console.log("innnn",t_zone, data);

                    for (var i = 0; i <data.length; i++) {
                      var final_list = {};
                      final_list['queries'] = data[i].query;
                      final_list['channel'] = data[i].channel;
                      final_list['name'] = data[i].name;
                      // final_list['qid'] = data[i].qid;
                      var time_login = moment.unix(data[i].time).tz(t_zone).format('D-M-YYYY hh:mm A');
                      var timestr = time_login.split(' ');
                      final_list['date'] = timestr[0];
                      final_list['time'] = timestr[1]+' '+timestr[2];

                      final_data.push(final_list);
                    }
                    cb(null,final_data);

                  } else {
                    var failed_queries_count = {'count':data[0].count}
                    if (data && data[0].bot && data[0].platform){
                        failed_queries_count.bot = data[0].bot
                        failed_queries_count.platform = data[0].platform
                    }
                    cb(null, failed_queries_count);
                  }
              } else {
                cb(null,{});
              }

            }
        });
      }
        /*
        * this function used for get failedQueryData
        * return null
        */
        Common.prototype.getDownloadLog = function(type, getStore, limit, offset, fromDate, toDate, t_zone, flag,cb){
           var params = {"type":type,  "limit":limit, "offset":offset, "fromDate":fromDate, "toDate":toDate, "flag":flag}
           var final_data = [];
            getStore.logDb.getDownloadLog(params,function(err, data){
                if (err) {
                    console.log("error",err);
                } else {
                  if (!isEmpty(data)) {
                      // console.log("download link",data);
                      if (flag) {
                        var final_list = {};
                        for (var i = 0; i <data.length; i++) {
                          final_list['name'] = data[i].name;
                          final_list['download'] = data[i].download;
                          // final_list['qid'] = data[i].qid;
                          var time_login = moment.unix(data[i].time).tz(t_zone).format('D-M-YYYY hh:mm A');
                          var timestr = time_login.split(' ');
                          final_list['date'] = timestr[0];
                          final_list['time'] = timestr[1]+' '+timestr[2];

                          final_data.push(final_list);
                        }
                        // console.log("datttaa=============",final_data);
                        cb(null,final_data);

                      } else {

                        cb(null, {'count':data[0].count});
                      }
                  } else {
                    cb(null,{});
                  }

                }
            });

          };


          /*
          * this function used for get formated time
          * return data object
          */
          function createCalander(time, t_zone){
            var time_login = moment.unix(time).tz(t_zone).calendar(null,{
              sameDay: 'LT',
              nextDay: '[Tomorrow]',
              nextWeek: 'dddd MMM DD',
              lastDay: '[Yesterday] LT',
              lastWeek: '[Last] dddd LT',
              sameElse: 'D/M/YYYY LT'});
              return time_login;
          }

          /*
          * this function used check key exists in array of objects
          * return data object
          */
          function checkValue(data, key, value){
            for (var i = 0; i < data.length; i++) {

                if (data[i][key] == value) {
                    // console.log("**********",i,value);
                    return i;
                }
            }
            return "not"
          }


          /*
          * this function used for get chat logs
          * return data object
          */
          Common.prototype.getChatLog = function(type, getStore,user_id, limit, time_stamp, t_zone,cb){
             var params = {"type":type,  "limit":limit, "time_stamp":time_stamp, "user_id":user_id};
            //  console.log("params", time_stamp);
             var final_data = [];
             var last_timestamp = 0;
              getStore.logDb.getChatLog(params,function(err, data){
                  if (err) {
                      console.log("error",err);
                  } else {
                    if (!isEmpty(data)) {
                        var query_obj_list = [];
                        // console.log("here all adata",data);
                          // data = sortObject(data, 'answertime');
                          for (var i = 0; i <data.length; i++) {
                            var final_obj = {};
                            final_obj['answers'] = [];
                            var indx = checkValue(final_data, 'qid', data[i].qid);
                            if (indx == "not") {
                                final_obj['qid'] = data[i].qid;
                                final_obj['querytime'] = createCalander(data[i].querytime, t_zone);
                                final_obj['query'] = data[i].query;
                                final_obj['answers'].push({
                                  "aid":data[i].aid,
                                  "answer":data[i].answer,
                                  "answertime": createCalander(data[i].answertime, t_zone),
                                });
                                final_data.push(final_obj);
                            } else {
                              final_data[indx]['answers'].push({
                                "aid":data[i].aid,
                                "answer":data[i].answer,
                                "answertime": createCalander(data[i].answertime, t_zone),
                              });
                            }
                            if (last_timestamp <= 0 || last_timestamp > data[i].answertime) {
                                last_timestamp = data[i].answertime;
                            }

                          }
                          console.log("all_chat",final_data,last_timestamp);
                          cb(null,{"data":final_data, "timestamp":last_timestamp});

                    } else {
                      cb(null,{});
                    }

                  }
              });

            };

            /*
            * this function used for save notification if user is offline and send online users socket
            * return list of sockets
            */
            Common.prototype.sendComments = function(params, getStore, redisclient, type, save_flag,cb){

               var final_data = [];
               var ofline_users = [];
               var online_users = [];
              //console.log("type",params);
               redisclient.get(type, function(err, reply) {
                 if (err) {
                     console.log("error",err);
                     cb(err,null);
                 } else {
                     if (!isEmpty(reply)) {
                       try {
                         reply = JSON.parse(reply);
                        // console.log("reply", params);
                           // created for sorting
                           var reply_array = [];
                           var ids = [];
                           for(var id in reply){
                             ids.push(parseInt(id));
                           }
                          //  console.log("ids",ids);
                           for (var id in params.user_list) {
                             var indx = ids.indexOf(parseInt(params.user_list[id]));
                              // console.log("---",indx);
                             if (indx !== -1) {
                                  online_users.push(params.user_list[id]);
                             } else {

                                   ofline_users.push(params.user_list[id]);
                             }

                           }
                           //console.log("user--",online_users);
                           // add notification from calandar for analyst
                           if (!isEmpty(online_users) && save_flag) {
                              var param = {user_list: online_users, id:params.id, comment:params.comment, companyId:params.company_id, tabName: params.tab_name, imageUrl: params.image_url, type: params.type};
                              if (params.heading) {
                                  param['heading'] = params.heading;
                              }
                              getStore.logDb.setNotificationLog(param,true, function(err){
                                  if (err) {
                                      console.log("error in save notification",err);
                                  } else {
                                      cb(null, online_users);
                                  }
                              });
                           }
                           // store it for ofline users
                           if (!isEmpty(ofline_users)) {
                              var param = {user_list: ofline_users, id:params.id, comment:params.comment, companyId:params.company_id, tabName: params.tab_name, imageUrl: params.image_url, type: params.type};
                              if (params.heading) {
                                  param['heading'] = params.heading;
                              }
                              getStore.logDb.setNotificationLog(param,true, function(err){
                                if (err) {
                                    console.log("error in save notification",err);
                                } else {
                                    cb(null, online_users);
                                }
                              });
                           }



                         } catch (e) {
                             console.log("error",e);
                         }
                        if (!save_flag) {
                            cb(null, online_users);
                        }


                       } else {
                         //  no user is online
                          if (!isEmpty(params.user_list)) {
                            var param = {user_list: params.user_list, id:params.id, comment:params.comment, companyId:params.company_id, tabName: params.tab_name, imageUrl: params.image_url, type:params.type};
                            if (params.heading) {
                                param['heading'] = params.heading;
                            }
                             getStore.logDb.setNotificationLog(param,true, function(err){
                               if (err) {

                               }
                                cb(null, null);
                             });

                          }
                       }

                  }
                });

            };

            /*
            * this function used for save notification if user is offline and send online users socket
            * return list of sockets
            */
            Common.prototype.sendNotifications = function(params, getStore,cb){
              console.log("========in common");
              var c_id = "";
               var image_url = "";
                asyncLoop(params.events, function (events, next)
                {
                   if(events.company_id){
                               c_id = events.company_id;
                             }
                             var image_url = '';
                             if(events.image_url){
                               image_url = events.image_url;
                             }

                              var param = {user_list: [params.user_id], id:params.id, comment:events.response_text, companyId:c_id, tabName: params.tab_name, imageUrl: image_url, type:params.type};
                              if (events.company_name) {
                                  param['heading'] = events.company_name;
                              }
                              getStore.logDb.setNotificationLog(param,true, function(err){
                                  if (err) {
                                      console.log("error in save notification",err);
                                        next(err);
                      return;
                                  } else {
                                         // cb(null, []);
                                  }
                      next();
                              });

                },function (err)
                {
                   if(err) {
                  cb(err, null);
                   } else {
                      cb(null,[]);
                   }
                });





            };




            /*
            * this function used set outlook users if new then store also find type using analystDB
            * params object
            * return userId
            */
            Common.prototype.setOutlookUsers = function(param , getStore, cb){


                getStore.userDb.checkAuthUser(param.email,function(err, data){
                    if (err) {
                        console.log("error",err);
                        cb(err,null);
                    } else {
                        if (!isEmpty(data)) {
                          //user found
                              var user_id = data.id;
                              var type = data.type;
                              var name = data.firstName;
                              if ((!data.deviceId || !data.fcmId || !data.iosfcmId) && param.uid) {
                                  var uid = param.uid.split("@#@");
				  //console.log("-------",uid)
                                  getStore.userDb.updateUser({"type":data.type, "id":data.id, "uid":uid}, function(err){});
                              }
                              var response = {"user_id":user_id, "type": type, "name":name};

                              cb(null, response);
                        } else {
                            // user not found
                            // check type if it is analyst
                            getStore.userDb.checktype(param.email,function(err, tdata){
                                if (err) {
                                    console.log("error",err);
                                    cb(err,null);
                                } else {
                                    var type = "normal";
                                    if (!isEmpty(tdata)) {

                                          type = "analyst";
                                    }
				     if(param.uid){
					var uid = param.uid.split("@#@");
				     }	else {
					var uid = "";
				     }

                                    getStore.userDb.setUser(type, param.email, param.displayName, uid,function(err, udata){

                                        if (err) {
                                            return cb && cb(err, null);
                                        }
                                        if (!isEmpty(udata)) {
                                          var response = {"user_id":udata, "type": type, "name":param.displayName, };



                                            cb(null, response);
                                        }

                                    });
                                }
                            });
                        }

                    }
                });

            };
            /*
            * this function used set outlook users if new then store also find type using analystDB
            * params object
            * return userId
            */
            Common.prototype.setPassportData = function(param , redisclient, cb){
              // var user = {};
              if (param.flag == "get") {
                redisclient.get(param.oid, function(err, reply) {
                  if (err) {
                      console.log("error",err);
                      cb(err,null);
                  } else {
                      try {
                        //console.log("parse",reply);
                        var user = JSON.parse(reply);

                          return cb(null, user);

                      } catch (e) {
                        console.log("error in user parse",e);
                      }
                  }
                  return cb(null, null);
                });
              } else if(param.flag == "set"){
                  // console.log("dataaaaa",param);
                  delete param.profile.name;
                  delete param.profile.emails;
                  redisclient.set(param.oid,JSON.stringify(param.profile), function(err, data){
                  });

              }


                return cb(null, null);

            };
            /*
            * this function used for get notifications for a user
            * return data object
            */
            Common.prototype.getNotificationforUser = function(type, getStore, user_id, t_zone, limit, offset, tz_flag, redirect_url,cb){
               var params = {"type":type,"user_id":user_id};
               if (limit) {
                 params['limit'] = limit;
                 params['offset'] = offset;
               }
               params['tz_flag'] = tz_flag;
               if (redirect_url) {
                 params['redirect_url'] = redirect_url;
               }


               var final_data = [];
               var last_timestamp = 0;
              //  console.log("____",params);
                getStore.logDb.getNotificationforUser(params ,function(err, data){
                    if (err) {
                        console.log("error",err);
                    } else {
                      if (!isEmpty(data)) {

                            // data = sortObject(data, 'answertime');
                            for (var i = 0; i <data.length; i++) {
                                  var final_obj = {};
                                  final_obj['nid'] = data[i].nid;
                                  if (redirect_url && redirect_url=="addtime") {
                                      final_obj['time'] = createCalander(data[i].createdOn, t_zone);
                                  } else {
                                      final_obj['time'] = data[i].createdOn;
                                  }

                                  final_obj['notification'] = data[i].notification;
                                  if (data[i].heading) {
                                      final_obj['heading'] = data[i].heading;
                                  } else {
                                      final_obj['heading'] = "Notification";
                                  }
                        				  if(redirect_url) {
                        					final_obj['redirect_url'] = redirect_url;
                        				  }
                                  if (data[i].image) {
                                      final_obj['image_url'] = data[i].image;
                                  } else {
                                      final_obj['image_url'] = '';
                                  }

                                  if (data[i].companyId) {
                                      final_obj['companyId'] = data[i].companyId;
                                  } else {
                                      final_obj['companyId'] = "";
                                  }
                                  if (data[i].tabName) {
                                      final_obj['tabName'] = data[i].tabName;
                                  } else {
                                      final_obj['tabName'] = "";
                                  }

                                  final_obj['flag'] = data[i].send_flag;
                                  final_data.push(final_obj);
                                  if (last_timestamp <= 0 || last_timestamp > data[i].createdOn) {
                                      last_timestamp = data[i].createdOn;
                                  }
                              }

                            // console.log("all_chat",final_data,last_timestamp);
                            return cb(null,{"data":final_data,"timestamp":last_timestamp});

                      } else {
                        return cb(null,{});
                      }

                    }
                });

              };
              /*
              * this function used for save notification if user is offline and send online users socket
              * return list of sockets
              */
              Common.prototype.sendNotification = function(params, getStore, redisclient, type, cb){

                 var final_data = [];
                 var ofline_users = [];
                 var online_users = [];
                 redisclient.get(type, function(err, reply) {
                   if (err) {
                       console.log("error",err);
                       cb(err,null);
                   } else {
                       if (!isEmpty(reply)) {
                         try {
                           reply = JSON.parse(reply);
                          // console.log("reply", reply);
                             // created for sorting
                             var reply_array = [];
                             var ids = [];
                             for(var id in reply){
                               ids.push(id);
                             }
                             if (ids.indexOf(params.id) !== -1) {
                               var param = {user_list: [params.id], id:params.id, comment:params.comment};
                               if (params.heading) {
                                   param['heading'] = params.heading;
                               }
                               online_users.push(id);
                               getStore.logDb.setNotificationLog(param,false, function(){});
                             } else {
                               var param = {user_list: [params.id], id:params.id, comment:params.comment};
                               if (params.heading) {
                                   param['heading'] = params.heading;
                               }
                                getStore.logDb.setNotificationLog(param,true, function(){});
                             }


                           } catch (e) {
                               console.log("error",e);
                           }

                           cb(null, online_users); // there is no list

                         } else {
                           //  no user is onlines
                              var param = {user_list: [params.id], id:params.id, comment:params.comment};
                              if (params.heading) {
                                  param['heading'] = params.heading;
                              }
                               getStore.logDb.setNotificationLog(param,true, function(){});
                         }

                    }
                  });

              };

              /*
              * this function used for set online devices
              * params type, data
              * return list of online users
              */
              Common.prototype.setOnlineDevices = function(id,socket_id,flag,redisclient,cb){
                  // console.log("get",id);
                redisclient.get(id, function(err, data) {
                  if (err) {
                      console.log("error",err);
                      cb(err,null);
                  } else {
                      if (!isEmpty(data)) {
                        try {
                          var reply = JSON.parse(data);
                          if (!isEmpty(reply[id])) {
                              // reply = reply[id]
                            } else {
                              reply[id] = {};
                              reply[id]['socket'] = [];
                            }

                              if (flag) {
                                  var index = reply[id]['socket'].indexOf(socket_id);
                                  if (index!=-1) {
                                        reply[id]['socket'].splice(index, 1);
                                        if (!reply[id]['socket'].length) {
                                          delete reply[id];
                                        }
                                  }
                              } else {

                                reply[id]['socket'].push(socket_id);

                              }


                            redisclient.set(id, JSON.stringify(reply));
                        } catch (e) {
                            console.log("error",e);
                        }
                      } else {
                        if (!flag) {
                          // console.log("-------");
                          var reply = {};
                          reply[id] = {};
                          reply[id]['socket'] = [];
                          reply[id]['socket'].push(socket_id);
                          redisclient.set(id, JSON.stringify(reply));
                        }
                      }
                      cb(null,reply);
                  }
                });



              };

              /*
              * this function used for get online devices list
              * params type, data
              * return list of online sockets
              */
              Common.prototype.getOnlineDevice = function(id,redisclient,cb){
                var socket_list = [];
                redisclient.get(id, function(err, reply) {
                  if (err) {
                      console.log("error",err);
                      cb(err,null);
                  } else {

                        if (!isEmpty(reply)) {
                            try {
                                reply = JSON.parse(reply);
                                for (var ids in reply) {

                                      socket_list = reply[ids]['socket'];

                                }
                                cb(null,socket_list);
                            } catch (e) {
                               console.log("error in parsing online users",e);
                            }
                      } else {
                        cb(null,socket_list);
                      }
                  }
                });
              };

              /*
              * function for send notification to android
              * params userType
              * return array of ids matched with type
              */
              Common.prototype.sendAndroidNotification = function(id, data, flag){
                if (!isEmpty(data)) {
		flag = typeof flag  !== 'undefined' ? flag : true;
	        if(flag){
		     var payload = {
                     data: {
                       title: data.heading,
                       body: data.notification,
                       redirectionUrl:data.data.redirectionUrl
                     },

                   };
		} else {
                  var payload = {
                     notification: {
                       title: data.heading,
                       body: data.notification,
                       redirectionUrl:data.data.redirectionUrl
                     },

                   };
                }
		 //console.log("payload",payload);
                  // Send a message to the device corresponding to the provided
                  // registration token.
                  firebase.messaging()
                    .sendToDevice(id, payload)
                    .then(function (response) {
                      // See the MessagingDevicesResponse reference documentation for
                      // the contents of response.
                      console.log("Successfully sent message fcm:", response);
                    })
                    .catch(function (error) {
                      console.log("Error sending message: fcm", error);
                    });
                }


              };


             /*
             * function for get overall feedback
             * params data
             * return feedback data
             */
             Common.prototype.getOverallFeedback = function(getStore ,param,cb){
               var final_list = [];
                //console.log("ids list", param);
                 getStore.queryDb.getOverallFeedback(param,function(err, data){
                     if(err){
                       console.log("erro occured",err);
                       return cb(err, null);
                     } else {
                       //console.log("ids list", data);
                       if (data) {
                         for (var j = 0; j < data.length; j++) {
                               var final_data = {};
                               final_data['feedback'] = data[j].feedback;
                               final_data['user_name'] = data[j].name;
                               final_data['channel'] = data[j].channel;
                               var time_login = moment.unix(Math.round(data[j].time)).tz(param.timezone).format('D-M-YYYY hh:mm A');
                               var timestr = time_login.split(' ');
                               final_data['date'] = timestr[0];;
                               final_data['time'] = timestr[1]+' '+timestr[2];

                               final_list.push(final_data);
                           }

                       // console.log("list",final_list);


                       }
                       return cb(null,final_list);;
                     }
                 });


             };
             /*
             * function for get user list for newsletter from solr
             * params query
             * return user data
             */
            Common.prototype.autocompletenewsletteruser =  function (query, cb){
               var suggestions = [];
               req('http://localhost:8983/solr/newsletter_recepients/select?q=' +query+ '&qt=dismax_ac&indent=true&rows=100&sort=name_str+asc&wt=json', function (error, status,response ) {
                  if (error) {
                      cb(error, null);
                  }
                   if (!error && status.statusCode == 200) {
                       response = JSON.parse(response);
                       if ((response.hasOwnProperty("response")) && (response["response"].hasOwnProperty("numFound")) && (response["response"]["numFound"] >0)){
                           for (comp in response["response"]["docs"]){
                               suggestions[comp] = {"name":response["response"]["docs"][comp]["name"] ,"id":response["response"]["docs"][comp]["id"],"emailid":response["response"]["docs"][comp]["emailid"],"type":response["response"]["docs"][comp]["usertype"]};
                           }
                          //  console.log("|||----->>>" ,suggestions);
                          return cb(null,suggestions);
                       }
                    }
                    return cb(null,suggestions);
               });
            };

            /*
            * function for get company list for newsletter from solr
            * params query
            * return company data
            */
           Common.prototype.autocompletenewslettercompany =  function (query, cb){
             var suggestions = [];
		query = query.replace(regex_newsletter_comp, "");
              req('http://localhost:8983/solr/newsletter_companies3/select?q=' +query+ '&qt=dismax_ac&indent=true&rows=100&sort=company_name_str+asc&wt=json', function (error, status,response ) {
                  if (error) {
                      cb(error, null);
                  }
                  if (!error && status.statusCode == 200) {
                      response = JSON.parse(response);
                      if ((response.hasOwnProperty("response")) && (response["response"].hasOwnProperty("numFound")) && (response["response"]["numFound"] >0)){
                          for (comp in response["response"]["docs"]){
                              suggestions[comp] = {"company_name":response["response"]["docs"][comp]["company_name"] ,"id":response["response"]["docs"][comp]["id"]};
                          }
                          // console.log("|||----->>>" ,suggestions);
                          return cb(null,suggestions);
                      }
                   }
                   return cb(null,suggestions);
              });
           }

           /*
           * function for get company list for newsletter from solr
           * params query
           * return company data
           */
          Common.prototype.getnewsleterwithuser =  function (param, getStore, cb){
            getStore.newsletterDb.getNewsletter(param, function(err, ndata){
              if (err) {
                  console.log("error in get newsletter", err);
                  return cb(err, null);
              } else {


                    var user_data = {};
                    asyncLoop(ndata, function (news_data, next)
                		{
                        getStore.newsletterDb.getUserForNotification({id:news_data.id}, function(err, udata){
                          if (err) {
                              console.log("error in save notification",err);
                              next(err);
                			        return;
                          } else {
                            user_data[news_data.id] = udata;
                          }
                		      next();
                        });

                		},function (err)
                		{
                		   if(err) {
                			      cb(err, null);
                		   } else {

                         for (var i = 0; i < ndata.length; i++) {
                             ndata[i].createdOn = moment.unix(ndata[i].createdOn).tz(param.timezone).format('DD-MM-YYYY hh:mm A');
                             ndata[i].updatedOn = moment.unix(ndata[i].updatedOn).tz(param.timezone).format('DD-MM-YYYY hh:mm A');
                             ndata[i]['udata'] = user_data[ndata[i].id];
                          }
                          getnewsleterwithcompany(ndata,getStore,cb)
                		   }

                         //cb(null, ndata);
                		});

                }


                  });


            }


             /*
           * function for get company list for newsletter from solr
           * params query
           * return company data
           */
          getnewsleterwithcompany =  function (ndata, getStore, cb){

                    var user_data = {};
                    asyncLoop(ndata, function (news_data, next)
                		{
                        getStore.newsletterDb.getCompanyForNotification({id:news_data.id}, function(err, udata){
                          if (err) {
                              console.log("error in save notification",err);
                              next(err);
                			        return;
                          } else {
                            user_data[news_data.id] = udata;
                          }
                		      next();
                        });

                		},function (err)
                		{
                		   if(err) {
                			      cb(err, null);
                		   } else {

                         for (var i = 0; i < ndata.length; i++) {
                             ndata[i]['cdata'] = user_data[ndata[i].id];
                          }
                		   }

                         cb(null, ndata);
                		});







            }








    module.exports = new Common();
