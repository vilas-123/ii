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


// function createKeyPeople_new(data){
//     console.log("++++keyPeoplDate" , data);
//     $('.right_sec').show();
//     $('.keyPeople_new').show();
//     var html = '';
//     var parentIndex = 0;
//     var childIndex = 0;
//     if(checkObject(data)){
//       console.log("In Keypeople");
      
//       for(var row in data){
//         childIndex = 0;
//         console.log("data", data);
//         parentIndex += 1;
//         console.log("index", parentIndex);
//         html += '<h4>'+row+'</h4>';
//         html += '<div class="panel-group" id="'+parentIndex+'">';
//         console.log("datarow:", data[row],"dataChildren:", data[row].children);
//         if(data[row].children && data[row].children.length > 0){
//           console.log("In data children++++++");
//           var data2 = data[row].children;

//           for(var row2 in data2){
//             console.log(data2[row2]);
//             childIndex += 1;
//             var img;
//             var fullName;
//             var title;
//             var location;
//             var linkedin;
//             var twitterlink;
//             var collpasibleNo = parentIndex.toString() + childIndex;
//             html+= '<div class="panel panel-default"><div class="panel-heading"><div class="people_container"><div class="peopleInfo_container">';
//             if(data2[row2].image_url){
//               html += '<div class="people_photo"><img src="'+data2[row2].image_url+'"/></div>';
//             }                            
//             html += '<div class="people_info">';
//             if(data2[row2].fullName){
//               html += '<div class="people_name">'+data2[row2].fullName+'</div>';
//             }  
//             if(data2[row2].title){
//               html += '<div class="people_designation">'+data2[row2].title+'</div>';
//             }                              
                                  
//             if(data2[row2].location){
//               html += '<div class="people_location">'+data2[row2].location+'</div>';
//             }                  
            
                                  
//             html += '</div><a href="javascript:void(0)" class="newKeypeople_flag" title="downvote"><i class="fa fa-flag"></i></a></div>';
//            //people container closed       
            
//             html +='<div class="people_more_info">';
            
//             if(data[row].children && data[row].children.length > 0){
//               html += '<div class="reportingTeam" data-toggle="collapse" data-parent="#'+parentIndex+'" href="#collapse'+collpasibleNo+'"><div class="teamIcon"><img src="images/bot/teams.png" /></div>Reporting Team <span><i class="fa fa-angle-down"></i></span></div>';
//             }
//             if(data2[row2].linkedInUrl || data2[row2].twitterHandle){
//               html += '<div class="connect_media">';                            
//               if(data2[row2].linkedInUrl){
//                 html += '<a href="javascript:void(0)" target="_blank" class="linkedin_newKey"><i class="fa fa-linkedin"></i>&nbsp;&nbsp;Connect on Linkedin</a>';
//               }                      
//               if(data2[row2].twitterHandle){
//                 html += '<a href="javascript:void(0)" target="_blank" class="twitter_newKey"><i class="fa fa-twitter"></i>&nbsp;&nbsp;Connect on Twitter</a>';
//               }                      
//               html += '</div>';
//             }
                                                            
//             html +='</div><div class="clear"></div></div></div>';
//             if(data[row].children && data[row].children.length > 0){
//               html += '<div id="collapse'+collpasibleNo+'" class="panel-collapse collapse"><div class="panel-body">01</div></div>';
//             }
            
//             html += '</div>';                                             

//           }
//         }
//         html += '</div>';
//       }


//     // html += '<div class="panel-group" id="accordion1"><div class="panel panel-default"><div class="panel-heading"><div class="people_container"><div class="peopleInfo_container"><div class="people_photo"></div><div class="people_info"><div class="people_name">Lorrence (Larry) Ellison </div><div class="people_designation">Executive Chairman of the board & chief Technology Officer Finanace</div><div class="people_location">Newyork, USA</div></div><a href="javascript:void(0)" class="newKeypeople_flag" title="downvote"><i class="fa fa-flag"></i></a></div><div class="people_more_info"><div class="reportingTeam" data-toggle="collapse" data-parent="#accordion1" href="#collapse1"><div class="teamIcon"><img src="images/bot/teams.png" /></div>Reporting Team <span><i class="fa fa-angle-down"></i></span></div><div class="connect_media"><a href="javascript:void(0)" class="linkedin_newKey"><i class="fa fa-linkedin"></i>&nbsp;&nbsp;Connect on Linkedin</a><a href="javascript:void(0)" class="twitter_newKey"><i class="fa fa-twitter"></i>&nbsp;&nbsp;Connect on Twitter</a></div></div><div class="clear"></div></div></div><div id="collapse1" class="panel-collapse collapse in"><div class="panel-body">01</div></div></div></div>';

//     } 

//     //return html;
//     $('.keyPeople_new').html(html);
// }




var rec_html ='';
var parentIndex = 0;
var childIndex = 0;

function createKeyPeople_new(data){
    $('.right_sec').show();
    $('.keyPeople_new').show();
   
    
    
    if(checkObject(data)){
      console.log("In Keypeople");      
        // childIndex = 0;
        // parentIndex += 1;
        
          recursive(data);
       
        // rec_html += '</div>';      

    } 

    $('.keyPeople_new').html(rec_html);
}


