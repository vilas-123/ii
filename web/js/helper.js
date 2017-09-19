function countrySelector(data){
      var html = "";
      if(checkObject(data)){
        // console.log(data);
        html += '<option value="all" selected >All</option>';
        for(var row in data){
            html += '<option value="'+data[row].country_name+'">'+data[row].country_name+'</option>';


        }
      }
      return html;
    }

    function createCountrySelector(data){
      var html ="";
      $('#ict_country').show();
      html = countrySelector(data);
      $('#select_country').append(html);

      // $('.selectpicker').selectpicker('refresh');
    }
    
     
    function newsNotification(data){
      var html = "";
      var latestCount = 0;
      html += '<a href="#" class="notification_close">x</a><div class="clear"></div>';
      if(checkObject(data)){

            html += '<div class="newsContainer">';
            for(var row in data){
                  
                  if(data[row].flag){
                      latestCount += 1;                      
                        if(data[row].heading){
                              html += '<h3 class="blue_color">'+data[row].heading+'</h3>';
                        }
                        if(data[row].description){
                          html += '<p class="newsDetails blue_color">'+data[row].description+'</p>';
                        }
                        if(data[row].time){
                          html += '<div class="timing blue_color">'+data[row].time+'</div>';
                        }                         
                  }else{
                        if(data[row].heading){
                        html += '<h3>'+data[row].heading+'</h3>';
                        }
                        if(data[row].description){
                              html += '<p class="newsDetails">'+data[row].description+'</p>';
                        }
                        if(data[row].time){
                              html += '<div class="timing">'+data[row].time+'</div>';
                        }   
                  }
                                                 
            }
            $('#notification_no').text(latestCount);            
      }      
      html += '</div><div class="trngle_01"></div><div class="trngle_02"></div>';
      $("#newsContainer").html(html);
      $('.newNotification').show();
      setTimeout(function(){
        $('.newNotification').hide();
      }, 5000);

      $('.newNotification').on('click', function(){
        $(this).hide();
        $('#newsContainer').show();
        count_i=1;
      });
      
      
      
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
          event.stopPropagation();
          
      });
      
    }

$(document).ready(function(){
      
      var newsdata  = [{"heading": "1 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, when an unknown", "time": "09:58", "flag":"latest"},
                        {"heading": "2 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's e the 1500s, when an unknown", "time": "09:51" , "flag":"latest"},
                        {"heading": "3 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text evan unknown", "time": "05:57"},
                        {"heading": "4 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the d dummy text ever since the 1500s, when an unknown", "time": "07:57"},
                        {"heading": "5 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since thewn", "time": "02:57"},
                        {"heading": "6 What is Lorem Ipsum?" , "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy te the 1500s, when an unknown", "time": "06:57"}
                  ];
      
      newsNotification(newsdata);
      
      

});
