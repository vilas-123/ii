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


  function countrySelector(data, all_flag){
      var html = "";
      if(checkObject(data)){
        // console.log(data);
        if (all_flag) {
            html += '<option value="all" selected >All</option>';
        }

        for(var row in data){
            var select = '';
            if (!all_flag && row == 0) {
                select = "selected";
            }
            html += '<option value="'+data[row].country_name+'" '+select+'>'+data[row].country_name+'</option>';
        }
      }
      return html;
    }

    function createCountrySelector(data, all_flag){
      var html ="";
      $('#ict_country').show();
      html = countrySelector(data, all_flag);
      $('#select_country').append(html);

      // $('.selectpicker').selectpicker('refresh');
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

    function createNotList(data){
      var html = '';
      var latestCount = 0;
      offset = offset + data.length;
      for(var row in data){

            if(data[row].flag == 'N'){
                  latestCount += 1;

                  if(data[row].heading){
                        html += '<h3 class="blue_color">'+data[row].heading+'</h3>';
                  }
                  if(data[row].notification){
                    html += '<p class="newsDetails blue_color">'+data[row].notification+'</p>';
                  }
                  if(data[row].time){
                    var time_converted = getTimeLocalFormat(data[row].time);
                    var time_local =  time_converted ? time_converted : ''
                    html += '<div class="timing blue_color">'+time_local+'</div>';
                  } else {
                    html += '<div class="timing blue_color">'+getCurrentTime()+'</div>';
                  }
            }else{
                  if(data[row].heading){
                  html += '<h3>'+data[row].heading+'</h3>';
                  }
                  if(data[row].notification){
                        html += '<p class="newsDetails">'+data[row].notification+'</p>';
                  }
                  if(data[row].time){
                    var time_converted = getTimeLocalFormat(data[row].time);
                    var time_local =  time_converted ? time_converted : ''
                      html += '<div class="timing">'+time_local+'</div>';
                  } else {
                    html += '<div class="timing">'+getCurrentTime()+'</div>';
                  }
            }

      }
      return {html : html , count: latestCount};
    }
    function newsNotification(data, flag){
      var html = "";
      var count_data = {};
      var latestCount = 0;
      if (offset <= 0) {
          html += '<a href="#" class="notification_close">x</a><div class="clear"></div>';
          html += '<div class="newsContainer">';
          if(checkObject(data)){


               count_data = createNotList(data);
               html += count_data.html;

          }
          html += '</div><div class="trngle_01"></div><div class="trngle_02"></div>';
          $("#newsContainer").html(html);
          $('#notification_no').text(count_data.count);
      } else {
          count_data = createNotList(data);
          var old_cnt = parseInt($('#notification_no').text());
          $('#notification_no').text(count_data.count + old_cnt);
          if (flag) {
                $('.newsContainer').append(count_data.html);
          } else {
                $('.newsContainer').prepend(count_data.html);
          }

      }






      //Opening closing news container scritp
      var count_i = 0;
      $('#news_notification').on('click', function(){
            if(count_i==0){
                  $('#newsContainer').show();
                  $('.newNotification').hide();
                  count_i=1;
            }else if(count_i==1){
                  $('#newsContainer').hide();
                  $('.newsContainer h3 , .newsContainer p , .newsContainer div').removeClass('blue_color');
                  $('#notification_no').text('0');
                  count_i=0;
            }

            });

      //$(window).on('click', function(){
      //      $('#newsContainer').hide();
      //});

      $('.notification_close').on('click' , function(){
                  $('#newsContainer').hide();
                  $('.newsContainer h3 , .newsContainer p , .newsContainer div').removeClass('blue_color');
                  $('#notification_no').text('0');
                  count_i=0;
      });

      $('#newsContainer , #news_notification').on('click',function(event){
          //event.stopPropagation();

      });
      listenForScrollEvent($(".newsContainer"));

    }
    function listenForScrollEvent(el){
        el.on("scroll", function(){
            el.trigger("custom-scroll");
        })
    }
$(document).ready(function(){

      var newsdata  = [{"heading": "1 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, when an unknown", "time": "09:58", "flag":"latest"},
                        {"heading": "2 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's e the 1500s, when an unknown", "time": "09:51" , "flag":"latest"},
                        {"heading": "3 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text evan unknown", "time": "05:57"},
                        {"heading": "4 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the d dummy text ever since the 1500s, when an unknown", "time": "07:57"},
                        {"heading": "5 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since thewn", "time": "02:57"},
                        {"heading": "6 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy te the 1500s, when an unknown", "time": "06:57"}
                  ];

      // newsNotification(newsdata);
 // $(document).on('scroll','.newsContainer', function(){
 //   console.log("pos===========", $(this).scrollTop());
 //    if ($(this).scrollTop() == 0) {
 //        socket.emit("get_notifications", {t_zone:getTimeZone(), limit:limit, offset: offset});
 //    }
 // });
 $("body").on("custom-scroll", ".newsContainer", function(){
    if (($(this).scrollTop() + $(this).prop('clientHeight')) == $(this).prop('scrollHeight')) {

        getNotification();
    }
})







});
