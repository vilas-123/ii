var not_offset = 0;
var not_limit = 0;
var scroll_flag = false;
$(document).ready(function(){

      var newsdata  = [{"heading": "1 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, when an unknown", "time": "09:58", "flag":"latest"},
                        {"heading": "2 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's e the 1500s, when an unknown", "time": "09:51" , "flag":"latest"},
                        {"heading": "3 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text evan unknown", "time": "05:57"},
                        {"heading": "4 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the d dummy text ever since the 1500s, when an unknown", "time": "07:57"},
                        {"heading": "5 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since thewn", "time": "02:57"},
                        {"heading": "6 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy te the 1500s, when an unknown", "time": "06:57"}
                  ];

      // newsNotification(newsdata);

      //Opening closing news container scritp
      var count_i = 0;
      $('.notification').on('click', function(){
          // console.log($('.newsDetails').find("*").length);
            if ($('.newsDetails').find("*").length > 0) {
              if(count_i==0){
                    $('#newsContainer').show();
                    //$('.newNotification').hide();
                    count_i=1;
              }else if(count_i==1){
                    $('#newsContainer').hide();
                   // $('.newsContainer h3 , .newsContainer p , .newsContainer div').removeClass('blue_color');
                    //$('#notification_no').text('0');
                    count_i=0;
              }
           }


            });
            $("body").on("custom-scroll", ".newsContainer", function(){
              // console.log("=========", $(this).prop('clientHeight'));
               if (($(this).scrollTop() + $(this).prop('clientHeight')) == $(this).prop('scrollHeight')) {
                  if (scroll_flag) {
                      getNotification();
                      scroll_flag = false;
                  }


               }
           });
           // event for notification click
           $(document).on('click','.newsDetails',function(){
             $(this).find("*").removeClass("blue_color");
             $(this).css("cursor", "default");
             var old_cnt = parseInt($('#notification_no').html());
             var timestmp = new Date().getHours();
             if (old_cnt && old_cnt > 0) {
                 $('#notification_no').html(old_cnt - 1);
             }
             $('#newsContainer').hide();

             var nid = $(this).attr("data-nid") ? $(this).attr("data-nid") : "";
             var cid = $(this).attr("data-cid") ? $(this).attr("data-cid") : "";
             var tab = $(this).attr("data-tab") ? $(this).attr("data-tab") : "";

             if (nid && cid && tab) {
                var param = {"nid": nid};
                socket.emit("web_notification_readreceipt",param);
                var timezone = getTimeZone();
                socket.emit('initial_msg_send', {token: "" , timestamp : timestmp , initial_flag : 0, timezone:timezone, company_id : cid, tab_name : 'overview', notification_call: true});
             }
           });

});

function getTimeLocalFormat(time) {
  var a = moment.unix(time).tz(getTimeZone()).calendar(null,{
    sameDay: 'LT',
    nextDay: '[Tomorrow]',
    nextWeek: 'dddd MMM DD',
    lastDay: '[Yesterday] LT',
    lastWeek: '[Last] dddd LT',
    sameElse: 'D/M/YYYY LT'});

    return a;
}

function getNotification(){
  socket.emit("get_notifications", {t_zone:getTimeZone(), limit:not_limit, offset: not_offset});
}
socket.on('bot_notifications', function(data) {
  // console.log("here are notificationsddddddd", data);
    if (checkObject(data) && checkObject(data.notification_data)) {
        scroll_flag = true;
        //timestamp = data.notification_data.timestamp;
        if (data.flag) {
            newsNotification(data.notification_data.data, 0);
        } else {
           newsNotification(data.notification_data.data, 1);
        }
    }
});

function newsNotification(data, flag){
  // alert("asdf");

      var html = "";
      var count_data = {};
      var latestCount = 0;
      if (not_offset <= 0) {
        // alert("asdf");
          html += '<a href="#" class="notification_close">x</a><div class="clear"></div>';
          html += '<div class="newsContainer">';
          if(checkObject(data)){
            // alert("asdf");
               count_data = createNotList(data);
               html += count_data.html;

          }
          html += '</div><div class="trngle_01"></div><div class="trngle_02"></div>';
          $("#newsContainer").html(html);
          $('#notification_no').html(count_data.count);
      } else {
          count_data = createNotList(data);
          var old_cnt = parseInt($('#notification_no').html());
          $('#notification_no').html(count_data.count + old_cnt);
          if (flag) {
                $('.newsContainer').append(count_data.html);
          } else {
                $('.newsContainer').prepend(count_data.html);
          }

      }
      $('#notification_no').show();


      //$(window).on('click', function(){
      //      $('#newsContainer').hide();
      //});

      $('.notification_close').on('click' , function(){
            $('#newsContainer').hide();
            //$('.newsContainer h3 , .newsContainer p , .newsContainer div').removeClass('blue_color');
            //$('#notification_no').html(0);
            //$('#notification_no').hide();
            count_i=0;
      });

      $('#newsContainer , #news_notification').on('click',function(event){

      });
      listenForScrollEvent($(".newsContainer"));
    }

    function listenForScrollEvent(el){
            el.on("scroll", function(){
                el.trigger("custom-scroll");
            })
        }

        function createNotList(data){
          // console.log("ddddddddddddddddddddddddddddd" , data);
              var html = '';
              var latestCount = 0;
              not_offset = not_offset + data.length;
              for(var row in data){

                    if(data[row].flag == 'N'){
                        html += '<div class="newsDetails" style="cursor:pointer;" data-nid="'+data[row].nid+'" data-cid="'+data[row].companyId+'" data-tab="'+data[row].tabName+'">';
                        latestCount += 1;
                          if(data[row].heading){
                                html += '<h3 class="blue_color">'+data[row].heading+'</h3>';
                          }
                          if(data[row].notification){
                            html += '<p class="blue_color">'+data[row].notification+'</p>';
                          }
                          if(data[row].time){
                            var time_converted = getTimeLocalFormat(data[row].time);
                            var time_local =  time_converted ? time_converted : '';
                            html += '<div class="timing blue_color">'+time_local+'</div>';
                          } else {
                            html += '<div class="timing blue_color">'+getCurrentTime()+'</div>';
                          }

                    }else{
                      //  console.log("hhhhhhhhhhhhhhhhhhhhhhhhhh" , data[row].heading);
                      html += '<div class="newsDetails" style="cursor:default;" >';

                          if(data[row].heading){
                          html += '<h3>'+data[row].heading+'</h3>';
                          }
                          if(data[row].notification){
                                html += '<p>'+data[row].notification+'</p>';
                          }
                          if(data[row].time){
                              var time_converted = getTimeLocalFormat(data[row].time);
                              var time_local =  time_converted ? time_converted : '';
                              html += '<div class="timing">'+time_local+'</div>';
                          } else {
                            html += '<div class="timing">'+getCurrentTime()+'</div>';
                          }
                    }

                    html += '</div>';

              }
              // console.log("htmlllllllllllllllllll", html);
              return {html : html , count: latestCount};

            }

// function newsNotification(data){
//       var html = "";
//       var latestCount = 0;

//       if(checkObject(data)){
//         $('.notification').attr('title' , '');
//         $('.newNotification').show();
//         $('.notification_no').show();
//         setTimeout(function(){
//           $('.newNotification').hide();
//         }, 5000);
//       }


//       $('.newNotification').on('click', function(){
//         $(this).hide();
//         $('.notification_no').hide();
//         $('.notification').attr('title' , '0 notifications');
//       });

//     }
