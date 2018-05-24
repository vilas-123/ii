//tab feedback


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

   function overallFeedback(){

   }


var rec_html ='';
var rec_html2 ='';
var parentIndex = 0;
var childIndex = 0;
var newData = '';

function createKeyPeople_new(data){
    $('.right_sec').show();
    $('.keyPeople_new').show();

    if(checkObject(data)){
      // console.log("In Keypeople");      
        // childIndex = 0;
        // parentIndex += 1;
        
          recursive(data);
       
        // rec_html += '</div>';      

    } 

    // $('.keyPeople_new').html(rec_html);
    
}

// function recursive2(data){

//   console.log(data);

//   rec_html += '<ol>'
//   for(var row in data){
//     console.log(data[row]);
//     if(checkObject(data[row].children) && data[row].children.length > 0){
      

//       rec_html += '<li>'+data[row].fullName+'</li>';
//     }else{
//       rec_html += '<li>'+data[row].fullName+'</li>'
//     }
//   }
//   rec_html += '</ol>';
//   return rec_html;
  
// }


// function recursive(data){

//   rec_html += '<ol>'
//   for(var row in data){
    
//     if(checkObject(data[row].children) && data[row].children.length > 0){
//       newData = data[row].children;
//       console.log(data[row].children);

//       rec_html += '<li>'+data[row].fullName+recursive2(newData)+'</li>';
//     }else{
//       rec_html += '<li>'+data[row].fullName+'</li>'
//     }
//   }
//   rec_html += '</ol>';
//   $('.keyPeople_new').html(rec_html);
  
// }





function recursive(data){
   
  for(var row in data){
    parentIndex += 1;
    // rec_html += '<h4>'+row+'</h4>';
    rec_html += '<div class="panel-group" id="'+parentIndex+'">';
    if(data[row].children && data[row].children.length > 0){
      
      var data2 = data[row].children;

      for(var row2 in data2){
        childIndex += 1;
        // console.log('Inside Data Loop');
        rec_html += '<div class="panel panel-default">';
        rec_html += '<div class="panel-heading"><div class="people_container">';

            var img;
            var fullName;
            var title;
            var location;
            var linkedin;
            var twitterlink;
            var collpasibleNo = parentIndex.toString() + childIndex;
        
        // if(data2[row2].fullName){          
        //   rec_html += data2[row2].fullName;
        //   console.log('FullName: '+data2[row2].fullName);          
        // } 

        rec_html += '<div class="peopleInfo_container">';
            if(data2[row2].image_url){
              rec_html += '<div class="people_photo"><img src="'+data2[row2].image_url+'"/></div>';
            }                            
            rec_html += '<div class="people_info">';
            if(data2[row2].fullName){
              rec_html += '<div class="people_name">'+data2[row2].fullName+'</div>';
            }  
            if(data2[row2].title){
              rec_html += '<div class="people_designation">'+data2[row2].title+'</div>';
            }                              
                                  
            if(data2[row2].location){
              rec_html += '<div class="people_location">'+data2[row2].location+'</div>';
            }                  
                                            
        rec_html += '</div></div>';

        // if(data2[row2].children && data2[row2].children.length > 0){
          rec_html +='<div class="people_more_info">';
            
            if(data2[row2].children && data2[row2].children.length > 0){
              rec_html += '<div class="reportingTeam" data-toggle="collapse" data-parent="#'+parentIndex+'" href="#collapse'+collpasibleNo+'"><div class="teamIcon"><img src="images/bot/teams.png" /></div>Reporting Team <span><i class="fa fa-angle-down"></i></span></div>';
            }
            if(data2[row2].linkedInUrl || data2[row2].twitterHandle){
              rec_html += '<div class="connect_media">';                            
              if(data2[row2].linkedInUrl){
                rec_html += '<a href="javascript:void(0)" target="_blank" class="linkedin_newKey"><i class="fa fa-linkedin"></i>&nbsp;&nbsp;Connect on Linkedin</a>';
              }                      
              if(data2[row2].twitterHandle){
                rec_html += '<a href="javascript:void(0)" target="_blank" class="twitter_newKey"><i class="fa fa-twitter"></i>&nbsp;&nbsp;Connect on Twitter</a>';
              }                      
              rec_html += '</div>';
            }
                                                            
            rec_html +='</div>';
        // }

        rec_html += '<div class="clear"></div></div></div>';
        
        

        if(data2[row2].children && data2[row2].children.length > 0){

          rec_html += '<div id="collapse'+collpasibleNo+'" class="panel-collapse collapse">';
          rec_html += '<div class="panel-body">';
          recursive(data2);
          rec_html += '</div></div>';//panel-collapse ends
        }
        rec_html += '</div>';//panel-default ends
      }
      

    }
    rec_html += '</div>';//panel ground ends
  }
  return;
}







     // swot analysis
    function swot(swot_json, key) {

    swot_html = '';
    for1_html = '';
    var org_data = {};
    var swot_data = {};

    if (checkObject(swot_json) && checkObject(swot_json.swot)) {




        swot_data = swot_json;

        //for (var key in swot_json.swot) {
            if (checkObject(swot_json.swot[key]))  {

                 $('.swot-sec').show();
                 $('.right_sec').show();
                 $('.swot-sec-overlay').hide();

                if (key.indexOf("summarize") === -1) {
                    org_data[key] = swot_json.swot[key];

                }
                for1_html = swotHtml(swot_json.swot[key]);
                var div_key = key.split("_")[0];
                $("#" + div_key).html(for1_html);
                $('#'+ div_key).show();
                $('.'+ div_key).show();
            }
        //}
        localStorage.setItem('swot', JSON.stringify(swot_json.swot));


    }

    //$(".readmore-limit").niceScroll();

    }
        function swotHtml(swot){

            var for2_html = '';
            var for1_html = '';
            for(var values in swot){
                if( swot[values].Description){
                    var title = swot[values].Title ? swot[values].Title : '';
                    for1_html += '<li>'+ title +'<ul class="swot-child"><li>'+ swot[values].Description +'</li></ul></li>';
                }
            }
            for2_html += '<ul class="swot-parent">' + for1_html + '</ul>';

            return for2_html;
        }

// used for disable radio after submit
function resetRadio() {
    $('input[type=radio]').attr("disabled", true);
    $('.company_list').attr("disabled",true)

}

  function renderAddrList(data){
    // alert('asdfasd');
    var html;
    if(data){
      for(var row in data) {
        html += '<tr>';
        html += '<td>'+row+'</td>';
        html += '<td>'+data[row];+'</td>';
        html += '</tr>';
    }
    $('#addrs_list').modal('show');
    $('#city_adrr_list').html(html);
    }
    return false;
  }




