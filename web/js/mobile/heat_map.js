//HEAT MAP FUNCTIONS

var setScroll = function(i) {
        if($(i).length>0)
        $(i).niceScroll().updateScrollBar();
} 


function heatMap_companyInfo(data){
  // console.log('heatMap_companyInfoDa', data);
  if(data){
    // console.log();

     $('.heatmap_company_info').show();
    $('.right_sec').show();
    $('.popOverlay').show();

    if(data.account_name){
      $('#heat_company').text(data.account_name).css('color','#0074E1');
    }else{
      $('#heat_company').text('No data').css('color','#ccc');
    }

    if(data.tier){
      $('#status').text(data.tier).css('color','#0074E1');
    }else{
      $('#status').text('No data').css('color','#ccc');
    }

    if(data.industry){
      $('#comp_type').text(data.industry).css('color','#0074E1');
    }else{
      $('#comp_type').text('No data').css('color','#ccc');
    }

    if(data.hq_region){
      $('#region').text(data.hq_region).css('color','#0074E1');
    }else{
      $('#region').text('No data').css('color','#ccc');
    }

    if(data.account_rtm){
      $('#rtm').text(data.account_rtm).css('color','#0074E1');
    }else{
      $('#rtm').text('No data').css('color','#ccc');
    }

    if(data.global_footprint){
      $('#globalFootprint').text(data.global_footprint).css('color','#0074E1');
    }else{
      $('#globalFootprint').text('No data').css('color','#ccc');
    }

    if(data.client_sites){
      $('#clientSiteStats').text(data.client_sites).css('color','#0074E1');
    }else{
      $('#clientSiteStats').text('No data').css('color','#ccc');
    }

  }
}


