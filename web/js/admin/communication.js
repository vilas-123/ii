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
    html += "<ul class='list-group color_strips'>";
    for(var key in data){
      
      if(data[key].id){
        html += "<li class='list-group-item' data-userId='" + data[key].id + "'>"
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

      html += "</span><span class='clearfix'></span></li>"




    }

    html+= "</ul>"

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

/*
 * this function creates html for online chats
 * params data {}
 * return null
 */


function onlinechat(messages, type, flag){
  var html = "";

  if (checkObject(messages)) {

    //console.log("msg",messages);

        var org_div_old = $('.chatTextBoxWrp').prop("scrollHeight");

        if(type == "user"){
             html = ""
             html += "<div class='textWrpRow OppUserTxt'>";

              html += "<div class='userPhotoChat'><img src='./../images/admin/photo.jpg' /></div>";


             html += "<div class='textBox'>";

              html += "<h5>User</h5>"

             if(messages.msg){
              html += "<p>"+ messages.msg +"</p>"
             }

             if(messages.time){
              html += "<span class='pingTimeLeft'>"+ messages.time +"</span>"
             }



             html += "<span class='triangle trngLeft'><img src='/images/admin/triangleLeft.png'></span></div><div class='clearfix'></div></div>"

             //console.log("user  " + messages["message"][row].username);
             if (flag) {
                 $('#chat_message_container').preppend(html);
             } else {
                $('#chat_message_container').append(html);
             }





        }else if(type == "bot"){
             //console.log("bot" + messages["message"][row].username);

             html = ""

             html += "<div class='textWrpRow userTxt'>"
              html += "<div class='userPhotoChat'><img src='./../images/admin/photo.jpg' /></div>";

             html += "<div class='textBox'>"

            html += "<h5>Bot</h5>"

             if(messages.msg){
              html += "<p>"+ messages.msg +"</p>"
             }

             if(messages.time){
              html += "<span class='pingTimeRight'>"+ messages.time +"</span>"
             }



             html += "<span class='triangle trngRight'><img src='/images/admin/triangleRight.png'></span></div><div class='clearfix'></div></div>"

             //console.log("user  " + messages["message"][row].username);

             if (flag) {
                 $('#chat_message_container').preppend(html);
             } else {
                $('#chat_message_container').append(html);
             }

        }
        $('.chatTextBoxWrp').animate({
               scrollTop: org_div_old - 100},
               30);
        resetButtons();
  }

}

/*
 * this function resets buttons in msgs
 * params data {}
 * return string (html of list)
 */

function resetButtons(){
  $('.userTxt input[type=button]').prop("disabled",true);
  $('.userTxt input[type=button]').css("width","100%");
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
    getProfile(user_id,flag);

}

function getProfile(id, flag){
  socket.emit("init_chat_page",{user_id:id,"t_zone":getTimeZone(),"flag":flag, "name":''});
}

function createChats(data){
  if (checkObject(data)) {
       for(var row in data){
          var msg = {};

          msg['msg'] = data[row].query;
          msg['qid'] = data[row].qid;
          msg['time'] = data[row].querytime;
          onlinechat(msg, 'user');
          if (data[row].answers) {
              for(var sub_row in data[row].answers){
                msg['msg'] = data[row].answers[sub_row].answer;
                msg['aid'] = data[row].answers[sub_row].aid;
                msg['time'] = data[row].answers[sub_row].answertime;

                onlinechat(msg, 'bot');
              }
          }

       }
  }
}



function sendRequest(flag, name){


  socket.emit("init_chat_page",{"t_zone":getTimeZone(),"flag":flag, "name":name});
}



var no_of_selected = 0; 
var arrayOf_selectedUsers = [];

function clearchat(){
      $('#chat_message_container').html("");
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
          // set profile_info if any
          createUserProfile(data.profile_info);
          createChats(data.user_chat);





      }else{
        setTimeout(function(){
        $("#" + divId).siblings(".loaderOverlay").hide();
        $("#" + divId).siblings(".errorOverlay").show();
      } , 1000);

      }
    });
    var scroll_flag = false;
    $('#chat_message_container').on('scroll',function(){
        console.log($(this).scrollTop());

        if ($(this).scrollTop() <= 100 && !scroll_flag) {
            // TODO: call for history
              scroll_flag = true;
        } else {
          scroll_flag = false;
        }
    });


//Total selected users on chat page
$("#noOfselectedUser").text(no_of_selected + " selected");


//
$(document).on('click', '#chatUserList .list-group-item',function(event){
      no_of_selected = 0;
      arrayOf_selectedUsers;

    if(event.ctrlKey){
      //$(this).toggleClass("selected"); 

      if($(this).hasClass("selected")){
        console.log("true");
        $(this).removeClass("selected");
        var inx = arrayOf_selectedUsers.indexOf($(this).attr("data-userid"));
        console.log("value:" + $(this).attr("data-userid") + "  index: " + inx);
        arrayOf_selectedUsers.splice(inx, 1);
      }else{
        //console.log("false");
        $(this).addClass("selected");
        arrayOf_selectedUsers.push($(this).attr("data-userid"));
      }

    }else{
        $(this).addClass("selected");
        arrayOf_selectedUsers = [];
        arrayOf_selectedUsers.push($(this).attr("data-userid"));
        
        $(this).siblings().removeClass("selected");
        var usrId = $(this).attr('data-userid');       
       
    }

    no_of_selected = $(".list-group-item.selected").length;
    $("#noOfselectedUser").text(no_of_selected + " selected");
    
    console.log(arrayOf_selectedUsers);

    $('#chatUserList .list-group-item').removeClass("selected");
    $(this).toggleClass("selected");
    clearchat();
    var usrId = $(this).attr('data-userid');

    //UserProfileInfo(usrId);
    getProfile(usrId,"");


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



  

});
