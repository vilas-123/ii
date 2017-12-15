/*
*Add all Communication (chat) related functionality goes here
*/

  var timestamp = 0;
  var scroll_flag = false;
  var offset = 0;
  var arrayOf_selectedUsers = [];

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
          html += "<a href='javascript:void(0);' class='profileName'>"+ data[key].name +"</a><br/>"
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

  //$("#chatUserList").siblings(".loaderOverlay").show();

    if (checkObject(data)) {

      setTimeout(function(){
          $("#chatUserList").siblings(".loaderOverlay").hide();
          $("#chatUserList").siblings(".errorOverlay").hide();
        }, 1000);
      var old_offset = offset;
      offset = offset + data.length;


      var html = createList(data, flag);
      // console.log(html);
      if (old_offset <= 0) {

           $('#chatUserList').html(html);
      } else {


         $('#chatUserList').append(html);
      }


    } else{

      setTimeout(function(){

        $("#chatUserList").siblings(".loaderOverlay").hide();

        if (offset<=0) {
            $("#chatUserList").html("");
            $("#chatUserList").siblings(".errorOverlay").show();
        }

      } , 1000);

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
        setTimeout(function(){
          $("#userProfile").siblings(".loaderOverlay").hide();                                
          $("#userProfile").siblings(".errorOverlay").hide();  
        }, 1000);
        console.log("innnnnnnnnnnnnnnnnn");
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
                    console.log("userID present");
                    html += "<span class='userID'>"+ chatUserData.userId +"</span>";

                    $('li[data-userid="'+chatUserData.userId+'"]').addClass('selected');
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

              html += "<div class='userPhotoChat'><img src='./../images/admin/user-icon.png' /></div>";


             html += "<div class='textBox'>";

              html += "<h5>User</h5>"

             if(messages.msg){
              html += "<p>"+ messages.msg +"</p>"
             }

             if(messages.time){
              html += "<span class='pingTimeLeft' data-qid='"+messages.qid+"'>"+ messages.time +"</span>"
             }



             html += "<span class='triangle trngLeft'><img src='/images/admin/triangleLeft.png'></span></div><div class='clearfix'></div></div>"

             //console.log("user  " + messages["message"][row].username);
             if (flag) {
                 $('#chat_message_container').prepend(html);
                 $('#chat_message_container').siblings(".loaderOverlay").show();
                 setTimeout(function(){
                    $("#chat_message_container").siblings(".loaderOverlay").hide();
                  }, 500); 
             } else {
                $('#chat_message_container').append(html);
             }





        }else if(type == "bot"){
             //console.log("bot" + messages["message"][row].username);

             html = ""

             html += "<div class='textWrpRow userTxt'>"
              html += "<div class='userPhotoChat'><img src='./../images/admin/bot-icon-2.png' /></div>";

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
                 $('#chat_message_container').prepend(html);
                  $('#chat_message_container').siblings(".loaderOverlay").show();
                 setTimeout(function(){
                    $("#chat_message_container").siblings(".loaderOverlay").hide();
                  }, 500);
             } else {
                $('#chat_message_container').append(html);
             }

        }

          $('.chatTextBoxWrp').animate({
                 scrollTop: org_div_old - 100},
                 10);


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
  $('.userTxt .like-btn').remove();
}


/*
 * this function gets id of current user
 * params null
 * return userID if any otherwise 0
 */
function getUserId(){
  var user_id = $('#host_port').attr('data-user');
  if (!user_id) {
    user_id = 0;
  }
  return user_id;
}


/*
 * send initail requaest to server
 * params null
 * return null
 */
function initChats(){
    var flag = "online";
    if($('#allUsersList').hasClass("selected")){
      flag = "all";
    }
    var user_id = getUserId();
    getProfile(user_id,flag);

}



/*
 * send server requast call for profile only
 * params null
 * return null
 */
function getProfile(id, flag){
  timestamp = 0;
  scroll_flag = true;
  socket.emit("init_chat_page",{user_id:id,"t_zone":getTimeZone(),"flag":flag, "name":''});
}


/*
 * send load history of msgs from server
 * params null
 * return null
 */

