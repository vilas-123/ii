/*
*Add all adminPage related functionality here
*/

var offset = 0;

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

        html += "<li class='list-group-item' data-url='chats/"+data[key].id+"'>";

        if (data[key].name) {
          if (data[key].type && data[key].type == "normal") {
              html += "<a href='/chats/"+data[key].id+"'>" + data[key].name+ "</a>"
          } else {
              html += "<a >" + data[key].name+ "</a>"
          }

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
        html += '<ul class="list-group">';
        for(var key in data.data){

            html += '<li class="list-group-item" data-value="'+data.data[key].id+'"><span class="profileThum"><span class="status"></span></span>';

            if (data.data[key].name) {
              html += '<a href="/chats/'+data.data[key].id+'" class="profileName">' + data.data[key].name+ '</a>';
            }
            if (data.data[key].time) {
              html += '<span class="online_status">Active from<br/>'+data.data[key].time+'</span>';
            }

          html +="<span class='clearfix'></span></li>";
        }
        html +="</ul>";
      }

   }
   return html;
}



function createTopUserList(data, key, divId){

   // console.log("---------",data,",", key,",", divId);
  var html = "";


    $("#" + divId).siblings(".loaderOverlay").show();
    $("#" + divId).siblings(".errorOverlay").hide();


    if (key == "unique_users") {

        noOfFiles2(data ,"unique_users", "newUniqueusers");

      }else if (key == "active_users") {

        noOfFiles2(data ,"active_users", "active_percentage_users");

      }else if (key == "failed_per") {

        noOfFiles2(data ,"failed_per", "resolvedQueriedCompanies");

      }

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
            // console.log("innnnnnnnnnnnnnnnnnn",html);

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

      }
      else {

        var html = createList(data[key]);
          $('#'+ divId).html(html);
      }


    }else{

      setTimeout(function(){
        $("#" + divId).siblings(".loaderOverlay").hide();
        $("#" + divId).siblings(".errorOverlay").show();
        $("#" + divId).parents('.board').siblings(".errorOverlay").show();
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

    setTimeout(function(){
        $("#" + divId).parents('.bord').siblings(".loaderOverlay").hide();
    }, 1000);

    if(data[key]){
      var text = data[key].count ;
    $('#'+ divId).text(text);
  } else {
    $('#'+ divId).text("--");
  }


} else {
  setTimeout(function(){
        $("#" + divId).parents('.bord').siblings(".loaderOverlay").hide();
        $("#" + divId).parents('.bord').siblings(".errorOverlay").hide();
      } , 1000);

  $('#'+ divId).text("--");
}

    return text;
}




/*
* this function no of downloaded files
* params data {}
* return string ()
*/
function noOfFiles2(data ,key, divId){
  var text = "";

  if (checkObject(data)) {
    // console.log("Innnnnnnnnnn", $('#' + divId).parent().siblings('.loaderOverlay').hide());
    setTimeout(function(){
       $('#' + divId).parent('.bord').siblings('.loaderOverlay').hide();
    }, 1000);

    if(data[key]){
      var text = data[key] ;
    $('#'+ divId).text(text);
  } else {
    $('#'+ divId).text("0");
  }


} else {
  setTimeout(function(){
        $("#" + divId).parent('.bord').siblings('.loaderOverlay').hide();
        $("#" + divId).parent('.bord').siblings('.loaderOverlay').hide();
      } , 1000);

  $('#'+ divId).text("0");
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
var mapping = {"top_users_bot":"topUsersListBot","top_users_platform":"topUsersListPlatform","top_account_searches_bot":"top_account_searches_bot","top_account_searches_platform":"top_account_searches_platform","online_users":"online_users", "failed_queries":"no_of_failed_queris","file_download":"no_of_files_downloaded","unique_users":"newUniqueusers","active_users":"active_percentage_users","failed_per":"resolvedQueriedCompanies"};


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
        setTimeout(function(){$("#admin_ongoing_chat").find(".loader").hide();}, 1000);
        showAlert ("admin_ongoing_chat");
    }
  }



$(document).ready(function(){
  // initiaze dates

// get initail data from server


  var type = $("#userType").val();
  sendInitRequest({"type":type,"t_zone":getTimeZone()});

  //  event for get all data from server
  socket.on("send_data_admin",function(data){
      if (checkObject(data)) {

          // console.log("------------",data);
          for (var row in data) {
              createTopUserList(data , row , mapping[row]);
          }

      }
  });

  // EVENT FOR GET FEEDBACK DATA FROM SERVER
  socket.on('receive_feedback_dashboard', function(data){


    $("#feedback_table").parents('.col-xs-12').find(".loaderOverlay").show();
    clearData();
    if (checkObject(data)) {

        setTimeout(function(){
            $("#feedback_table").parents('.col-xs-12').find(".loaderOverlay").hide();
            $("#feedback_table").parents('.col-xs-12').find(".errorOverlay").hide();
          }, 1000);


        var old_offset = offset;
        offset = offset + data.length;
        var html = createTable(data , 'feedback_table', old_offset);



        if (old_offset <= 0) {
            $('#feedback_table').html(html);
        } else {

           //$('#feedback_table').append(html);
        }

    } else {

     setTimeout(function(){

              $("#feedback_table").parents('.col-xs-12').find(".loaderOverlay").hide();
              if (offset<=0) {
                $('#feedback_table').html("");
                $("#feedback_table").parents('.col-xs-12').find(".errorOverlay").show();
              }
            } , 1000);
  }


  });

  $("#userType").on('change',function(){
      if ($(this).val()) {
          offset = 0;
          sendInitRequest({"type":$(this).val(),"t_zone":getTimeZone()});
      };

  });
});
