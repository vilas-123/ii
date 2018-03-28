//HEAT MAP FUNCTIONS

function current_intent(data, div){
  var html = '';
  var i;
  if(data){
    if(checkObject(data.data.current_intent)){
      var data2 = data.data.current_intent;
      $(div+'.container_loader').hide();
      html += '<ol class="orderedList">';
      for(i = 0; i < data2.length; i++){
        
        html += '<li>'+data2[i]+'</li>';

        }
         html += '</ol>'

      }else{
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}

function createHeatMapList(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data.icp_products)){
      var data2 = data.data.icp_products;
      $(div+'.container_loader').hide();
      html += '<ol class="orderedList">';
      for(var row in data2){
        
        if(data2[row].highlight == 'True'){
          html += '<li class="highlighted">'+row+'<img src="images/goldStar.png" style="margin-right:3px;" /><br/><a href="'+data2[row].link+'" target="_blank" class="heatLinksStyle">'+data2[row].link_type+'</a></li>';
        }else{
          html += '<li>'+row+'<br/><a href="'+data2[row].link+'" target="_blank" class="heatLinksStyle">'+data2[row].link_type+'</a></li>';
        }

        }
         html += '</ol>'

      }else{
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}

  function heatMap_companyInfo(data){
  //alert('asdfa');
  if(data){
    if(data.company_name){
      $('#heat_company').text(data.company_name);
    }else{
      $('#heat_company').text('No data');
    }

    if(data.data.industry){
      $('#comp_type').text(data.data.industry);
    }else{
      $('#comp_type').text('No data');
    }

    if(data.data.hq_region){
      $('#region').text(data.data.hq_region);
    }else{
      $('#region').text('No data');
    }

    if(data.data.account_rtm){
      $('#rtm').text(data.data.account_rtm);
    }else{
      $('#rtm').text('No data');
    }

    if(data.data.global_footprint){
      $('#globalFootprint').text(data.data.global_footprint);
    }else{
      $('#globalFootprint').text('No data');
    }

    if(data.data.client_sites){
      $('#clientSiteStats').text(data.data.client_sites);
    }else{
      $('#clientSiteStats').text('No data');
    }

  }
}

// $(document).on('click', '.plusAccordian', function(){
//   var row = $(this).attr('data-attr');

//   if(data){
//     if(checkObject(data.data.shared_assets)){
//       var data2 = data.data.shared_assets[row];
//       html += '<ol>';
//       for(var row2 in data2){
//        html += '<li><a href="'+data2[row2]+'" target="_blank">'+row2+'</a></li>';
//       }
//       html += '</ol>';
//     }
//   }
//   $('#sharedAssets_products').html(html);
// })

function createSharedAssets(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data.shared_assets)){
      var data2 = data.data.shared_assets;
      $(div+'.container_loader').hide();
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
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}




$(document).ready(function() {

var heat_data = {
  "tab_name": "heatmap",
  "company_name": "3m india limited",
  "query": "oracle",
  "query_details": {},
  "timestamp": "1522050817250",
  "socket_id": "ptkZe3MgBvRY7Ll7AAAB",
  "company_id": "M20gaW5kaWEgbGltaXRlZF9iYW5nYWxvcmUgX2luZGlh",
  "channel": "ui",
  "data":
  // [
    {
      "icp_products": {
        "ETHERNET":{"link": "", "link_type":"Marekting Insight", "highlight": "True"},
        "INTERNET":{"link": "", "link_type":"Marekting Insight", "highlight": "True"},
        "GSIP": {"link": "", "link_type":"Marekting Insight", "highlight": "True"}
      },
      "current_intent": ["product1", "product2", "product3", "product4"],
      "shared_assets": {
        "category1":{"product1": "hyperlink1", "product2": "hyperlink2", "product2": "hyperlink2"},
        "category2":{"product1": "hyperlink1", "product2": "hyperlink2", "product2": "hyperlink2"},
        "category3":{}
      },
      "client_sites": 243,
      "revenue_dist": {
        "Total Revenue": 25.286981348906306,
        "Media": 0,
        "Network Services": 19.976698055343984,
        "MSS": 0,
        "Data Center Services": 0.7259293935623212,
        "UCC": 4.5843539,
        "Mobility & IoT": 0
      },
      "quest_sfdc_names": "Microsoft Corporation",
      "global_footprint": 211,
      "industry": "Information Technology",
      "customer_names": "Microsoft Corporation",
      "account_rtm": "Top X",
      "sales_group_name": "Microsoft Corporation",
      "hq_region": "Americas",
      "tier": "Tier 1",
      "sfdc_name": "Microsoft Corporation",
      "ict_spent": 939.4786,
      "account_name": "Microsoft Corporation",
      "key_people":[{"name":"EdPeters", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}, {"name":"EdPeters", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}, {"name":"EdPeters", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}, {"name":"EdPeters", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"},{"name":"EdPeters", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}],
      "news":[{"headline":"Lorem Ipsum is simply dummy text", "snippet":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, ", "date":"20 September, 2018", "link": "https://codebeautify.org/jsonviewer"}, {"headline":"Lorem Ipsum is simply dummy text", "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, ", "date":"20 September, 2018", "link": "https://codebeautify.org/jsonviewer"}]
    }
  // ]
}


function createHeatKeyPeople(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data.key_people)){
      var data2 = data.data.key_people;
      $(div+'.container_loader').hide();
      // html += '<ol class="orderedList">';
      // for(var row in data2){                
      //     console.log("data2[row]", data2[row]);
      //     if(checkObject(data2[row])){
      //       var plusBtn = '<a href="javascript:void(0)" class="plusAccordian" data-attr="'+row+'" data-toggle="modal" data-target="#sharedAssetsModal">+</a>';
      //     }          
      //     html += '<li>'+row+plusBtn+'</li>';
      //   }
      //    html += '</ol>'

      for(var row in data2){   

      html += '<div class="people_heatMap">';
      if(data2[row].profileImg){
        html += '<div class="people_img"><img src="'+data2[row].profileImg+'"></div>';
      }
                     
      html +='<div class="people_info">';
        if(data2[row].name){
          html += '<h5>'+data2[row].name+'</h5>';
        }
        if(data2[row].designation){
          html += data2[row].designation+'<br>';
        }
        if(data2[row].department){
          html += data2[row].department ;
        }
                                                  
      html +='</div>';
                        
      html += '<div class="clear"></div></div>';

    }

      }else{
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}



createHeatKeyPeople(heat_data, '.keyPeple_heatMap_container');
createSharedAssets(heat_data, '#sharedAssets');
createHeatMapList(heat_data, '#ICP');
current_intent(heat_data, '#currentaIntent')
heatMap_companyInfo(heat_data);

});