function createChats(data){
  if (checkObject(data)) {

    setTimeout(function(){            
              $("#chat_message_container").parents('.commun_Chat_Wrp').find(".loaderOverlay").hide();                                
              $("#chat_message_container").parents('.commun_Chat_Wrp').find(".errorOverlay").hide();              

            } , 1000);


    scroll_flag = true;
    console.log(data.timestamp);
    if (timestamp > 0) {
      if(!jQuery(".scroll-div").length)
          jQuery("#chat_message_container").find(".OppUserTxt:first").addClass("scroll-div");

    }
    timestamp = data.timestamp;
    if (data.data) {


      data = data.data;
      for(var row in data){
         var msg = {};
         if (data[row].answers) {
            for (var sub_row=0; sub_row < data[row].answers.length; sub_row++) {
               msg['msg'] = data[row].answers[sub_row].answer;
               msg['aid'] = data[row].answers[sub_row].aid;
               msg['time'] = data[row].answers[sub_row].answertime;

               onlinechat(msg, 'bot',1);
             }
         }
         msg['msg'] = data[row].query;
         msg['qid'] = data[row].qid;
         msg['time'] = data[row].querytime;
         onlinechat(msg, 'user',1);


      }

      if ($('.scroll-div').length) {
        $('.chatTextBoxWrp').animate({
               scrollTop:$('.scroll-div').offset().top - 150 },
               10);
      }
      if(jQuery(".scroll-div").length)
          jQuery("#chat_message_container").find(".OppUserTxt").removeClass("scroll-div");
    } else {

    }


  }else{
    setTimeout(function(){
              console.log("In--chatdiv", "offser:-", offset);
                  $("#chat_message_container").parents('.commun_Chat_Wrp').find(".loaderOverlay").hide();              
                  $('#chat_message_container').html("");
                  $("#chat_message_container").parents('.commun_Chat_Wrp').find(".errorOverlay").show();              

            } , 1000);
  }
}


/*
 * send load userlist from server when searched by name
 * params flag for online or offline users
 * return null
 */
function sendRequest(flag, name){
  var limit = 10;
  setSelected();
  //$("#chatUserList").siblings(".loaderOverlay").show();
  console.log("--",flag,"--",name,"--lim",limit,"---",offset);
  socket.emit("init_chat_page",{"t_zone":getTimeZone(),"flag":flag, "name":name,"limit":limit, "offset":offset});
}



/*
 * get current time for append msgs
 * params null
 * return curent time string
 */
function getCurrentTime(){
  var date = new Date();
   var timestamp = date.toLocaleString('en-US', { hour: 'numeric',minute:'numeric', hour12: true });
   return timestamp;
}



/*
 * append realtime msgs
 * params data object from server
 * return null
 */
function createAppendChat(data){
  var msg = {};
  if (checkObject(data)) {
    var uid = getUserId();
    console.log("-----------",uid, data.user_id, data);
    // add msg if user is selected
    if (uid == data.user_id) {
      if (data.answer_text) {
          msg['msg'] = data.answer_text;
      } else if (data.response_text) {
          msg['msg'] = data.response_text;
      }

    console.log(getCurrentTime());
      msg['time'] = getCurrentTime();
      onlinechat(msg, data.type,0);
    }
  }
  // else{
  //   console.log("data");

  //   if (offset>0) {
  //     //$('.dataOver').show();
  //   }
  //     setTimeout(function(){

  //             $("#chat_message_container").parents('.col-xs-12').find(".loaderOverlay").hide();
  //             if (offset<=0) {
  //                 $('#chat_message_container').html("");
  //                 $("#chat_message_container").parents('.col-xs-12').find(".errorOverlay").show();
  //             }

  //           } , 1000);

  // }
}


// variables are used for select users
// var no_of_selected = 0;
var arrayOf_selectedUsers = [];

/*
 * clear chat when user changes
 * params null
 * return null
 */
function clearchat(){
      $('#chat_message_container').html("");
      $('#userProfile').html("");
}


/*
* function for get last qid
* params null
* returns qid
*/
function getQid(){
  var qid = 0;
  if($(".pingTimeLeft").length){
    qid = $("#chat_message_container").find(".pingTimeLeft:last").attr('data-qid');
  }

  return qid;
}


function setSelected(){
  $("#noOfselectedUser").text(arrayOf_selectedUsers.length + " selected");
}

/*
 * clear send comment to bot
 * params text
 * return null
 */