$(document).ready(function() {
    // Configure/customize these variables.
    var showChar = 200;  // How many characters are shown by default
    var ellipsestext = "...";
    var moretext = "show more";
    var lesstext = "show less";
    var flag = false;
    

    var WindowHeight = $(window).innerHeight();
    var chatHeader = $(".chatHeader").height();
    var Height =  (WindowHeight - chatHeader);
    var inputBox = $('.input');
    var sendBtnBox = $('.send');
    

    if (navigator.userAgent.match(/(iPod|iPhone|iPad)/)) {
      console.log("IOS:True");
      $('#mic').remove();
    }

    // $(document).on('click','.newsDetails', function(){
    //   var timestmp = new Date().getHours();
    //   var company_id = '';
    //   var tab_name = '';
    //   company_id = getParameterByName("companyId") ? getParameterByName("companyId") : '';
    //   tab_name = 'Overview' ;
    //   var timezone = getTimeZone();
    //   socket.emit('initial_msg_send', {token: username , timestamp : timestmp , initial_flag : initial_flag, timezone:timezone, company_id : company_id, tab_name : tab_name, notification_call: true});    
    //   console.log('notificationDAta: ',{token: username , timestamp : timestmp , initial_flag : initial_flag, timezone:timezone, company_id : company_id, tab_name : tab_name, notification_call: true});
    // });


    $('.input').focus();
    $('.send').show();
    $('.mic').hide();

    $(document).on('focus', '.input', function(){
      $('.send').show();
      $('.mic').hide();
    });


// createKeyPeople_new(keyData);
    
    $(document).mouseup(function(e){
      if (!inputBox.is(e.target) && inputBox.has(e.target).length === 0 && !sendBtnBox.is(e.target) && sendBtnBox.has(e.target).length === 0 && !navigator.userAgent.match(/(iPod|iPhone|iPad)/)) {
          // $('.input').focus();
          $('.mic').show();
          $('.send').hide();
      }
  });



  $(document).on("click", ".countryTd", function(){
    var comp_id = c_id;
    var countryCode = $(this).attr('data-attr');
    var socket_id = socket.id;
    var dataToSend = {'country_code':countryCode, 'company_id': comp_id, 'sId': socket_id};

    // console.log('99999999', dataToSend);
    if(comp_id){
      socket.emit('send_addrs_list', dataToSend);
    }

  });

    //
    // $('[data-toggle="tooltip"]').tooltip();
    $('[data-toggle="popover"]').popover({
        placement : 'top',
        trigger : 'hover'
    });


    $(document).on('click', '.help', function(){
      clearHtml()
      $('.right_sec').show();
      $('#helping_content').show();
    });

    $(document).on('click', '.helpTabs', function(e){
      var displayDiv = $(this).attr('id');
      $('.help_tab_content').hide();
      $('.'+displayDiv).show();
      $('.helpTabs').removeClass('active');
      $(this).addClass('active');

    });


    //$.getJSON("../config.json", function(data){
      // productionServer = data.production_server;
      //alert(productionServer);

      if(productionServer == 1){
        $('title').text("Tata Communication Marketing Insights");
        $('.comp_logo').html('<img src="images/bot/logo.png">');
        $('.beta').show();
        $('.circle-wrapper').css('background', '#fefefe url(../../images/bot/icon1.png)  center center no-repeat');
        $('.typingBot').css('background', '#fefefe url(../../images/bot/icon1.png)  center center no-repeat');
      }
      else if(productionServer == 0){
        $('title').text("Insights");
        $('.comp_logo').html('Insights');
        $('.beta').hide();
        $('.circle-wrapper').css('background', '#fefefe url(../../images/bot/icon0.png)  center 2px no-repeat');
        $('.typingBot').css('background', '#fefefe url(../../images/bot/icon0.png)  center center no-repeat');
      }


    //bot city radio buttons
                $(document).on('change','.radio-option', function(){
                  var flag = false;
                  var cls = $(this).attr("name");

                  $(".message-wrapper.them:last").find(".radio-option").each(function(){

                        if($(this).is(':checked')){
                          flag = true;
                      } else {

                          if (cls == $(this).attr("name")) {
                                flag = true;
                          } else {
                              flag = false;
                          }

                        }
                  });

                  if(flag){
                    $(this).parents('.radio_container').find('.submit').removeAttr('disabled');
                  }
                });

                $(document).on('click','.submit',function(){
                  var data = [];
                  var date = new Date();
                  var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                  date = new Date(timestamp);
                  var time_stamp = date.getTime();
                  time_stamp = time_stamp /1000;

                  var dataTosSend = {'query': '', 'timestamp': time_stamp, 'channel':'ui', "remote_ip":"localhost"};

                  $(this).parent('.radio_container').find('input[type=radio]:checked').each(function(){
                    var radioName = $(this).attr('name');
                    var radioVal =  $(this).val();
                    data.push({"name":radioName, "val": radioVal});

                  });
                  if(checkObject(data)){
                    dataTosSend['radio_options']= data;
                     socket.emit('message_bot',dataTosSend);
                     $(this).attr("disabled", "disabled");
                     resetRadio();
                  }

                });


      $(".chat-window").height(Height - 30);
      $(".right_sec , .wrapper_graph").height(WindowHeight - 80);
      $('.rightCol').height(WindowHeight);


    $(window).resize(function(){
      var WindowHeight = $(window).innerHeight();
    var chatHeader = $(".chatHeader").height();
    var Height =  (WindowHeight - chatHeader);
      // console.log("windowHe++", WindowHeight , headerHeight , Height);

      $(".chat-window").height(Height - 30);
      $(".right_sec").height(WindowHeight - 80);
      $('.rightCol').height(WindowHeight);

    });





    $(document).on('click', '.readMoreBtn' , function(e){
      e.preventDefault();
      if($(this).text() == "Read More.."){
        $(this).text('Read Less..');
        $(this).parents('.bot-chat').find('.well').css({'height':'auto'});

      }else if($(this).text() == "Read Less.."){
        $(this).text('Read More..');
        $(this).parents('.bot-chat').find('.well').css({'height':'200px'});

      }

    });



  $(document).on('click','#development_table a.down-btn',function(e){
    e.preventDefault();
    // console.log('clickedDown',$(this).parents('td').attr('class'));

      var row = $(this).parents('tr');
      var tdLength = row.children().length;
      var rowSpan = $(this).parents('tr').children().first().attr('rowspan');
      // console.log('tr childrens', tdLength);
      // console.log('rowSpan', rowSpan);

      if(tdLength == 1){
        //$(this).parents('td').hide();
        $(this).parents('td').addClass('HideIt');
      }else if(tdLength > 1) {
        // row.hide();
        if(rowSpan == 1){

          //row.hide();
          $(this).parents('tr').addClass('HideIt');
        }else if (rowSpan > 1){
          //$(this).parents('tr').find('td').html('').css('padding' , '0px');
          $(this).parents('tr').find('td').addClass('emptyIt')
        }
      }

  });


  //hide disliked content from recent development
  $(document).on('click','#feedback_submit',function(e){
    e.preventDefault();

    $('.HideIt').hide();
    $('.emptyIt').html('').css('padding' , '0px');
  });


  $(document).on('click','#feedback_modal .close',function(e){
    e.preventDefault();

    $('.HideIt').removeClass("HideIt");
    $('.emptyIt').removeClass("emptyIt");
  });



  // replace cloud images respective to time(on day/night)
  var time = new Date();
  var hour = time.getHours();
  var cloud1_day = "images/bot/left-cloud.png";
  var cloud1_night = "images/bot/cloud-left-night.png";
  var cloud2_day = "images/bot/right-cloud.png";
  var cloud2_night = "images/bot/cloud-samll-right-night.png";
  var cloud3_day = "images/bot/right-big-cloud.png";
  var cloud3_night = "images/bot/night-big-cloud-night.png";
  var sunMoon_day = "images/bot/sun.png";
  var sunMoon_night = "images/bot/moon.png";

  if(hour >=6 && hour < 19){
    $('#cloud1').css('background' , 'url('+cloud1_day+')');
    $('#cloud2').css('background' , 'url('+cloud2_day+')');
    $('#cloud3').css('background' , 'url('+cloud3_day+')');
    $('#sun_moon').css({'background':'url('+sunMoon_day+')' , 'animation': 'rotate2 17s 1s linear infinite'});
  }else{
    $('#cloud1').css('background' , 'url('+cloud1_night+') bottom right');
    $('#cloud2').css('background' , 'url('+cloud2_night+')');
    $('#cloud3').css('background' , 'url('+cloud3_night+')');
    $('#sun_moon').css({'background':'url('+sunMoon_night+')', 'animation':'rotate 3s 1s linear infinite alternate'});
  }

  $('#cloud1').css('left' , '-200px').animate({'left':'-47px'} , 2000);
  $('#cloud2').css('right' , '-200px').animate({'right':'75px'} , 3000);
  $('#cloud3').css('right' , '-200px').animate({'right':'-41px'} , 2500);
  $('#sun_moon').css('right' , '-200px').animate({'right':'31px'} , 3500);






$(document).on('slid.bs.carousel', function(){
        //$(".slideSec-inner").niceScroll().resize();

    });

$(document).on('mouseover',".slideSec-inner",function() {
        //$(".slideSec-inner").getNiceScroll().resize();
         //$(".slideSec-inner").niceScroll().resize();
    });

$(document).on('click' , '#closeRightSection', function(){
        clearHtml();
        $('.right_sec').hide();

    });








 $(document).on('click',".right_sec .close",function() {
      $('.right_sec').hide();

    });


function checkObject(object){
        if(object){
            if(object instanceof Object){
                return $.isEmptyObject(object) ? false : true;
            }
            else if(object instanceof Array)
                return object.length > 0 ? true : false;
        } else {

            return false;
        }
    }



$(document).on('click','.tabfeedback_btn',function(e){
        e.preventDefault();
        $('#feedback_text').removeAttr("data-val","");
        $('#feedback_modal').modal({backdrop: 'static',
            keyboard: false},'show');
        $('.modal-title').attr("modal-type", "tab_feedback");

        var tab_name = $(this).attr('data-val');
        $('.modal-title').text(heading_processor(tab_name)).css('text-transform','capitalize');

        $('.modal-title').attr("modal-tab-name", tab_name);


});
//end of tab feedback

 /************* for feedback like dislike*/
    $(document).on('click','.like-btn a',function(e){
       //console.log("hgdf hgfhjdsf sfhjsdgf ");
        e.preventDefault();
        resetAttributes();
        $('#feedback_text').val('');
        var like_class = $(this).prop('class');

        $('.modal-title').attr('modal-type', "bot_feedback")
        if(like_class == 'up-btn'){
            $('#feedback_text').attr('data-choice',1);
        } else {
            $('#feedback_text').attr('data-choice',-1);
        }
        if($(this).attr('data-line')){
            $('#feedback_text').attr('data-line',$(this).attr('data-line'));
        }
        if($(this).attr('data-key')){
            $('#feedback_text').attr('data-key',$(this).attr('data-key'));
        }
        if($(this).attr('data-type')){
              $('#feedback_text').attr('data-type',$(this).attr('data-type'));
        }
        var sec = $(this).attr('data-value');
        $('#feedback_text').attr('data-sec',sec);
        $('.modal-title').text(heading_processor(sec)).css('text-transform','capitalize');
        $('#feedback_modal').modal({backdrop: 'static',
    keyboard: false},'show');
    });


/************* for feedback like dislike of sharepoint*/
$(document).on('click','.like-btn1 a',function(e){
        e.preventDefault();
        resetAttributes();
        $('#feedback_text').val('');
        var like_class = $(this).prop('class');

        $('.modal-title').attr('modal-type', "sharepoint_feedback")
        if(like_class == 'up-btn'){
            $('#feedback_text').attr('data-choice',1);
        } else {
            $('#feedback_text').attr('data-choice',-1);
        }
        if($(this).attr('data-key')){
            $('#feedback_text').attr('data-key',$(this).attr('data-key'));
        }
        if($(this).attr('data-type')){
              $('#feedback_text').attr('data-type',$(this).attr('data-type'));
        }
        if($(this).attr('data-qid')){
              $('#feedback_text').attr('data-qid',$(this).attr('data-qid'));
        }
        if($(this).attr('data-query')){
              $('#feedback_text').attr('data-query',$(this).attr('data-query'));
        }
        if($(this).attr('data-companyid')){
              $('#feedback_text').attr('data-companyid',$(this).attr('data-companyid'));
        }
        if($(this).attr('data-company')){
              $('#feedback_text').attr('data-company',$(this).attr('data-company'));
        }
        var hyper_link = $(this).parent().prev('a').attr('href');
        var pptx = $(this).parent().prevAll('b').first().find('a').attr('data_file');
        var sec = $(this).attr('data-value');
        $('#feedback_text').attr('data-link',hyper_link);
        $('#feedback_text').attr('data_file',pptx);
        $('.modal-title').text(heading_processor(sec)).css('text-transform','capitalize');
    });


      $('#Overall_feedback_submit').on('click',function(){
        // console.log("hdssgfsdgf shdfgsdhfg ");
        $('#overallfeedback_form').find(':submit').click();
      });

      $('#overallfeedback_form').on('submit',function(e){
        // console.log("overallfeedback_formSubmited");
        e.preventDefault();
        var overallFeedback_val="";
        overallFeedback_val = $('#overall_feedback_text').val();
        $('#overall_feedback_text').val("");
        var data = {"feedback" : overallFeedback_val, "channel" : "bot"}

        if (overallFeedback_val) {
                    socket.emit('set_ovarall_feedback',data);
                    $('.alert-success2').fadeIn("slow");
                    setTimeout(function(){
                      $('.alert-success2').hide();
                      $('#overall_feedbackModal').modal('toggle');
                    }, 1500);
                    // console.log("++++____",data);
                }
      });

      //bot select city and company radio buttons
      $('#selectCity').on('submit',function(e){
        e.preventDefault();

        var selected_city_val="";
        overallFeedback_val = $('#overall_feedback_text').val();
        $('#overall_feedback_text').val("");
        var data = {"feedback" : overallFeedback_val, "channel" : "bot"}

        // if (overallFeedback_val) {
        //             socket.emit('set_ovarall_feedback',data);
        //             $('.alert-success2').fadeIn("slow");
        //             setTimeout(function(){
        //               $('.alert-success2').hide();
        //               $('#overall_feedbackModal').modal('toggle');
        //             }, 1500);
        //             console.log("++++____",data);
        //         }
      });


       $(document).on('click', '.close', function(){
        $('.alert-success2').hide();
      });


    $('#feedback_submit').on('click',function(){
        // console.log("hdssgfsdgf shdfgsdhfg ");
        $('#feedback_form').find(':submit').click();
    });


    $('#feedback_form').on('submit',function(e){
      // console.log("submited");
        e.preventDefault();
        var feedback_val="";
        feedback_val = $('#feedback_text').val();
        var key_points = $('#key_points').val();
        var source = $('#source_url').val();
        var fdbk_type = $('.modal-title').attr('modal-type');
        $('#feedback_text').val("");

        // console.log("fdbk_type", fdbk_type);
        if (fdbk_type == "sharepoint_feedback") {
            // console.log('123');
            sharePointFeedback(feedback_val);

        }
        else if (fdbk_type == "bot_feedback") {
            botFeedback(feedback_val);
        }
        else if (fdbk_type && fdbk_type == "tab_feedback") {
            // console.log("submitted for feddback", feedback_val)
            var sid = $('#search_bar').attr('data-com_id');
            //var tab_name = $('.modal-title').val()
            var tab_name = $('.modal-title').attr('modal-tab-name')
            $('.modal-title').attr("modal-type", "");
            $('.modal-title').attr('modal-tab-name', '')

            var company =  $('#search_bar').attr('data-com_name');
            var company_id =  $('#search_bar').attr('data-com_id');
            $('#helpBlock2').hide();
            $('.modal-title').attr("modal-type", "");
            $('.form-group').removeClass('has-error');

            if (tab_name == "geographical_presence") {
                tab_name = "geographic";
            }
            // console.log("tab_name", tab_name)


            if (company_id) {
              var data = {"company_name" : company,
                          "company_id" : company_id,
                          "tab_name" : tab_name+"_tab",
                          "feedback_text": feedback_val,
                          "source_link": source,
                          "key_points": key_points,
                          "flag" : "tab_feedback",
                          "socket_id" : sid}
            }
            if (checkObject(data)) {
                if (feedback_val) {
                    socket.emit('get_tab_feedback',data);
                    $('.alert-success').fadeIn("slow");
                    // console.log("FeedbackData", data);
                }

                $(this).prop("disabled",true);
                setTimeout(function(){
                    $('.alert-success').fadeOut();
                    $('#feedback_submit').prop("disabled",false);
                    $('#source_url').val('');
                    $('#key_points').val('');
                    $('#feedback_modal').modal('toggle');
                    resetAttributes();
                },500);
            }

        }else{

        // if(feedback_val && feedback_val.length > 0){
            $('#helpBlock2').hide();
            $('.form-group').removeClass('has-error');
            var company =  $('#search_bar').attr('data-com_name');
            var sec =  $('#feedback_text').attr('data-sec');
            var line = $('#feedback_text').attr('data-line');
            var key = $('#feedback_text').attr('data-key');
            var type = $('#feedback_text').attr('data-type');
            var data = {};
            if(sec){
                var choice = $('#feedback_text').attr('data-choice');
                // data["company_name"] = company;
                var sec_con = sec.trim().replace(' ','_');
                var  list = ["company_overview","swot", "ict", "financial_overview", "strategy", "key_people", "recent_development", "geographical_presence"];
                // this is used for new feedback changes
                if (list.indexOf(sec_con) !== -1) {



                    if(sec_con == 'recent_development'){
                        // console.log("inside recent development");
                        var newData = {};
                        newData["downvote"]= 0;
                        newData["id"]=key;
                        newData["net_result"]='';
                        if(choice !="0"){
                            newData["sentiment"] = choice;
                          }else{
                            newData["sentiment"] = -1;
                          }
                        newData["source_link"]='';
                        newData["source_name"]='';
                        newData["tab_name"]='recent_development';
                        newData["upvote"]= 0;

                        var dataToSend = {};
                          dataToSend["company_name"] = company;
                          dataToSend["company_id"] = companyId;
                          dataToSend["feedback_text"] = feedback_val;
                          dataToSend["recent_development"] = {"data":newData};
                          dataToSend["source"] = source;
                          dataToSend["key_points"] = key_points;
                          //dataToSend["news_id"] = key;

                          // if(choice !="0"){
                          //   dataToSend["sentiment"] = choice;
                          // }else{
                          //   dataToSend["sentiment"] = -1;
                          // }

                          data["data"] = dataToSend;
                          // console.log("dataToSend", dataToSend);
                      }else{
                        if (type) {
                          key = type + "_" + key
                      }
                      var get_data = getData(sec_con, key);
                      if (checkObject(get_data)) {
                          if (choice !="0") {
                              get_data[sec_con][key].upvote = get_data[sec_con][key].upvote + 1;
                          } else {
                              get_data[sec_con][key].downvote = get_data[sec_con][key].downvote + 1;
                          }
                          get_data["feedback_text"] = feedback_val;
                          get_data["source_link"] = source;
                          get_data["key_points"] = key_points;
                          data["data"] = get_data;
                      } else {

                      }
                      
                      }


                      

                      if (checkObject(data)) {
                        var tm_stamp =  localStorage.getItem("init_time");
                        var id = $('#search_bar').attr('data-com_id');
                        if(tm_stamp && id){
                            data["_id"] = id;
                            data["remote_ip"] = remote_ip;
                            data["timestamp"] = tm_stamp;
                            socket.emit('get_feedback_new',data);
                            $('.alert-success').fadeIn("slow");
                            $(this).prop("disabled",true);
                            setTimeout(function(){
                                $('.alert-success').fadeOut();
                                $('#feedback_submit').prop("disabled",false);
                                $('#feedback_modal').modal('hide');
                                resetAttributes();
                            },200);
                        }

                      }


                } else {
                  var saved_data = getStorageData(sec);
                  if(saved_data){
                      saved_data = JSON.parse(saved_data);
                      var ui_link = window.location.href;
                      data[sec_con] = {"collection_name":sec_con,"like":choice,"value_bot":saved_data,
                                      "value_analyst":feedback_val,"source_link":source,
                                      "ui_link": ui_link };

                      if(line){
                          data[sec]["value_bot"] = line;
                      }
                    }

                    if (checkObject(data)) {
                      //socket.emit('get_feedback',data);
                      $('.alert-success').fadeIn("slow");
                      $(this).prop("disabled",true);
                      setTimeout(function(){
                          $('.alert-success').fadeOut();
                          $('#feedback_submit').prop("disabled",false);
                          $('#feedback_modal').modal('hide');
                          resetAttributes();
                      },200);
                    }
                  }

            }
            $(this)[0].reset();

        }
    });


    /********** End code for feedback*/



    // overview();
    //orgChart();
     //swot();
    //client_relation();
    //geograph();
    // finance();
    //testIct();
    //testpeople();
    //testrecent();
    // enableTabs('sw','sec3');
    // testgeo();
    // teststartegy();
    //createDownloadLink();


      
        //swot(swot_json);
        //swotHtml(swot_json);
        //createStratergy(strategyData.strategy_data.company_data.data);

        // SWOT
        $('.swot-sec-overlay').removeClass('animated zoomOut');
        $('.read-more').click(function(e){
            e.preventDefault();
             var id = $(this).parent().attr('id');
            var div_id = id.split('_')[0];
        var swot_data = localStorage.getItem('swot');
        if(swot_data){
            swot_data = JSON.parse(swot_data);
            if(swot_data[div_id]) {
                var color = {'weaknesses':'blue-bg','strengths':'grey-bg', 'threats':'green-bg-full', 'opportunities':'orange-bg-full'};

                $('.swot-sec-overlay').addClass(color[div_id]);
                for(var cl in color){
                    if(cl != div_id){
                       $('.swot-sec-overlay').removeClass(color[cl]);
                    }
                }

                $('.swot-sec-overlay').fadeIn();
                $('.swot-sec-overlay').removeClass('animated zoomOut');
                $('.swot-sec-overlay').addClass('animated zoomIn');
                $('.readmore-limit').each(function(){
                         $(this).trigger("destroy.dot");
                    });

                if(!flag){
                    // $("#overlay_html").niceScroll();
                flag = true;
                } else {

                    //$("#overlay_html").niceScroll().resize();
                }

                var html = swotHtml(swot_data[div_id]);
                $('#overlay_html').html(html);

                div_id = div_id.charAt(0).toUpperCase() + div_id.slice(1);
                $('#overlay_title').text(div_id);
            }

        }
    });

        $('.swot-sec-overlay .tab-title i').click(function(){
            // $('.readmore-limit').each(function(){
            //     $(this).trigger("destroy.dot");
            //});
        //    $('.readmore-limit').dotdotdot({
        //});
        $('.swot-sec-overlay').fadeOut();
        $('.swot-sec-overlay').removeClass('animated zoomIn');
        $('.swot-sec-overlay').addClass('animated zoomOut');
        });

    // mScustomScroll




    $('.more').each(function() {
        var content = $(this).html();

        if(content.length > showChar) {

            var c = content.substr(0, showChar);
            var h = content.substr(showChar, content.length - showChar);

            var html = c + '<span class="moreellipses">' + ellipsestext+ '&nbsp;</span><span class="morecontent"><span>' + h + '</span>&nbsp;&nbsp;<a href="" class="morelink">' + moretext + '</a></span>';

            $(this).html(html);
        }

    });

    $(".morelink").click(function(){
        if($(this).hasClass("less")) {
            $(this).removeClass("less");
            $(this).html(moretext);
        } else {
            $(this).addClass("less");
            $(this).html(lesstext);
        }
        $(this).parent().prev().toggle();
        $(this).prev().toggle();
        return false;
    });



     //createStratergy(statergy_data);
     //enableTabs('strategy','sec4');
});
function resetAttributes(){
  var text_box = $('#feedback_text');
  text_box.removeAttr("data-sec","");
  text_box.removeAttr("data-line","");
  text_box.removeAttr("data-key","");
  text_box.removeAttr("data-type","");
  text_box.removeAttr("data-choice","");
  $('.modal-title').attr("modal-type", "");
}
function getData(sec, key){
    switch (sec) {
      case "company_overview":
            return getAll.getDataForOverview(sec, key);
        break;
      case "swot":
          return getAll.getDataForSwot(sec, key);
        break;
      case "ict":
            return getAll.getDataForIct(sec, key);
        break;
      case "financial_overview":
          return getAll.getDataForFinance(sec, key);
      break;
      case "strategy":
          return getAll.getDataForStrategy(sec, key);
      break;
      case "key_people":
          return getAll.getDataForKeyPeople(sec, key);
      break;
      case "recent_development":
          return getAll.getDataForRecentdevelopment(sec, key);
      break;
      case "geographical_presence":
          return getAll.getDataForpresence(sec, key);
      break;
      default:

    }
}

