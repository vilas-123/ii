/*
*Add all Communication (chat) related functionality goes here
*/



/*
* this function creates list of all communication User 
* params data {}
* return string (html of list)
*/
function createList(data, flag){


  var html = "";

  if (checkObject(data)) { 

    var html = ""; 

    for(var key in data){

    if(flag == 1){
      if(data[key].status && data[key].status == "online"){
        // console.log("1");


      if(data[key].userId){
        html += "<li class='list-group-item' data-userId='" + data[key].userId + "'>"   
      }
             

        html += "<span class='profileThumWrp'>"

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
          
          
                
        html += "</span></span><span class='profileNameWrp'>"

        if (data[key].username) {
          html += "<a href='#' class='profileName'>"+ data[key].username +"</a><br/>"
        }

        if (data[key].shortDescription) {
          html += "<p>"+ data[key].shortDescription +"</p>";
        }
              
      html += "</span><span class='clearfix'></span></li>"        

      }

      
      
    }else if(flag == 0){
      if(data[key].userId){
        html += "<li class='list-group-item' data-userId='" + data[key].userId + "'>"   
      }
             

        html += "<span class='profileThumWrp'>"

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
          
          
                
        html += "</span></span><span class='profileNameWrp'>"

        if (data[key].username) {
          html += "<a href='#' class='profileName'>"+ data[key].username +"</a><br/>"
        }

        if (data[key].shortDescription) {
          html += "<p>"+ data[key].shortDescription +"</p>";
        }
              
      html += "</span><span class='clearfix'></span></li>"

      
    }
         
    }
 
}
  return html; 
}


function createUserList(data, key, flag){
    
    if (checkObject(data[key])) {
      setTimeout(function(){$(".loader").hide();}, 1000);
      var html = createList(data[key], flag);
        $('#chatUserList').html(html);
        $(".boxscroll").getNiceScroll().resize(); 
        //console.log($(".boxscroll").height()); 
    } else{    
        setTimeout(function(){$(".loader").hide();}, 1500);
        showAlert ("chatUserList");

    }
  }




 /*
  * this function creates html for user profile
  * params data {}
  * return string (html of list)
  */
    function createUserProfile(chatUserData, usrId){

      var html = '';
      if (checkObject(chatUserData)) {

        if (checkObject(chatUserData["UserInfo"])){
          // console.log("+++++");
          for(var row in chatUserData["UserInfo"]){

            if(chatUserData["UserInfo"][row].userId){
              // console.log("+++++");
              if(usrId == chatUserData["UserInfo"][row].userId){
                //console.log(chatUserData["UserInfo"][row].username);

                if (chatUserData["UserInfo"][row].photoLink) {
      html += "<div class='profileWrp' id='user_profile_info'><div class='userPic'><img src='"+ chatUserData["UserInfo"][row].photoLink +"' alt='userName' /></div>"
    }else{
      html += "<div class='userPic'><img src='images/admin/photo.jpg' alt='userName' /></div>"
    }

    html += "<div class='userInfo'>"

    if (chatUserData["UserInfo"][row].username) {
      html += "<span class='userName'>"+ chatUserData["UserInfo"][row].username +"</span>"
    }

    if (chatUserData["UserInfo"][row].designation) {
      html += "<span class='userDesignation'>"+ chatUserData["UserInfo"][row].designation +"</span>"
    }

    if (chatUserData["UserInfo"][row].userId) {
      html += "<span class='userID'>"+ chatUserData["UserInfo"][row].userId +"</span>"
    }

    html += "</div><div class='clearfix'></div></div><ul class='list-group'>"    

    if (chatUserData["UserInfo"][row].userId) {
      html += "<li class=list-group-item>No of Feedback given <span class='badge' style='color: #08314a;'>"+ chatUserData["UserInfo"][row].no_feedback +"</span></li>"
    }

    if (chatUserData["UserInfo"][row].userId) {
      html += "<li class='list-group-item'>No of Possitive Feedback <span class='badge' style='color: #10922c;'>"+ chatUserData["UserInfo"][row].positiveFeedback +"</span></li> "
    }

    if (chatUserData["UserInfo"][row].userId) {
      html += "<li class='list-group-item'>No of Negative Feedback <span class='badge' style='color: #dc4f38;'>"+ chatUserData["UserInfo"][row].negativeFeedback +"</span></li>"
    }

    if (chatUserData["UserInfo"][row].userId) {
      html += "<li class='list-group-item'>No of Downloads <span class='badge' style='color: #08314a;'>"+ chatUserData["UserInfo"][row].no_of_downloads +"</span></li>"
    }

    html += "<li class='list-group-item'>How Active <span class='badge' style='color: #08314a;'>--</span></li></ul>"

    if (chatUserData["UserInfo"][row].full_description) {
      html += "<p>" +chatUserData["UserInfo"][row].full_description+ "</p>"
    }   

              }  
            }        
      } 
        }
      
      }
      return html;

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
             
             
             
             html += "<span class='triangle trngLeft'><img src='images/admin/triangleLeft.png'></span></div><div class='clearfix'></div></div>"
             
             //console.log("user  " + messages["message"][row].username);                   

             $('#chat_message_container').append(html);

             $(".boxscroll").getNiceScroll().resize(); 
             
    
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
             
             
             
             html += "<span class='triangle trngRight'><img src='images/admin/triangleRight.png'></span></div><div class='clearfix'></div></div>"
             
             //console.log("user  " + messages["message"][row].username);                   

             $('#chat_message_container').append(html);
             $(".boxscroll").getNiceScroll().resize(); 

        }
      }

    }
      $(".boxscroll").getNiceScroll().resize(); 
        console.log($(".boxscroll").height()); 
  }
 
}