function sendComment(msg){
  var user_id = getUserId();
  var qid = getQid();


console.log("userrrrr", user_id);
var msg1 = [];
msg1['msg'] = msg;
msg1['time'] = getCurrentTime();
onlinechat(msg1, "bot",0);
        if (arrayOf_selectedUsers.length == 1 && user_id == arrayOf_selectedUsers[0] && qid > 0) {
            console.log("called qith");

            socket.emit("send_msg_to_bot_from_admin",{user_id:[user_id],qid:qid,"t_zone":getTimeZone(),"comment":msg});

          } else  if (arrayOf_selectedUsers.length) {
            console.log("called mmmmqith");
            socket.emit("send_msg_to_bot_from_admin",{user_id:arrayOf_selectedUsers,qid:qid,"t_zone":getTimeZone(),"comment":msg});
          } else if (qid > 0 || user_id > 0) {

                socket.emit("send_msg_to_bot_from_admin",{user_id:[user_id],qid:qid,"t_zone":getTimeZone(),"comment":msg});
          }





}

/*
 *  * load users on scroll
 *   * params flag for online or offline users
 *    * return null
 *     */
function loadUsers(){
  var flag = "all";
  if ($('#activeUserBtn').hasClass("selected")) {
      flag = "online";
  }
  var name = "";
  name = $("#name_search").val() ? $("#name_search").val() : "";
  console.log("--",flag,"--",name);
	
  sendRequest(flag, name);

}



