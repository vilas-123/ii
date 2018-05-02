/* this file contains common functionality for admin panel*/
var socket;
var production_server = 1;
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

// function showAlert (divId){
//   setTimeout(function(){$("#" + divId).find(".alertMsg").show();}, 1500);
// }




  var loader = "<div class='loaderOverlay'></div>";
  var alert = "<div class='errorOverlay'>Data not found</div>";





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

var no_of_tablerow = 0 ;

$(document).ready(function(){


    //$.getJSON("../config.json", function(data){
      //alert(data.production_server);
      if(production_server == 1){
        $('title').text("TATA Communication | Marketing Insights");
        $('.tataCommunicationLogo').html('<span><img src="/images/admin/tataBotLogo.png" alt="tata communication" /></span><span>&nbsp|&nbsp Marketing Insights</span>');        
      }
      else if(production_server == 0){
        $('title').text("Insights");
        $('.tataCommunicationLogo').html('Insights');        
      }
    //});





  var protocol = getProtocol();

  var hdn_element = $("#host_port");


  var host = hdn_element.attr("data-host");
  console.log(host);

  var port = hdn_element.attr("data-port");

  if (host && port) {
    // TODO: add error msg here
  }
  try {
    // var serverUrl = "http://192.168:8054";
    var serverUrl = "http://"+host+":"+port;
      // socket = io.connect(host,{transports:['websocket']});
      socket = io.connect(serverUrl,{transports:['websocket']});
  } catch (e) {
    // TODO: handle error;
  }
  socket.on("connect",function(data){
      socket.emit("connected",{});
  });

  // initiaze dates
  $('.input-daterange').datepicker({
      todayBtn: "linked",
      format:"dd/mm/yyyy",
      autoclose: true,
      clearBtn: true
  });

  // socket.on("latestUser",function(data){
  //     if(data.id && data.userName){
  //       var latest_user_html = '<li class="list-group-item" data-userid="'+data.id+'"><span class="profileThumWrp"><span class="profileThum"><span class="status online"></span></span></span><span class="profileNameWrp">'+data.userName+'</span><span class="clearfix"></span></li>';        

  //       //$('#chatUserList ul').
  //       $('#chatUserList ul').prepend(latest_user_html);
  //     }
  // });  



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
                        var headerHeight = $(".subHeader").height() + $(".navbar").height();
                        var Height =  (WindowHeight - headerHeight) - 80;
                        console.log("on Load Height:", Height);

            if(windowWidth >= 992) {

                        $("#displayBord").height(Height);
                        $("#displayBord2").height(Height);
                        //$('.tableBodyConatainer').height(Height -31);
                        $("#displayBord").show();
                        $("#displayBord2").show();
                        $(".commun_profile_Wrp").height(Height - 40);
                        $(".user_Wrp").height(Height - 40);
                         $(".commun_Chat_Wrp").height(Height - 40);
                        //$(".commun_Chat_Wrp").css("max-height", (Height - 40));

                        var chatWrapHeight =  $(".commun_Chat_Wrp").height()
                        var chatMaxHeight = chatWrapHeight - 54;
                        var communication_list_maxHeight =   chatWrapHeight - 77;
                        $(".chatTextBoxWrp").css('max-height', chatMaxHeight);
                        $(".commun_onlineUsersList").css('height', communication_list_maxHeight);


            }else{

                        $("#displayBord").height(350);
                        $("#displayBord2").height("auto");
                        //$('.tableBodyConatainer').height(319);
                        $("#displayBord").show();
                        $("#displayBord2").show();
                        $(".commun_profile_Wrp").height(487);
                        $(".user_Wrp").height(487);
                         $(".commun_Chat_Wrp").height(487);
                        //$(".commun_Chat_Wrp").css("max-height", (Height - 40));
                        //$(".chatTextBoxWrp").css('max-height', 373);
                        $(".commun_onlineUsersList").css('height', 365);

            }


             $(window).resize(function(){
                        var WindowHeight = $(window).innerHeight();
                        var windowWidth = $(window).innerWidth();
                        var headerHeight = $(".subHeader").height() + $(".navbar").height();
                        var Height =  (WindowHeight - headerHeight) - 80;
                        var headerHeight = $(".subHeader").height() + $(".navbar").height();
                        var Height =  (WindowHeight - headerHeight) - 80;
                        console.log("On resize Height:", Height);

            if(windowWidth >= 992) {

                        $("#displayBord").height(Height);
                        $("#displayBord2").height(Height);
                        //$('.tableBodyConatainer').height(Height -31);
                        $("#displayBord").show();
                        $("#displayBord2").show();
                        $(".commun_profile_Wrp").height(Height - 40);
                        $(".user_Wrp").height(Height - 40);
                         $(".commun_Chat_Wrp").height(Height - 40);
                        //$(".commun_Chat_Wrp").css("max-height", (Height - 40));

                        var chatWrapHeight =  $(".commun_Chat_Wrp").height()
                        var chatMaxHeight = chatWrapHeight - 54;
                        var communication_list_maxHeight =   chatWrapHeight - 77;
                        $(".chatTextBoxWrp").css('max-height', chatMaxHeight);
                        $(".commun_onlineUsersList").css('height', communication_list_maxHeight);

            }else{

                        $("#displayBord").height(350);
                        $("#displayBord2").height("auto");
                        //$('.tableBodyConatainer').height(319);
                        $("#displayBord").show();
                        $("#displayBord2").show();
                        $(".commun_profile_Wrp").height(487);
                        $(".user_Wrp").height(487);
                         $(".commun_Chat_Wrp").height(487);
                        //$(".commun_Chat_Wrp").css("max-height", (Height - 40));
                        $(".chatTextBoxWrp").css('max-height', 373);
                        $(".commun_onlineUsersList").css('height', 365);

            }

            // $(".boxscroll").getNiceScroll().resize();

  });







        /***************
        function to Load more table rows
        in multiple of 15
        ********************************/


        var no_of_tablerow = 15;

/***************
        function to Load more table rows
        in multiple of 15
        ********************************/

        // $("#displayBord").on('scroll' , function(){
        // // var scrollTop    = this.scrollTop;
        // // var scrollHeight = $(this).prop("scrollHeight") - 50;
        // //
        // //
        // //     if(scrollHeight <= (scrollTop + Height)){
        //
        //     // tableForGivenData(data, "failedQueryData", "failedQuery_table");
        //     // tableForGivenData(data, "FailedDownloadedData", "fileDownloaded_table");
        //     // tableForGivenData(data, "top_account_searches", "topAccount_searches_table");
        //     //console.log("again Callled");
        //   }
        // });




});

