//HEAT MAP FUNCTIONS


var setScroll = function(i) {
        if($(i).length>0)
        $(i).niceScroll().updateScrollBar();
} 

function current_intent(data, div){
  var html = '';
  var i;
  if(data){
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

function createHeatMapList(data, div){
  var html = '';
  var link = '';
  if(data){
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
  setTimeout( function(){    
    $(div).niceScroll();
    $(window).trigger('resize');
  }, 500);
}

  


function heatMap_companyInfo(data){
  //alert('asdfa');
  if(data){
   
    if(checkObject(data.data) && data.company_name){
      $('#heat_company').text(data.company_name);
    }else{
      $('#heat_company').text('No data').css('color','#ccc');
    }

    if(checkObject(data.data) && data.data.tier){
      $('#status').text(data.data.tier);
    }else{
      $('#status').text('No data').css('color','#ccc');
    }

    if(checkObject(data.data) && data.data.industry){
      $('#comp_type').text(data.data.industry);
    }else{
      $('#comp_type').text('No data').css('color','#ccc');
    }

    if(checkObject(data.data) && data.data.hq_region){
      $('#region').text(data.data.hq_region);
    }else{
      $('#region').text('No data').css('color','#ccc');
    }

    if(checkObject(data.data) && data.data.account_rtm){
      $('#rtm').text(data.data.account_rtm);
    }else{
      $('#rtm').text('No data').css('color','#ccc');
    }

    if(checkObject(data.data) && data.data.global_footprint){
      $('#globalFootprint').text(data.data.global_footprint);
    }else{
      $('#globalFootprint').text('No data').css('color','#ccc');
    }

    if(checkObject(data.data) && data.data.client_sites){
      $('#clientSiteStats').text(data.data.client_sites);
    }else{
      $('#clientSiteStats').text('No data').css('color','#ccc');
    }

  }
}



function createSharedAssets(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data) && checkObject(data.data.shared_assets)){
      var data2 = data.data.shared_assets;
      localStorage.setItem('sharedObject', JSON.stringify(data2));

      
      $('.sharedAssets .container_loader').hide();
      html += '<ol class="orderedList">';
      for(var row in data2){                         
          console.log("data2[row]", data2[row]);
          if(checkObject(data2[row])){
            var plusBtn = '<a href="javascript:void(0)" class="plusAccordian" data-attr="'+row+'" data-toggle="modal" data-target="#sharedAssetsModal">+</a>';
          }          
          html += '<li>'+row+plusBtn+'</li>';
        }
         html += '</ol>'

      }else{
      $('.sharedAssets .container_loader').hide();
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);
  setTimeout( function(){    
    $(div).niceScroll();
    $(window).trigger('resize');
  }, 500);
}



// function createHeatKeyPeople(data, div){
//   var html = '';
//   if(data){
//     if(checkObject(data.data) && checkObject(data.data.key_people)){
//       var data2 = data.data.key_people.;
//       $('.key_people_col .container_loader').hide();     
      
//       for(var row in data2){   
//       html += '<div class="people_heatMap">';
//       if(data2[row].profileImg){
//         html += '<div class="people_img"><img src="'+data2[row].profileImg+'"></div>';
//       }
                     
//       html +='<div class="people_info">';
//         if(data2[row].name){
//           html += '<h5>'+data2[row].name+'</h5>';
//         }
//         if(data2[row].designation){
//           html += data2[row].designation+'<br>';
//         }
//         if(data2[row].department){
//           html += data2[row].department ;
//         }
                                                  
//       html +='</div>';
                        
//       html += '<div class="clear"></div></div>';

//     }

//       }else{
//         $('.key_people_col .container_loader').hide();
//         html = '<div class="dataNotFound">No data Found</div>';
//     }
//   }
//   $(div).html(html);  
//   setTimeout( function(){$(div).niceScroll().resize()}, 500);
// }


function createHeatKeyPeople(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data) && checkObject(data.data.key_people)){
      var data2 = data.data.key_people.key_records;
      $('.key_people_col .container_loader').hide();

      console.log("key_records_data2", data2);     
      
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
        // if(data2[row].Description){
        //   html += data2[row].Description ;
        // }
                                                  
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
    if(checkObject(data.data) && checkObject(data.data.news)){
      var data2 = data.data.news;
      $('.news-col .container_loader').hide();

      for(var row in data2){ 
        html += '<div class="news">';



      // if(data2[row].news_img){
      //     html += '<div class="newsImg"><img src="'+data2[row].news_img+'"></div>';
      //   }else{
      //     html += '<div class="newsImg"><img src="images/news_dummy.jpg"></div>';
      //   }  
      
                                                   
        html += '<div class="news_short_description">';
        
        if(data2[row].headline && data2[row].link){
          html += '<h5><a href="'+data2[row].link+'" target="_blank">'+data2[row].headline+'</a></h5>';
        }

        if(data2[row].date){
                html += '<div class="news_date">'+data2[row].date+'</div>';
        } 

        // if(data2[row].link){
        //         var link = '<br/><a href="'+data2[row].link+'" target="_blank" style="font-weight:500; margin:10px 0; display:block; float:left;">View More</a>';
        // } 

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


// function createRevenueList(data, div){
//   var html = '';
//   var totalRevenue;
//   var width;
//   if(data){
//     if(checkObject(data.data) && checkObject(data.data.revenue_dist)){
//       var data2 = data.data.revenue_dist;
//       $('.revenueBox .container_loader').hide();
//       var revenue;

//       for(var row in data2){
//         //totalRevenue = data2.Total_Revenue;              

//         if(row == 'Total Revenue'){
//           totalRevenue = data2[row];
//           console.log("totalRevenue", totalRevenue);
//           $('#totalRevenue').html(totalRevenue);
//         }
//           width = data2[row] /totalRevenue * 100;
//           console.log("totalRevenue_width", width);
//           revenue = data2[row];
//           console.log('revenue', revenue);

//           html += '<div class="revenue">';
//           html += '<div class="revenue_name">'+row+'</div>';
//           html += '<div class="revenue_value">'+data2[row]+'</div>';
//             html += '<div class="revenue_bar_container">';
//             html += '<div class="revenue_bar blue" style="width: '+width+'%;"></div>';
//             html += '</div>';
//           html += '</div>';
//     }

//       }else{
//         $('.revenueBox .container_loader').hide();
//         html = '<div class="dataNotFound">No data Found</div>';
//     }
//   }
//   $(div).html(html);  
//   setTimeout( function(){    
//     $(div).niceScroll();
//     $(window).trigger('resize');
//   }, 500);
// }



function createRevenueList(data, div){
  var html = '';
  var totalRevenue;
  var width;
  if(data){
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
          console.log("totalRevenue", totalRevenue);
          $('#totalRevenue').html(totalRevenue);
        }
          width = data2[row] /totalRevenue * 100;
          console.log("totalRevenue_width", width);
          revenue = data2[row];
          console.log('revenue', revenue);          
    }

          for(var sortRow in sortable){
            console.log('sortable[sortRow]',sortable[sortRow][0]);
            width = sortable[sortRow][1] /totalRevenue * 100;

          html += '<div class="revenue">';
          html += '<div class="revenue_name">'+sortable[sortRow][0]+'</div>';
          html += '<div class="revenue_value">'+sortable[sortRow][1]+'</div>';
            html += '<div class="revenue_bar_container">';
            html += '<div class="revenue_bar blue" style="width: '+width+'%;"></div>';
            html += '</div>';
          html += '</div>';

          }
          


      }else{
        $('.revenueBox .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
  setTimeout( function(){    
    $(div).niceScroll();
    $(window).trigger('resize');
  }, 500);
}








function createSFDC_Snapshot(data, div){

  $('.middle-col_2').hide();
  $('.middle-col').show();
  $('.bottom_row').show().css('display','flex');

  var html = '';
  if(data){
    if(checkObject(data.data) && checkObject(data.data.sfdc_snapshot)){
      var data2 = data.data.sfdc_snapshot;
      $('.SFDC_Snapshot .container_loader').hide();


      for(var row in data2){
        console.log('SFDC_Snapshot', data2[row]);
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


function createRevenueList_SFDC_analysis(data, div, totalRevenue){
  var html = '';
  var totalRevenue =totalRevenue;
  var width;
  if(data){
    if(checkObject(data)){      
      $('#revenue_SFDC_analysis .container_loader').hide();


      for(var row in data){
        width = data[row].prod_count / totalRevenue * 100;  
        console.log('totalRevenue: ', totalRevenue, 'width_percentage: ', width);      
        html += '<div class="revenew_row">';
        html += '<div class="revenue_graph">';                          
        html += '<div class="revenue">';
        if(data[row].name){
          html += '<div class="revenue_name">'+data[row].name+'</div>';
        }
        if(data[row].prod_count){
          html += '<div class="revenue_value">'+data[row].prod_count+'</div>';
        }              
        html += '<div class="revenue_bar_container"><div class="revenue_bar blue" style="width: '+width+';"></div></div>';
        html += '</div>';
        html += '</div>';
        if(data[row].product_mrc){
          html += '<div class="MRC_value">'+data[row].product_mrc+'</div>';
        }        
        html += '</div>';
        html += '<div class="clear"></div>';        
    }

    }else{
        $('#revenue_SFDC_analysis .container_loader').hide();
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
  console.log("retrievedObject", JSON.parse(shared_assets));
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


// $(".keyPeple_heatMap_container").mouseover(function() {
//         $(".keyPeple_heatMap_container").getNiceScroll().resize();
// });

$(".heatMap_scroll").mouseover(function() {
        $(".heatMap_scroll").getNiceScroll().resize();
});

$(document).on('change', '#filter_02',function(){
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

    var current_company = getCurrentCompany();
    var dataToSend = [];
        dataToSend['company_id']= current_company;
        dataToSend['selected_val']= $('#filter_01').val();

    console.log('dataToSend', dataToSend);
    // socket.emit('main_category_change', dataToSend);
});


// var heat_data = {
//   "tab_name": "heatmap",
//   "company_name": "3m india limited",
//   "query": "oracle",
//   "query_details": {},
//   "timestamp": "1522050817250",
//   "socket_id": "ptkZe3MgBvRY7Ll7AAAB",
//   "company_id": "M20gaW5kaWEgbGltaXRlZF9iYW5nYWxvcmUgX2luZGlh",
//   "channel": "ui",
//   "data":
//     {
//       "icp_products": {
//         "ETHERNET":{"link": "", "link_type":"Marekting Insight", "highlight": "True"},
//         "INTERNET":{"link": "", "link_type":"Marekting Insight", "highlight": "True"},
//         "GSIP": {"link": "", "link_type":"Marekting Insight", "highlight": "True"}
//       },
//       "current_intent": ["product1", "product2", "product3", "product4"],
//       "shared_assets": {
//         "category1":{"product1": "hyperlink1", "product2": "hyperlink2", "product2": "hyperlink2"},
//         "category2":{"product1": "hyperlink1", "product2": "hyperlink2", "product2": "hyperlink2"},
//         "category3":{}
//       },
//       "client_sites": 243,
//       "revenue_dist": {
//         "Total Revenue": 25.286981348906306,
//         "Media": 0,
//         "Network Services": 19.976698055343984,
//         "MSS": 0,
//         "Data Center Services": 0.7259293935623212,
//         "UCC": 4.5843539,
//         "Mobility & IoT": 0
//       },
//       "quest_sfdc_names": "Microsoft Corporation",
//       "global_footprint": 211,
//       "industry": "Information Technology",
//       "customer_names": "Microsoft Corporation",
//       "account_rtm": "Top X",
//       "sales_group_name": "Microsoft Corporation",
//       "hq_region": "Americas",
//       "tier": "Tier 1",
//       "sfdc_name": "Microsoft Corporation",
//       "ict_spent": 939.4786,
//       "account_name": "Microsoft Corporation",
//       'key_people': {
//       'excel_path': 'localhost:7054/docs/key_people/b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=.xlsx',
//       'key_records': [
//         {
//           'Description': 'Information Technology',
//           'Title': 'Senior VP & Chief Information Officer',
//           'Url': '',
//           'Id': '1505407335_discover_541',
//           'Email': 'mark.sunday@oracle.com',
//           'Name': 'Mark Sunday'
//         },
//         {
//           'Description': 'Information Technology',
//           'Title': 'Chief Security Officer',
//           'Url': '',
//           'Id': '1505407335_discover_594',
//           'Email': 'mary.ann.davidson@oracle.com',
//           'Name': 'Mary-Ann Davidson'
//         }]
//       },
//       "news":[{"headline":"1Lorem Ipsum is simply dummy text", "snippet":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, ", "date":"21 September, 2018", "link": "https://codebeautify.org/jsonviewer" , "news_img": "https://codebeautify.org/jsonviewer"}, {"headline":"2Lorem Ipsum is simply dummy text", "snippet":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, ", "date":"21 September, 2018", "link": "https://codebeautify.org/jsonviewer", "news_img": "https://codebeautify.org/jsonviewer"}],          
//       "sfdc_snapshot": [
//     ["opportunity_in_pipeline", "21", "03", "36.14"],
//     ["Closed_won", "80", "04", "19.88"],
//     ["Closed_lost", "80", "04", "19.88"]
//   ],
//   "sfdc_analysis": {
//     "opportunity_in_pipeline": {
//       "new_opportunities": {
//         "sfdc_snapshot": [
//           "21",
//           "03",
//           "36.14"
//         ],
//         "products": [{
//             "name": "product1",
//             "prod_count": 18,
//             "product_mrc": 28.5
//           },
//           {
//             "name": "product2",
//             "prod_count": 18,
//             "product_mrc": 28.5
//           },
//           {
//             "name": "product3",
//             "prod_count": 18,
//             "product_mrc": 28.5
//           }
//         ]
//       },
//       "all": {
//         "sfdc_snapshot": [],
//         "products": [{
//             "name": "",
//             "prod_count": null,
//             "product_mrc": null
//           },
//           {
//             "name": "",
//             "prod_count": null,
//             "product_mrc": null
//           },
//           {
//             "name": "",
//             "prod_count": null,
//             "product_mrc": null
//           }
//         ]
//       },
//       "renewable": {
//         "sfdc_snapshot": [],
//         "products": [{
//             "name": "",
//             "prod_count": null,
//             "product_mrc": null
//           },
//           {
//             "name": "",
//             "prod_count": null,
//             "product_mrc": null
//           },
//           {
//             "name": "",
//             "prod_count": null,
//             "product_mrc": null
//           }
//         ]
//       }
//     },
//     "Closed_won": {},
//     "Closed_lost": {}
//   }
//     }
  
// }




function setSFDC_SelectedData(){
  var totalRevenue;
  console.log('Val: ', $('#filter_02').val());
  var data = localStorage.getItem('selected_sfdc');
  if (data) {
      data = JSON.parse(data);
  // console.log("sfdc_storedData", JSON.parse(data));
  var selectedFilterVal = $('#filter_02').val();  
  if(checkObject(data) && checkObject(data[selectedFilterVal])) {
      
      // console.log('filterVal: ', selectedFilterVal, 'row: ', selectedFilterVal);
      var data2 = data[selectedFilterVal];

        // check sfdc snapshot
        if(checkObject(data2.sfdc_snapshot)){
          var i = 0;

        
            if(data2.sfdc_snapshot[0]){
              $('#no_unique_products').html(data2.sfdc_snapshot[0]);
            }
            if(data2.sfdc_snapshot[1]){
              $('#count').html(data2.sfdc_snapshot[1]);
            }
            if(data2.sfdc_snapshot[2]){
              $('#total_MRC').html(data2.sfdc_snapshot[2]);
              totalRevenue = data2.sfdc_snapshot[2];
            }
          
           

        }
        // call for drow rows
         if(checkObject(data2.products)){
            createRevenueList_SFDC_analysis(data2.products, '#revenue_SFDC_analysis', totalRevenue);        
         }   
    
  }else{

  }
  } 
  
}

function createSFDC_analysis(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data) && checkObject(data.data.sfdc_analysis)){
       localStorage.removeItem('selected_sfdc');
      var data2 = data.data.sfdc_analysis;
      $('.SFDC_Analysis .container_loader').hide();

      var filter1_otions='';
      for(var row in data2){
       
        filter1_otions += '<option val="'+row+'">'+row+'</option>';
        var data3 = data2[row];
        
        if(checkObject(data3)){
          console.log('selected_sfdc', data3);          
          localStorage.setItem('selected_sfdc', JSON.stringify(data3));
          var filter2_otions = '';
          var i = 0;
          var selected = '';
          for(var row2 in data3){
            if(i==0){
              selected = 'selected';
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
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  //$(div).html(html);  
  return html;
}










// createSFDC_analysis(heat_data, '#SFDC_analysis');
// createSFDC_Snapshot(heat_data, '#SFDC_table')
// createRevenueList(heat_data, '.revenue_list');
// createNewsList(heat_data, '.news_list');
// createHeatKeyPeople(heat_data, '.keyPeple_heatMap_container');
// createSharedAssets(heat_data, '#sharedAssets');
// createHeatMapList(heat_data, '#ICP');
// current_intent(heat_data, '#currentaIntent')
// heatMap_companyInfo(heat_data);

});