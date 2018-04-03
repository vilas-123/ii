//HEAT MAP FUNCTIONS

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
  setTimeout( function(){$(div).niceScroll().resize()}, 500);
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
  setTimeout( function(){$(div).niceScroll().resize()}, 500);  
}

  function heatMap_companyInfo(data){
  //alert('asdfa');
  if(data){
    if(checkObject(data.data) && data.company_name){
      $('#heat_company').text(data.company_name);
    }else{
      $('#heat_company').text('No data').css('color','#ccc');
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
  setTimeout( function(){$(div).niceScroll().resize()}, 500);  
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
        if(data2[row].name){
          html += '<h5>'+data2[row].name+'</h5>';
        }
        if(data2[row].Title){
          html += data2[row].Title+'<br>';
        }
        if(data2[row].Description){
          html += data2[row].Description ;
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
  setTimeout( function(){$(div).niceScroll().resize()}, 500);
}


function createNewsList(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data) && checkObject(data.data.news)){
      var data2 = data.data.news;
      $('.news-col .container_loader').hide();

      for(var row in data2){ 
        html += '<div class="news">';



      if(data2[row].news_img){
          html += '<div class="newsImg"><img src="'+data2[row].news_img+'"></div>';
        }else{
          html += '<div class="newsImg"><img src="images/news_dummy.jpg"></div>';
        }  
      
                                                   
        html += '<div class="news_short_description">';
        
        if(data2[row].headline){
          html += '<h5>'+data2[row].headline+'</h5>';
        }

        if(data2[row].date){
                html += '<div class="news_date">'+data2[row].date+'</div>';
        } 

        if(data2[row].link){
                var link = '<br/><a href="'+data2[row].link+'" target="_blank" style="font-weight:500; margin:10px 0; display:block; float:left;">View More</a>';
        } 

        if(data2[row].snippet){
                html += '<div class="news_details">'+data2[row].snippet+ link+'</div>';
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
  setTimeout( function(){$(div).niceScroll().resize()}, 500);
}


function createRevenueList(data, div){
  var html = '';
  var totalRevenue;
  var width;
  if(data){
    if(checkObject(data.data) && checkObject(data.data.revenue_dist)){
      var data2 = data.data.revenue_dist;
      $('.revenueBox .container_loader').hide();


      for(var row in data2){
        //totalRevenue = data2.Total_Revenue;
        
        
        if(row == 'Total Revenue'){
          totalRevenue = data2[row];
          console.log("totalRevenue", totalRevenue);
        }else {
          width = data2[row] /totalRevenue * 100;
          console.log("totalRevenue_width", width);

          html += '<div class="revenue">';
          html += '<div class="revenue_name">'+row+'</div>';
          html += '<div class="revenue_value">'+data2[row]+'</div>';
            html += '<div class="revenue_bar_container">';
            html += '<div class="revenue_bar blue" style="width: '+width+'%;"></div>';
            html += '</div>';
          html += '</div>';

        }
    }

      }else{
        $('.revenueBox .container_loader').hide();
        html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
  setTimeout( function(){$(div).niceScroll().resize()}, 500);
}


function createSFDC_Snapshot(data, div){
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
//   // [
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
//         "Total_Revenue": 25.286981348906306,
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
//       //"key_people":[{"name":"EdPeters1", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}, {"name":"EdPeters2", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}, {"name":"EdPeters3", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}, {"name":"EdPeters", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"},{"name":"EdPeters", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}],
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
//       "sfdc_snapshot":[["opportunity_in_pipeline",21, 03, 36.14 ],["Closed_won",80, 04, 19.88], ["Closed_lost",80, 04, 19.88]],
      
//       "sfdc_analysis":{
//         "id":"0012000000OU9VUAA1",
//         "filter_1":{

//         "opportunity_in_pipeline":{
//          "sfdc_snapshot":[ 21, 03, 36.14],
//          "products":[
//           {"name":"product1", "prod_count":18, "product_mrc":28.5},
//           {"name":"product2", "prod_count":18, "product_mrc":28.5},
//           {"name":"product3", "prod_count":18, "product_mrc":28.5}
//           ]
//          },

//          "Closed_won":{
//          "sfdc_snapshot":[80, 04, 19.88],
//          "products":[
//           {"name":"product1", "prod_count":18, "product_mrc":28.5},
//           {"name":"product2", "prod_count":18, "product_mrc":28.5},
//           {"name":"product3", "prod_count":18, "product_mrc":28.5}
//          ]
//         },

//        "Closed_lost":{
//        "sfdc_snapshot":[80, 04, 19.88],
//        "products":[
//           {"name":"product1", "prod_count":18, "product_mrc":28.5},
//           {"name":"product2", "prod_count":18, "product_mrc":28.5},
//           {"name":"product3", "prod_count":18, "product_mrc":28.5}
//        ]
//        } 

//       },
//       "filter_2":"all"
//     }

//     }
//   // ]
// }


function createSFDC_analysis(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data) && checkObject(data.data.sfdc_analysis)){
      var data2 = data.data.sfdc_analysis;
      $('.SFDC_Analysis .container_loader').hide();


      for(var row in data2){
        console.log('SFDC_Snapshot', data2[row]);
        var data3 = data2[row];        
        var i;
        html += '<tr>';
          for (i = 0; i< data3.length; i++){

            if(i == 0){
              html += '<th>'+data3[i]+'</th>';
            }else{
              html += '<td><div class="sfdc_number">'+data3[i]+'</div></td>';  
            }            
          };
        html += '</tr>';           
    }

      }else{
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}











// createSFDC_Snapshot(heat_data, '#SFDC_table')
// createRevenueList(heat_data, '.revenue_list');
// createNewsList(heat_data, '.news_list');
// createHeatKeyPeople(heat_data, '.keyPeple_heatMap_container');
// createSharedAssets(heat_data, '#sharedAssets');
// createHeatMapList(heat_data, '#ICP');
// current_intent(heat_data, '#currentaIntent')
// heatMap_companyInfo(heat_data);

});