var moment = require('moment');
var Common = function () {};

    Common.prototype.log = function () {
      console.log('buz!');
    };

    /*
    * function for genrate query id
    * params companyId companyName userId sessionId channel
    * return id
    */
    Common.prototype.getQueryIdForPlatform = function (companyId, companyName, userId, sessionId, channel, getStore){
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

    };

    /*
    * function for genrate query id
    * params query userId sessionId channel
    * return id
    */
     Common.prototype.getQueryIdForBot = function(query,userId, sessionId, channel, getStore){
      var id = 0;
      if (query && userId && sessionId) {
        var params = {"query":query, "userId":userId,  "sessionId":sessionId, "channel":channel }
        getStore.queryDb.setQuery(params,"botInsert",function(err, data){
            if(err){
              console.log("erro occured",err);
            } else {
              console.log("qdata",data);
              id = data;
            }
        });
      }
      return id;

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
    * this function checks if object or array is empty
    * params object or array
    * return boolean false if empty otherwise false
    */
    Common.prototype.processFeedback = function(data, getStore, cb){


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

                // console.log("list",final_list);
                cb(null,final_list);
            }
        });
      }
    };

    /*
    * this function used for get top users based on query
    * params type, limit, offset
    * return boolean false if empty otherwise false
    */
    Common.prototype.getTopUsers = function(type,getStore,limit,offset ,cb){


        var final_list = [];
        var param = {"type":type,"limit":limit,"offset":offset,"flag":0}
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
                        final_list.push(final_data);
                    }
                }

                console.log("list",final_list);
                cb(null,final_list);
            }
        });

    };

    /*
    * this function used for get top users based on session
    * params type, limit, offset
    * return boolean false if empty otherwise false
    */
    Common.prototype.getTopUsersSession = function(type,getStore,limit,offset ,cb){


        var final_list = [];
        var param = {"type":type,"limit":limit,"offset":offset,"flag":0}
        getStore.userDb.getTopUsersOnSession(param,function(err, data){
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
                        final_list.push(final_data);
                    }
                }
                cb(null,final_list);
            }
        });

    };

    /*
    * this function used for get top account searches
    * params type, limit, offset
    * return object
    */
    Common.prototype.getTopAccountSearch = function(type,getStore,limit,offset, fromDate, toDate, search_type, cb){


        var final_list = [];
        var param = {"type":type,"limit":limit,"offset":offset,"flag":0, fromDate:fromDate, toDate:toDate}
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
                }
                cb(null,final_list);
            }
        });

    };


    /*
    * this function used for get and set online users info
    * params type, data
    * return list of online users
    */
    Common.prototype.getOnlineUsers = function(type,cb){


          redisclient.get(type, function(err, reply) {
            if (err) {
                console.log("error",err);
                cb(err,null);
            } else {
                if (!isEmpty(reply)) {
                  try {
                    reply = JSON.parse(reply);
                  } catch (e) {
                      console.log("error",e);
                  }
                }
                cb(null,reply);
            }
          });


    };

    /*
    * this function used for set online users info
    * params type, data
    * return list of online users
    */
    Common.prototype.setOnlineUsers = function(type,id,socket_id,flag,redisclient,cb){

      redisclient.get(type, function(err, reply) {
        if (err) {
            console.log("error",err);
            cb(err,null);
        } else {
            if (!isEmpty(reply)) {
              try {
                reply = JSON.parse(reply);
                if (flag) {
                    var index = reply.indexOf(socket_id);
                    console.log(index);
                    if (index!=-1) {
                          reply.splice(index, 1);
                    }
                    console.log("reply",reply);
                } else {
                  reply.push(socket_id);
                }
                redisclient.set(type, JSON.stringify(reply));

              } catch (e) {
                  console.log("error",e);
              }
            } else {
              if (!flag) {
                var reply = [];
                reply.push(socket_id);
                console.log(type, reply);
                redisclient.set(type, JSON.stringify(reply));
              }
            }
            cb(null,reply);
        }
      });



    };



    module.exports = new Common();
