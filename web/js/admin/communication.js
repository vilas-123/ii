/*
*Add all Communication (chat) related functionality goes here
*/



/*
* this function creates list of all communication User
* params data {}
* return string (html of list)
*/
function createList(data, flag){


  // var html = "<div class='kart-loader loader'><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div><div class='sheath'><div class='segment'></div></div></div><div class='alertMsg'>Data not found</div>";
  var html = "";



  if (checkObject(data)) {

    var html = "";

    for(var key in data){

      if(data[key].id){
        html += "<ul class='list-group color_strips'><li class='list-group-item' data-userId='" + data[key].id + "'>"
      }


        html += "<span class='profileThumWrp'>"

        if(data[key].photoLink){
            html += "<span class='profileThum' style='background:url("+data[key].photoLink+") center center no-repeat'>"
        } else {
          html += "<span class='profileThum'>"
        }

        if(data[key].status && data[key].status == "online"){
            html += "<span class='status online'></span>"
        } else {
          html += "<span class='status offline'></span>"
        }





        html += "</span></span><span class='profileNameWrp'>"
        //console.log(data[key]);
        if (data[key].name) {
          html += "<a href='#' class='profileName'>"+ data[key].name +"</a><br/>"
        }

        if (data[key].shortDescription) {
          html += "<p>"+ data[key].shortDescription +"</p>";
        }

      html += "</span><span class='clearfix'></span></li></ul>"




    }

  }
  return html;

}


function createUserList(data, flag){

  $("#chatUserList").siblings(".loaderOverlay").show();

    if (checkObject(data)) {

      setTimeout(function(){$("#chatUserList").find(".loader").hide();}, 1000);

      var html = createList(data, flag);
        $('#chatUserList').html(html);

    } else{

        setTimeout(function(){$("#chatUserList").find(".loader").hide();}, 1500);
        showAlert ("chatUserList");

    }
  }




 /*
  * this function creates html for user profile
  * params data {}
  * return string (html of list)
  */
    function createUserProfile(chatUserData){
      // console.log(chatUserData);
      var html = '';
      if (checkObject(chatUserData)) {
                html+= "<div class='profileWrp' id='user_profile_info'>";
                if (chatUserData.photoLink) {
                    html += "<div class='userPic'><img src='"+ chatUserData.photoLink +"' alt='userName' /></div>";
                  }else{
                    html += "<div class='userPic'><img src='/images/admin/photo.jpg' alt='userName' /></div>";
                  }

                  html += "<div class='userInfo'>";

                  if (chatUserData.username) {
                    html += "<span class='userName'>"+ chatUserData.username +"</span>";
                  }

                  if (chatUserData.designation) {
                    html += "<span class='userDesignation'>"+ chatUserData.designation +"</span>";
                  }

                  if (chatUserData.userId) {
                    html += "<span class='userID'>"+ chatUserData.userId +"</span>";
                  }

                  html += "</div><div class='clearfix'></div></div><ul class='list-group'>"


                  html += "<li class=list-group-item>No of Feedback given <span class='badge' style='color: #08314a;'>"+ chatUserData.no_feedback  +"</span></li>";
                  html += "<li class='list-group-item'>No of Possitive Feedback <span class='badge' style='color: #10922c;'>"+ chatUserData.positiveFeedback +"</span></li>";
                  html += "<li class='list-group-item'>No of Negative Feedback <span class='badge' style='color: #dc4f38;'>"+ chatUserData.negativeFeedback  +"</span></li>";
                  html += "<li class='list-group-item'>No of Downloads <span class='badge' style='color: #08314a;'>"+ chatUserData.no_of_downloads  +"</span></li></ul>";

                  // html += "<li class='list-group-item'>How Active <span class='badge' style='color: #08314a;'>--</span></li></ul>"

                  if (chatUserData.full_description) {
                    html += "<p>" +chatUserData.full_description+ "</p>"
                  }






      }
       $('#userProfile').html(html);

}