$(document).ready(function(){
  // initiaze dates

  //load all user list
  // sendRequest("all", '');
  // $('#allUsersList').addClass('selected');


  /***********EnScroller*****************/
    $('.scrollbox3').enscroll({
        showOnHover: true,
        verticalTrackClass: 'track3',
        verticalHandleClass: 'handle3'
    }).bind('scroll', function() {
      // load history on scroll
    if (this.id == "chat_message_container") {
      if (this.scrollTop === 0 && !scroll_flag) {


          scroll_flag = true;
          var user_id = getUserId();
          socket.emit("init_chat_page",{user_id:user_id,"t_zone":getTimeZone(),"flag":"","limit":10, "time_stamp": timestamp, "name":''});


      } else {
        scroll_flag = false;
      }
    }

      if (this.id == "chatUserList") {
          var scrollTop    = this.scrollTop;
          var scrollHeight = $(this).prop("scrollHeight");
          // console.log( scrollHeight, scrollTop, $('.track3').height());
          if(scrollHeight <= (scrollTop + $('.track3').height())){
            if(offset > 1)  
              console.log("loading users on scroll");
              loadUsers();
          }
      }

    });;



    //REQUEST DATA FROM SERVER
    initChats();

    //get updates of chat from server
    socket.on("resp_message_bot_to_admin",function(data){
      createAppendChat(data);
    });
    //get data from server
    socket.on("send_data_chat",function(data){
      // console.log("++++data", data);
      console.log("++++", "insocket");
      scroll_flag = true;
      $(".dataOver").remove();
      $('.errorOverlay').hide();  

      if (checkObject(data.online_users)) {
        $("#chatUserList").siblings(".loaderOverlay").show();  
      } 

      if (checkObject(data)) {
        console.log("++++", "dataFound");

          console.log("datta",data);
          setTimeout(function(){
            $("#chatUserList").siblings(".loaderOverlay").hide();
            $("#chatUserList").siblings(".errorOverlay").hide();
          } , 1000);

          if (checkObject(data.online_users) && checkObject(data.online_users.data)) {
              arrayOf_selectedUsers = [];
              setSelected();
              createUserList(data.online_users.data, 1);
          }else if (data.online_users) {
            console.log("online_users NULL" , "--Offset", offset);
            
            if (offset>0) {
              console.log("offset:", offset);
              $(".dataOver").remove();
              $("#chatUserList ul").append('<li class="dataOver" style="display:block;">No more data found</li>');
              }  

              setTimeout(function(){
              $("#chatUserList").siblings(".loaderOverlay").hide();                    
              if (offset<=0) {
                // console.log("++++", "offset<=0");
                $("#chatUserList").html("");
                $("#chatUserList").siblings(".errorOverlay").show();
            }
            } , 1000);

          }
          // set profile_info if any
          // if (data.profile_info) {
          //     createUserProfile(data.profile_info);
          // }

          //createChats(data.user_chat);

      }else{
        console.log("no data");
        console.log("offset++++" , offset);

        if (offset>0) {
          // console.log("++++", "offset>0");
        $(".dataOver").remove();
        $("#chatUserList ul").append('<li class="dataOver" style="display:block;">No more data found</li>');
        }
        
        setTimeout(function(){
        $("#chatUserList").siblings(".loaderOverlay").hide();

        if (offset<=0) {
          // console.log("++++", "offset<=0");
          $("#chatUserList").html("");
          $("#chatUserList").siblings(".errorOverlay").show();
      }

      } , 1000);

      }
    });

    socket.on("send_data_profile",function(data){
      
      console.log("data_profile++++", data);   
      if(data.profile_info){
        console.log("----------------++++++")
        $("#userProfile").siblings(".loaderOverlay").show();
        createUserProfile(data.profile_info);
      }else{
        setTimeout(function(){              
          $("#userProfile").siblings(".loaderOverlay").hide();                                
          $("#userProfile").siblings(".errorOverlay").show();              
        } , 1000);
      }  
    });

    socket.on("send_data_user_chat",function(data){
      //console.log("data_user_chat", data);      

      if(data.user_chat){
        $("#chat_message_container").parents('.commun_Chat_Wrp').find(".loaderOverlay").show();
        createChats(data.user_chat);
      }else{
         setTimeout(function(){              
          $("#chat_message_container").parents('.commun_Chat_Wrp').find(".loaderOverlay").hide();                                
          $("#chat_message_container").parents('.commun_Chat_Wrp').find(".errorOverlay").hide();              
        } , 1000);    
      }
      
    });  



//
$(document).on('click', '#chatUserList .list-group-item',function(event){
      // no_of_selected = 0;
      // arrayOf_selectedUsers = [];
      timestamp = 0;
    if(event.ctrlKey){
      //$(this).toggleClass("selected");

      if($(this).hasClass("selected")){
        console.log("true");
        $(this).removeClass("selected");
        var inx = arrayOf_selectedUsers.indexOf($(this).attr("data-userid"));
        arrayOf_selectedUsers.splice(inx, 1);
      }else{
        //console.log("false");
        $(this).addClass("selected");
        arrayOf_selectedUsers.push($(this).attr("data-userid"));
      }
      clearchat();
      scroll_flag = true;


    }else{
        $(this).addClass("selected");
        arrayOf_selectedUsers = [];
        arrayOf_selectedUsers.push($(this).attr("data-userid"));

        $(this).siblings().removeClass("selected");

        clearchat();
        var usrId = $(this).attr('data-userid');
        $('#host_port').attr('data-user', usrId);

        //UserProfileInfo(usrId);
        if (arrayOf_selectedUsers.length == 1 && usrId == arrayOf_selectedUsers[0]) {
            getProfile(usrId,"");
        }

    }
    setSelected();


    console.log(arrayOf_selectedUsers);

    // $('#chatUserList .list-group-item').removeClass("selected");
    // $(this).toggleClass("selected");

  });




$(document).on('click', '#activeUserBtn',function(){
  $(this).addClass('selected');
  $('#allUsersList').removeClass('selected');
  //$(".dataOver").remove();
  //console.log("dataOver removed");
  $('#chatUserList').scrollTop(0);
  offset = 0;
  sendRequest("online", '');
  console.log("offset", offset);

  });


$(document).on('click', '#allUsersList',function(){
  $(this).addClass('selected');
  $('#activeUserBtn').removeClass('selected');
  //$(".dataOver").remove();
  //createUserList(chatUserData, "UserInfo", 0);
  $('#chatUserList').scrollTop(0);
  offset = 0;
  sendRequest("all", '');

  });
//for serach text input event
$("#name_search").on("keypress",function(event){
  var keycode = event.keyCode || event.which;
  if(keycode == '13') {
    offset = 0;
    if ($(this).val() && $(this).val().trim() !== '') {
        sendRequest("all",$(this).val());
    }

  }
});

//for  input event
$("#comment").on("keyup",function(event){
  var keycode = event.keyCode || event.which;
  if(keycode == '13') {
    if ($(this).val() && $(this).val().trim() !== '') {
        var chatMsg = $('#comment').val().replace(/\n/, '');
        sendComment(chatMsg);
        $('#comment').val("");
        $("#comment").val($("#comment").val().replace(/^\s(\n)\s$/, ''));

    } else {
      $('#comment').val("");
      $("#comment").val($("#comment").val().replace(/^\s(\n)\s$/, ''));
    }
  }
});



});