function clearData(){
  //$('#topAccount_searches_table').html('');
  $('.errorOverlay').hide();
  $('.loaderOverlay').show();
  $('.dataOver').hide();
}





/*
* this function creates html table for given data
* params data {}
* return string (html of table)
*/
function createTable(data, divId, offset){



  var html = '';
  var  no_of_tablerow = 0;



  if (checkObject(data)) {

    setTimeout(function(){
        $("#" + divId).siblings(".loaderOverlay").hide();
        $("#" + divId).siblings(".errorOverlay").hide();
        $('.dataOver').hide();
      }, 1000);

    if (offset <= 0) {
        var cnt = data.length;
      // create headings
      var headings = Object.keys(data[cnt-1]);
        if (checkObject(headings)) {
          var hd_class_name  = '';
          html += '<thead><tr>';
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
        }
    }

      // create row
        html += '<tbody id="tableList">';
        var cnt = offset + 1;
        var sh_cnt = '';

        for(row in data){

          if (cnt < 10) {
            sh_cnt = "0"+cnt;
          } else {
            sh_cnt = cnt;
          }
          html += createRow(data[row], sh_cnt);
          cnt++;
          no_of_tablerow++;
          //console.log("aaa" , no_of_tablerow);
        }
        html += '</tbody></table>';


    }else{
        setTimeout(function(){
        $("#" + divId).siblings(".loaderOverlay").hide();
        $("#" + divId).siblings(".errorOverlay").show();
      } , 1000);

      }
    return html;
}

function createRow(data, sh_cnt){
  //console.log("OldData", data);

  var html = '';
  html += '<tr><td style="padding-left: 20px;">'+sh_cnt+'</td>';
  var rw_class_name = "";
  var rw_html = '';

  for(sub_row in data){

    //console.log("++++data",sub_row);
    if (data[sub_row]) {

      rw_html = data[sub_row];
      if (sub_row == "sentiment") {
          rw_class_name = "centiments";
          if (data[sub_row] == "0") {
              rw_html = '<img src="images/admin/icon/thumps-down.png" alt="like"/>';
          } else {
              rw_html = '<img src="images/admin/icon/thumpsup.png" alt="like"/>';
          }

      } else if (sub_row == "feedback") {
        console.log("emptyRow");
          if(data[sub_row] == ""){
            rw_html = "--";
          }
          rw_class_name = "feedbackRow";
      }
      else {
          rw_class_name = "";
      }

      html += '<td class="'+rw_class_name+'">'+rw_html+'</td>';
    }else{
      html += '<td class="'+rw_class_name+'">'+'--'+'</td>';
    }

  }

  html += '</tr>';
  return html;
  //console.log("----" , no_of_tablerow % 15);

}





function tableForGivenData(data, key , divId, offset){

    var html = createTable(data[key], divId);
    $('#' + divId).html(html);
  }