function onlinechat(messages){
  var html = "";

  if (checkObject(messages)) {

    if (checkObject(messages["message"])) {

      for(var row in messages["message"]){

        if(messages["message"][row].type && messages["message"][row].type == "user"){
             html = ""
             html += "<div class='textWrpRow OppUserTxt'>"
             if(messages["message"][row].photoLink){
              html += "<div class='userPhotoChat'><img src='"+ messages["message"][row].photoLink +"' /></div>"
             }

             html += "<div class='textBox'>"

             if(messages["message"][row].username){
              html += "<h5>"+ messages["message"][row].username +"</h5>"
             }

             if(messages["message"][row].msg){
              html += "<p>"+ messages["message"][row].msg +"</p>"
             }

             if(messages["message"][row].time){
              html += "<span class='pingTimeLeft'>"+ messages["message"][row].time +"</span>"
             }



             html += "<span class='triangle trngLeft'><img src='/images/admin/triangleLeft.png'></span></div><div class='clearfix'></div></div>"

             //console.log("user  " + messages["message"][row].username);

             $('#chat_message_container').append(html);




        }else if(messages["message"][row].type && messages["message"][row].type == "bot"){
             //console.log("bot" + messages["message"][row].username);

             html = ""

             html += "<div class='textWrpRow userTxt'>"
             if(messages["message"][row].photoLink){
              html += "<div class='userPhotoChat'><img src='"+ messages["message"][row].photoLink +"' /></div>"
             }

             html += "<div class='textBox'>"

             if(messages["message"][row].username){
              html += "<h5>"+ messages["message"][row].username +"</h5>"
             }

             if(messages["message"][row].msg){
              html += "<p>"+ messages["message"][row].msg +"</p>"
             }

             if(messages["message"][row].time){
              html += "<span class='pingTimeRight'>"+ messages["message"][row].time +"</span>"
             }



             html += "<span class='triangle trngRight'><img src='/images/admin/triangleRight.png'></span></div><div class='clearfix'></div></div>"

             //console.log("user  " + messages["message"][row].username);

             $('#chat_message_container').append(html);



        }
      }

    }

  }

}


function initChats(){


    var flag = "online";
    if($('#allUsersList').hasClass("selected")){
      flag = "all";
    }
    var user_id = $('#host_port').attr('data-user');
    if (!user_id) {
      user_id = 0;
    }
    getProfile(user_id);

}

function getProfile(id, flag){
  socket.emit("init_chat_page",{user_id:id,"t_zone":getTimeZone(),"flag":'', "name":''});
}



function sendRequest(flag, name){


  socket.emit("init_chat_page",{"t_zone":getTimeZone(),"flag":flag, "name":name});
}

$(document).ready(function(){
  // initiaze dates


    //REQUEST DATA FROM SERVER
    initChats();

    //get data from server
    socket.on("send_data_chat",function(data){

      $("#chatUserList").siblings(".loaderOverlay").show();

      if (checkObject(data)) {
          //console.log("datta",data);
          setTimeout(function(){
            $("#chatUserList").siblings(".loaderOverlay").hide();
            $("#chatUserList").siblings(".errorOverlay").hide();
          } , 1000);
          if (checkObject(data.online_users) && checkObject(data.online_users.data)) {
              createUserList(data.online_users.data, 1);
          }
          if (data.profile_info) {
            // set profile_info if any
            createUserProfile(data.profile_info);
          }


      }else{
        setTimeout(function(){
        $("#" + divId).siblings(".loaderOverlay").hide();
        $("#" + divId).siblings(".errorOverlay").show();
      } , 1000); 

      }
    });


$(document).on('click', '#chatUserList .list-group-item',function(){

    $('#chatUserList .list-group-item').removeClass("selected");
    $(this).toggleClass("selected");

    var usrId = $(this).attr('data-userid');

    //UserProfileInfo(usrId);
    getProfile(usrId);

  });



$(document).on('click', '#activeUserBtn',function(){
  $(this).addClass('selected');
  $('#allUsersList').removeClass('selected');

  sendRequest("online");

  });


$(document).on('click', '#allUsersList',function(){
  $(this).addClass('selected');
  $('#activeUserBtn').removeClass('selected');
  //createUserList(chatUserData, "UserInfo", 0);
  sendRequest("all");

  });
//for text input event
$("#name_search").on("keypress",function(event){
  var keycode = event.keyCode || event.which;
  if(keycode == '13') {
    if ($(this).val() && $(this).val().trim() !== '') {
        sendRequest("all",$(this).val());
    }

  }
});



  onlinechat(messages);

});
