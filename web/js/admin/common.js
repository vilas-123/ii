/* this file contains common functionality for admin panel*/
var socket;
/*
* this function checks if object or array is empty
* params object or array
* return boolean false if empty otherwise false
*/
function checkObject(object){

    if(object){
        if(object instanceof Object){
            return $.isEmptyObject(object) ? false : true;
        }
        else if(object instanceof Array){
            return object.length > 0 ? true : false;
        }
    } else {

        return false;
    }
}

function showAlert (divId){
  setTimeout(function(){$("#" + divId).find(".alertMsg").show();}, 1500);
}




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
* this function find outs current protocol
* params --
* return protocol
*/
function getProtocol(){
  return window.location.protocol;
}

/*
* this function gets clients timezone
* params --
* return timezone
*/
function getTimeZone(){
  return jstz.determine().name();
}

/*
* this is an common ready event for socket connection
* params --
* return --
*/

$(document).ready(function(){



  var protocol = getProtocol();

  var hdn_element = $("#host_port");

  var host = hdn_element.attr("data-host");

  var port = hdn_element.attr("data-port");

  if (host && port) {
    // TODO: add error msg here
  }
  try {
      socket = io.connect(host + ":" + port);
  } catch (e) {
    // TODO: handle error;
  }
  // socket.on("connect",function(data){
  //     socket.emit("connected",{});
  // });

  // initiaze dates
  $('.input-daterange').datepicker({
      todayBtn: "linked",
      format:"dd/mm/yyyy",
      autoclose: true,
      clearBtn: true
  });



  // $('.pg-div').twbsPagination({
  //      totalPages: 35,
  //      visiblePages: 7,
  //      onPageClick: function (event, page) {
  //         //  $('#page-content').text('Page ' + page);
  //      }
  //  });


  $(document).on('click','.plus',function(e){
      e.preventDefault();
      var url = $(this).attr("data-url");
      if (url) {
          window.location = url;
      }      

  });




  /*********  Calculating display bord's height   *********/ 

                        var WindowHeight = $(window).innerHeight();
                        var windowWidth = $(window).innerWidth();
                        var headerHeight = $(".subHeader").height() + $(".navbar").height();
                        var Height =  (WindowHeight - headerHeight) - 80;  

                        var windowWidth = $(window).innerWidth();                  
                        var WindowHeight = $(window).innerHeight();
                        var headerHeight = $(".subHeader").height() + $(".navbar").height();
                        var Height =  (WindowHeight - headerHeight) - 80;  
                        //console.log(Height);                  

            if(windowWidth >= 992) {   

                        $("#displayBord").height(Height);
                        $(".commun_profile_Wrp").height(Height - 40);
                        $(".user_Wrp").height(Height - 40);
                         $(".commun_Chat_Wrp").height(Height - 40);
                        //$(".commun_Chat_Wrp").css("max-height", (Height - 40));

                        var chatWrapHeight =  $(".commun_Chat_Wrp").height()
                        var chatMaxHeight = chatWrapHeight - 74;     
                        var communication_list_maxHeight =   chatWrapHeight - 77;      
                        $(".chatTextBoxWrp").css('max-height', chatMaxHeight);
                        $(".commun_onlineUsersList").css('height', communication_list_maxHeight); 
                        $(".boxscroll").getNiceScroll().resize();

            }else{

                        $("#displayBord").height("auto");
                        $(".commun_profile_Wrp").height(487);
                        $(".user_Wrp").height(487);
                         $(".commun_Chat_Wrp").height(487);
                        //$(".commun_Chat_Wrp").css("max-height", (Height - 40));
                        $(".chatTextBoxWrp").css('max-height', 373);
                        $(".commun_onlineUsersList").css('height', 365); 

            }




                        
                          
                        
              
            
            
            
            $(window).resize(function(){
                        var WindowHeight = $(window).innerHeight();
                        var windowWidth = $(window).innerWidth();
                        var headerHeight = $(".subHeader").height() + $(".navbar").height();
                        var Height =  (WindowHeight - headerHeight) - 80;  

                        var windowWidth = $(window).innerWidth();                  
                        var WindowHeight = $(window).innerHeight();
                        var headerHeight = $(".subHeader").height() + $(".navbar").height();
                        var Height =  (WindowHeight - headerHeight) - 80;  
                        //console.log(Height);                  

            if(windowWidth >= 992) {   

                        $("#displayBord").height(Height);
                        $(".commun_profile_Wrp").height(Height - 40);
                        $(".user_Wrp").height(Height - 40);
                         $(".commun_Chat_Wrp").height(Height - 40);
                        //$(".commun_Chat_Wrp").css("max-height", (Height - 40));

                        var chatWrapHeight =  $(".commun_Chat_Wrp").height()
                        var chatMaxHeight = chatWrapHeight - 74;     
                        var communication_list_maxHeight =   chatWrapHeight - 77;      
                        $(".chatTextBoxWrp").css('max-height', chatMaxHeight);
                        $(".commun_onlineUsersList").css('height', communication_list_maxHeight); 

            }else{

                        $("#displayBord").height("auto");
                        $(".commun_profile_Wrp").height(487);
                        $(".user_Wrp").height(487);
                         $(".commun_Chat_Wrp").height(487);
                        //$(".commun_Chat_Wrp").css("max-height", (Height - 40));
                        $(".chatTextBoxWrp").css('max-height', 373);
                        $(".commun_onlineUsersList").css('height', 365); 

            } 

            $(".boxscroll").getNiceScroll().resize(); 


                      


            });

  



        /***************
        function to Load more table rows 
        in multiple of 15 
        ********************************/


        var Scroll_offset = 15;

        $("#displayBord").on('scroll' , function(){
        var scrollTop    = this.scrollTop;
        var scrollHeight = $(this).prop("scrollHeight") - 50;
               
            if(scrollHeight <= (scrollTop + Height)){
            console.log("load More Items");

               
           }
        });







});