$(document).ready(function(){
  // initiaze dates  
var chatUserData = {
    "UserInfo":[{"photoLink":"../../images/admin/photo.jpg", 
              "status":"online", 
              "username":"Jayesh Doe",
              "shortDescription":"Lorem Ipsum is simply dummy text of the printing and typesetting", 
              "designation":"marketing Manager", 
              "userId": "JD1204567", 
              "no_feedback":"20", 
              "positiveFeedback":"0", 
              "negativeFeedback": "7", 
              "no_of_downloads": "12", 
              "full_description": "Lorem Ipsum is simply typesetting industry."
            },
            {"photoLink":"../../images/admin/photo.jpg", 
              "status":"offline", 
              "username":"Arati Phadtare",
              "shortDescription":"Lorem Ipsum is simply dummy text of the printing and typesetting", 
              "designation":"UI Developer", 
              "userId": "JD1234967", 
              "no_feedback":"20", 
              "positiveFeedback":"3", 
              "negativeFeedback": "9", 
              "no_of_downloads": "12", 
              "full_description": "Lorem Ipsum is simply typesetting industry.Lorem Ipsum is simply typesetting industry"
            },
            {"photoLink":"../../images/admin/photo.jpg", 
              "status":"online", 
              "username":"Johnathan Doe",
              "shortDescription":"Lorem Ipsum is simply dummy text of the printing and typesetting", 
              "designation":"Designer", 
              "userId": "JD1235567", 
              "no_feedback":"20", 
              "positiveFeedback":"4", 
              "negativeFeedback": "7", 
              "no_of_downloads": "12", 
              "full_description": "LoremLorem Ipsum is simply typesetting industry Ipsum is simply typesetting industry."
            },
            {"photoLink":"../../images/admin/photo.jpg", 
              "status":"offline", 
              "username":"Doe",
              "shortDescription":"Lorem Ipsum industry dummy text of the printing and typesetting", 
              "designation":"Manager", 
              "userId": "JD1234467", 
              "no_feedback":"30", 
              "positiveFeedback":"6", 
              "negativeFeedback": "9", 
              "no_of_downloads": "1", 
              "full_description": "Lorem Ipsum is simplyLorem  industry typesetting industry."
            },
            {"photoLink":"../../images/admin/photo.jpg", 
              "status":"online", 
              "username":"Jayesh Doe",
              "shortDescription":"Lorem Ipsum is simply dummy text of the printing and typesetting", 
              "designation":"marketing Manager", 
              "userId": "JD8204567", 
              "no_feedback":"20", 
              "positiveFeedback":"0", 
              "negativeFeedback": "7", 
              "no_of_downloads": "12", 
              "full_description": "Lorem Ipsum is simply typesetting industry."
            },
            {"photoLink":"../../images/admin/photo.jpg", 
              "status":"offline", 
              "username":"Arati Phadtare",
              "shortDescription":"Lorem Ipsum is simply dummy text of the printing and typesetting", 
              "designation":"UI Developer", 
              "userId": "JD9234967", 
              "no_feedback":"20", 
              "positiveFeedback":"3", 
              "negativeFeedback": "9", 
              "no_of_downloads": "12", 
              "full_description": "Lorem Ipsum is simply typesetting industry.Lorem Ipsum is simply typesetting industry"
            },
            {"photoLink":"../../images/admin/photo.jpg", 
              "status":"online", 
              "username":"Johnathan Doe",
              "shortDescription":"Lorem Ipsum is simply dummy text of the printing and typesetting", 
              "designation":"Designer", 
              "userId": "JD0235567", 
              "no_feedback":"20", 
              "positiveFeedback":"4", 
              "negativeFeedback": "7", 
              "no_of_downloads": "12", 
              "full_description": "LoremLorem Ipsum is simply typesetting industry Ipsum is simply typesetting industry."
            },
            {"photoLink":"../../images/admin/photo.jpg", 
              "status":"offline", 
              "username":"Doe",
              "shortDescription":"Lorem Ipsum industry dummy text of the printing and typesetting", 
              "designation":"Manager", 
              "userId": "JD0234467", 
              "no_feedback":"30", 
              "positiveFeedback":"6", 
              "negativeFeedback": "9", 
              "no_of_downloads": "1", 
              "full_description": "Lorem Ipsum is simplyLorem  industry typesetting industry."
            }]
          };

var messages = {
    message : [{
        "username":"User 1", 
        "photoLink":"../../images/admin/photo.jpg",        
        "msg":"Hi Bot!",
        "time": "06:00 PM",
        "type": "user"        
      },
      {
        "username":"bot 2",
        "photoLink":"../../images/admin/photo.jpg",         
        "msg":"Hi User!",
        "time": "06:00 PM", 
        "type": "bot"        
      },
      {
        "username":"User 3",
        "photoLink":"../../images/admin/photo.jpg",         
        "msg":"Hi Bot!",
        "time": "06:00 PM",
        "type": "user"                
      },
      {
        "username":"bot 4",
        "photoLink":"../../images/admin/photo.jpg",         
        "msg":"Hi User!",
        "time": "06:00 PM",
        "type": "bot"                
      },
      {
        "username":"User 5", 
        "photoLink":"../../images/admin/photo.jpg",        
        "msg":"Hi Bot!",
        "time": "06:00 PM",
        "type": "user"                
      },
      {
        "username":"bot 6",
        "photoLink":"../../images/admin/photo.jpg",         
        "msg":"Hi User!",
        "time": "06:00 PM",
        "type": "bot"                
      }]
};  


   function UserProfileInfo( userId){
      var html = createUserProfile(chatUserData, userId);
        $('#userProfile').html(html);    
      }  



$(document).on('click', '#chatUserList .list-group-item',function(){
    
    $('#chatUserList .list-group-item').removeClass("selected");
    $(this).toggleClass("selected");

    var usrId = $(this).attr('data-userid');  

UserProfileInfo(usrId);
   
  });



$(document).on('click', '#activeUserBtn',function(){
  $(this).addClass('selected');
  $('#allUsersList').removeClass('selected');

  createUserList(chatUserData, "UserInfo", 1); 
   
  });


$(document).on('click', '#allUsersList',function(){
  $(this).addClass('selected');
  $('#activeUserBtn').removeClass('selected');
  createUserList(chatUserData, "UserInfo", 0); 
   
  });


  createUserList(chatUserData, "UserInfo", 1); 

  onlinechat(messages);

});
