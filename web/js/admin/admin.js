/*
*Add all adminPage related functionality here
*/



/*
* this function creates html list for given data
* params data {}
* return string (html of list)
*/
function createList(data){

  var html = "";

  if (checkObject(data)) {  


       html+= "<ul class='list-group color_strips'>"
      for(var key in data){        

        html += "<li class='list-group-item'>";

        if (data[key].name) {
          html += "<a href='#'>" + data[key].name+ "</a>"
        }

        if (data[key].cnt) {
          html += "<span class='badge'>" + data[key].cnt+ "</span>";
        }

      html += "</li>"
      
    }
    html+="</ul>";
 

}
   return html;
}


/*
* this function creates html list for online userlist
* params data {}
* return string (html of list)
*/
function createListUser(data){  

  var html = "";

    if (checkObject(data)) {
      // set total connect_count
      if (data.total) {
          $('#chats_count').text(data.total);
      }
      if (checkObject(data.data)) {
        for(var key in data.data){

            html += '<ul class="list-group"><li class="list-group-item" data-value="'+data.data[key].id+'"><span class="profileThum"><span class="status"></span></span>';

            if (data.data[key].name) {
              html += '<a href="/chats/'+data.data[key].id+'" class="profileName">' + data.data[key].name+ '</a>';
            }
            if (data.data[key].time) {
              html += '<span class="online_status">Active from<br/>'+data.data[key].time+'</span>';
            }

          html +="</li></ul>";
        }
      }

   }
   return html;
}



function createTopUserList(data, key, divId){
  var html = ""; 

   

    if (checkObject(data[key])) {

      setTimeout(function(){
        $("#" + divId).siblings(".loaderOverlay").hide();
        $("#" + divId).siblings(".errorOverlay").hide();
      }, 1000);

      if (key == "online_users") {

          var html = createListUser(data[key]);
          $('#'+ divId).html(html);
          $("#" + divId).siblings(".loaderOverlay").show();

          if(html !== ""){

            setTimeout(function(){
              $("#" + divId).siblings(".loaderOverlay").hide();
              $("#" + divId).siblings(".errorOverlay").hide();
            }, 1000);
            
          }else{

            setTimeout(function(){
              $("#" + divId).siblings(".loaderOverlay").hide();
              $("#" + divId).siblings(".errorOverlay").show();
            } , 1000); 
            
          }        

      } else if (key == "failed_queries") {

        noOfFiles(data ,"failed_queries", "no_of_failed_queris");

      } else if (key == "file_download") {

        noOfFiles(data ,"file_download", "no_of_files_downloaded");

      }else {

        var html = createList(data[key]);
          $('#'+ divId).html(html);
      }


    }else{

      setTimeout(function(){
        $("#" + divId).siblings(".loaderOverlay").hide();
        $("#" + divId).siblings(".errorOverlay").show();
      } , 1000); 

    }

  }


/*
* this function no of downloaded files
* params data {}
* return string ()
*/
function noOfFiles(data ,key, divId){
  var text = "";

  if (checkObject(data)) {

    if(data[key]){
      var text = data[key].count ;
    $('#'+ divId).text(text);
  } else {
    $('#'+ divId).text("--");
  }


} else {
  $('#'+ divId).text("--");
}

    return text;
}

/*
* this function for send feedback request on page load
* params type
* return null
*/

function sendFeedbackRequest(type){
    var filter = {
      "company":"",
      "userIds":[],
      "fromDate":0,
      "toDate":0,
      "socketId":"",
      "limit":6,
      "offset":0
    };
    filter['type'] = type;
    filter['flag'] = "by_all";
    filter['timezone'] = getTimeZone();
    socket.emit("get_feedback_dashboard",filter);
}

// send init request to server
function sendInitRequest(type){

  $(".loaderOverlay").show();

  sendFeedbackRequest(type.type);
  socket.emit('get_init_admin',type);
}

// used to map class names
var mapping = {"top_users":"topUsersList","top_users_based_session":"topUsers_based_on_session","top_account_searches":"top_account_searches","online_users":"online_users", "failed_queries":"no_of_failed_queris","file_download":"no_of_files_downloaded"};


function active_chatUser_list(data){

  var html = "";

  if (checkObject(data)) {

    var html = "";

    for(var key in data){

      if(data[key].status && data[key].status == "online"){
        // console.log("1");
        html +="<ul>"
      if(data[key].userId){
        html += "<li class='list-group-item'>"
      }


        if(data[key].photoLink){
            html += "<span class='profileThum' style='background:url("+data[key].photoLink+") center center no-repeat'>"
        } else{
          html += "<span class='profileThum'>"
        }


        if(data[key].status && data[key].status == "online"){
            html += "<span class='status online'></span>"
        } else{
          html += "<span class='status offline'></span>"
        }


        html += "</span>"

        if (data[key].username) {
          html += "<a href='#' class='profileName'>"+ data[key].username +"</a>"
        }

        if (data[key].active_from) {
          html += "<span class='online_status'>Active from<br/>"+ data[key].active_from +"</span>";
        }

      html += "<span class='clearfix'></span></li></ul>"

      }
    }
}
  return html;
}

function adminActiveUserList(data, key){
    if (checkObject(data[key])) {
      var html = active_chatUser_list(data[key]);
        $('#admin_ongoing_chat').html(html);
    } else{    
    }
  }