/*
* this function creates html table for given data
* params data {}
* return string (html of table)
*/
function createTable(data, divId){

  setTimeout(function(){$("#"+ divId).find(".loader").hide();}, 1000);
  //console.log(divId);

  var html = '';
  if (checkObject(data)) {


    // create headings
    var headings = Object.keys(data[0]);
      if (checkObject(headings)) {
        var hd_class_name  = '';
        html += '<table class="table table-hover"><thead><tr>';
        html += '<th style="padding-left: 20px;">No</th>';
        for(row in headings){
          if (headings[row] == "sentiment") {
              hd_class_name = "centiments";
          } else {
              hd_class_name = "";
          }
          if (headings[row]) {
                html += '<th class="'+hd_class_name+'">'+heading_processor(headings[row])+'</th>';
          }
        }
        html += '</tr></thead>';

      // create row
        html += '<tbody id="tableList">';
        var cnt = 1;
        var sh_cnt = '';''
        for(row in data){
          if (cnt < 10) {
            sh_cnt = "0"+cnt;
          } else {
            sh_cnt = cnt;
          }
          html += '<td style="padding-left: 20px;">'+sh_cnt+'</td>';
          var rw_class_name = "";
          var rw_html = '';
          for(sub_row in data[row]){
            if (data[row][sub_row]) {
              rw_html = data[row][sub_row];
              if (sub_row == "sentiment") {
                  rw_class_name = "centiments";
                  if (data[row][sub_row] == "0") {
                      rw_html = '<img src="images/admin/icon/thumps-down.png" alt="like"/>';
                  } else {
                      rw_html = '<img src="images/admin/icon/thumpsup.png" alt="like"/>';
                  }

              } else if (sub_row == "feedback") {
                  rw_class_name = "feedbackRow";
              }
              else {
                  rw_class_name = "";
              }

              html += '<td class="'+rw_class_name+'">'+rw_html+'</td>';
            }
          }
          cnt++;
          html += '</tr>';
        }
        html += '</tbody></table>';
      }
    }else{
        showAlert (divId);

      }
    return html;
}

