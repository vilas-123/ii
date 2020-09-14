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
var MongoClient = require('mongodb').MongoClient;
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
    //common.getOnlineSockets(type,redisclient,id,function(err, sdata){
    //    if (err) {
    //      console.log("errr",err);
    //      if (sid) {
    //            io.to(sid).emit(event_name, data);
    //      }
    //
    //    } else {
    //      if (!common.isEmpty(sdata)) {
    //
    //          for (var id1 in sdata) {
    //            if (sdata[id1]) {
    //
    //                if (sdata[id1] != sid) {
    //                  //io.to("user_id"+id).emit(event_name, data);
    //                }
    //            }
    //          }
    //          // emit to room
    //            io_redis.to("user_id"+id).emit(event_name, data);
    //
    //
    //      } else {
    //        if (sid) {
    //          console.log("user_id=====================");
    //              io_redis.to(sid).emit(event_name, data);
    //        }
    //      }
    //    }
    //
    //});
    io_redis.to("user_id"+id).emit(event_name, data);
  }

}




/*
* send msg to all sockets
*/

function emitToDevice(id, data, event_name){

  if (data && event_name) {

    io_redis.to("device"+id).emit(event_name, data);

  }

}




io.sockets.on("connection", function(socket) {
    // socket.on('time', function(data){
    //     io_redis.emit('resp_message_bot', {answer_text: "hi", type: "bot", user_id: 2})
    // });

    socket.on("response_decider", function(data){
        //console.log("received response from response_decider1111",data);
        //return;
        var sid = data.sessionId;
        if(data.user_type && data.user_type == 'analyst')
      	{
      	     emitToAllSockets(sid, data.user_id, 'normal', data, "resp_message_bot");
      	} else {

        common.getOnlineIDs('normal',redisclient, data.user_id,data.response_text, getStore, function(err, sdata){
            if (err) {

            } else{
              // console.log("called here", sdata);
              if (!sdata) { // user is offline so no need to send msgs
		console.log("ooooooooooo");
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
                                  common.sendAndroidNotification(list.fcmId, {"heading":"New Message","notification":data.response_text, data:{}}, true)
                              }
			      if (list.iosfcmId) {
                                  common.sendAndroidNotification(list.iosfcmId, {"heading":"New Message","notification":data.response_text, data:{}}, false)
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
        }
        if (data.response_text) {
          //send updated answer to admin also
          data['type'] = "bot";
          emitToAllSockets(null, 0, 'admin', data, "resp_message_bot_to_admin");
        }



    });


    // send call to merge ppts
     socket.on("download_merged_ppt", function(data) {
       if (!common.isEmpty(data)) {
          emitToAllSockets(null, data.user_id, "normal", data, "download_selected_ppt_bot");
       }
     });

     //update newsletter subscription
      socket.on("send_profile_data", function(data) {
         console.log("received newsletter subscription" + data);
       if (!common.isEmpty(data)) {
          emitToAllSockets(null, data.userId, 'normal', data, "profile_status");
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
    * this event added for set context on bot page
    */
     socket.on("contexts_name_to_ui_processor", function(redis_data, session_id){
         emitToAllSockets(session_id, redis_data.query_details.user_id, 'normal', {redis_data:redis_data, session_id:session_id}, "contexts_name_to_ui");
     });

     /*
     * this event added for send data from all tabs to bot responder
     */
     socket.on("platform_tab_data_bot", function(data){
         //  console.log("platform_tab_data_bot",data);
         dataToSend = JSON.stringify(data);
         gearman_client.submitJob(responder, dataToSend, background=true);

     });
     /*
     * this event added for send landing page data on platform
     */
     socket.on('asmi_intro_user_form', function(asmi_intro_user_form){
        console.log("USER asmi intro data",asmi_intro_user_form);
         var socket_id = asmi_intro_user_form.sId
         console.log("socket_id",  socket_id);
         io_redis.to(socket_id).emit("asmi_intro_user_form", asmi_intro_user_form);
     });


     socket.on('landing_page_data', function(landing_page_data){
         var socket_id = landing_page_data.sId
         delete landing_page_data.sId
         console.log("socket_id",  socket_id);
         console.log("\n\ninitial_data", landing_page_data)
         io_redis.to(socket_id).emit("initial_data", landing_page_data);
     });

     /*
     * this event added for send landing page data on platform
     */
     socket.on('analyst_landing_page_data', function(analyst_page_data){
         var socket_id = analyst_page_data.sId
         delete analyst_page_data.sId
         console.log("socket_id",  socket_id);
        //  console.log("\nanalyst_page_data", analyst_page_data)
         io_redis.to(socket_id).emit("analyst_page_data", analyst_page_data);
     });

     /*
     * this event added for send Company Logo and opportunities on platform
     */
     socket.on('logo_and_opp', function(logo_opp_data){
         var socket_id = logo_opp_data.sId
         delete logo_opp_data.sId
         io_redis.to(socket_id).emit("logo_and_opp_to_ui", logo_opp_data);
     });
     /*
     * this event added for send opportunity page data on platform
     */
     socket.on('opportunity_page_data', function(opportunity_page_data){
         var socket_id = opportunity_page_data.sId
         delete opportunity_page_data.sId
         io_redis.to(socket_id).emit("opportunity_page_data_to_ui", opportunity_page_data);
     });

     /*
     * this event added for send data for excel_interface
     */
     socket.on('asmi_data_request', function(asmi_data){
         // console.log("\n\t geographic_data", geographic_data);
         socket_id = asmi_data.sId
         delete asmi_data.sId
         io_redis.to(socket_id).emit("asmi_data_request_to_ui", asmi_data.data);
     });

     socket.on('icp_product_content_data', function(asmi_data){
         //console.log("icp_product_content_data", asmi_data);
         socket_id = asmi_data.sId
         delete asmi_data.sId
         io_redis.to(socket_id).emit("icp_product_content_data_to_ui", asmi_data);
     });

     /*
     * this event added to send intent data on salesforce
     */
     socket.on('salesforce_intent_data', function(intent_data){
         var socket_id = intent_data.sId
         delete intent_data.sId
         io_redis.to(socket_id).emit("salesforce_intent_data_to_ui", intent_data);
     });

     /*
     * this event added for send propensity_page_data on platform
     */
     socket.on('propensity_graph_data', function(data){
         var socket_id = data.sId
         delete data.sId
         io_redis.to(socket_id).emit("propensity_graph_data_to_ui", data);
     });

     /*
     * this event added for send propensity_page_data on platform
     */
     socket.on('propensity_page_data', function(propensity_page_data){
         var socket_id = propensity_page_data.sId
         delete propensity_page_data.sId
         io_redis.to(socket_id).emit("propensity_page_data_to_ui", propensity_page_data);
     });


     /*
     * this event added to handle filters data for relationship summary widget on propensity page
     */
     socket.on('propensity_filters_data', function(propensity_page_data){
         var socket_id = propensity_page_data.sId
         delete propensity_page_data.sId
         io_redis.to(socket_id).emit("propensity_filters_data_to_ui", propensity_page_data);
     });

     /*
     * this event added to send propensity_grid_data on platform
     */
     socket.on('propensity_grid_data', function(propensity_grid_data){
         var socket_id = propensity_grid_data.sId
         delete propensity_grid_data.sId
         io_redis.to(socket_id).emit("propensity_grid_data_to_ui", propensity_grid_data);
     });

     /*
     * this event added to send campaign_flow_questions data on platform
     */
     socket.on('campaign_flow_questions', function(campaign_flow_questions){
         var socket_id = campaign_flow_questions.sId
         delete campaign_flow_questions.sId
         io_redis.to(socket_id).emit("campaign_flow_questions_to_ui", campaign_flow_questions);
     });

     /*
     * this event added to send campaign_flow_questions data on platform
     */
     socket.on('campaign_history_data', function(campaign_history_data){
         var socket_id = campaign_history_data.sId
         delete campaign_history_data.sId
         io_redis.to(socket_id).emit("campaign_history_data_to_ui", campaign_history_data);
     });

     /*
     * this event added to send MarketingView data on platform
     */
     socket.on('marketing_view_data', function(marketing_view_data){
         var socket_id = marketing_view_data.sId
         delete marketing_view_data.sId
         io_redis.to(socket_id).emit("marketing_view_data_to_ui", marketing_view_data);
     });


     /*
     * this event added to send MarketingView data on platform
     */
     socket.on('cust_ref_dashboard', function(cust_ref_dashboard_data){
         var socket_id = cust_ref_dashboard_data.sId
         delete cust_ref_dashboard_data.sId
         io_redis.to(socket_id).emit("cust_ref_dashboard_data_to_ui", cust_ref_dashboard_data);
	 console.log("cust_ref_dashboard data sent!!")
     });

     /*
     * this event added to send campaign_analyzer data on platform
     */
     socket.on('campaign_analyzer', function(marketing_view_data){
         var socket_id = marketing_view_data.sId
         delete marketing_view_data.sId
         io_redis.to(socket_id).emit("campaign_analyzer_data_to_ui", marketing_view_data);
     });
     /*
     * this event added to send campaign_analyzer_pagination data on platform
     */
     socket.on('campaign_analyzer_pagination', function(marketing_view_data){
         console.log('campaign_analyzer_pagination')
         var socket_id = marketing_view_data.sId
         delete marketing_view_data.sId
         io_redis.to(socket_id).emit("campaign_analyzer_pagination_data_to_ui", marketing_view_data);
     });
     /*
     * this event added to send competition_view_dashboard data on platform
     */
     socket.on('competition_view_dashboard', function(competition_view_dashboard_data){
         var socket_id = competition_view_dashboard_data.sId
         delete competition_view_dashboard_data.sId
         io_redis.to(socket_id).emit("competition_view_dashboard_data_to_ui", competition_view_dashboard_data);
     });
     /*
     * this event added to send competition_view_dashboard_pagination data on platform
     */
     socket.on('competition_view_dashboard_tweets', function(competition_view_dashboard_data){
         var socket_id = competition_view_dashboard_data.sId
         delete competition_view_dashboard_data.sId
         io_redis.to(socket_id).emit("competition_view_dashboard_tweets_data_to_ui", competition_view_dashboard_data);
     });

     socket.on('competition_view_dashboard_blogs', function(competition_view_dashboard_data){
         var socket_id = competition_view_dashboard_data.sId
         delete competition_view_dashboard_data.sId
         io_redis.to(socket_id).emit("competition_view_dashboard_blogs_data_to_ui", competition_view_dashboard_data);
     });

     
     socket.on('competition_view_dashboard_themes', function(competition_view_dashboard_data){
         var socket_id = competition_view_dashboard_data.sId
         delete competition_view_dashboard_data.sId
         io_redis.to(socket_id).emit("competition_view_dashboard_themes_data_to_ui", competition_view_dashboard_data);
     });
     /*
     * ASMI v3 DATA t0 UI
     */
     socket.on('asmi_v3_emit', function(asmi_v3_data){
         var socket_id = asmi_v3_data.socket_id
         delete asmi_v3_data.socket_id
         io_redis.to(socket_id).emit("asmi_v3_from_dev_to_ui",asmi_v3_data );
     });

     /*
     * this event added for send alexa OTP on platform
     */
     socket.on('alexa_otp_response', function(data){
        var socket_id = data.socket_id;
        io_redis.to(socket_id).emit("alexa_otp_response", data.otp);
     });
     /*
     * this event added for send alexa loader on platform
     */
     socket.on('alexa_loader', function(data){
         var socket_id = data.socket_id;
         io_redis.to(socket_id).emit("alexa_loader", data);
     });

     /*
     * this event added for send alexa results on platform
     */
     socket.on('alexa_results', function(data){
         var socket_id = data.socket_id;
         io_redis.to(socket_id).emit("alexa_results", JSON.parse(data.data));
     });

     /*
     * this event added for send competition view classification results
     */
     socket.on('competition_view_correction', function(data){
         var socket_id = data.socket_id;
         delete data.socket_id;
         io_redis.to(socket_id).emit("competition_view_correction_to_ui", data);
     });

     /* this event added to send marketing dependency data */
     socket.on('marketing_dependency_call', function(data){
         var socket_id = data.socket_id;
         delete data.socket_id;
         //console.log("MARKETING REQUEST TYPE ", data.request_type);
         if (data.request_type == "get_marketing_dependence_data") {
              io_redis.to(socket_id).emit("marketing_dependency_data_to_ui", data);
         }
         if (data.request_type == "marketing_dependency_data_to_play") {
              io_redis.to(socket_id).emit("marketing_dependency_data_to_play", data);
         }
     });

     /*
     * this event added to render 404 not found HTML page when company_id / opportunity_id is incorrect
     */
     socket.on('page_not_found', function(data){
         var socket_id = data.sId;
         delete data.sId
         console.log("404 ERROR: ", socket_id, data);
         io_redis.to(socket_id).emit("page_not_found", data);
     });

     /*
     * this event added for send data overveiw tab on platform
     */
     socket.on('tata_overview', function(overview_data){
        //  console.log("\n\noverview_data", overview_data)
         var socket_id = overview_data.sId
         delete overview_data.sId
         io_redis.to(socket_id).emit("tata_overview_to_ui", overview_data);

     });
     /*
     * this event added for send data geographic tab on platform
     */
     socket.on('tata_geographic_presence', function(geographic_data){
         // console.log("\n\t geographic_data", geographic_data);
         socket_id = geographic_data.sId
         delete geographic_data.sId
         io_redis.to(socket_id).emit("tata_geographic_presence_to_ui", geographic_data);
     });

     /*
     * this event added for send data finance tab on platform
     */
     socket.on('tata_finance', function(finance_data){
         //console.log("\n\t tata_finance", finance_data);
         socket_id = finance_data.sId
         delete finance_data.sId
         io_redis.to(socket_id).emit("tata_finance_to_ui", finance_data);
     });
     /*
     * this event added for send data people profile page
     */
     socket.on('tata_profile', function(data){
         // console.log("\n\t profile", data);
         socket_id = data.sId;
         delete data.sId;
         io_redis.to(socket_id).emit("tata_profile_socket_to_ui", data);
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
                             io_redis.to(socket_id).emit("tata_download_link_to_ui",items[0].link);
                         }
                     });
                 });
             });
         }


     });

     /*
     * this event added for send data people tab on platform
     */
     socket.on('tata_people', function(people_data){
         // console.log("\n\t tata_people", people_data);
        if (people_data) {
         people_data = JSON.parse(people_data);
         socket_id = people_data.sId
         delete people_data.sId
         io_redis.to(socket_id).emit("tata_people_to_ui", JSON.stringify(people_data));
        }
     });
     /*
     * this event added for send data ppt on platform
     */
     socket.on('tata_ppt', function(data){
         socket_id = data.sId;
         delete data.sId
        //  console.log("\n\socket_id===>", socket_id);
         io_redis.to(socket_id).emit("tata_download_link_to_ui", data);
        //  console.log("\n\tupdated_ppt===>", data);
     });

     socket.on('tata_ppt_path',function(data){
         socket_id = data.sId;
         delete data.sId
        //  console.log("\n\socket_id===>", socket_id);
         io_redis.to(socket_id).emit("tata_download_pptpath_to_ui", data);
        //  console.log("\n\tupdated_ppt===>", data);


     })
     /*
     * this event added for send data ppt on bot
     */
     socket.on("ppt_created",function(valz){
         jsonContent = JSON.parse(valz);
         socket_id = jsonContent.socket_id;
         // console.log("received ppt link", socket_id);
         io_redis.to(socket_id).emit('resp_message_bot', jsonContent);
    });

    /*
    * this event added for send data strategy on platform
    */
    socket.on('tata_strategy', function(strategy_data){
        //console.log("\n\t tata_people", strategy_data);
        socket_id = strategy_data.sId
        delete strategy_data.sId
        io_redis.to(socket_id).emit("tata_strategy_to_ui", strategy_data);
    });
    /*
    * this event added for send data swot platform
    */
    socket.on('tata_swot', function(swot_data){
        //console.log("\n\t tata_swot", swot_data)
        socket_id = swot_data.sId
        delete swot_data.sId
        io_redis.to(socket_id).emit("tata_swot_to_ui", swot_data);
    });
    /*
    * this event added for send data vendor on platform
    */
    socket.on('tata_vendor_data_to_node', function(data){

        socket_id = data.sId;
        io_redis.to(socket_id).emit("tata_vendor_data_to_ui", data);
    });
    /*
    * this event added for send data client relation on platform
    */
    socket.on('tata_client_relation_socket', function(client_relation_data){
        // console.log("\n\t client_relation_data", client_relation_data);
        socket_id = client_relation_data.sId
        delete client_relation_data.sId
        io_redis.to(socket_id).emit("tata_client_relation_socket_to_ui", client_relation_data);
    });

    /*
    * this event added for send data ict on platform
    */
    socket.on('tata_ict', function(ict_data){

        socket_id = ict_data.sId;
        delete ict_data.sId;
        io_redis.to(socket_id).emit("tata_ict_to_ui", ict_data);
    });
    /*
    * this event added for send data recent on platform
    */
    socket.on('tata_recent_development', function(recent_development_data){
        //console.log("\n\t tata_recent_development", recent_development_data);
        socket_id = recent_development_data.sId
        delete recent_development_data.sId
        io_redis.to(socket_id).emit("tata_recent_development_data_to_ui", recent_development_data);
    });
    /*
    * this event added for send data resp company
    */
    socket.on("platform_return_data", function(data){
          var socket_id = data.session_id;
          io_redis.to(socket_id).emit('resp_company', data.search_results)
      });
      /*
      * this event added for send data default company
      */
      socket.on('set_default_company', function(data){
          var socket_id = data.socket_id;
          // console.log("========>",data)
          delete data.socket_id
          io_redis.to(socket_id).emit("set_company_platform", data);
      });

      /*
      * this event added for send data sharepoint to platform
      */
      socket.on('platform_sharepont', function(dataToNode){
        if (dataToNode && dataToNode.data) {
          var socket_id = dataToNode.sId;
           io_redis.to(socket_id).emit("tata_sharepoint_to_platform",dataToNode);
        }

      });

      /*
      * this event added for send data sharepoint to platform
      */
      socket.on('get_address_details', function(dataToNode){
        dataToNode = JSON.parse(dataToNode);
        // console.log("In get_address_details", dataToNode, dataToNode["address_details"]);
        if (dataToNode && dataToNode.address_details) {
          console.log("In if Condition");
          var socket_id = dataToNode.sId;
           io_redis.to(socket_id).emit("receivedAddrsList",dataToNode.address_details);
        }
      });


      /*
      * this event added for send data research tab to platform
      */
      // socket.on('company_details_accenture', function(dataToNode){
      //   if (dataToNode) {
     	//     var dataToNode = JSON.parse(dataToNode);
      //     var socket_id = dataToNode.sId;
      //     var params = {"companyId":dataToNode['company_id']};
      //     var analystPointOfview = getStore.logDb.getAnalystPointOfView(params, function(err ,data){
      //       if (err) {
      //           console.log("error in get analyst point of view", err);
      //           // io_redis.to(socket_id).emit("tata_company_overview_crisil", dataToNode);
      //       } else{
      //           if(data){
      //             dataToNode['point_of_view'] = data;
      //           }
      //       }
      //       io_redis.to(socket_id).emit("tata_company_overview_crisil", dataToNode);

      //     });

      //   }
      // });


        socket.on('company_details_accenture', function(dataToNode){
        if (dataToNode) {
          var dataToNode = JSON.parse(dataToNode);
          var socket_id = dataToNode.sId;
          var params = {"companyId":dataToNode['company_id']};
          //console.log("+++++++++",dataToNode);
          var analystPointOfview = getStore.logDb.getAnalystPointOfView(params, function(err ,data){
            if (err) {
                console.log("error in get analyst point of view", err);
                // io_redis.to(socket_id).emit("tata_company_overview_crisil", dataToNode);
            } else{
                if(data){
                  dataToNode['point_of_view'] = data;
                }
            }

            if("product" in dataToNode){
              io_redis.to(socket_id).emit("tata_company_overview_crisil_Products", dataToNode);
            }else if("shareholding_pattern" in dataToNode  || "shareholding_pattern_table" in dataToNode  || "shareholding_pattern_table_heading" in dataToNode){
              console.log('+++++sahre');
              io_redis.to(socket_id).emit("tata_company_overview_crisil_ShareholdingPattern", dataToNode);

            }else  if("financial_results_table" in dataToNode || "financial_results" in dataToNode){
              io_redis.to(socket_id).emit("tata_company_overview_crisil_FinancialResults", dataToNode);
            }else if("expansion_data" in dataToNode){
              io_redis.to(socket_id).emit("tata_company_overview_crisil_ExpansionDetails", dataToNode);
            }else if("technology_data" in dataToNode){
              io_redis.to(socket_id).emit("tata_company_overview_crisil_Technology", dataToNode);
            }else if('plant_locations_list' in dataToNode || 'plant_locations' in dataToNode){
              io_redis.to(socket_id).emit("tata_company_overview_crisil_PlantLocations", dataToNode);
            }else if('financial_analysis_table' in dataToNode){
              io_redis.to(socket_id).emit("tata_company_overview_crisil_FinancialAnalysis", dataToNode);
            }

          });

        }
      });


      /*
      * this event added for send data heatmap on platform
      */
      socket.on('tata_heatmap', function(data){
          //console.log("\n\t heatmap", data);
          var socket_id = data.socket_id
          delete data.socket_id;
          io_redis.to(socket_id).emit("tata_heatmap_data_to_ui", data);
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
            // console.log("udata ",udata);
              if(!common.isEmpty(udata)){
                var user_list = [];
                // for(var user in udata){
                //     user_list.push(user.id);
                // }
                for(var row in udata){
                  // if company_id present in notification
                  var c_id = '';
                  user_list.push(udata[row].id);





                  //get heading and text
                var params = { events : data[udata[row].emailId], id: 0, user_id :udata[row].id, tab_name:"overview", type:"notification" }
                common.sendNotifications(params, getStore,function(err, sdata){
                    if (err) {
                        console.log("error in get user notification", err);
                    } else {

                            // send notification to all users for wich notifiation is recieved

                              var final_list = [];
                              var redirect_url = "";
			                        var serverPort_redirect = "";
                              // path for asmi
                              if(ui_config.serverip.indexOf("asmi") === -1){
			                                serverPort_redirect = ":"+config.serverport;
			                         }
  			                      // if(data[udata[row].emailId][0].company_id)
			                        // {
                          		// 		if(udata[row].deviceId) {
                          		// 		 redirect_url = ui_config.serverProtocol + ui_config.serverip +serverPort+ "/device?guid="+udata[row].deviceId+"&companyId="+encodeURIComponent(data[udata[row].emailId][0].company_id) + "&tabName=overview";
                          		// 		}
                      			  // }
                              common.getNotificationforUser(udata[row].type, getStore, udata[row].id, "Asia/Kolkata", 0, 0, false, "", function(err, ndata){
				console.log("called here");
                                if (err) {
                                    console.log("error in get notification", err);
                                } else{
                                      //console.log("data",ndata);
                                  if (!common.isEmpty(ndata)) {
					console.log("coune", ndata.data.length);
					//var nids = [];
    				                          for (var i = 0; i < ndata.data.length; i++) {
                                        //nids.push(ndata.data[i].nid);
                                        if (udata[row].type == 'normal') {
                                          if (udata[row].fcmId) {
                                              if (ndata.data[i].flag = "N") {
                                    					    if(ndata.data[i].companyId)	{
                                    						        redirect_url = ui_config.serverProtocol + ui_config.serverip + serverPort_redirect+"/device?fcmId="+udata[row].fcmId+"&companyId="+encodeURIComponent(ndata.data[i].companyId) + "&tabName="+ encodeURIComponent(ndata.data[i].tabName);
                                    					     } else{
                                    							      redirect_url = "";
                                    						   }
						console.log("====redirect", {"heading":ndata.data[i].heading,"notification":JSON.stringify({msg:ndata.data[i].notification, redirectionUrl:redirect_url})});
                                                common.sendAndroidNotification(udata[row].fcmId, {"heading":ndata.data[i].heading,"notification":ndata.data[i].notification, data:{redirectionUrl:redirect_url}},true)
                                              }
                                          }
 					  if (udata[row].iosfcmId) {
                                              if (ndata.data[i].flag = "N") {
                                                                            if(ndata.data[i].companyId) {
                                                                                        redirect_url = ui_config.serverProtocol + ui_config.serverip + serverPort_redirect+"/device?iOSFcmId="+udata[row].fcmId+"&companyId="+encodeURIComponent(ndata.data[i].companyId) + "&tabName="+ encodeURIComponent(ndata.data[i].tabName);
                                                                             } else{
                                                                                              redirect_url = "";
                                                                                   }
                                                console.log("====redirect", {"heading":ndata.data[i].heading,"notification":JSON.stringify({msg:ndata.data[i].notification, redirectionUrl:redirect_url})});
                                                common.sendAndroidNotification(udata[row].fcmId, {"heading":ndata.data[i].heading,"notification":ndata.data[i].notification, data:{redirectionUrl:redirect_url}}, false)
                                              }
                                          }
					   if (ndata.data[i].flag == "N") {
                                          var send_data = {"notification_data":{"data":[ndata.data[i]]},user_id:udata[row].id, flag:1 };
					//console.log("senddd",send_data);
                                          emitToAllSockets(null, udata[row].id, udata[row].type, send_data, "bot_notifications");
					}
                                        } else {
					  if (ndata.data[i].flag == "N") {
                                          var send_data = {"notification_data":{"data":[ndata.data[i]]}, user_id:udata[row].id, flag:1 }
                                          emitToAllSockets(null, udata[row].id, "analyst", send_data, "platform_notifications");
					}

                                        }
					console.log("her in ", udata[row].deviceId);
                                        if (udata[row].deviceId) {
                                            var device_ndata = {};
                                            // send msgs only once
                                            if (ndata.data[i].flag == "N") {
                                              device_ndata["nid"] = ndata.data[i].nid;
                                              device_ndata["time"] = ndata.data[i].time;
                                              device_ndata["notification"] = ndata.data[i].notification;
                                              device_ndata["heading"] = ndata.data[i].heading;
                                              if (ndata.data[i].image_url) {
                                                  device_ndata["image_url"] = ui_config.serverProtocol + ui_config.serverip + serverPort_redirect+ "/logo_images/"+ndata.data[i].image_url;
                                              } else {
                                                  device_ndata["image_url"] = ui_config.serverProtocol + ui_config.serverip + serverPort_redirect+ "/images/bot/icon1.png";
                                              }
                                              if (ndata.data[i].companyId) {
                                                  device_ndata["redirect_url"] = ui_config.serverProtocol + ui_config.serverip +serverPort_redirect+ "/device?guid="+udata[row].deviceId+"&companyId="+encodeURIComponent(ndata.data[i].companyId) + "&tabName=" + encodeURIComponent(ndata.data[i].tabName);
                                              } else {
                                                    device_ndata["redirect_url"]  = "";
                                              }
					      //console.log("dvice data",device_ndata);
                                              emitToDevice(udata[row].deviceId, {"notification_data":[device_ndata]}, "device_notifications");
                                            }

                                        }
                                      }
                                      // update notifications pushed to devices to avoid resend
                                      if (user_list) {
				      //  console.log("users", user_list);
                                        getStore.logDb.updateNotificationforUser({flag:'D',uids:user_list, nid:0},function(err, data){
                                           if (err) {
                                               console.log("error in read reciept");
                                           } else {

                                           }
                                        });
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
      socket.on('news_letter_status', function(data){
        //console.log("status===", data);
          var socket_id = data.socket_id;
          if (data.newsletter_id) {
              getStore.newsletterDb.updateNewsletterStatus({id:data.newsletter_id}, function(err, data){

              });
          }
          io_redis.to(socket_id).emit("newsletter_status",data);
      });
      socket.on('send_newslist', function(data){
          var socket_id = data.socket_id;
          io_redis.to(socket_id).emit("news_list",data);
      });

      socket.on('send_heatmap_filterdata', function(data){
        	  //console.log("====================$$$$$$$$$$$$$$$$$$$$$$$$$$$$", data.data)
        	  if(data.data) {
        	    var socket_id = data.socket_id;
                  io_redis.to(socket_id).emit("get_heatmap_filterdata",data.data);
        	  }
      });

      // send emailer data
      socket.on('send_emailer_data', function(data){
            //console.log("====================$$$$$$$$$$$$$$$$$$$$$$$$$$$$", data.data)
            if(data.data) {
              var socket_id = data.socket_id;
              io_redis.to(socket_id).emit("emailer_data",data.data);
            }
      });

      // send emailer data
      socket.on('send_emailer_preview', function(data){
            //console.log("====================$$$$$$$$$$$$$$$$$$$$$$$$$$$$", data.data)
            if(data.data) {
              var socket_id = data.socket_id;
              io_redis.to(socket_id).emit("send_emailer_preview_ui",data.data);
            }
      });

      // send emailer data
      socket.on('send_emailer_list', function(data){
            //console.log("====================$$$$$$$$$$$$$$$$$$$$$$$$$$$$", data.data)
            if(data.data) {
              var socket_id = data.socket_id;
              io_redis.to(socket_id).emit("send_emailer_list_ui",data.data);
            }
      });

      // send competitor data
      socket.on('send_competitor_data', function(data){
            //console.log("====================$$$$$$$$$$$$$$$$$$$$$$$$$$$$", data.data)
            if(data.data) {
              var socket_id = data.socket_id;
              io_redis.to(socket_id).emit("send_competitor_data_to_ui",data.data);
            }
      });

      // send filter results for relationship_analysis widget
      socket.on('send_relationship_data', function(data){
            //console.log("====================$$$$$$$$$$$$$$$$$$$$$$$$$$$$", data.data)
            if(data.data) {
              var socket_id = data.socket_id;
              io_redis.to(socket_id).emit("relationship_data_to_ui",data.data);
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