function recursive(data){
   
  for(var row in data){
    parentIndex += 1;
    // rec_html += '<h4>'+row+'</h4>';
    rec_html += '<div class="panel-group" id="'+parentIndex+'">';
    if(data[row].children && data[row].children.length > 0){
      
      var data2 = data[row].children;

      for(var row2 in data2){
        childIndex += 1;
        console.log('Inside Data Loop');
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

          rec_html += '<div href="#collapse'+collpasibleNo+'" class="panel-collapse collapse in">';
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



    //swot_json = {"company_data":{"source_link":["http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329"],"summary":"Citrix Systems, Inc. (Citrix) is a provider of virtualization, networking and cloud infrastructure solutions. It undertakes the designing, development and marketing of technology solutions that enable information technology (IT), services to be securely delivered on demand. The company extensive sales channel partners, research and development activities and technology alliances are its strengths, while patent infringement concerns could be cause for concern. The company could benefit from strategic acquisitions, growing cloud computing markets and strategic initiatives. Nevertheless, its performance could be affected by competitive environment, rapid technological changes and foreign exchange risks.","swot":{"weaknesses_summarized":[{"Description":"The company was involved in patent infringement litigations with some of Digital Verifications Systems, Collaborative Agreements, Xanthus Data Technologies and Clouding Corp among others.","Sequence":"2","Type":"Weaknesses","Id":"284161","Title":"Patent Infringement Concerns"}],"opportunities_summarized":[{"Description":"In January, the company acquired Unidesk, technological company.","Sequence":"1","Type":"Opportunities","Id":"284162","Title":"Strategic Acquisitions"},{"Description":"In May, the company announced the expansion of its strategic partnership with Microsoft, to help businesses embrace digital transformation with cloud and mobility.In February 2016, the company entered into Citrix Service Providers (CSP) agreement with Cloud DC Inc., a cloud company.","Sequence":"1","Type":"Opportunities","Id":"284164","Title":"Growth initiatives"},{"Description":"In terms of variants of cloud, Software-as-a-Service (SaaS) is projected to remain the most popular cloud computing solution among enterprises with 56.9% of the market share by 2020, followed by Infrastructure-as-a-Service (IaaS) and Platform-as-a-Service (PaaS) with 24.8% and 18.3% market share, respectively.","Sequence":"4","Type":"Opportunities","Id":"284163","Title":"Cloud Computing Markets "}],"strengths_summarized":[{"Description":"The company markets and licenses its products and services through multi-channels worldwide.","Sequence":"2","Type":"Strengths","Id":"284158","Title":"Extensive Sales Channel Partners "},{"Description":"Citrix research and development (R&D) activities focuses on the development of new products and core technologies and also to enhance the performance, functionality, reliability and flexibility of its solutions. In FY2016, the company incurred expenditure of US$489.2 million on its R&D activities, which accounted for 14.5% of the company’s total revenue. The company software development teams expertise spans across extensible markup language based software development, multi-tier web-based application development and deployment, SSL secure access, hypervisor technologies, networking technologies, VoIP based audio technology, web-based video technology and building SaaS. Such strong focus on R&D enabled the company to develop technologies such as Citrix HDX, Citrix Smart Access, NetScaler Software packet engine, NetScalern Core Technology, Xen Mobile, Citrix Internet Overlay Platform, Citrix PST/VoIP bridge and HD faces in GoToMeeting, GoTo Webinar and GoToTraining. ","Sequence":"2","Type":"Strengths","Id":"284159","Title":"Research and Development"},{"Description":"Strong partnerships and alliances such as these facilitate the company in developing and offering critical end-use solutions.","Sequence":"2","Type":"Strengths","Id":"284160","Title":"Technology Alliances "}],"weaknesses":[{"Title":"Patent Infringement Concerns","Id":"284161","Type":"Weaknesses","Description":"Citrix was involved in patent infringement issues, which led to litigations. Lawsuits, including regulatory actions and patent infringement issues, may lead to adverse verdicts and recovery of large and indeterminate amounts or otherwise limit its operations.  The company was involved in patent infringement litigations with some of Digital Verifications Systems, Collaborative Agreements, Xanthus Data Technologies and Clouding Corp among others.  In May 2016, Digital Verification Systems filed a patent infringement lawsuit against Citrix for infringement of U.S. Patent No. 9,054,860. Patent infringement litigations are expensive to defend and can result in the award of damages and injunctions that could prevent the manufacture and sale of products or force the company to make royalty payments in order to continue selling the affected products.","Sequence":"2"}],"threats_summarized":[{"Description":"In mobility application market, the company faces competition from Adobe Connect, Cisco, WebEx, TeamViewer, Microsoft Lync and Skype, BlueJeans, AT&T, BT, Intercall, PGi, RingCentral, Verizon and Vonage.","Sequence":"4","Type":"Threats","Id":"284165","Title":"Competitive Environment"},{"Description":"To minimize risks from currency fluctuations, the company could involve in foreign exchange hedging activities by entering into foreign exchange forward contracts.","Sequence":"5","Type":"Threats","Id":"284167","Title":"Foreign Exchange Risks"},{"Description":"The technology market is subject to rapid changes, and to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and increase its sales, the company needs to adapt to the rapidly changing business environment.","Sequence":"6","Type":"Threats","Id":"284166","Title":"Technological Changes"},{"Description":"The company operates in an industry, where security and privacy of the information used in the transactions is major to the provision of services. The firm employs information security and forensics firms and advanced technologies to address issues related to the processing system security. Any unauthorized access to its processing system may adversely affect the company's business and lead to the loss of clients.","Sequence":"8","Type":"Threats","Id":"340568","Title":"Breach of Privacy and Security"}],"opportunities":[{"Title":"Strategic Acquisitions","Id":"284162","Type":"Opportunities","Description":"Citrix continues to view acquisitions as a major part of its growth strategy. These acquisitions are intended to augment growth, expand its business with new technologies and products, and enhance its geographical reach. In September, the company announced the acquisition of Norskale, a privately held user environment management company. This could help the company to serve mobility solutions for end users. In January 2016, the company acquired Comtrade’s management packs for Microsoft System Center Operations Manager from Comtrade Systems Software & Tools (Comtrade), a provider of IT infrastructure and application management and monitoring solutions. In January, the company acquired Unidesk, technological company. This could enable the company to grow its solution,.","Sequence":"1"},{"Title":"Growth initiatives","Id":"284164","Type":"Opportunities","Description":"The company implemented certain strategic initiatives aimed at enhancing business operations. The partnership could help the company to meet the requirements of the modern workforce with application and desktop virtualization in the cloud, network delivery and enterprise mobility management In August 2016, Citrix introduced NetScaler CPX Express, a free developer version of NetScaler CPX, that delivers a battle-tested load balancer for microservices app developers. In May, the company announced the expansion of its strategic partnership with Microsoft, to help businesses embrace digital transformation with cloud and mobility.In February 2016, the company entered into Citrix Service Providers (CSP) agreement with Cloud DC Inc., a cloud company. Through this agreement Cloud DC will be a distributor of Citrix licensing. The company expanded its partnership with Microsoft, a technology based company that develops, licenses, and supports software products, services, and devices. ","Sequence":"1"},{"Title":"Cloud Computing Markets ","Id":"284163","Type":"Opportunities","Description":"Cloud-based operations enable enterprises to scale their operations instantly, handle demand fluctuations, and access systems and services over a variety of devices at a lower cost. According to in-house research, the global cloud computing market is expected to grow at a CAGR of 35.1% to reach US$297.2 billion by 2020 from US$66.0 billion in 2015. During the forecast period, public cloud is expected to attract the major share of investments from enterprises with a market share of 58.4%, followed by private cloud (27%) and hybrid cloud (14.6%). In terms of variants of cloud, Software-as-a-Service (SaaS) is projected to remain the most popular cloud computing solution among enterprises with 56.9% of the market share by 2020, followed by Infrastructure-as-a-Service (IaaS) and Platform-as-a-Service (PaaS) with 24.8% and 18.3% market share, respectively. North America is expected to account for 60.3% market share, followed by Europe (20.6%), Asia-Pacific (13.5%), Central and Latin America (4.2%), and the Middle East and Africa (1.4%) during the forecast period. Citrix’s mobility business unit comprises communication cloud and workflow cloud products. ","Sequence":"4"}],"threats":[{"Title":"Competitive Environment","Id":"284165","Type":"Threats","Description":"Though Citrix is one of the leading market players, it faces intense competition from many large and small firms both in the domestic as well as in the international market. Since many of its competitors have a longer operating history, greater brand recognition, established customer and supplier relationships and greater financial resources, it could become difficult for the company to compete with them. Its Windows App Delivery solutions face competition from VMware’s Horizon View product. Its enterprise mobility management product line XenMobile faces competition from VMware, MobileIron,B BlackBerry and others. Citrix delivery networking product NetScaler faces competition from F5 Networks, Inc., Radware and A10 networks. In mobility application market, the company faces competition from Adobe Connect, Cisco, WebEx, TeamViewer, Microsoft Lync and Skype, BlueJeans, AT&T, BT, Intercall, PGi, RingCentral, Verizon and Vonage.  Intense competition could pose challenges to the company. Failure in handling such competition could adversely affect its financial performance and market position.","Sequence":"4"},{"Title":"Foreign Exchange Risks","Id":"284167","Type":"Threats","Description":"Citrix operates in many parts of the world and is exposed to fluctuations in foreign exchange rates. The company reports financials in the US dollar and therefore its revenue is exposed to volatility of the US dollar against other functional currencies. The company denominated its revenues in other currencies such as Australian dollar, Brazilian Real, British Pounds, Canadian dollars, Chinese renminbi, Danish Krone, Euro, Hong Kong dollars, Indian rupees, Japanese yen, Singapore dollars and Swiss francs. Major elements exposed to exchange rate risks include the company’s investments in overseas subsidiaries and affiliates and monetary assets and liabilities arising from business transactions in foreign currencies. To minimize risks from currency fluctuations, the company could involve in foreign exchange hedging activities by entering into foreign exchange forward contracts. However, there could be no assurance that such hedging activities or measures would limit the impact of movements in exchange rates on the company’s results of operations.","Sequence":"5"},{"Title":"Technological Changes","Id":"284166","Type":"Threats","Description":"The technology market is subject to rapid changes, and to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and increase its sales, the company needs to adapt to the rapidly changing business environment.","Sequence":"6"},{"Title":"Breach of Privacy and Security","Id":"340568","Type":"Threats","Description":"The company operates in an industry, where security and privacy of the information used in the transactions is major to the provision of services. The firm employs information security and forensics firms and advanced technologies to address issues related to the processing system security. Any unauthorized access to its processing system may adversely affect the company's business and lead to the loss of clients.","Sequence":"8"}],"strengths":[{"Title":"Extensive Sales Channel Partners ","Id":"284158","Type":"Strengths","Description":"The company markets and licenses its products and services through multi-channels worldwide. Its products and services are marketed and licensed through multi-channels such as value added resellers (VARs), system integrators (SIs), channel distributors, independent software vendors (ISVs), original equipment manufacturers (OEMs), and websites. The company’s SI partners include Accenture, Capgemini, Computer Science Corporation, Dimension Data, Fujitsu, Hewlett Packard, IBM Global Service and Wipro among others. Its ISV program has strong representation in targeted industries including telecommunications, healthcare, and financial services. Its channel partners include Microsoft, Epic Systems Corporation, SAP AG, ESRI, McKesson Corporation, Cerner Corporation, Oracle Corporation, and Siemens Medical Health Solutions, among many others. Also, it has multi-channel distribution agreement with Ingram Micro. Extensive channel network helps the company to serve various enterprises and hundreds of thousands of small businesses worldwide.","Sequence":"2"},{"Title":"Research and Development","Id":"284159","Type":"Strengths","Description":"Citrix research and development (R&D) activities focuses on the development of new products and core technologies and also to enhance the performance, functionality, reliability and flexibility of its solutions. In FY2016, the company incurred expenditure of US$489.2 million on its R&D activities, which accounted for 14.5% of the company’s total revenue. The company software development teams expertise spans across extensible markup language based software development, multi-tier web-based application development and deployment, SSL secure access, hypervisor technologies, networking technologies, VoIP based audio technology, web-based video technology and building SaaS. Such strong focus on R&D enabled the company to develop technologies such as Citrix HDX, Citrix Smart Access, NetScaler Software packet engine, NetScalern Core Technology, Xen Mobile, Citrix Internet Overlay Platform, Citrix PST/VoIP bridge and HD faces in GoToMeeting, GoTo Webinar and GoToTraining. ","Sequence":"2"},{"Title":"Technology Alliances ","Id":"284160","Type":"Strengths","Description":"Citrix has strong alliances with various companies globally in developing robust products and solutions. It signed partnership agreements with the players such as Microsoft, Google and Intel. The company also has alliances with Hewlett-Packard Company, Dell, IBM and Fujitsu which offer workspace services solutions and delivery networking products.  To complement its offerings, the company entered into partnership with companies such as SAP, Samsung, Nutanix and NVIDIA. Through Citrix Ready program, the company has verified over 27,000 products that work with Citrix technologies. Strong partnerships and alliances such as these facilitate the company in developing and offering critical end-use solutions.","Sequence":"2"}]}},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"company_data":{"source_link":["https://intelligence.kable.co.uk"],"summary":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"swot":{"weaknesses_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"opportunities_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"strengths_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"weaknesses":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"threats_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"opportunities":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"threats":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"strengths":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0}}},"company_name":"oracle"}};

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


    $(document).on('focus', '.input', function(){
      $('.send').show();
      $('.mic').hide();
    });

    $(document).mouseup(function(e){
      if (!inputBox.is(e.target) && inputBox.has(e.target).length === 0 && !sendBtnBox.is(e.target) && sendBtnBox.has(e.target).length === 0) {
          $('.mic').show();
      $('.send').hide();
      }
  });

// var data = {
//                "edinburgh" : [
//                    "9-10 St Andrew Square, Edinburgh, EH2 2AF, Scotland, United Kingdom"
//                ],
//                "belfast" : [
//                    "Cromac St, Belfast, Northern Ireland, United Kingdom"
//                ],
//                "manchester airport" : [
//                    "Kingsley Hall 20 Bailey Ln, Manchester Airport, M90 4AN, England, United Kingdom"
//                ],
//                "greater london" : [
//                    "30 Fenchurch St, Greater London, EC3M 3AD, England, United Kingdom"
//                ],
//                "tyne and wear" : [
//                    "15A Cobalt Business Park 1 Quick Silver Way, Tyne and Wear, NE27 0QQ, England, United Kingdom"
//                ]
//            }
//     renderAddrList(data);

// var data = {
//   "c-suit": {
//     "title": "",
//     "country": "",
//     "twitterHandle": "https://twitter.com/login?lang=en",
//     "linkedInUrl": "https://in.linkedin.com/",
//     "image_url": "images/company1.jpg",
//     "address": "",
//     "fullName": "paren1(c-suit)",
//     "root": true,
//     "children": [
//       {
//         "image_url": "images/icon-person1.png",
//         "fullName": "child1(c-suit)",
//         "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//         "address": "",
//         "country": "",
//         "geography": "",
//         "twitterHandle": "https://twitter.com/login?lang=en",
//         "linkedInUrl": "https://in.linkedin.com/",
//         "children": [
//           {
//             "image_url": "images/icon-person1.png",
//             "fullName": "children1(c-suit)",
//             "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//             "address": "",
//             "country": "",
//             "geography": "",
//             "twitterHandle": "https://twitter.com/login?lang=en",
//             "linkedInUrl": "https://in.linkedin.com/",
//             "children": [
//               {
//                 "image_url": "images/icon-person1.png",
//                 "fullName": "grandChild1(c-suit)",
//                 "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//                 "address": "",
//                 "country": "",
//                 "geography": "",
//                 "twitterHandle": "https://twitter.com/login?lang=en",
//                 "linkedInUrl": "https://in.linkedin.com/",
//                 "children": []
//               }
//             ]
//           },
//           {
//             "image_url": "images/icon-person1.png",
//             "fullName": "children2(c-suit)",
//             "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//             "address": "",
//             "country": "",
//             "geography": "",
//             "twitterHandle": "https://twitter.com/login?lang=en",
//             "linkedInUrl": "https://in.linkedin.com/",
//             "children": []
//           },
//           {
//             "image_url": "images/icon-person1.png",
//             "fullName": "children3(c-suit)",
//             "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//             "address": "",
//             "country": "",
//             "geography": "",
//             "twitterHandle": "https://twitter.com/login?lang=en",
//             "linkedInUrl": "https://in.linkedin.com/",
//             "children": []
//           }
//         ]
//       },
//       {
//         "image_url": "images/icon-person1.png",
//         "fullName": "child2 (c-suit)",
//         "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//         "address": "",
//         "country": "",
//         "geography": "",
//         "twitterHandle": "https://twitter.com/login?lang=en",
//         "linkedInUrl": "https://in.linkedin.com/",
//         "children": []
//       }
//     ]
//   },
//   "Tedd":{
//     "title": "",
//     "country": "",
//     "twitterHandle": "https://twitter.com/login?lang=en",
//     "linkedInUrl": "https://in.linkedin.com/",
//     "image_url": "images/company1.jpg",
//     "address": "",
//     "fullName": "paren1(Tedd)",
//     "root": true,
//     "children": [{
//         "image_url": "images/icon-person1.png",
//         "fullName": "child1 (Tedd)",
//         "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//         "address": "",
//         "country": "",
//         "geography": "",
//         "twitterHandle": "https://twitter.com/login?lang=en",
//         "linkedInUrl": "https://in.linkedin.com/",
//         "children": []
//       }]
//   },
//   "Finance":{
//     "title": "",
//     "country": "",
//     "twitterHandle": "https://twitter.com/login?lang=en",
//     "linkedInUrl": "https://in.linkedin.com/",
//     "image_url": "images/company1.jpg",
//     "address": "",
//     "fullName": "paren1(Finance)",
//     "root": true,
//     "children": [{
//         "image_url": "images/icon-person1.png",
//         "fullName": "child1 (Finance)",
//         "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//         "address": "",
//         "country": "",
//         "geography": "",
//         "twitterHandle": "https://twitter.com/login?lang=en",
//         "linkedInUrl": "https://in.linkedin.com/",
//         "children": [{
//         "image_url": "images/icon-person1.png",
//         "fullName": "childrens1 (Finance)",
//         "title": "Executive VP, Chief of Staff & Head of Corporate Development",
//         "address": "",
//         "country": "",
//         "geography": "",
//         "twitterHandle": "https://twitter.com/login?lang=en",
//         "linkedInUrl": "https://in.linkedin.com/",
//         "children": []
//       }]
//       }]
//   }
// }

  // createKeyPeople_new(data);

//   var recentDev_data = {
//     "company_data":{
//             "data":[
//                 {
//                   "heading":"Heading01",
//                   "snippet":"asdf asdfasdf",
//                   "date":"02 feb 2018"
//                 },
//                 {
//                   "heading":"Heading01",
//                   "snippet":"asdf asdfasdf",
//                   "date":"02 feb 2018"
//                 },
//                 {
//                   "heading":"Heading01",
//                   "snippet":"asdf asdfasdf",
//                   "date":"02 feb 2018"
//                 }
//             ],
//             "intend_data":{
//                 "intent_data_graph":{},
//                 "intent_data": []
//             }
//     },  
//  "replica_data":{
//             "data":[
//                 {
//                     "upvote" : 0,
//                     "downvote" : 0,
//                     "source_name" : "",
//                     "source_link" : "",
//                     "id" : "" ,
//                     "tab_name": "recent_development",
//                     "net_result" : 0
//                 }
//             ]
//  }
// }

// createRecentDevelopmentTable(recentDev_data);


  $(document).on("click", ".countryTd", function(){
    var comp_id = c_id;
    var countryCode = $(this).attr('data-attr');
    var socket_id = socket.id;
    var dataToSend = {'country_code':countryCode, 'company_id': comp_id, 'sId': socket_id};

    console.log('99999999', dataToSend);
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
      $('.right_sec').show();
      $('#helping_content').show();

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

    //});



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

    //sharepoint container height managed
    // var readMore = 0;
    // $(document).on('click', '.readMoreBtn' , function(e){
    //   e.preventDefault();
    //   if(readMore == 0){
    //     $(this).text('Read less..');
    //     $(this).parents('.bot-chat').find('.well').css({'height':'auto'});
    //     readMore = 1;
    //   }else if(readMore == 1){
    //     $(this).text('Read more..');
    //     $(this).parents('.bot-chat').find('.well').css({'height':'200px'});
    //     readMore = 0;
    //   }

    // });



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



    //fireworksgif animation on like button
    // function generateRandom() {
    //   var num = Math.floor(Math.random() * 800);
    //   return num;
    // }

    // $(document).on('click','.like-btn1 a.up-btn',function(e){
    //     e.preventDefault();

    //     setTimeout(function(){
    //     var left = generateRandom();
    //     // var top = generateRandom();
    //     var top = 200;
    //     console.log(left , top);
    //     $(".fireworksContainer1").css({"position":"absolute","top": top + "px", "left": left + "px" , "z-index": 999999 , "width": "170px"});
    //     $('.fireworksContainer1').show();
    //     $('.fireworksContainer1').append('<img src="images/bot/upvote-blast.gif" width="100%" title="fireworks"/>');
    //   }, 100);

    //   setTimeout(function(){
    //     var left = generateRandom();
    //     //var top = generateRandom();
    //     var top = 250;
    //     console.log(left , top);
    //     $(".fireworksContainer2").css({"position":"absolute","top": top + "px", "left": left + "px", "z-index": 999999 , "width": "250px"});
    //     $('.fireworksContainer2').show();
    //     $('.fireworksContainer2').append('<img src="images/bot/upvote-blast.gif" title="fireworks"/>');
    //   }, 50);

    //   setTimeout(function(){
    //     var left = generateRandom();
    //     //var top = generateRandom();
    //     var top = 100;
    //     console.log(left , top);
    //     $(".fireworksContainer3").css({"position":"absolute","top": top + "px", "left": left + "px" , "z-index": 999999 , "width": "360px"});
    //     $('.fireworksContainer3').show();
    //     $('.fireworksContainer3').append('<img src="images/bot/upvote-blast.gif" width="100%" title="fireworks"/>');
    //   }, 70);

    //   setTimeout(function(){
    //     var left = generateRandom();
    //     //var top = generateRandom();
    //     var top = 150;
    //     console.log(left , top);
    //     $(".fireworksContainer4").css({"position":"absolute","top": top + "px", "left": left + "px" , "z-index": 999999 , "width": "220px"});
    //     $('.fireworksContainer4').show();
    //     $('.fireworksContainer4').append('<img src="images/bot/upvote-blast.gif" width="100%" title="fireworks"/>');
    //   }, 150);




    //   setTimeout(function(){
    //     $('.fireworksContainer4 , .fireworksContainer3 , .fireworksContainer2 , .fireworksContainer1').html('');
    //   }, 2000);

    // });


  $(document).on('click','#development_table a.down-btn',function(e){
    e.preventDefault();
    console.log('clickedDown',$(this).parents('td').attr('class'));

      var row = $(this).parents('tr');
      var tdLength = row.children().length;
      var rowSpan = $(this).parents('tr').children().first().attr('rowspan');
      console.log('tr childrens', tdLength);
      console.log('rowSpan', rowSpan);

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
        console.log("hdssgfsdgf shdfgsdhfg ");
        $('#overallfeedback_form').find(':submit').click();
      });

      $('#overallfeedback_form').on('submit',function(e){
        console.log("overallfeedback_formSubmited");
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
                    console.log("++++____",data);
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
        console.log("hdssgfsdgf shdfgsdhfg ");
        $('#feedback_form').find(':submit').click();
    });


    $('#feedback_form').on('submit',function(e){
      console.log("submited");
        e.preventDefault();
        var feedback_val="";
        feedback_val = $('#feedback_text').val();
        var key_points = $('#key_points').val();
        var source = $('#source_url').val();
        var fdbk_type = $('.modal-title').attr('modal-type');
        $('#feedback_text').val("");

        console.log("fdbk_type", fdbk_type);
        if (fdbk_type == "sharepoint_feedback") {
            console.log('123');
            sharePointFeedback(feedback_val);

        }
        else if (fdbk_type == "bot_feedback") {
            botFeedback(feedback_val);
        }
        else if (fdbk_type && fdbk_type == "tab_feedback") {
            console.log("submitted for feddback", feedback_val)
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
            console.log("tab_name", tab_name)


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
                    console.log("FeedbackData", data);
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
                        console.log("inside recent development");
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


        //var swot_json = {"company_data":{"source_link":["http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329"],"summary":"Citrix Systems, Inc. (Citrix) is a provider of virtualization, networking and cloud infrastructure solutions. It undertakes the designing, development and marketing of technology solutions that enable information technology (IT), services to be securely delivered on demand. The company extensive sales channel partners, research and development activities and technology alliances are its strengths, while patent infringement concerns could be cause for concern. The company could benefit from strategic acquisitions, growing cloud computing markets and strategic initiatives. Nevertheless, its performance could be affected by competitive environment, rapid technological changes and foreign exchange risks.","swot":{"weaknesses_summarized":[{"Description":"The company was involved in patent infringement litigations with some of Digital Verifications Systems, Collaborative Agreements, Xanthus Data Technologies and Clouding Corp among others.","Sequence":"2","Type":"Weaknesses","Id":"284161","Title":"Patent Infringement Concerns"}],"opportunities_summarized":[{"Description":"In January, the company acquired Unidesk, technological company.","Sequence":"1","Type":"Opportunities","Id":"284162","Title":"Strategic Acquisitions"},{"Description":"In May, the company announced the expansion of its strategic partnership with Microsoft, to help businesses embrace digital transformation with cloud and mobility.In February 2016, the company entered into Citrix Service Providers (CSP) agreement with Cloud DC Inc., a cloud company.","Sequence":"1","Type":"Opportunities","Id":"284164","Title":"Growth initiatives"},{"Description":"In terms of variants of cloud, Software-as-a-Service (SaaS) is projected to remain the most popular cloud computing solution among enterprises with 56.9% of the market share by 2020, followed by Infrastructure-as-a-Service (IaaS) and Platform-as-a-Service (PaaS) with 24.8% and 18.3% market share, respectively.","Sequence":"4","Type":"Opportunities","Id":"284163","Title":"Cloud Computing Markets "}],"strengths_summarized":[{"Description":"The company markets and licenses its products and services through multi-channels worldwide.","Sequence":"2","Type":"Strengths","Id":"284158","Title":"Extensive Sales Channel Partners "},{"Description":"Citrix research and development (R&D) activities focuses on the development of new products and core technologies and also to enhance the performance, functionality, reliability and flexibility of its solutions. In FY2016, the company incurred expenditure of US$489.2 million on its R&D activities, which accounted for 14.5% of the company’s total revenue. The company software development teams expertise spans across extensible markup language based software development, multi-tier web-based application development and deployment, SSL secure access, hypervisor technologies, networking technologies, VoIP based audio technology, web-based video technology and building SaaS. Such strong focus on R&D enabled the company to develop technologies such as Citrix HDX, Citrix Smart Access, NetScaler Software packet engine, NetScalern Core Technology, Xen Mobile, Citrix Internet Overlay Platform, Citrix PST/VoIP bridge and HD faces in GoToMeeting, GoTo Webinar and GoToTraining. ","Sequence":"2","Type":"Strengths","Id":"284159","Title":"Research and Development"},{"Description":"Strong partnerships and alliances such as these facilitate the company in developing and offering critical end-use solutions.","Sequence":"2","Type":"Strengths","Id":"284160","Title":"Technology Alliances "}],"weaknesses":[{"Title":"Patent Infringement Concerns","Id":"284161","Type":"Weaknesses","Description":"Citrix was involved in patent infringement issues, which led to litigations. Lawsuits, including regulatory actions and patent infringement issues, may lead to adverse verdicts and recovery of large and indeterminate amounts or otherwise limit its operations.  The company was involved in patent infringement litigations with some of Digital Verifications Systems, Collaborative Agreements, Xanthus Data Technologies and Clouding Corp among others.  In May 2016, Digital Verification Systems filed a patent infringement lawsuit against Citrix for infringement of U.S. Patent No. 9,054,860. Patent infringement litigations are expensive to defend and can result in the award of damages and injunctions that could prevent the manufacture and sale of products or force the company to make royalty payments in order to continue selling the affected products.","Sequence":"2"}],"threats_summarized":[{"Description":"In mobility application market, the company faces competition from Adobe Connect, Cisco, WebEx, TeamViewer, Microsoft Lync and Skype, BlueJeans, AT&T, BT, Intercall, PGi, RingCentral, Verizon and Vonage.","Sequence":"4","Type":"Threats","Id":"284165","Title":"Competitive Environment"},{"Description":"To minimize risks from currency fluctuations, the company could involve in foreign exchange hedging activities by entering into foreign exchange forward contracts.","Sequence":"5","Type":"Threats","Id":"284167","Title":"Foreign Exchange Risks"},{"Description":"The technology market is subject to rapid changes, and to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and increase its sales, the company needs to adapt to the rapidly changing business environment.","Sequence":"6","Type":"Threats","Id":"284166","Title":"Technological Changes"},{"Description":"The company operates in an industry, where security and privacy of the information used in the transactions is major to the provision of services. The firm employs information security and forensics firms and advanced technologies to address issues related to the processing system security. Any unauthorized access to its processing system may adversely affect the company's business and lead to the loss of clients.","Sequence":"8","Type":"Threats","Id":"340568","Title":"Breach of Privacy and Security"}],"opportunities":[{"Title":"Strategic Acquisitions","Id":"284162","Type":"Opportunities","Description":"Citrix continues to view acquisitions as a major part of its growth strategy. These acquisitions are intended to augment growth, expand its business with new technologies and products, and enhance its geographical reach. In September, the company announced the acquisition of Norskale, a privately held user environment management company. This could help the company to serve mobility solutions for end users. In January 2016, the company acquired Comtrade’s management packs for Microsoft System Center Operations Manager from Comtrade Systems Software & Tools (Comtrade), a provider of IT infrastructure and application management and monitoring solutions. In January, the company acquired Unidesk, technological company. This could enable the company to grow its solution,.","Sequence":"1"},{"Title":"Growth initiatives","Id":"284164","Type":"Opportunities","Description":"The company implemented certain strategic initiatives aimed at enhancing business operations. The partnership could help the company to meet the requirements of the modern workforce with application and desktop virtualization in the cloud, network delivery and enterprise mobility management In August 2016, Citrix introduced NetScaler CPX Express, a free developer version of NetScaler CPX, that delivers a battle-tested load balancer for microservices app developers. In May, the company announced the expansion of its strategic partnership with Microsoft, to help businesses embrace digital transformation with cloud and mobility.In February 2016, the company entered into Citrix Service Providers (CSP) agreement with Cloud DC Inc., a cloud company. Through this agreement Cloud DC will be a distributor of Citrix licensing. The company expanded its partnership with Microsoft, a technology based company that develops, licenses, and supports software products, services, and devices. ","Sequence":"1"},{"Title":"Cloud Computing Markets ","Id":"284163","Type":"Opportunities","Description":"Cloud-based operations enable enterprises to scale their operations instantly, handle demand fluctuations, and access systems and services over a variety of devices at a lower cost. According to in-house research, the global cloud computing market is expected to grow at a CAGR of 35.1% to reach US$297.2 billion by 2020 from US$66.0 billion in 2015. During the forecast period, public cloud is expected to attract the major share of investments from enterprises with a market share of 58.4%, followed by private cloud (27%) and hybrid cloud (14.6%). In terms of variants of cloud, Software-as-a-Service (SaaS) is projected to remain the most popular cloud computing solution among enterprises with 56.9% of the market share by 2020, followed by Infrastructure-as-a-Service (IaaS) and Platform-as-a-Service (PaaS) with 24.8% and 18.3% market share, respectively. North America is expected to account for 60.3% market share, followed by Europe (20.6%), Asia-Pacific (13.5%), Central and Latin America (4.2%), and the Middle East and Africa (1.4%) during the forecast period. Citrix’s mobility business unit comprises communication cloud and workflow cloud products. ","Sequence":"4"}],"threats":[{"Title":"Competitive Environment","Id":"284165","Type":"Threats","Description":"Though Citrix is one of the leading market players, it faces intense competition from many large and small firms both in the domestic as well as in the international market. Since many of its competitors have a longer operating history, greater brand recognition, established customer and supplier relationships and greater financial resources, it could become difficult for the company to compete with them. Its Windows App Delivery solutions face competition from VMware’s Horizon View product. Its enterprise mobility management product line XenMobile faces competition from VMware, MobileIron,B BlackBerry and others. Citrix delivery networking product NetScaler faces competition from F5 Networks, Inc., Radware and A10 networks. In mobility application market, the company faces competition from Adobe Connect, Cisco, WebEx, TeamViewer, Microsoft Lync and Skype, BlueJeans, AT&T, BT, Intercall, PGi, RingCentral, Verizon and Vonage.  Intense competition could pose challenges to the company. Failure in handling such competition could adversely affect its financial performance and market position.","Sequence":"4"},{"Title":"Foreign Exchange Risks","Id":"284167","Type":"Threats","Description":"Citrix operates in many parts of the world and is exposed to fluctuations in foreign exchange rates. The company reports financials in the US dollar and therefore its revenue is exposed to volatility of the US dollar against other functional currencies. The company denominated its revenues in other currencies such as Australian dollar, Brazilian Real, British Pounds, Canadian dollars, Chinese renminbi, Danish Krone, Euro, Hong Kong dollars, Indian rupees, Japanese yen, Singapore dollars and Swiss francs. Major elements exposed to exchange rate risks include the company’s investments in overseas subsidiaries and affiliates and monetary assets and liabilities arising from business transactions in foreign currencies. To minimize risks from currency fluctuations, the company could involve in foreign exchange hedging activities by entering into foreign exchange forward contracts. However, there could be no assurance that such hedging activities or measures would limit the impact of movements in exchange rates on the company’s results of operations.","Sequence":"5"},{"Title":"Technological Changes","Id":"284166","Type":"Threats","Description":"The technology market is subject to rapid changes, and to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and increase its sales, the company needs to adapt to the rapidly changing business environment.","Sequence":"6"},{"Title":"Breach of Privacy and Security","Id":"340568","Type":"Threats","Description":"The company operates in an industry, where security and privacy of the information used in the transactions is major to the provision of services. The firm employs information security and forensics firms and advanced technologies to address issues related to the processing system security. Any unauthorized access to its processing system may adversely affect the company's business and lead to the loss of clients.","Sequence":"8"}],"strengths":[{"Title":"Extensive Sales Channel Partners ","Id":"284158","Type":"Strengths","Description":"The company markets and licenses its products and services through multi-channels worldwide. Its products and services are marketed and licensed through multi-channels such as value added resellers (VARs), system integrators (SIs), channel distributors, independent software vendors (ISVs), original equipment manufacturers (OEMs), and websites. The company’s SI partners include Accenture, Capgemini, Computer Science Corporation, Dimension Data, Fujitsu, Hewlett Packard, IBM Global Service and Wipro among others. Its ISV program has strong representation in targeted industries including telecommunications, healthcare, and financial services. Its channel partners include Microsoft, Epic Systems Corporation, SAP AG, ESRI, McKesson Corporation, Cerner Corporation, Oracle Corporation, and Siemens Medical Health Solutions, among many others. Also, it has multi-channel distribution agreement with Ingram Micro. Extensive channel network helps the company to serve various enterprises and hundreds of thousands of small businesses worldwide.","Sequence":"2"},{"Title":"Research and Development","Id":"284159","Type":"Strengths","Description":"Citrix research and development (R&D) activities focuses on the development of new products and core technologies and also to enhance the performance, functionality, reliability and flexibility of its solutions. In FY2016, the company incurred expenditure of US$489.2 million on its R&D activities, which accounted for 14.5% of the company’s total revenue. The company software development teams expertise spans across extensible markup language based software development, multi-tier web-based application development and deployment, SSL secure access, hypervisor technologies, networking technologies, VoIP based audio technology, web-based video technology and building SaaS. Such strong focus on R&D enabled the company to develop technologies such as Citrix HDX, Citrix Smart Access, NetScaler Software packet engine, NetScalern Core Technology, Xen Mobile, Citrix Internet Overlay Platform, Citrix PST/VoIP bridge and HD faces in GoToMeeting, GoTo Webinar and GoToTraining. ","Sequence":"2"},{"Title":"Technology Alliances ","Id":"284160","Type":"Strengths","Description":"Citrix has strong alliances with various companies globally in developing robust products and solutions. It signed partnership agreements with the players such as Microsoft, Google and Intel. The company also has alliances with Hewlett-Packard Company, Dell, IBM and Fujitsu which offer workspace services solutions and delivery networking products.  To complement its offerings, the company entered into partnership with companies such as SAP, Samsung, Nutanix and NVIDIA. Through Citrix Ready program, the company has verified over 27,000 products that work with Citrix technologies. Strong partnerships and alliances such as these facilitate the company in developing and offering critical end-use solutions.","Sequence":"2"}]}},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"company_data":{"source_link":["https://intelligence.kable.co.uk"],"summary":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"swot":{"weaknesses_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"opportunities_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"strengths_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"weaknesses":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"threats_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"opportunities":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"threats":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"strengths":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0}}},"company_name":"oracle"}};
        //var  strategyData = {"strategy_data":{"source_name":"sec","replica":{"Business Continued":{"source_name":"SEC","upvote":0,"tab_name":"strategy","net_result":0,"source_link":["https://www.sec.gov/Archives/edgar/data/1341439/000119312516628942/d203801d10k.htm","www.oracle.com/applications/enterprise-resource-planning/erp-cloud-midsize-companies/growth-cfo.html"],"downvote":0,"id":"1505732157388_1_sec"},"Investor Release":{"source_name":"SEC","upvote":0,"tab_name":"strategy","net_result":0,"source_link":["https://www.sec.gov/Archives/edgar/data/1341439/000119312516628942/d203801d10k.htm","www.oracle.com/applications/enterprise-resource-planning/erp-cloud-midsize-companies/growth-cfo.html"],"downvote":0,"id":"1505732157388_0_investor_release"},"Annual Report":{"source_name":"SEC","upvote":0,"tab_name":"strategy","net_result":0,"source_link":["https://www.sec.gov/Archives/edgar/data/1341439/000119312516628942/d203801d10k.htm","www.oracle.com/applications/enterprise-resource-planning/erp-cloud-midsize-companies/growth-cfo.html"],"downvote":0,"id":"1505732157388_1_annual_report_strategy"},"Business":{"source_name":"SEC","upvote":0,"tab_name":"strategy","net_result":0,"source_link":["https://www.sec.gov/Archives/edgar/data/1341439/000119312516628942/d203801d10k.htm","www.oracle.com/applications/enterprise-resource-planning/erp-cloud-midsize-companies/growth-cfo.html"],"downvote":0,"id":"1505732157388_0_sec"}},"company_data":{"source_link":["https://www.sec.gov/Archives/edgar/data/1341439/000119312516628942/d203801d10k.htm","www.oracle.com/applications/enterprise-resource-planning/erp-cloud-midsize-companies/growth-cfo.html"],"data":[{"text":"Business","subtext":{"sub_heading":"Marketing And Sales and Competition","subtext":[{"subtext":["We directly market and sell our products and services to businesses of many sizes and in many industries, government agencies and educational institutions.","We also market and sell our offerings through indirect channels.","Outside the United States, our international subsidiaries sell, support and service our offerings in their local countries as well as within other foreign countries where we do not operate through a direct sales subsidiary.","Our geographic coverage allows us to draw on business and technical expertise from a global workforce, provides stability to our operations and revenue streams to offset geography specific economic trends and offers us an opportunity to take advantage of new markets for our offerings."],"heading":"Marketing And Sales"},{"subtext":["The nature of the IT industry creates a competitive landscape that is constantly evolving as firms emerge, expand or are acquired, as technology evolves and as customer demands and competitive pressures otherwise change.","Our customers are demanding less complexity and lower total cost in the implementation, sourcing, integration and ongoing maintenance of their enterprise software and hardware.","Our enterprise cloud and onpremise software and hardware offerings compete directly with some offerings from some of the largest and most competitive companies in the world, including Microsoft Corporation (Microsoft), International Business Machines Corporation (IBM), Intel, HewlettPackard Enterprise, SAP SE and Amazon.com, Inc. and smaller companies like salesforce.com, inc.","In addition, due to the low barriers to entry in many of our market segments, new technologies and new and growing competitors frequently emerge to challenge our offerings."],"heading":"Competition"}]}},{"text":"Business Continued","subtext":{"sub_heading":"Research And Development","subtext":[{"subtext":["We develop the substantial majority of our product offerings internally.","In addition, we have extended our product offerings and intellectual property through acquisitions of businesses and technologies.","Internal development allows us to maintain technical control over the design and development of our products.","We have a number of United States and foreign patents and pending applications that relate to various aspects of our products and technology."],"heading":"Research And Development"}]}},{"text":"Investor Release","subtext":{"sub_heading":"","subtext":[{"subtext":["Midsize cfos must seize new opportunities and automate processes to accelerate growth.<br>The insight below will put you on the path to becoming a true growth cfo.<br>Heres how the largest internet radio service in the u.s. will support billions of users (hint: finance is front and center.<br>Western alliance bancorp powers a solid expansion strategy with epm planning solutions."],"heading":""}]}},{"text":"Annual Report","subtext":{"sub_heading":"","subtext":[{"subtext":[" is designed to enable business users to easily collaborate, simplify business automation and communicate more effectively and includes the following offerings, among others: Oracle Documents Cloud Service, which is an enterprise level, content collaboration solution that is designed to enable information to be accessed, uploaded and shared via the Oracle Cloud; Oracle Sites Cloud Service, which is designed to enable the assembly of content, applications and processes to rapidly build and publish marketing and community websites; and Oracle Process Cloud Service, which is designed to enable organizations to collaboratively model business processes, design forms, model decisions, and implement and deploy a process application to automate business tasks that are typically repetitive and manual.","We could suffer significant damage to our brand and reputation if a cyberattack or other security incident were to allow unauthorized access to or modification of our customers or suppliers data, other external data, or our own data or our IT systems or if the services we provide to our customers were disrupted, or if our products or services are perceived as having security vulnerabilities.","We have a reputation for secure and reliable product offerings and related services and we have invested a great deal of time and resources in protecting the integrity and security of our products, services and the internal and external data that we manage.","In addition, U.S. and foreign governments have enacted or are considering enacting legislation or regulations, or may in the near future interpret existing legislation or regulations, in a manner that could significantly impact the ability of Oracle and our customers and data partners to collect, augment, analyze, use, transfer and share personal and other information that is integral to certain services Oracle provides and data services.","Production of our hardware products requires that we purchase materials, supplies, product subassemblies and full assemblies from a number of vendors.","These clusters are designed to scale incrementally as required to address our customers IT capacity requirements, satisfy their planning and procurement needs, support their business applications with a standardized platform architecture, reduce their risk of data loss and IT infrastructure downtime and efficiently utilize available IT resources to meet quality of service expectations.","Our platform technologies are designed to provide a costeffective, standardsbased, highperformance platform for running and managing business applications for midsize businesses, as well as large, global enterprises.","If we are unable to manage our relationships with these third parties effectively, or if these third parties experience delays, disruptions, capacity constraints, regulatory issues or quality control problems in their operations, or fail to meet our future requirements for timely delivery, our ability to ship and deliver certain of our hardware products to our customers could be impaired and our hardware business could be harmed.","Our geographic coverage allows us to draw on business and technical expertise from a global workforce, provides stability to our operations and revenue streams to offset geography specific economic trends and offers us an opportunity to take advantage of new markets for our offerings.","At times, we encounter attempts by third parties to identify and exploit product and service vulnerabilities, penetrate or bypass our security measures, and gain unauthorized access to our or our customers, partners and suppliers software, hardware and cloud offerings, networks and systems, any of which could lead to the compromise of personal information or the confidential information or data of Oracle or our customers.","Errors in our software, hardware or cloud offerings could affect their ability to properly function or operate with other software, hardware or cloud offerings, could delay the development or release of new products or services or new versions of products or services, could create security vulnerabilities in our products or services, and could adversely affect market acceptance of our products or services.","Our integrated Oracle Cloud offerings are designed to be rapidly deployable to enable customers shorter time to innovation; easily maintainable to reduce integration and testing work; connectable among differing deployment models to enable interchangeability and extendibility between cloud and onpremise IT environments; compatible to easily move workloads between onpremise IT environments and the Oracle Cloud; costeffective by requiring lower upfront customer investment; and secure, standardsbased and reliable.","In addition to Oracle Database, we also offer a portfolio of specialized database software products to address particular customer requirements, including the following: MySQL, the worlds most popular open source database, designed for high performance and scalability of web applications and embedded applications, available in Enterprise, Standard, Classic, Cluster and Community editions; Oracle TimesTen InMemory Database, designed to deliver realtime data management and transaction processing speeds for performancecritical applications.","We expect to continue to acquire companies, products, services and technologies in furtherance of our corporate strategy.","Our quarterly revenues have historically been affected by a variety of seasonal factors, including the structure of our sales force incentive compensation plans, which are common in the technology industry.","Our Oracle Application Development Cloud offerings include the following, among others: Oracle Java Cloud Service, which is a platform and infrastructure cloud solution designed for building, deploying and managing Java EE applications easily, rapidly and agilely; Oracle Developer Cloud Service, which is designed to be an easytouse, automatically provisioned enterprise development platform deployed in the cloud that supports the complete software development lifecycle; Oracle Messaging Cloud Service, which is a cloudbased messaging service that is designed to enable reliable communication between software components both in the Oracle Cloud and onpremise using standard interfaces; 8 Oracle Mobile Cloud Service, which is designed to assist developers in defining mobile application programming interfaces (APIs) and building mobile applications that connect to enterprise systems quickly and securely; Oracle Application Builder Cloud Service, which is designed to enable the creation and hosting of business applications with a visual development environment from a web browser that integrates with Oracle SaaS applications such as Oracle Sales Cloud; and Oracle Application Container Cloud, which is designed to enable the development of additional programming languages like Java SE and Node.JS within the Oracle Cloud and provides additional lifecycle tools for continuous integration and deployment.","We directly market and sell our products and services to businesses of many sizes and in many industries, government agencies and educational institutions.","Software license agreements, sales of hardware or sales of services that occur within a threemonth time period from the date we have purchased goods or services from that same customer are reviewed for appropriate accounting treatment and disclosure.","Quarterly revenues, expenses and operating income have historically been affected by a variety of seasonal factors, including the structure of sales force incentive compensation plans.","We offer these technologies through our cloud and onpremise software, hardware and services businesses and deliver them through flexible and interoperable deployment models that enable customer choice and best meet customer IT needs.","Oracle offers a comprehensive portfolio of products and services to help enterprises capture, manage and analyze big data alongside an enterprises existing enterprise and streaming data.","These preintegrated products are designed to integrate multiple Oracle technology components to work together to deliver improved performance, availability, security and operational efficiency relative to our competitors products; to be upgraded effectively and efficiently; and to simplify maintenance cycles by providing a single solution for software patching.","Oracle Mobile Platform supports access to native device services, enables offline applications and is designed to protect enterprise investments from future technology shifts.","Our Oracle Data Management Cloud offerings include the following, among others: Oracle Database Cloud Service, which is designed to provide customers with access to the Oracle Database via a cloud computing IT model.","Our SaaS and PaaS revenues and new software licenses revenues are affected by the strength of general economic and business conditions, governmental budgetary constraints, the strategy for and competitive position of our software offerings, our acquisitions, our ability to deliver and renew our SaaS and PaaS contracts with our existing customers and foreign currency rate fluctuations.","We also have an active acquisition program and have acquired a number of companies, products, services and technologies over the years.","Any such violations could result in prohibitions on our ability to offer our products and services in one or more countries, could delay or prevent potential acquisitions and could also materially damage our reputation, our brand, our international expansion efforts, our ability to attract and retain employees, our business and our operating results.","Our commitment to industry standards results in software offerings that work in customer environments with Oracle or nonOracle hardware or software components and that can be adapted to meet specific industry or business needs."," We seek to protect and enhance our customers current investments in Oracle application and platform technologies by offering proactive and personalized support services, including Oracle Lifetime Support and product enhancements and upgrades.","In addition, we cannot provide any assurance that the standards on which we choose to develop new products will allow us to compete effectively for business opportunities in emerging areas.","Our customers are increasingly focused on reducing the total cost of their IT infrastructure and we believe that our platform technologies help them achieve this goal.","Oracle Database security options are designed to ensure data privacy, protect against insider threats, and enable regulatory compliance for both Oracle and nonOracle databases; in the areas of cloud computing and consolidation, we offer the Oracle Multitenant software option that is designed to make it easier to consolidate multiple databases quickly and manage them as a cloud service, which enables customers to easily consolidate multiple databases into one without changing their applications.","Compliance with these laws requires a significant amount of management attention and effort, which may divert managements attention from running our business operations and could harm our ability to grow our business, or may increase our expenses as we engage specialized or other additional resources to assist us with our compliance efforts.","As businesses drive more of their critical operations and information management through IT solutions, the volume of this data generated by businesses is increasing at unprecedented levels.","We believe that if our acquired companies had operated independently and sales forces had not been integrated, the relative mix of products and services sold would have been different; and although substantially all of our onpremise software license customers, including customers from acquired companies, renew their software license updates and product support contracts when the contracts are eligible for renewal, and we strive to renew cloud SaaS and PaaS contracts and hardware support contracts, the amounts shown as cloud SaaS and PaaS deferred revenues, software license updates and product support deferred revenues, and hardware support deferred revenues in our Supplemental Disclosure Related to Certain Charges (presented below) are not necessarily indicative of revenue improvements we will achieve upon contract renewals to the extent customers do not renew.","As the majority shareholder of Oracle Financial Services Software Limited (OFSS), a publicly traded company in India, and Oracle Corporation Japan (NOKK), a publicly traded company in Japan, we are faced with several additional risks, including being subject to local securities regulations and being unable to exert full control that we would otherwise have if OFSS or NOKK were whollyowned subsidiaries.","Among its other middleware offerings, Oracle provides a wide range of software for mobile computing to address the development needs of businesses that are increasingly focused on delivering mobile device applications to their customers.","We expect to make investments in research and development to improve existing hardware products and services and to develop new hardware products and services.","We expect to continue to acquire companies, products, services and technologies to further our corporate strategy.","We expect to continue to receive such claims as: we continue to acquire companies and expand into new businesses; the number of products and competitors in our industry segments grows; 31 the use and support of thirdparty code (including open source code) becomes more prevalent in the industry; the volume of issued patents continues to increase; and the proliferation of nonpracticing entities asserting intellectual property infringement claims increases.","Since announcing the Oracle Applications Unlimited program in 2005, we have delivered major releases of all application product lines by combining business functionality with innovative technologies, providing customers with more adaptive industry processes, business intelligence and optimal enduser productivity.","We also offer Oracle Exadata Cloud Service, which is a database cloud service that combines the Oracle Database with the high performance and high availability of an Oracle Exadata Engineered System; Oracle Database Backup Cloud Service, which is designed as a secure, scalable, ondemand storage solution for backing up Oracle databases to an offsite storage location within the Oracle Cloud; Oracle Big Data Cloud Service, which is a data management platform that is designed to run a variety of big data workloads and technologies while simplifying operations and, when combined with Oracle Big Data SQL Cloud Service, enables organizations to analyze data across Hadoop, NoSQL and Oracle SQL; and Oracle Big Data Preparation Cloud Service, which is designed to be an enterprise data processing and enrichment solution in the Oracle Cloud built natively for Hadoop and Spark.","We believe our acquisitions enhance the products and services that we can offer to customers, expand our customer base, provide greater scale to accelerate innovation, grow our revenues and earnings, and increase stockholder value.","Oracle Managed Cloud Services provide comprehensive software and hardware management and maintenance services for customer IT infrastructure for a fee for a stated term that is hosted at our Oracle data center facilities, select partner data centers or physically onpremise at customer facilities.","Our cloud IaaS segment also offers Oracle Managed Cloud Services, which are comprehensive software and hardware management and maintenance services for customer IT infrastructure for a fee for a stated term that are hosted at our Oracle data center facilities, select partner data centers or physically onpremise at customer facilities.","In addition to providing a broad spectrum of cloud offerings, we develop and sell our products and services to our customers worldwide for use in their global data centers and onpremise IT environments.","If an arrangement contains multiple elements and does not qualify for separate accounting for the product and service transactions, then new software licenses revenues and/or hardware products revenues, including the costs of hardware products, are generally recognized together with the services based on contract accounting using either the percentageofcompletion or completedcontract method.","Oracle HCM Cloud includes: Oracle Recruiting Cloud, which is designed to provide customers the ability to identify, source, recruit, screen and hire applicants efficiently and collaboratively; Oracle HR Cloud, which is designed to provide organizations a complete view of their employee base and permit employees to manage their profiles and collaborate with other employees; Oracle Compensation and Benefits Cloud, which is designed to provide organizations the tools to manage employee compensation, benefits, and payroll; Oracle Performance Management Cloud, which is designed to provide customers with the ability to set meaningful performance management goals and capture feedback about employees to help them develop; Oracle Learning Cloud, which is designed to provide customers with the ability to create and deliver personalized learning content to multiple audiences and track compliance; and Oracle Workforce Management Cloud, which allows customers to track, monitor and increase accuracy of time reporting and implement absence and leave policies globally or locally.","Outside the United States, our international subsidiaries sell, support and service our offerings in their local countries as well as within other foreign countries where we do not operate through a direct sales subsidiary.","We continue to evolve hardware support processes that are intended to proactively identify and solve quality issues and to increase the amount of new and renewed hardware support contracts sold in connection with the sales of our hardware products.","We plan to continue to dedicate a significant amount of resources to research and development efforts to maintain and improve our current product and services offerings."," Oracle invests in a range of management technologies and products in order to meet the needs of customers building and efficiently operating complex IT environments, including both end users and service providers cloud environments.","Our infrastructure technologies help customers manage growing amounts of data and business requirements, meet increasing compliance and regulatory demands and reduce energy, space and operational costs.","Enterprise customers rely on our software, hardware and cloud offerings and services to run their businesses and errors in our software, hardware or cloud offerings could expose us to product liability, performance and warranty claims as well as significant harm to our brand and reputation, which could impact our future sales.","It provides customers with a choice of a dedicated database instance with direct network connections and full administrative control, or a dedicated schema with a full development and deployment platform managed by Oracle.","Oracle Cloud IaaS offerings include, among others: Oracle Compute Cloud Service, which is designed to allow organizations to quickly enable virtual compute environments and run them at scale on the Oracle Cloud with predictable, consistent performance and network isolation; Oracle Storage Cloud Service, which is designed to be a secure and scalable object storage solution for storing and accessing data from any environment connected to the internet; and Oracle Network Cloud Service, which offers sitetosite virtual private network secure extension and high bandwidth connection services.","Product support includes internet access to technical content, as well as internet and telephone access to technical support personnel.","Our SaaS and PaaS offerings are designed to deliver secure data isolation and flexible upgrades, selfservice access controls for users, a ServiceOriented Architecture (SOA) for integration with onpremise systems, and a high performance, high availability infrastructure based on our infrastructure technologies including Oracle Engineered Systems.","Oracle HCM cloud applications are designed to be complete and integrated to help organizations find, grow and retain the best talent, enable collaboration, provide complete workforce insights, increase operational efficiency and enable people to connect from any device.","The key components of a big data platform are integrated into the Oracle Big Data Appliance to reduce deployment, integration and management risks in comparison to custombuilt solutions; and Oracle Zero Data Loss Recovery Appliance, an engineered system that is integrated with Oracle Database and is designed to eliminate data loss exposure for databases without impacting production environments.","Oracle Cloud Software as a Service (SaaS) Our broad spectrum of SaaS offerings provides customers a choice of software applications that are delivered via a cloudbased IT environment that we host, manage and support.","Our Oracle Multitenant architecture option offers the efficiency and cost savings of managing many databases at one time, yet retains the isolation and resource prioritization of separate databases that is necessary for multitenant cloud services; and in the areas of performance and scalability, we offer Oracle Real Application Clusters, Oracle Database InMemory, Oracle Advanced Compression and Oracle Partitioning software options.","For example, our Oracle Engineered Systems are designed to integrate multiple Oracle technology components to work together to deliver improved performance, availability, security and operational efficiency relative to our competitors products.","In connection with a business combination or other strategic initiative, we may estimate costs associated with restructuring plans committed to by our management.","We believe our acquisition program strengthens our competitive position, enhances the products and services that we can offer to customers, expands our customer base, provides greater scale to accelerate innovation, grows our revenues and earnings and increases stockholder value.","The growth of software license updates and product support revenues is primarily influenced by three factors: (1) the percentage of our software support contract customer base that renews its software support contracts, (2) the amount of new software support contracts sold in connection with the sale of new software licenses and (3) the amount of software support contracts assumed from companies we have acquired.","Our services revenues are impacted by our strategy for and the competitive position of our services, certain of our acquisitions, general economic conditions, governmental budgetary constraints, personnel reductions in our customers IT departments, tighter controls over discretionary spending, our strategic emphasis on growing our cloud revenues and the growth in our software and hardware offerings.","We depend on suppliers to design, develop, manufacture and deliver on a timely basis the necessary technologies and components for our hardware products, and there are some technologies and components that can only be purchased from a single vendor due to price, quality, technology, availability or other business constraints.","Changes in laws or regulations associated with the enhanced protection of certain types of sensitive data, such as healthcare data or other personal information, could greatly increase our cost of providing our products and services or even prevent us from offering certain of our services in jurisdictions that we operate.","Our Oracle Applications software strategy is designed to provide customers with complete choice and a secure path to benefit from the latest technological advances.","Our ability to offer applications to address industryspecific complex processes provides us an opportunity to expand our customers knowledge of our broader product offerings and address customerspecific technology challenges.","We may also face increased costs in complying with conflict minerals disclosure requirements.","We have a number of United States and foreign patents and pending applications that relate to various aspects of our products and technology."],"heading":""}]}}]},"company_name":"oracle corporation","crawled_timestamp":"1505745904905"}};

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


// function createStratergy(data){
//   $('.right_sec').show();
//   $('.strategy_sect').show();
//   $('.right_sec').show();

//     html = '';
//     for(var row in data){
//         if(row == 0){
//             html += '<div class="item active">';
//         } else{
//             html += '<div class="item">';
//         }

//                 html += '<div class="slideSec">';
//                         html += '<div class="slideSec-title">'+data[row].text;
//                         html += '<div class="like-btn" style="margin-right:10%;" ><a href="" class="up-btn"  style="color: azure;" data-value="strategy" data-key="'+data[row].text+'" data-toggle="modal" data-target="#feedback_modal"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" style="color: azure;" class="down-btn" data-value="strategy" data-key="'+data[row].text+'" data-toggle="modal" data-target="#feedback_modal"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
//                         html += '</div> <!--/slideSec-title-->';
//                         html +=	'<div class="slideSec-inner">';
//                         //html += '<p>'+data[row].subtext.sub_heading+'</p>';
//                         html += '<ul class="swot-parent slideSec-parent">';
//                     for(var sub_row in data[row].subtext.subtext){

//                             html += '<li>'+data[row].subtext.subtext[sub_row].heading;
//                                     var list = data[row].subtext.subtext[sub_row].subtext;
//                                     html += '<ul class="swot-child">';
//                                     for(var line in list){
//                                         html += '<li>'+list[line]+'</li>';
//                                     }
//                                     html +=	'</ul>';
//                                 html += '</li>';
//                     }
//                         html += '</ul>';


//                 html += '</div> <!--/slideSec-inner-->';
//             html += '</div> <!--/slideSec-->';
//         html += '</div> <!--/item-->';
//     }

//     $('#stratergy_div').html(html);

// }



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
        console.log("ydata, xdata", row, ydata, xdata, cnt, type, text)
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

function createSvg(divId, height, width){
  var svg_html = '<svg id="'+divId+'_svg" style="height:'+height+'; width:'+width+'px" ></svg>';
  $("#"+divId).append(svg_html);
}



function createICTchart(type, data, title)
{

//     var colors = Highcharts.getOptions().colors;
//     var browserData = [];
//     var dataLen = data.length;
//     var total = "";
//     var main_title = '';
//     for (i = 0; i < dataLen; i += 1) {
//     if(data[i].name && data[i].name == "Total ICT Expenditure"){
//         total =  data[i].y;
//         main_title = data[i].name;
//         continue;
//     }
//     if(data[i].name == "Technology(product)vendors(direct)")
//     {
//         data[i].name = "Technology(product) vendors(direct)";
//     }
//     var gtitle = ''
//     if(type == 'byFunction'){
//         gtitle = "Expenditure By Function";
//     } else if(type == 'byChannel'){
//         gtitle = "Expenditure By Channel";
//     }else if(type == 'bySegment'){
//         gtitle = "Expenditure By Segment";
//     }

//     // add browser data
//     if (type == "bySegment") {
//         browserData.push({
//             name: data[i].name,
//             y: parseFloat(data[i].value),
//             color: colors[i]
//         });
//     }else{
//         browserData.push({
//             name: data[i].name,
//             y: parseFloat(data[i].y),
//             color: colors[i]
//         });
//     }


// }

// // Create the chart
// Highcharts.chart({


//     chart: {
//         renderTo:type,
//         type: 'pie',
//         height:500,
//         spacing: [20,20,20,20],


//     },

//     legend:{
//         enabled:false
//     },

//     title: {
//         text:gtitle,
//         margin: 1


//     },

//     yAxis: {
//         title: {
//             text: ''
//         }
//     },
//     plotOptions: {
//         pie: {
//             allowPointSelect: true,
//             shadow: false,
//             center: ['50%', '50%']
//         },
//          point: {
//                     events: {
//                         mouseOver: function(event) {
//                             this.slice(true);
//                         },
//                         mouseOut: function(event) {
//                             this.slice(false);
//                         }
//                     }
//          }
//     },
//     tooltip: {
//     formatter: function() {
//         return '</b><b>' + this.y + '%</b>';

//     }
// },
//      credits: {
//         enabled: false
//     },
//     series: [{

//         name: '',
//         data: browserData,
//         size: '50%',
//         innerSize: '50%',
//         dataLabels: {
//             enabled: true,
//             style: {
//                 width: '100px'
//             },
//         },
//         showInLegend: true





//     }]
// },function(chart) { // on complete
//         var textX = chart.plotLeft + (chart.plotWidth  * 0.5);
//         var textY = chart.plotTop  + (chart.plotHeight * 0.5);



//         var span = '<span id="pieChartInfoText_'+type+'" style="position:absolute; text-align:center; padding-left: 10px;">';
//         span += '<span style="font-size: 13px;text-align:center;">'+total+'</span><br>';
//         span += '<span style="font-size: 13px; text-align:centre;">'+main_title+'</span>';
//         span += '</span>';
//         $('.highcharts-legend').remove();
//         $("#addText_"+type).html(span);
//         span = $('#pieChartInfoText_'+type);
//         //if(type == "byFunction"){
//             span.css('left', textX + (span.width() * -0.65));
//             span.css('top', textY + (span.height() * 2.3));
//         //} else{
//             //span.css('left', (textX + (span.width() ))*1.44);
//             //span.css('top', textY + (span.height() * 0.1));
//         //}



//     });


    $('.right_sec').show();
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
    } else if(type == 'byFunction'){
        gtitle = "Expenditure By Function";
    } else {
        gtitle = "Expenditure By Channel";
    }
    $('#'+type).html("");
    $('#'+type).append('<h4>'+gtitle+'</h4>');
    createSvg(type, '280px', act_width);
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

  console.log(treeData);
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


      // var bnt_div = nodeEnter.append("div").attr("class","like-btn").attr("text","sample")
      // .attr("y", function(d) {
      //   return d.children  || d._children ? 20 : 20;
      // })
      // .attr("dy", function(d){
      //     return d.children  || d._children ? -5 : 0;
      // });
      // bnt_div.append("a").attr("class","up-btn")
      // .attr("data-type","key_poeple").attr("data-key",function(d){
      //   return d.fullName;
      // })
      // .append("i").attr("class","fa fa-thumbs-up fa-lg")
      // .attr("title","Like");
      //nodeEnter.append("text")
      //  .attr("x", function(d) {
      //    return d.children || d._children ? -35 : 55;
      //  })
      //  .attr("dy", "0")
      //  .attr("text-anchor", function(d) {
      //    return d.children || d._children ? "end" : "start";
      //  })
      //  .text(function(d) {
      //    return d.title;
      //  })
      //  .style("fill-opacity", 1);
      //nodeEnter.append("text")
      //  .attr("x", function(d) {
      //    return d.children || d._children ? -35 : 55;
      //  })
      //  .attr("dy", "15")
      //  .attr("text-anchor", function(d) {
      //    return d.children  || d._children ? "end" : "start";
      //  })
      //  .text(function(d) {
      //    return  d.department ? "(" + d.department + ")" : "";
      //  })
      //
      //  .style("fill-opacity", 1);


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
//     var color = '';
//     if(type == 'annual'){
//         color = '';
//     } else {
//         color = '#48C9B0';
//     }
//     var chart = new Highcharts.Chart({
//     chart: {
//         renderTo: type+'_'+cnt,
//         type: 'column',
//         height: 300,
//         options3d: {
//             enabled: true,
//             alpha: 10,
//             beta: 15,
//             depth: 50,
//             viewDistance: 25
//         }
//     },
//     tooltip: {
//     formatter: function() {
//         return '<b>' + this.x + '</b><br><b>' + this.y + ' million US$</b>';

//     }
// },
//     legend:{
//         enabled: false
//     },
//     title: {
//         text: text,
//          style: {

//             fontWeight: 'bold',
//             fontSize:"10px"
//         }
//     },
//     xAxis: {
//         categories: xdata,

//     },
//     yAxis: {
//         title: 'test'
//     },
//     credits: {
//         enabled: false
//     },
//     subtitle: {
//         text: ''
//     },
//     plotOptions: {
//         column: {
//             depth: 25
//         }
//     },
//     series: [{
//         data: ydata,
//         color: color
//     }]
// });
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
    createSvg(type+'_'+cnt, '350px', width);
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
    console.log("datta",data);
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