function tableForGivenData(data, key , divId){

    var html = createTable(data[key], divId);
    $('#' + divId).html(html);
  }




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
                                  "Time":"08:00 AM"},
                                                  {"Queries":"Lorem ipsum company ratio not correctd as per marketing repor",
                                                  "Name":"Swapnil",
                                                  "Date":"01-08-2017",
                                                  "Time":"08:00 AM"},
                                                                   {"Queries":"Lorem ipsum company ratio not correctd as per marketing repor",
                                                                  "Name":"Swapnil",
                                                                  "Date":"01-08-2017",
                                                                  "Time":"08:00 AM"}],

            "FailedDownloadedData": [{ "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                       { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                       { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                       { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                       { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                       { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                       { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                       { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"},
                                     { "Name":"Swapnil",
                                       "Download":"Lorem ipsum company ratio not correctd as per marketing repor",
                                       "Date":"01-08-2017",
                                       "Time":"08:00 AM"}

                                       ],

            "top_account_searches":[  {"name":"Cognizant Technology Limited Pune, India","cnt":10},
                                      {"name":"Tata Communication Pune, India","cnt":20},
                                      {"name":"IBM Technology Limited Pune, India","cnt":30},
                                      {"name":"IBM Technology Limited Pune, India","cnt":60},
                                      {"name":"Cognizant Technology Limited Pune, India","cnt":70},
                                      {"name":"Infosys Technology Limited Pune, India","cnt":80}
                                    ]
          };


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
              "full_description": "Lorem Ipsum is simply typesetting industry.",
              "active_from": "8:00 pm"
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
              "full_description": "Lorem Ipsum is simply typesetting industry.Lorem Ipsum is simply typesetting industry",
              "active_from": "8:00 pm"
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
              "full_description": "LoremLorem Ipsum is simply typesetting industry Ipsum is simply typesetting industry.",
              "active_from": "8:00 pm"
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
              "full_description": "Lorem Ipsum is simplyLorem  industry typesetting industry.",
              "active_from": "8:00 pm"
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
              "full_description": "Lorem Ipsum is simply typesetting industry.",
              "active_from": "8:00 pm"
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
              "full_description": "Lorem Ipsum is simply typesetting industry.Lorem Ipsum is simply typesetting industry",
              "active_from": "8:00 pm"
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
              "full_description": "LoremLorem Ipsum is simply typesetting industry Ipsum is simply typesetting industry.",
              "active_from": "8:00 pm"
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
              "full_description": "Lorem Ipsum is simplyLorem  industry typesetting industry.",
              "active_from": "8:00 pm"
            }, {"photoLink":"../../images/admin/photo.jpg", 
              "status":"offline", 
              "username":"Arati Phadtare",
              "shortDescription":"Lorem Ipsum is simply dummy text of the printing and typesetting", 
              "designation":"UI Developer", 
              "userId": "JD9234967", 
              "no_feedback":"20", 
              "positiveFeedback":"3", 
              "negativeFeedback": "9", 
              "no_of_downloads": "12", 
              "full_description": "Lorem Ipsum is simply typesetting industry.Lorem Ipsum is simply typesetting industry",
              "active_from": "8:00 pm"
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
              "full_description": "LoremLorem Ipsum is simply typesetting industry Ipsum is simply typesetting industry.",
              "active_from": "8:00 pm"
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



  //  tableForGivenData(data, "feedbackData", "feedback_table");
   tableForGivenData(data, "failedQueryData", "failedQuery_table");
   tableForGivenData(data, "FailedDownloadedData", "fileDownloaded_table");


/*
* data for feedback table
*/