function createHeatMapList(data, div){
  var html = '';
  var link = '';
  if(data){

    $('.ICP').show();
    $('.right_sec').show();
    $('.popOverlay').show();

    if(checkObject(data.data) && checkObject(data.data.icp_products)){
      var data2 = data.data.icp_products;
      $('.ICP .container_loader').hide();
      html += '<ol class="orderedList">';
      for(var row in data2){
        
        if(data2[row].link && data2[row].link_type){
          link = '<a href="'+data2[row].link+'" target="_blank" class="heatLinksStyle">'+data2[row].link_type+'</a>';
        }

        if(data2[row].highlight == 'True'){
          html += '<li class="highlighted">'+row+'<img src="images/goldStar.png" style="margin-right:3px;" /><br/>'+link+'</li>';
        }else{
          html += '<li>'+row+'<br/>'+link+'</li>';
        }

        }
         html += '</ol>'

      }else{
        $('.ICP .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);
  // setTimeout( function(){    
  //   $(div).niceScroll();
  //   $(window).trigger('resize');
  // }, 500);
}



function createSharedAssets(data, div){
  var html = '';
  if(data){

    $('.sharedAssets').show();
    $('.right_sec').show();
    $('.popOverlay').show();

    if(checkObject(data.data) && checkObject(data.data.shared_assets)){
      var data2 = data.data.shared_assets;
      //localStorage.setItem('sharedObject', JSON.stringify(data2));


      $('.sharedAssets .container_loader').hide();
      html += '<ol class="orderedList">';
      var plusBtn='';          
      
      for(var row in data2){
          // console.log("data2[row]", data2[row]);
          if(checkObject(data2[row])){            
            var subProductList='';
            var subProductList_no = 0;

            for(var subrow in data2[row]){
              subProductList += '<li><a href="'+data2[row][subrow]+'" target="_blank">'+subrow+'</a></li>';
              subProductList_no++;
            }
            
            plusBtn = '<span class="no_shared_products">'+subProductList_no+'</span><a href="javascript:void(0)" class="openAccordion" data-attr="'+row+'"></a>';

          }
          html += '<li>'+row+plusBtn+'<div class="product_links"><ul class="shared_products_list">'+subProductList+'</ul></div></li>';
        }
         html += '</ol>'

      }else{
      $('.sharedAssets .container_loader').hide();
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);
  // setTimeout( function(){    
  //   $(div).niceScroll();
  //   $(window).trigger('resize');
  // }, 500);
}





function createRevenueList(data, div){
  var html = '';
  var legendHtml = '';
  var totalRevenue;
  var width;
  var roundWidth;
  var colorList = ['#668cff','#d580ff','#99cc00','#6666ff','#00cc99','#a366ff','#8cff66','#ff99ff','#a366ff','#99c2ff','#ff8c66','#79d2a6','#d699ff','#ff80b3','#cc99ff','#ff80bf','#66b3ff','#80bfff','#ffcc66','#ff8080','#d98cb3'];

  if(data){

    $('.right_sec').show();
    $('.popOverlay').show();
    $('.revenueBox').show();

    if(checkObject(data.data) && checkObject(data.data.revenue_dist)){
      var data2 = data.data.revenue_dist;
      $('.revenueBox .container_loader').hide();
      var revenue;

      var sortable = [];
      for (var vehicle in data2) {
         sortable.push([vehicle, data2[vehicle]]);
      }

      sortable.sort(function(a, b) {
         return b[1] - a[1];
      })

       console.log(sortable);

      for(var row in data2){
        //totalRevenue = data2.Total_Revenue;

        if(row == 'Total Revenue'){
          totalRevenue = data2[row];
          // console.log("totalRevenue", totalRevenue);
          $('#totalRevenue').html(totalRevenue);
        }
          width = data2[row] /totalRevenue * 100;
          // console.log("totalRevenue_width", width);
          revenue = data2[row];
          // console.log('revenue', revenue);
    }
          var i = 0;

          for(var sortRow in sortable){
             // console.log('sortable[sortRow]',sortable[sortRow][0]);
             if(i !== 0){
              width = sortable[sortRow][1] /totalRevenue * 100;
              roundWidth = Math.round(width);
              console.log("width: ", sortable[sortRow][1], "width%: ", width, "roundWidth%: ", roundWidth, );
              if(roundWidth !== 0){
                
                if(width > 5){
                  html += '<div class="revenueBox" style="width:'+width+'%; background: '+colorList[i]+';">'+roundWidth+'%</div>';
                }else{
                  html += '<div class="revenueBox" style="width:'+width+'%; background: '+colorList[i]+';"></div>';
                }
              }

              legendHtml += '<div class="legend_row">';
              legendHtml += '<div class="legend_box" style="background: '+colorList[i]+';"></div>';
              legendHtml += '<div class="legendName">'+sortable[sortRow][0]+': </div>';
              legendHtml += '<div class="legendVal">'+sortable[sortRow][1]+'</div>';
              legendHtml += '</div>';
              
             }             
             i++;          
          }

      }else{
        $('.revenueBox .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $('.revenueChart').html(html);
  $('.revenue_legend').html(legendHtml);

}






function createSFDC_Snapshot(data, div){

  var html = '';
  if(data){

    $('.SFDC_Snapshot').show();
    $('.right_sec').show();
    $('.popOverlay').show();

    if(checkObject(data.data) && checkObject(data.data.sfdc_snapshot)){
      var data2 = data.data.sfdc_snapshot;
      $('.SFDC_Snapshot .container_loader').hide();


      for(var row in data2){
        // console.log('SFDC_Snapshot', data2[row]);
        var data3 = data2[row];        
        var i;
        html += '<tr>';
          for (i = 0; i< data3.length; i++){
            // html += '<th>'+row+'</th>';
            if(i == 0){
              html += '<th>'+data3[i]+'</th>';
            }else{
              html += '<td><div class="sfdc_number">'+data3[i]+'</div></td>';  
            }
            
          };
        html += '</tr>';   
        
    }

      }else{
        $('.SFDC_Snapshot .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}

function sortableData(dt){
  var sortable = [];
  for (var vehicle in dt) {
    sortable.push([dt[vehicle].name, dt[vehicle].prod_count,dt[vehicle].product_mrc]);
  }

  sortable.sort(function(a, b) {
    return b[2] - a[2];
  });
  var fn =[];
  for(var i = 0;  i < sortable.length; i++){
    fn.push({name:sortable[i][0],prod_count:sortable[i][1],product_mrc:sortable[i][2],})
  }
  return fn;
  console.log(fn);
}


function createRevenueList_SFDC_analysis(data, div, totalRevenue){
  var html = '';
  var totalRevenue =totalRevenue;
  var width;
  var data = sortableData(data);
  if(data){

    html += '<div class="revenue"><div class="revenue_name" style="font-weight:600;">Total MRC</div><div class="revenue_value" style="font-weight:600;">'+totalRevenue+'</div><div class="revenue_bar_container"><div class="revenue_bar blue" style="width: 100%; background:#3d5ac2;"></div></div></div>';
    if(checkObject(data)){      
      $('#revenue_SFDC_analysis .container_loader').hide();


      for(var row in data){

        width = data[row].product_mrc / totalRevenue * 100;
        // console.log('totalRevenue: ', totalRevenue, 'width_percentage: ', width);
        html += '<div class="revenew_row">';
        html += '<div class="revenue_graph">';
        html += '<div class="revenue">';
        if(data[row].name){
          html += '<div class="revenue_name">'+data[row].name+' <span style="font-size:12px;">(Opportunities: '+data[row].prod_count+')</span></div>';
        }
        // if(data[row].prod_count){
        //   html += '<div class="revenue_value">'+data[row].prod_count+'</div>';
        // }
        if(data[row].product_mrc){
          html += '<div class="revenue_value">'+data[row].product_mrc+'</div>';
        }else{
          html += '<div class="revenue_value">0</div>';
        }

        html += '<div class="revenue_bar_container"><div class="revenue_bar blue" style="width: '+width+'%;"></div></div>';
        html += '</div>';
        html += '</div>';
        // if(data[row].product_mrc){
        //   html += '<div class="MRC_value">'+data[row].product_mrc+'</div>';
        // }else{
        //   html += '<div class="MRC_value">--</div>';
        // }
        html += '</div>';
        html += '<div class="clear"></div>';
    }

    }else{
        $('#revenue_SFDC_analysis .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }

  $(div).html(html); 

  // setTimeout( function(){    
  //   $(div).niceScroll();
  //   $(window).trigger('resize');
  // }, 500);

}


function setSFDC_SelectedData(){
  var totalRevenue;
  // console.log('Val: ', $('#filter_02').val());
  var data = localStorage.getItem('selected_sfdc');
  if (data) {
      data = JSON.parse(data);
  // console.log("sfdc_storedData", JSON.parse(data));

  

  var selectedFilterVal = $('#filter_02').val();
  var selectedFilterYear = $('#filter_year').val();

  if(checkObject(data) && checkObject(data[selectedFilterVal])) {

       console.log('filterVal: ', selectedFilterVal, 'selectedYear: ', selectedFilterYear);

        var filter_02_Data = data[selectedFilterVal];
        console.log('FilterTWOData:', filter_02_Data);   
        console.log('filterYearChange: ', filterYearChange);
        if(filterYearChange == false){
          setYearFilter(filter_02_Data);
          selectedFilterYear = $('#filter_year').val();
        }
        filterYearChange = false;
      

        for(var row in filter_02_Data){
          if(filter_02_Data[row].year == selectedFilterYear){

            if(checkObject(filter_02_Data[row].sfdc_snapshot)){
              var i = 0;

                if(filter_02_Data[row].sfdc_snapshot[0]){
                  $('#count').html(filter_02_Data[row].sfdc_snapshot[0]);
                }else{
                  $('#count').html('0');
                }
                if(filter_02_Data[row].sfdc_snapshot[1]){
                  $('#no_unique_products').html(filter_02_Data[row].sfdc_snapshot[1]);
                }else{
                  $('#no_unique_products').html('0');
                }
                if(filter_02_Data[row].sfdc_snapshot[2]){
                  $('#total_MRC').html(filter_02_Data[row].sfdc_snapshot[2]);
                  totalRevenue = filter_02_Data[row].sfdc_snapshot[2];
                }else{
                  totalRevenue =0;
                  $('#total_MRC').html('0');
                }

            }
            // call for drow rows
             if(checkObject(filter_02_Data[row].products)){
                createRevenueList_SFDC_analysis(filter_02_Data[row].products, '#revenue_SFDC_analysis', totalRevenue);
             }

          }
        }
        

  }else{

  }
  }
  
}

function setYearFilter(yearData){

  var yearFilterOptions = '';
  var k = 0;
         
  for(var yearRow in yearData){
    if(k==0){
      selected = 'selected';
    }else{
      selected = '';
    }
    yearFilterOptions += '<option data-value="'+yearData[yearRow].year+'" '+selected+' val="'+yearData[yearRow].year+'">'+yearData[yearRow].year+'</option>';
    k++;
  }

$('#filter_year').html(yearFilterOptions);
}

function createSFDC_analysis(data, div){

  var html = '';
  if(data){

    $('.right_sec').show();
    $('.popOverlay').show();
    // $('.SFDC_Analysis').show();
    $('#show_SFDC_Analysis').show();

    if(data.data.ratio){
      $('.sfdc_ratio').show();
      $('#avrg_win_ratio').text(data.data.ratio);
    }else{
      $('.sfdc_ratio').show();
      $('#avrg_win_ratio').text('0');
    }

    if(checkObject(data.data) && checkObject(data.data.sfdc_analysis)){
      // console.log("in funtion");
       localStorage.removeItem('selected_sfdc');
      var data2 = data.data.sfdc_analysis;
      $('.SFDC_Analysis .container_loader').hide();
      $("#filter_01").attr("data-attr",data2.id);
      var filter1_otions='';
      var first_selected = '';
      for(var row in data2){

        if(checkObject(data2[row])){
          first_selected = 'selected';
        }else{
          first_selected = '';
        }

        if(row !== 'id'){
          filter1_otions += '<option val="'+row+'" '+first_selected+' data-attr="'+data2.id+'" data-comp="'+data.company_name+'">'+row+'</option>';
        }

        var data3 = data2[row];

        if(checkObject(data3)){
          // console.log('selected_sfdc', data3);
          localStorage.setItem('selected_sfdc', JSON.stringify(data3));
          var filter2_otions = '';
          var i = 0;
          var selected = '';
          for(var row2 in data3){
            if(i==0){
              selected = 'selected';
              var filterDataYear = data3[row2];
              // console.log('filterDataYear: ', filterDataYear);
              setYearFilter(filterDataYear);
            }else{
              selected = '';
            }
            filter2_otions += '<option data-value="'+row+'" '+selected+' val="'+row2+'">'+row2+'</option>';
            i++;
                        

          }
          $('#filter_02').html(filter2_otions);
          setSFDC_SelectedData();
        }


    }
    $('#filter_01').html(filter1_otions);

      }else{
      $('.SFDC_Analysis .container_loader').hide();        
      html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  //$(div).html(html);
  return html;
}


function current_intent(data, div){
  // console.log("current intent innnnnnnnn");
  var html = '';
  var i;
  if(data){

    $('.currentaIntent').show();
    $('.right_sec').show();
    $('.popOverlay').show();

    if(checkObject(data.data) && checkObject(data.data.current_intent)){
      var data2 = data.data.current_intent;
      $('.currentaIntent .container_loader').hide();
      html += '<ol class="orderedList">';
      for(i = 0; i < data2.length; i++){

        html += '<li>'+data2[i]+'</li>';

        }
         html += '</ol>'

      }else{
        $('.currentaIntent .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);
  setTimeout( function(){
    $(div).niceScroll();
    $(window).trigger('resize');
  }, 500);
  }

  function createHeatKeyPeople(data, div){
  var html = '';
  if(data){

    // $('.keyPeople_heatmap').show();
    $('#show_keypeople').show();
    $('.right_sec').show();
    $('.popOverlay').show();


    if(data.data.key_people.excel_path){   
    $('.keyPeople_doc').show();   
      $('.keyPeople_doc').attr('href', data.data.key_people.excel_path);
    }

    if(checkObject(data.data) && checkObject(data.data.key_people) && checkObject(data.data.key_people.key_records)){
      var data2 = data.data.key_people.key_records;
      $('.keyPeople_heatmap .container_loader').hide();

      // console.log("key_records_data2", data2);

      for(var row in data2){
      html += '<div class="people_heatMap">';
      if(data2[row].Url && checkObject(data2[row].Url)){
        html += '<div class="people_img"><img src="'+data2[row].Url+'"></div>';
      }else{
        html += '<div class="people_img"><img src="images/icon-person1.png"></div>';
      }

      html +='<div class="people_info">';
        if(data2[row].Name){
          html += '<h5>'+data2[row].Name+'</h5>';
        }
        if(data2[row].Title){
          html += data2[row].Title+'<br>';
        }
      html +='</div>';

      html += '<div class="clear"></div></div>';

    }

      }else{
        $('.key_people_col .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);

  setTimeout( function(){
    $(div).niceScroll();
    $(window).trigger('resize');
  }, 500);

}

function createNewsList(data, div){
  var html = '';
  if(data){

    // $('.news_box').show();
    $('#show_news').show();
    $('.right_sec').show();
    $('.popOverlay').show();

    if(checkObject(data.data) && checkObject(data.data.news)){
      var data2 = data.data.news;
      $('.news_box .container_loader').hide();

      for(var row in data2){
        html += '<div class="news">';

        html += '<div class="news_short_description">';

        if(data2[row].headline && data2[row].link){
          html += '<h5><a href="'+data2[row].link+'" target="_blank">'+data2[row].headline+'</a></h5>';
        }

        if(data2[row].date){
                html += '<div class="news_date">'+data2[row].date+'</div>';
        }

        if(data2[row].snippet){
                html += '<div class="news_details">'+data2[row].snippet+'</div>';
        }


        html += '</div>';

        html += '<div class="clear"></div></div>';



    }

      }else{
        $('.news-col .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);

  setTimeout( function(){
    $(div).niceScroll();
    $(window).trigger('resize');
  }, 500);
}





$(document).ready(function() {

$(document).on('click', '.plusAccordian', function(){
  $('#sharedAssets_products_heatmap').html('');
  var html = '';
  var shared_assets = localStorage.getItem('sharedObject');
  // console.log("retrievedObject", JSON.parse(shared_assets));
  var shared_assets2 = JSON.parse(shared_assets);

  var row = $(this).attr('data-attr');

  if(shared_assets2){
    if(checkObject(shared_assets2)){
      var data2 = shared_assets2[row];
      html += '<ol>';
      for(var row2 in data2){
       html += '<li><a href="'+data2[row2]+'" target="_blank">'+row2+'</a></li>';
      }
      html += '</ol>';
    }
  }

  $('#sharedAssets_products_heatmap').html(html);

});


$(document).on('click', '.openAccordion', function(){
 $('.product_links').hide();
 $(this).siblings('.product_links').show();

});


$(document).on('change', '#filter_02',function(){
    filterYearChange = false;
    setSFDC_SelectedData();
});

$(document).on('change', '#filter_year',function(){
  filterYearChange = true;
    setSFDC_SelectedData();
});


$(document).on('change', '#filter_01',function(){
    localStorage.removeItem('selected_sfdc');
    $('#no_unique_products').html('');
    $('#count').html('');
    $('#total_MRC').html('');
    $('#revenue_SFDC_analysis').html('');
    $('.SFDC_Analysis .container_loader').show();
    $('#revenue_SFDC_analysis .container_loader').show();

    var current_company = company_id;
    var dataToSend = {};
        dataToSend['company_id']= current_company;
        dataToSend['selected_val']= $('#filter_01').val();
        dataToSend['ID']= $('#filter_01').find(':selected').attr('data-attr');
        dataToSend['company_name']= $('#filter_01').find(':selected').attr('data-comp');
        dataToSend['channel']= 'SFB';


     // console.log('dataToSend', dataToSend);
     socket.emit('main_category_change', dataToSend);
});


$(document).on('click', '.heatmap_btn', function(e){
  var displayDiv = $(this).attr('data-attr');
  $('.heatmap_tabs_content').hide();
  $('.'+displayDiv).show();
  $('.heatmap_btn').removeClass('active');
  $(this).addClass('active');

});

});