$(document).ready(function(){
  // initiaze dates

// get initail data from server


  var type = $("#userType").val();
  sendInitRequest({"type":type,"t_zone":getTimeZone()});

  //  event for get all data from server
  socket.on("send_data_admin",function(data){
    //console.log("asdasdasasdasdasd");
      if (checkObject(data)) {

          //console.log("------------",data);
          for (var row in data) {
              createTopUserList(data , row , mapping[row]);
          }

      }
  });

  // EVENT FOR GET FEEDBACK DATA FROM SERVER
  socket.on('receive_feedback_dashboard', function(data){
    // TODO: process data here
    //setTimeout(function(){$("#feedback_table").find(".loader").hide();}, 1000);
    if (checkObject(data)) {
        // $('#feedback_table').html("");
        tableForGivenData({"feedbackData":data}, "feedbackData", "feedback_table");
    } else {

      //showAlert ("feedback_table");
    }


  });

  $("#userType").on('change',function(){
      if ($(this).val()) {
          sendInitRequest({"type":$(this).val(),"t_zone":getTimeZone()});
      };

  });

var admindata = {
          "top_users":[ {"name":"Johnathan Doe","cnt":10},
                        {"name":"Johnathan Doe","cnt":20},
                        {"name":"Johnathan Doe","cnt":30},
                        {"name":"Johnathan Doe","cnt":60},
                        {"name":"Johnathan Doe","cnt":70},
                        {"name":"Johnathan Doe","cnt":80}
                      ],
          "top_users_based_session":[ {"name":"Johnathan Doe","cnt":10},
                                      {"name":"Johnathan Doe","cnt":20},
                                      {"name":"Johnathan Doe","cnt":30},
                                      {"name":"Johnathan Doe","cnt":60},
                                      {"name":"Johnathan Doe","cnt":70},
                                      {"name":"Johnathan Doe","cnt":80}
                                    ],
            "top_account_searches":[  {"name":"Cognizant Technology Limited Pune, India","cnt":10},
                                      {"name":"Tata Communication Pune, India","cnt":20},
                                      {"name":"IBM Technology Limited Pune, India","cnt":30},
                                      {"name":"IBM Technology Limited Pune, India","cnt":60},
                                      {"name":"Cognizant Technology Limited Pune, India","cnt":70},
                                      {"name":"Infosys Technology Limited Pune, India","cnt":80}
                                    ],

          "file_download":500,
          "failed_quries":400
        };




// noOfFiles(admindata ,"file_download", "no_of_files_downloaded");
// noOfFiles(admindata ,"failed_quries", "no_of_failed_queris");


var data = {"feedbackData": [{"feedback":"this is test feedback this is test feedback this is test feedback his is test feedback  this is test feedback this is test feedback this is test feedback",
                             "analyst":"Swapnil",
                             "date":"01-08-2017",
                             "time":"08:00 AM",
                             "sentiment":"0"},
                             {"feedback":"this is test feedback this is test feedback this is test feedback ",
                                         "analyst":"Swapnil",
                                         "date":"01-08-2017",
                                         "time":"08:00 AM",
                                         "sentiment":"0"},
                                         {"feedback":"this is test feedback this is test feedback this is test feedback ",
                                                     "analyst":"Swapnil",
                                                     "date":"01-08-2017",
                                                     "time":"08:00 AM",
                                                     "sentiment":"1"}],

         "failedQueryData": [{"Queries":"Lorem ipsum company ratio not correctd as per marketing repor",
                               "Name":"Swapnil",
                               "Date":"01-08-2017",
                               "time":"08:00 AM"},
                                               {"Queries":"Lorem ipsum company ratio not correctd as per marketing repor",
                                               "Name":"Swapnil",
                                               "Date":"01-08-2017",
                                               "time":"08:00 AM"},
                                                                {"Queries":"Lorem ipsum company ratio not correctd as per marketing repor",
                                                               "Name":"Swapnil",
                                                               "Date":"01-08-2017",
                                                               "time":"08:00 AM"}],

         "FailedDownloadedData": [{"Name":"Swapnil",
                                 "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                 "Date":"01-08-2017",
                                 "time":"08:00 AM"},
                                             {"Name":"Swapnil",
                                             "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                             "Date":"01-08-2017",
                                             "time":"08:00 AM"},
                                                           { "Name":"Swapnil",
                                                             "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                                             "Date":"01-08-2017",
                                                             "time":"08:00 AM"}],
         "top_account_searches":[  {"name":"Cognizant Technology Limited Pune, India","cnt":10},
                                   {"name":"Tata Communication Pune, India","cnt":20},
                                   {"name":"IBM Technology Limited Pune, India","cnt":30},
                                   {"name":"IBM Technology Limited Pune, India","cnt":60},
                                   {"name":"Cognizant Technology Limited Pune, India","cnt":70},
                                   {"name":"Infosys Technology Limited Pune, India","cnt":80}
                                 ]
       };


// tableForGivenData(data, "feedbackData", "feedback_table");
// tableForGivenData(data, "failedQueryData", "failedQuery_table");
// tableForGivenData(data, "FailedDownloadedData", "fileDownloaded_table");
// tableForGivenData(data, "top_account_searches" , "topAccount_searches_table");
//adminActiveUserList(chatUserData, "UserInfo");

});
