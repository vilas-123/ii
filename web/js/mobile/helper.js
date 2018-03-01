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

      //newsNotification(newsdata,1);
      var count_i = 0;
      $(document).on('click','.notification' ,function(){
      //   if ($('.newsDetails').find("*").length > 0) {
      //     if(count_i==0){
      //           $('#newsContainer').show();
      //           $('.right_sec').show();
      //           $('.popOverlay').show();
      //           count_i=1;
      //     }else if(count_i==1){
      //           $('#newsContainer').hide();
      //           $('.right_sec').hide();
      //           $('.popOverlay').hide();
      //           $('.newsContainer h3 , .newsContainer p , .newsContainer div').removeClass('blue_color');
      //           $('#notification_no').text('0');
      //           count_i=0;
      //     }
      //  }
      });

});

function listenForScrollEvent(el){
        el.on("scroll", function(){
            el.trigger("custom-scroll");
        })
    }


function createNotList(data){
  // console.log("ddddddddddddddddddddddddddddd" , data);
      var html = '';
      var latestCount = 0;
      offset = offset + data.length;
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
                    html += '<div class="timing blue_color">'+data[row].time+'</div>';
                  } else {
                    html += '<div class="timing blue_color">'+getCurrentTime()+'</div>';
                  }

            }else{
              html += '<div class="newsDetails">';

                  if(data[row].heading){
                  html += '<h3>'+data[row].heading+'</h3>';
                  }
                  if(data[row].notification){
                        html += '<p>'+data[row].notification+'</p>';
                  }
                  if(data[row].time){
                      html += '<div class="timing">'+data[row].time+'</div>';
                  } else {
                    html += '<div class="timing">'+getCurrentTime()+'</div>';
                  }
            }

            html += '</div>';

      }
      // console.log("htmlllllllllllllllllll", html);
      return {html : html , count: latestCount};

    }


function newsNotification(data, flag){
  // alert("asdf");

      var html = "";
      var count_data = {};
      var latestCount = 0;
      if (offset <= 0) {
        // alert("asdf");
          //html += '<a href="#" class="notification_close">x</a><div class="clear"></div>';
          html += '<div class="newsContainer">';
          if(checkObject(data)){
            // alert("asdf");
               count_data = createNotList(data);
               html += count_data.html;

          }
          html += '</div>';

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

      });
      listenForScrollEvent($(".newsContainer"));
    }

socket.on('bot_notifications', function(data) {
    if (checkObject(data) && checkObject(data.notification_data)) {
        //timestamp = data.notification_data.timestamp;
        if (data.flag) {
            newsNotification(data.notification_data.data, 0);
        } else {
           newsNotification(data.notification_data.data, 1);
        }
    }
});