var getAll = {
    getDataForOverview: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
       var data_to_send = {};
       var tmp_data_to_send = {};
       if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data.overview)) {
            if (checkObject(data.replica.company_data.overview[key])) {
                 tmp_data_to_send[key] = data.replica.company_data.overview[key];
                 data_to_send["company_name"] = data.company_name;
                 data_to_send["company_id"] = data.company_id;
                 data_to_send[sec] = tmp_data_to_send;
            }
       }
       return data_to_send;
    },
    getDataForSwot: function(sec, key){
      var data = {}
      data = localStorage.getItem("swot_data");
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }

      var data_to_send = {};
      var tmp_data_to_send = {};
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data.swot)) {

           if (checkObject(data.replica.company_data.swot[key])) {
                tmp_data_to_send[key] = data.replica.company_data.swot[key];
                data_to_send["company_name"] = data.replica.company_name;
                data_to_send["company_id"] = data.replica.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForIct: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }

      var data_to_send = {};
      var tmp_data_to_send = {};
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {

           if (checkObject(data.replica.company_data)) {
                tmp_data_to_send[key] = data.replica.company_data.ict;
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;

           }
      }
      return data_to_send;
    },
    getDataForFinance: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }


      var data_to_send = {};
      var tmp_data_to_send = {};
      var key_added = key.split("_");
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {

           if (checkObject(data.replica.company_data[key_added[0]])) {
                tmp_data_to_send[key] = data.replica.company_data[key_added[0]][key_added[1]];
                data_to_send["company_name"] = data.company_data.company_name;
                data_to_send["company_id"] = data.company_data.company_id;
                data_to_send[sec] = tmp_data_to_send;

           }
      }
      return data_to_send;
    },
    getDataForStrategy: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};
      if (checkObject(data) && checkObject(data.replica) ) {
           if (checkObject(data.replica[key])) {
                tmp_data_to_send[key] = data.replica[key];
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForKeyPeople: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};
      if (checkObject(data) && checkObject(data.replica) ) {
           if (checkObject(data.replica[key])) {
                tmp_data_to_send[key] = data.replica[key];
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForRecentdevelopment: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};
      var key_added = key.split("_");
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {
           if (checkObject(data.replica.company_data[key_added[1]])) {
                tmp_data_to_send[key] = data.replica.company_data[key_added[1]];
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForpresence: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};

      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {
        loop1:
          for (row in data.replica.company_data) {
              if(data.replica.company_data[row]){
              loop2:
                for (var sub_row in data.replica.company_data[row]) {
                    if (sub_row.indexOf(key) !== -1) {
                        tmp_data_to_send[key] = data.replica.company_data[row][sub_row];
                        break loop1;
                    }
                }
              }
          }
           if (checkObject(tmp_data_to_send)) {

                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
}

function getStorageData(key){
    var data;
    if(key.indexOf("swot") !== -1){
        //key = 'swot';
        var sub_key = key.split('_');
        var sub_data = localStorage.getItem(sub_key[0]);

        if(sub_data){
            sub_data = JSON.parse(sub_data);
            if(sub_data) {
                data = JSON.stringify(sub_data[sub_key[1]]);
            }
        }

    }
    if(key.indexOf("strategy") !== -1){

        var sub_key = key.split('_')[1];
        key = 'strategy';
        var sub_data = localStorage.getItem(key);
        if(sub_data){
            sub_data = JSON.parse(sub_data);

            if(sub_data){
                for(var row in sub_data){
                    if(sub_data[row].text == sub_key){
                        data = JSON.stringify(sub_data[row]);
                        break;
                    }
                }
            }
        }

    }

    if(key.indexOf("development") !== -1){
        key = 'recent_development';
    }
    if(!data){
        data = localStorage.getItem(key);
    }

   return data;
}



function createStratergy(data){
  $('.right_sec').show();
  $('.strategy_sect').show();

    html = '';
    for(var row in data){
        if(row == 0){
            html += '<div class="item active">';
        } else{
            html += '<div class="item">';
        }

                html += '<div class="slideSec">';
                        html += '<div class="slideSec-title">'+data[row].text;
                        html += '<div class="like-btn" style="margin-right:10%;" ><a href="" class="up-btn"  style="color: azure;" data-value="strategy" data-key="'+data[row].text+'"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" style="color: azure;" class="down-btn" data-value="strategy" data-key="'+data[row].text+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                        html += '</div> <!--/slideSec-title-->';
                        html += '<div class="slideSec-inner scrollbox3">';
                        var hd = data[row].subtext.sub_heading ? data[row].subtext.sub_heading : '';
                        html += '<p>'+hd+'</p>';
                        html += '<ul class="swot-parent slideSec-parent">';
                    for(var sub_row in data[row].subtext.subtext){
                        var sub_hd = data[row].subtext.subtext[sub_row].heading ? data[row].subtext.subtext[sub_row].heading : '';
                            html += '<li>'+sub_hd;
                                    var list = data[row].subtext.subtext[sub_row].subtext;
                                    html += '<ul class="swot-child">';
                                    for(var line in list){
                                        html += '<li>'+list[line]+'</li>';
                                    }
                                    html += '</ul>';
                                html += '</li>';
                    }
                        html += '</ul>';


                html += '</div> <!--/slideSec-inner-->';
            html += '</div> <!--/slideSec-->';
        html += '</div> <!--/item-->';
    }

    $('#stratergy_div').html(html);
    $('.scrollbox3').enscroll({
                      showOnHover: true,
                      verticalTrackClass: 'track3',
                      verticalHandleClass: 'handle3'
              });

    // $('#myCarousel').carousel();
}



function createICTtable(data)
{
    var table1_html = '';
    var table2_html = '';
    var other_html = '';
    for(var row in data){
        var rowspan = 0;
        html = '';
		var cnt = 0;
        if(data[row] instanceof Object){

            rowspan = data[row].subSegment.length;

            if(data[row].subSegment.length > 0) {
                html += '<tr>';
                html += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+data[row].value+'</td>';
                html += '<td class="v-align blue-bg" rowspan="'+rowspan+'">'+row+'</td>';

                for(sub_row in data[row].subSegment){

                        if(cnt > 0){
                            html += '<tr>';
                        }

                        html += '<td class="v-align " >'+data[row].subSegment[sub_row].value+'</td>';
                        html += '<td class="v-align " >'+data[row].subSegment[sub_row].name+'</td>';


                        html += '</tr>';

                    cnt = cnt +1;

                }
            }
            else {
                    if (row == "Other") {
                        other_html = '<tr>';
                        other_html += '<td class="v-align grey-bg" rowspan="">'+data[row].value+'</td>';
                        other_html += '<td class="v-align blue-bg" rowspan="">'+row+'</td>';
                        other_html += '<td>&nbsp;-</td><td>&nbsp;-</td></tr>';
                    }
                }

        } else {
                other_html = '<tr>';
                other_html += '<td class="v-align grey-bg" rowspan="">'+data[row].value+'</td>';
                other_html += '<td class="v-align blue-bg" rowspan="">'+row+'</td>';
                other_html += '<td>&nbsp;-</td><td>&nbsp;-</td></tr>';
        }
        if(row == 'Consulting' || row == 'Hardware' || row == 'Software'){
                table1_html += html;
        } else {
                table2_html += html;
        }

    }
    table2_html += other_html;
    $('#first_table').html(table1_html);
    $('#second_table').html(table2_html);
}




function createFinancialData(yearly, type, currency, format)
{
    var cnt = 0;
    for(var row in yearly){
         var ydata = [];
         var xdata = [];
         var alldata = [];
         var text = '';
        for (var sub_row in yearly[row]){
           for (var key in yearly[row][sub_row]){
               if (key !== "text"){
                   ydata.push(parseInt(yearly[row][sub_row][key]));
                   xdata.push(key);
                   alldata.push({label:key, value:parseInt(yearly[row][sub_row][key])});
               }else{
                   text = yearly[row][sub_row][key];
               }

           }
        }
        // console.log("ydata, xdata", row, ydata, xdata, cnt, type, text)
        finacialChart(row, ydata, xdata, cnt, type, text, alldata, currency, format);
        cnt = cnt + 1;
    }
}
function createHtmlForFinancial(title, data, div_id, type, div_class)
{
    $('.right_sec').show();
    var html = '';
    var id = 0;
    var cnt = 0;
    html = '<h3 class="">'+title+'</h3>';
    html += '<div class="row financial-sec-inner">';
    var keys = Object.keys(data);
    var last = keys[keys.length-1];
    for(row in data){
        if(cnt>=2){
            html += '</div> <!--/row-->';
            if(last == row){
                html += '<div class="row financial-sec-inner-last">';
            } else {
                html += '<div class="row financial-sec-inner">';
            }
        }
        var row_key = row.replace("/\s/g","_");
        var sub_type;
        if(type=="annual") {
          sub_type = "yearly";
        } else {
          sub_type = type;
        }
        html +=	'<div class="col-xs-12">';
            html += '<div class="annual-graphSec">';
                html += '<h4 class="title">'+row+'</h4>';
                html += '<div class="like-btn"><a href="" class="up-btn" data-key="'+row+'" data-type="'+sub_type+'" data-value="financial_overview" data-toggle="modal" data-target="#feedback_modal"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="financial_overview" data-key="'+row_key+'" data-type="'+sub_type+'" data-toggle="modal" data-target="#feedback_modal"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                html += '<div class="graph-sec" id="'+type+'_'+id+'">';
                html += '</div> <!--/graph-sec-->';
            html += '</div> <!--/annual-graphSec-->';
        html += '</div> <!--/col-md-6-->';
        if(cnt>=2){
            //html += '</div> <!--/row-->';
            cnt = 0;
        }
        cnt = cnt + 1;
        id = id +1;
    }
    html += '</div> <!--/row-->';
    $('#'+div_id).removeClass("col-xs-12");
    $('#'+div_id).addClass(div_class);
    $('#'+div_id).html(html);


}

function createSvg(divId, height, width, segmentTitle){
  var svg_html = '<svg id="'+segmentTitle+'_svg" style="height:'+height+'; width:'+width+'px" ></svg>';
  $("#"+divId).append(svg_html);
}



function createICTchart(type, data, title)
{

    $('.right_sec').show();
    var browserData = [];
    var dataLen = data.length;
    var total = "0 US$M";
    var main_title = '';
    var sub_total = 0;
    var act_width = $( '#'+type).actual( 'outerWidth' ) - 40;
    var gtitle = ''
    if (title) {
        gtitle = 'Expenditure By \''+title+'\'';
        main_title = title;
    } else if(type == 'byFunction'){
        gtitle = "Expenditure By Function";
    } else {
        gtitle = "Expenditure By Channel";
    }
    // $('#'+type).html("");
    // $('#'+type).find('h4').remove();
    $('#'+type).append('<h4>'+gtitle+'</h4>');
    if(type == 'bySegment'){
      var segment_title = title.replace(' ', '_');
      // console.log(segment_title)
      createSvg(type, '280px', act_width+"px", segment_title);
    }else{
      createSvg(type, '280px', act_width+"px" , type);
    }
    
    for (i = 0; i < dataLen; i += 1) {
      if (data[i].y) {
          sub_total = sub_total + parseFloat(data[i].y);
      } else if(data[i].value){
          sub_total = sub_total + parseFloat(data[i].value);
      }

    if(data[i].name && data[i].name == "Total ICT Expenditure"){
        total =  data[i].y + " US$M";
        main_title = data[i].name;
        continue;
    }
    if(data[i].name == "Technology(product)vendors(direct)")
    {
        data[i].name = "Technology(product) vendors(direct)";
    }
    var value = data[i].y ? data[i].y : data[i].value;
    // add browser data
    browserData.push({
        name: data[i].name,
        y: value,
        // color: colors[i]
    });

  }
  if (type == "bySegment") {
      total = sub_total.toFixed(2) + " US$M";
      type = segment_title;
  }

// Create the chart

nv.addGraph(function() {
  var chart = nv.models.pieChart()
      .x(function(d) { return d.name })
      .y(function(d) { return d.y })
      .showLabels(true)     //Display pie labels
      .labelThreshold(.05)  //Configure the minimum slice size for labels to show up
      .labelType("percent") //Configure what type of data to show in the label. Can be "key", "value" or "percent"
      .donut(true)          //Turn on Donut mode. Makes pie chart look tasty!
      .donutRatio(0.55)     //Configure how big you want the donut hole size to be.
      ;

      chart.showLegend(false);
      chart.title("--");
      chart.titleOffset(-20);


    d3.select("#"+type+"_svg")
        .datum(browserData)
        .transition().duration(350)
        .call(chart);

    chart.pie.dispatch.on('renderEnd', function() {
      d3.select("#"+type+"_svg"+' .nv-pie-title').text("").append('tspan').text(main_title).attr("dy",15).attr("x",0).attr("font-size","10px").attr("fill","#333");
      d3.select("#"+type+"_svg"+' .nv-pie-title').append('tspan').text(total).attr("dy",15).attr("x",0).attr("font-size","9px").attr("fill","#333")  ;
    });



     nv.utils.windowResize(function(){chart.update; d3.select("#"+type+"_svg"+' .nv-pie-title').text("").append('tspan').text(main_title).attr("dy",15).attr("x",0).attr("font-size","12px").attr("fill","#333");
     d3.select("#"+type+"_svg"+' .nv-pie-title').append('tspan').text(total).attr("dy",15).attr("x",0).attr("font-size","9px").attr("fill","#333")  ;});
  return chart;
});
}




function createHeatmap_ICTchart(type, data, title)
{

    $('.right_sec').show();
    $('#show_ICT').show();
    

    var browserData = [];
    var dataLen = data.length;
    var total = "0 US$M";
    var main_title = '';
    var sub_total = 0;
    var act_width = $( '#'+type).actual( 'outerWidth' ) - 40;
    var gtitle = ''
    
    if (title) {
        gtitle = "Expenditure By Segment";
        main_title = title;
    } else if(type == 'heat_byFunction'){
        gtitle = "Expenditure By Function";
    } else {
        gtitle = "Expenditure By Channel";
    }
    
    $('#'+type).html("");
    $('#'+type).append('<h4>'+gtitle+'</h4>');
    createSvg(type, '280px', act_width, type);
    for (i = 0; i < dataLen; i += 1) {
      if (data[i].y) {
          sub_total = sub_total + parseFloat(data[i].y);
      } else if(data[i].value){
          sub_total = sub_total + parseFloat(data[i].value);
      }

    if(data[i].name && data[i].name == "Total ICT Expenditure"){
        total =  data[i].y + " US$M";
        main_title = data[i].name;
        continue;
    }
    if(data[i].name == "Technology(product)vendors(direct)")
    {
        data[i].name = "Technology(product) vendors(direct)";
    }
    var value = data[i].y ? data[i].y : data[i].value;
    // add browser data
    browserData.push({
        name: data[i].name,
        y: value,
        // color: colors[i]
    });

  }
  if (type == "bySegment") {
      total = sub_total.toFixed(2) + " US$M";
  }

// Create the chart

nv.addGraph(function() {
  var chart = nv.models.pieChart()
      .x(function(d) { return d.name })
      .y(function(d) { return d.y })
      .showLabels(true)     //Display pie labels
      .labelThreshold(.05)  //Configure the minimum slice size for labels to show up
      .labelType("percent") //Configure what type of data to show in the label. Can be "key", "value" or "percent"
      .donut(true)          //Turn on Donut mode. Makes pie chart look tasty!
      .donutRatio(0.55)     //Configure how big you want the donut hole size to be.
      ;

      chart.showLegend(false);
      chart.title("--");
      chart.titleOffset(-20);


    d3.select("#"+type+"_svg")
        .datum(browserData)
        .transition().duration(350)
        .call(chart);

    chart.pie.dispatch.on('renderEnd', function() {
      d3.select("#"+type+"_svg"+' .nv-pie-title').text("").append('tspan').text(main_title).attr("dy",15).attr("x",0).attr("font-size","10px").attr("fill","#333");
      d3.select("#"+type+"_svg"+' .nv-pie-title').append('tspan').text(total).attr("dy",15).attr("x",0).attr("font-size","9px").attr("fill","#333")  ;
    });



     nv.utils.windowResize(function(){chart.update; d3.select("#"+type+"_svg"+' .nv-pie-title').text("").append('tspan').text(main_title).attr("dy",15).attr("x",0).attr("font-size","12px").attr("fill","#333");
     d3.select("#"+type+"_svg"+' .nv-pie-title').append('tspan').text(total).attr("dy",15).attr("x",0).attr("font-size","9px").attr("fill","#333")  ;});
  return chart;
});

}



function orgChart(treeData, div_id){

  // console.log(treeData);
    $('.right_sec').show();
    var company_name = $('#search_bar').attr('data-com_name');
    var company_id = $('#search_bar').attr('data-com_id');
    var url = "/people?company="+encodeURIComponent(company_name)+"&id="+encodeURIComponent(company_id);

    // *** Set up the SVG

    var margin = {
        top: 50,
        right: 80,
        bottom  : 20,
        left: 10
      },
      width = 1400 - margin.right - margin.left,
      height = 1200 - margin.top - margin.bottom;

    var i = 0,
      duration = 750,
      root;

    var tree = d3.layout.tree()
    .separation(function(a, b) { return ((a.parent == root) && (b.parent == root)) ? 10 : 10; })
      .size([width, height]);

    var diagonal = d3.svg.diagonal()
      .projection(function(d) {
        return [d.x, d.y];
      });
    $("#"+div_id).html("");
    var svg = d3.select("#"+div_id).append("svg")
      .attr("width", width + margin.right + margin.left)
      .attr("height", height + margin.top + margin.bottom)
      .attr("vertical-align","top")
      .append("g")
      .attr("transform", "translate(" + margin.left + "," + margin.top + ")");
    var nodesLayer = svg.append('g').attr('id', 'nodes-layer');


    root = treeData[0];

    root.x0 =  height / 2;
    root.y0 = 0;
    // Define the div for the tooltip
    var div = d3.select("body").append("div")
    .attr("class", "tooltip")
    .style("opacity", 0);


    function collapse(d) {
        //console.log("dddddddddddddddd",d);
      if (d.children && d.children.length > 0) {
        d._children = d.children;
        d._children.forEach(collapse);
        d.children = null;
      }
    }
    //console.log("rooooooooot",root);
    root.children.forEach(collapse);
    update(root);

    function update(source) {
      var newWidth = Math.max(tree.nodes(root).reverse().length * 50, width);

      d3.select("#"+div_id +" svg")
        .attr("width", newWidth + margin.right + margin.left)
        .attr("height", height + margin.top + margin.bottom);

tree = d3.layout.tree().size([height, newWidth]);
      // Compute the new tree layout.
      var nodes = tree.nodes(root).reverse(),
        links = tree.links(nodes);
      // Normalize for fixed-depth.
      nodes.forEach(function(d) {
        d.y = d.depth * 180;
      });

      // Update the nodes…
      var node = svg.selectAll("g.node")
        .data(nodes, function(d) {
          return d.id || (d.id = ++i);
        });

      // Enter any new nodes at the parent's previous position.
      var nodeEnter = node.enter().append("g")
        .attr("cursor", "pointer")
        .attr("class", "node")
        .attr("transform", function(d) {
          return "translate(" + source.x0 + "," + source.y0 + ")";
        });

      nodeEnter.append("circle")
        //.attr("r", 1e-6)
        .attr("r", 30)
        .style("fill", function(d) {
          return (d._children) ? "lightsteelblue" : "#fff";
        })
        .style("stroke", function(d) {
          return (d._children) ? "#7B6490" : "#009498"
        }).on("mouseover",hover_div).on("mouseout",mouse_out).on("click", click);

      var defs = nodesLayer.append('defs');
      var clipPath = defs.append('clipPath')
        .attr('id', 'clip-circle'+div_id)
        .append('circle')
        .attr('r', 27);

      nodeEnter.append("image")
        .attr("xlink:href", function(d) {
          return getBase64FromImageUrl(d.image_url);
        })
        .attr("x", "-35px")
        .attr("y", "-30px")
        .attr("width", "70px")
        .attr("height", "60px")
        //.style("border-radius""50%")
        .attr('clip-path', 'url(#clip-circle'+div_id+')').on("mouseover",hover_div).on("mouseout",mouse_out).on("click", click);
      nodeEnter.append("text")
        .attr("y", function(d) {
          return d.children  || d._children ? 55 : 55;
        })
        .attr("dy", function(d){
            return d.children  || d._children ? -5 : 0;
        })
        .attr("text-anchor", function(d) {
          return d.children  || d._children ? "middle" : "middle";
        })
        .text(function(d) {
          return d.fullName;
        })
        .style("fill-opacity", 1)
        .style("cursor", "pointer")
        .style("fill", "blue")
        .on("click", function(d) {
                if(d.depth){
                    window.open(url+"&name="+d.fullName);
                }
            });
            nodeEnter.append("image")
              .attr("xlink:href", function(d) {
                return getBase64FromImageUrl("images/bot/upvote.png");
              })
              .attr("x", "-30px")
              .attr("y", "55px")
              .attr("width", "40px")
              .attr("data-value","key-people")
              .attr("data-status","1")
              .attr("display",function(d){ return d.depth ? "" : 'none'})
              .attr("data-key",function(d){return d.id;})
              .attr("height", "30px").on("click", function(d) {
                  resetAttributes();
                    $('#feedback_text').attr('data-choice',1);
                    $('#feedback_text').attr('data-key',d.id);

                    people_tab = div_id;

                $('#feedback_text').attr('data-sec',"key_people");
                $('.modal-title').text(heading_processor("key_people")).css('text-transform','capitalize');
                $('#feedback_modal').modal({backdrop: 'static',
            keyboard: false},'show');

                    });
              nodeEnter.append("image")
                .attr("xlink:href", function(d) {
                  return getBase64FromImageUrl("images/downvote.png");
                })
                .attr("x", "-8px")
                .attr("y", "55px")
                .attr("width", "40px")
                .attr("data-value","key-people")
                .attr("data-status","0")
                .attr("display",function(d){ return d.depth ? "" : 'none'})
                .attr("data-key",function(d){return d.id;})
                .attr("height", "30px").on('click',function(d){
                  resetAttributes();
                  $('#feedback_text').attr('data-choice',0);
                  $('#feedback_text').attr('data-key',d.id);
                    people_tab = div_id;


                    $('#feedback_text').attr('data-sec',"key_people");
                    $('.modal-title').text(heading_processor("key_people")).css('text-transform','capitalize');
                    $('#feedback_modal').modal({backdrop: 'static',
                keyboard: false},'show');
                });



      // Transition nodes to their new position.
      var nodeUpdate = node.transition()
        .duration(duration)
        .attr("transform", function(d) {
          return "translate(" + d.x + "," + d.y + ")";
        });

      nodeUpdate.select("circle")
        //.attr("r", 4.5)
        .attr("r", 30)
        .style("fill", function(d) {
          return d._children ? "lightsteelblue" : "#fff";
        });

      //nodeUpdate.select("text")
      //  .style("fill-opacity", 1);

      // Transition exiting nodes to the parent's new position.
      var nodeExit = node.exit().transition()
        .duration(duration)
        .attr("transform", function(d) {
          return "translate(" + source.x + "," + source.y + ")";
        })
        .remove();

      nodeExit.select("circle")
        //.attr("r", 1e-6);
        .attr("r", "30");

      nodeExit.select("text")
        .style("fill-opacity", 1e-6);

      // Update the links…
      var link = svg.selectAll("path.link")
        .data(links, function(d) {
          return d.target.id;
        });

      // Enter any new links at the parent's previous position.
      link.enter().insert("path", "g")
        .attr("fill", "none")
        .attr("stroke", "#ccc")
        .attr("stroke-width", "2px")
         .attr("class", "link")
        .attr("d", function(d) {
          var o = {
            x: source.x0,
            y: source.y0
          };
          return diagonal({
            source: o,
            target: o
          });
        });

      // Transition links to their new position.
      link.transition()
        .duration(duration)
        .attr("d", diagonal);

      // Transition exiting nodes to the parent's new position.
      link.exit().transition()
        .duration(duration)
        .attr("d", function(d) {
          var o = {
            x: source.x,
            y: source.y
          };
          return diagonal({
            source: o,
            target: o
          });
        })
        .remove();

      // Stash the old positions for transition.
      nodes.forEach(function(d) {
        d.x0 = d.x;
        d.y0 = d.y;
      });
    }

    // Toggle children on click.
    function click(d) {
      //root.children.forEach(collapse);
      if (d.children) {
        d._children = d.children;
        d.children = null;
      } else {
        d.children = d._children;
        d._children = null;
      }
      update(d);
    }
    function hover_div(d) {
        if(d.depth){
        var html = ''+d.title;
        if(d.department){
            html+= '</br>('+d.department+')';
        }

        div.transition()
            .duration(100)
            .style("opacity", 0.9);
        div	.html( html)
            .style("left", (d3.event.pageX) + "px")
            .style("top", (d3.event.pageY - 28) + "px")
            .style("padding", 10+ "px");
          }
  }
  function mouse_out(d){
        div.transition()
            .duration(500)
            .style("opacity", 0);
    }


}




function finacialChart(row, ydata, xdata, cnt, type, text, alldata, currency, format){

$('.right_sec').show();
 var color = '';
    var rotate_angle = 0;
    if(type == 'annual'){
        color = '#7cb5ec';
    } else {
        color = '#48C9B0';
        rotate_angle = -35;
    }
    var data = [{
        values: alldata,
        key: "test",
        color: color
    }];
    var chart;
    var act_width = $( '#'+type+'_'+cnt).actual( 'outerWidth' );
    var margin = {left: 30, bottom: 50, top:50};
    var width = act_width - margin.left;
    createSvg(type+'_'+cnt, '350px', width, type+'_'+cnt);
    nv.addGraph(function() {
         var chart = nv.models.discreteBarChart()
             .x(function(d) { return d.label })
             .y(function(d) { return d.value })
             .staggerLabels(false)
             //.staggerLabels(historicalBarChart[0].values.length > 8)
             .showValues(false)
             .duration(250)

             ;
          chart.yAxis     //Chart x-axis settings
         .axisLabel('')
         .ticks(5)
         .tickFormat(d3.format('.2s'));
         chart.margin(margin);
          chart.tooltip.valueFormatter(function(d){var str = currency ? " "+currency : ''; var str1 = format ? " "+format : '';  return d+str1+str});
         chart.rotateLabels(rotate_angle);
         chart.color( function(d){ return color; } )

         d3.select('#'+type+'_'+cnt+'_svg')
             .datum(data)
             .call(chart);
         nv.utils.windowResize(chart.update);
         return chart;
     });
     var insertLinebreaks = function (t, d, width) {
         var el = d3.select(t);
         var p = d3.select(t.parentNode);
         p.append("foreignObject")
             .attr('x', 0)
             .attr("width", width)
           .append("xhtml:p")
             .attr('style','word-wrap: break-word; text-align:center; font-size:14px; font-weight:500; margin-bottom:20px;')
             .text(d);

         el.remove();

     };
     d3.select('#'+type+'_'+cnt+'_svg').append('text').attr('x', width / 2)
.attr('y', 10)
.attr('text-anchor', 'middle')
.attr('font-size', '10px')
.attr('class', 'chart-title')
.text(text).each(function(d){
  insertLinebreaks(this, text, width);
});

}

function geograph(data){
    // console.log("datta",data);
    //var data = [{code: "AF", z: 30},
    //            {code: "IN", z: 30},
    //            ];
    $('.right_sec').show();
    Highcharts.mapChart('geographical_presence_graph', {
        chart: {
            borderWidth: 1,
            map: 'custom/world',
            height: 400
        },

        title: {
            text: ''
        },

        subtitle: {
            text: ''
        },

        legend: {
            // enabled: false
        },

        mapNavigation: {
            enabled: true,
            buttonOptions: {
                verticalAlign: 'bottom'
            }
        },
        credits: {
        enabled: false
    },
        series: [{
            name: 'Countries',
            color: '#E0E0E0',
            enableMouseTracking: false
        }, {
            type: 'mapbubble',
            name: 'Presence',
            joinBy: ['iso-a2', 'code'],
            data: data,
            minSize: 3,
            maxSize: '8%',
            tooltip: {

                pointFormat: '{point.name}'
            }
        }]
    },function(chart) {
      if (checkObject(chart.series[1].data)) {
      	// alert("'clicked");
        var table_html = '';
        var i = 1;
        // table_html += '<tr class="geo-row"><td class="geo-td"><strong>Presence</strong></td><td class="text-center geo-td">Feedback</td></tr>';
        for(var key in chart.series[1].data){
            if(i==1){

               table_html += '<tr class="geo-row">';
            }
            if (chart.series[1].data[key]){

               table_html += '<td class="geo-hd countryTd" data-attr="'+data[key].code+'">'+ chart.series[1].data[key].name +'</td><td class="text-center geo-td"><div class="like-btn"><a href="" class="up-btn" data-value="geographical_presence" data-key="'+chart.series[1].data[key].code+'"><i class="fa fa-thumbs-up fa-lg" title="like"><img style="" src="images/bot/upvote.png" styel=""></i></a><a href="" class="down-btn" data-value="geographical_presence" data-key="'+chart.series[1].data[key].code+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"><img style="" src="images/bot/downvote.png"></i></a></div></td>';
            }
            i++;
            if (i==4) {
                table_html+='</tr>';
                i=1;
            }

        }
        var final_html = '<table><tbody>' + table_html + '</tbody></table>';
        $("#geo_table").html(final_html);
      }

    });
}

function createDownloadLink(link){
    //link  = "images/bar-graph.png";
    var btn = $('.dwnld-btn');
    btn.show();
    btn.prop('href',link);

}
