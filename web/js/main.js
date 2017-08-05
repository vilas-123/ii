var serverIp = '';
var serverPort = '';
var username = '';
var bot_id_name = "";

var comapny_name  = '';
var people_tab="";
$.ajax({
    type: 'GET',
    url: '../ui_config.json',
    dataType: 'json',
    success: function(config) {
        serverIp = config.serverip;
        serverPort = config.serverport;
        username = config.bot_name;
    },
    async: false
});
console.log("serverIp", serverPort)
var serverUrl = "http://" + serverIp + ":" + serverPort;
var socket = io.connect(serverUrl);

var stats = {status: false, nlpbot: 0, bot: 0};
var myId = '';

var req = new XMLHttpRequest();
req.open('GET', document.location, false);
req.send(null);
var headers = req.getAllResponseHeaders().toLowerCase();
var remote_ip = "default-user";
if (headers.split("\n").length > 4) {
    console.log(headers)
    remote_ip = headers.split("\n")[4].replace("access-control-allow-origin: ", "").trim().split(":");
    remote_ip = remote_ip[remote_ip.length -1];
    console.log(remote_ip)
}

 // swapnilg overview

function tabFeedbackBtn(tab_name, not_empty_data) {

    var map_dct_tab_sec= {
            "overview" : "sec1", "finance" : "sec2", "swot" : "sec3",
            "strategy" : "sec4", "ict" : "sec5", "people" : "sec6",
            "development" : "sec7", "geographical_presence" : "sec8", "client_relations" : "sec9"
    }
    var map_dct_tab = {
            "overview" : "overview", "finance" : "finance", "swot" : "swot",
            "strategy" : "strategy", "ict" : "ict", "people" : "people",
            "development" : "recent_development", "geographical_presence" : "geographical_presence", "client_relations" : "client_relation"

        }

    var sec_name = map_dct_tab_sec[tab_name];
    var tab_orig_name = map_dct_tab[tab_name]

    var fdbkbtn_html = "<input type ='button' class='tabfeedback_btn' id = "+map_dct_tab[tab_name]+" data-val = "+tab_orig_name+" data-type = 'btn_feedback'  value='Send Feedback'>"

    var class_sec = ".class_" + sec_name;

        $(class_sec).html("")
        $(class_sec).html('<a style="float:right;">'+fdbkbtn_html+'</a>')


      if(!not_empty_data){
        $(class_sec).siblings().hide();
        var er_html = '<div class="alert alert-danger alert-dismissible" role="alert"><span>Data Not Found.</span></div>';
        $(class_sec).append(er_html);
      }




}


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

function setSource(sec, source){
    if(checkObject(source)){
      var html = '';
      for (var i = 0; i < source.length; i++) {
          html += '<a class="" href="'+source[i]+'" target="_blank">'+source[i]+'</a><br>';
      }
        $('#'+sec+' .source').show();
          $('#'+sec+' .source').show();


        var a_tag = $('#'+sec+' .source .source-span');

        a_tag.html(html);
    }

}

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

    function overview(table_json) {


        //table_json = {"company_data":{"partners":[],"overview":{"website":"www.citrix.com","summarized_description":"(Citrix) is a provider of virtualization, networking and cloud infrastructure solutions. Its solutions include workspaces services, delivery networking products, communications cloud and workflow cloud products. The company markets and licenses its products directly to customers, over the web, and through system integrators in addition to value-added resellers, value-added distributors, OEMs and service providers.","description":"Citrix Systems, Inc. (Citrix) is a provider of virtualization, networking and cloud infrastructure solutions. It undertakes the designing, development and marketing of technology solutions that enable information technology (IT), services to be securely delivered on demand. Its solutions include workspaces services, delivery networking products, communications cloud and workflow cloud products. The company markets and licenses its products directly to customers, over the web, and through system integrators in addition to value-added resellers, value-added distributors, OEMs and service providers. The company, along with its subsidiaries and representative offices, operates in Americas, Europe, the Middle East and Africa; and Asia-Pacific. Citrix is headquartered in Fort Lauderdale, Florida, the US.","founder":"Ed Iacobucci","employees":"9,600","headquarter":"Fort Lauderdale, United States Of America","founded":"1989","address":"851 West Cypress Creek Road, Fort Lauderdale, United States Of America, 33309","geographic_presence":"Located in Hong Kong, India, Switzerland, United States of America","industry_type":"","class":"Public"},"segments":"","clients":[],"sources":["http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329","http://en.wikipedia.org/?curid=309948"],"products":["application delivery industry, virtualization software (daas), saas, cloud, and networking"],"owner":[],"key_financials":{"total_assets":"us$5,481.438 million (2015)","revenue":"3,418","operating_income":"us$350.085 million (2015)","gross_profit":"","fiscal_year_end":"December","net_income":""},"key_insights":""},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"company_data":{"partners":[],"founder":[],"source_link":[""],"segments":"","clients":[],"sources":["https://intelligence.kable.co.uk","https://en.wikipedia.org/"],"products":[],"overview":{"website":{"downvote":0,"upvote":0,"source_name":"","source_link":"","id":"1","net_result":0},"summarized_description":{"downvote":0,"upvote":0,"id":"3","net_result":0,"source_name":"","source_link":""},"description":{"id":"5","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""},"employees":{"id":"7","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""},"headquarter":{"id":"8","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""},"founded":{"id":"10","net_result":0,"downvote":0,"upvote":20,"source_name":"","source_link":""},"address":{"id":"12","downvote":0,"upvote":0,"net_result":0,"source_name":"","source_link":""},"geographic_presence":{"downvote":0,"upvote":0,"id":"13","net_result":0,"source_name":"","source_link":""},"industry_type":{"downvote":0,"upvote":0,"id":"14","net_result":0,"source_name":"","source_link":""},"class":{"net_result":0,"downvote":0,"id":"15","upvote":-5,"source_name":"","source_link":""}},"owner":[],"key_financials":{"total_assets":"","revenue":"37,047","operating_income":"","gross_profit":"","fiscal_year_end":"May","net_income":""},"key_insights":""},"company_name":"oracle"}}
        var overview_data = table_json;
        if(!checkObject(table_json)) return; //return if no data

        var table_html = '';
        var btn_html = '<div class="like-btn"><a href="" class="up-btn" data-value="company_overview"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="company_overview"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
        if(checkObject(table_json.source_link)){
            setSource('sec1',table_json.source_link);
        }
        if(checkObject(table_json.overview)) {

          for(var key in table_json.overview){
              if (table_json.overview[key] && table_json.overview[key] !== '' && table_json.overview[key].length > 0){
                  btn_html = '<div class="like-btn"><a href="" class="up-btn" data-value="company_overview" data-key="'+key+'"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="company_overview" data-key="'+key+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                  if(key == "description"){
                      if(table_json.overview['summarized_description'] !== ''){

                          table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center" style="cursor: pointer;text-align: justify;" data-toggle="popover" title="'+heading_processor(key.toString())+'" data-content="'+table_json.overview[key]+'" >'+ table_json.overview['summarized_description'] + btn_html +'</td></tr>';
                      }
                      else{
                          table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ table_json.overview[key] + btn_html +'</td></tr>';
                      }
                  }else if(key != "summarized_description"){

                      if(key == 'website')
                      {
                          var link = '<a href="http://'+table_json.overview[key]+'" >'+table_json.overview[key]+'</a>';
                          table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ link + btn_html + '</td></tr>';
                      } else {
                          table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ table_json.overview[key] + btn_html +'</td></tr>';
                      }

                  }
              }
          }
              if (table_html.length > 0) {
                  final_html = '<table><tbody>' + table_html + '</tbody></table>';
                  $("#overview_table").html(final_html);
                  $('[data-toggle="popover"]').popover({
                      placement : 'bottom',
                      trigger : 'hover',
                      container: 'body'
                  });
              }

        }




    } // overview end


    function createClientRelation(table_json) {

        var table_html = '';
        for(var key in table_json){
            if (table_json[key] !== ''){

               table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ table_json[key] +'</td></tr>';
            }
        }
        var final_html = '<table><tbody>' + table_html + '</tbody></table>';
        $("#client_table").html(final_html);


    } // client relation end

    // swot analysis
    function swot(swot_json) {

        //swot_json = {"company_data":{"source_link":["http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329"],"summary":"Citrix Systems, Inc. (Citrix) is a provider of virtualization, networking and cloud infrastructure solutions. It undertakes the designing, development and marketing of technology solutions that enable information technology (IT), services to be securely delivered on demand. The company extensive sales channel partners, research and development activities and technology alliances are its strengths, while patent infringement concerns could be cause for concern. The company could benefit from strategic acquisitions, growing cloud computing markets and strategic initiatives. Nevertheless, its performance could be affected by competitive environment, rapid technological changes and foreign exchange risks.","swot":{"weaknesses_summarized":[{"Description":"The company was involved in patent infringement litigations with some of Digital Verifications Systems, Collaborative Agreements, Xanthus Data Technologies and Clouding Corp among others.","Sequence":"2","Type":"Weaknesses","Id":"284161","Title":"Patent Infringement Concerns"}],"opportunities_summarized":[{"Description":"In January, the company acquired Unidesk, technological company.","Sequence":"1","Type":"Opportunities","Id":"284162","Title":"Strategic Acquisitions"},{"Description":"In May, the company announced the expansion of its strategic partnership with Microsoft, to help businesses embrace digital transformation with cloud and mobility.In February 2016, the company entered into Citrix Service Providers (CSP) agreement with Cloud DC Inc., a cloud company.","Sequence":"1","Type":"Opportunities","Id":"284164","Title":"Growth initiatives"},{"Description":"In terms of variants of cloud, Software-as-a-Service (SaaS) is projected to remain the most popular cloud computing solution among enterprises with 56.9% of the market share by 2020, followed by Infrastructure-as-a-Service (IaaS) and Platform-as-a-Service (PaaS) with 24.8% and 18.3% market share, respectively.","Sequence":"4","Type":"Opportunities","Id":"284163","Title":"Cloud Computing Markets "}],"strengths_summarized":[{"Description":"The company markets and licenses its products and services through multi-channels worldwide.","Sequence":"2","Type":"Strengths","Id":"284158","Title":"Extensive Sales Channel Partners "},{"Description":"Citrix research and development (R&D) activities focuses on the development of new products and core technologies and also to enhance the performance, functionality, reliability and flexibility of its solutions. In FY2016, the company incurred expenditure of US$489.2 million on its R&D activities, which accounted for 14.5% of the company’s total revenue. The company software development teams expertise spans across extensible markup language based software development, multi-tier web-based application development and deployment, SSL secure access, hypervisor technologies, networking technologies, VoIP based audio technology, web-based video technology and building SaaS. Such strong focus on R&D enabled the company to develop technologies such as Citrix HDX, Citrix Smart Access, NetScaler Software packet engine, NetScalern Core Technology, Xen Mobile, Citrix Internet Overlay Platform, Citrix PST/VoIP bridge and HD faces in GoToMeeting, GoTo Webinar and GoToTraining. ","Sequence":"2","Type":"Strengths","Id":"284159","Title":"Research and Development"},{"Description":"Strong partnerships and alliances such as these facilitate the company in developing and offering critical end-use solutions.","Sequence":"2","Type":"Strengths","Id":"284160","Title":"Technology Alliances "}],"weaknesses":[{"Title":"Patent Infringement Concerns","Id":"284161","Type":"Weaknesses","Description":"Citrix was involved in patent infringement issues, which led to litigations. Lawsuits, including regulatory actions and patent infringement issues, may lead to adverse verdicts and recovery of large and indeterminate amounts or otherwise limit its operations.  The company was involved in patent infringement litigations with some of Digital Verifications Systems, Collaborative Agreements, Xanthus Data Technologies and Clouding Corp among others.  In May 2016, Digital Verification Systems filed a patent infringement lawsuit against Citrix for infringement of U.S. Patent No. 9,054,860. Patent infringement litigations are expensive to defend and can result in the award of damages and injunctions that could prevent the manufacture and sale of products or force the company to make royalty payments in order to continue selling the affected products.","Sequence":"2"}],"threats_summarized":[{"Description":"In mobility application market, the company faces competition from Adobe Connect, Cisco, WebEx, TeamViewer, Microsoft Lync and Skype, BlueJeans, AT&T, BT, Intercall, PGi, RingCentral, Verizon and Vonage.","Sequence":"4","Type":"Threats","Id":"284165","Title":"Competitive Environment"},{"Description":"To minimize risks from currency fluctuations, the company could involve in foreign exchange hedging activities by entering into foreign exchange forward contracts.","Sequence":"5","Type":"Threats","Id":"284167","Title":"Foreign Exchange Risks"},{"Description":"The technology market is subject to rapid changes, and to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and increase its sales, the company needs to adapt to the rapidly changing business environment.","Sequence":"6","Type":"Threats","Id":"284166","Title":"Technological Changes"},{"Description":"The company operates in an industry, where security and privacy of the information used in the transactions is major to the provision of services. The firm employs information security and forensics firms and advanced technologies to address issues related to the processing system security. Any unauthorized access to its processing system may adversely affect the company's business and lead to the loss of clients.","Sequence":"8","Type":"Threats","Id":"340568","Title":"Breach of Privacy and Security"}],"opportunities":[{"Title":"Strategic Acquisitions","Id":"284162","Type":"Opportunities","Description":"Citrix continues to view acquisitions as a major part of its growth strategy. These acquisitions are intended to augment growth, expand its business with new technologies and products, and enhance its geographical reach. In September, the company announced the acquisition of Norskale, a privately held user environment management company. This could help the company to serve mobility solutions for end users. In January 2016, the company acquired Comtrade’s management packs for Microsoft System Center Operations Manager from Comtrade Systems Software & Tools (Comtrade), a provider of IT infrastructure and application management and monitoring solutions. In January, the company acquired Unidesk, technological company. This could enable the company to grow its solution,.","Sequence":"1"},{"Title":"Growth initiatives","Id":"284164","Type":"Opportunities","Description":"The company implemented certain strategic initiatives aimed at enhancing business operations. The partnership could help the company to meet the requirements of the modern workforce with application and desktop virtualization in the cloud, network delivery and enterprise mobility management In August 2016, Citrix introduced NetScaler CPX Express, a free developer version of NetScaler CPX, that delivers a battle-tested load balancer for microservices app developers. In May, the company announced the expansion of its strategic partnership with Microsoft, to help businesses embrace digital transformation with cloud and mobility.In February 2016, the company entered into Citrix Service Providers (CSP) agreement with Cloud DC Inc., a cloud company. Through this agreement Cloud DC will be a distributor of Citrix licensing. The company expanded its partnership with Microsoft, a technology based company that develops, licenses, and supports software products, services, and devices. ","Sequence":"1"},{"Title":"Cloud Computing Markets ","Id":"284163","Type":"Opportunities","Description":"Cloud-based operations enable enterprises to scale their operations instantly, handle demand fluctuations, and access systems and services over a variety of devices at a lower cost. According to in-house research, the global cloud computing market is expected to grow at a CAGR of 35.1% to reach US$297.2 billion by 2020 from US$66.0 billion in 2015. During the forecast period, public cloud is expected to attract the major share of investments from enterprises with a market share of 58.4%, followed by private cloud (27%) and hybrid cloud (14.6%). In terms of variants of cloud, Software-as-a-Service (SaaS) is projected to remain the most popular cloud computing solution among enterprises with 56.9% of the market share by 2020, followed by Infrastructure-as-a-Service (IaaS) and Platform-as-a-Service (PaaS) with 24.8% and 18.3% market share, respectively. North America is expected to account for 60.3% market share, followed by Europe (20.6%), Asia-Pacific (13.5%), Central and Latin America (4.2%), and the Middle East and Africa (1.4%) during the forecast period. Citrix’s mobility business unit comprises communication cloud and workflow cloud products. ","Sequence":"4"}],"threats":[{"Title":"Competitive Environment","Id":"284165","Type":"Threats","Description":"Though Citrix is one of the leading market players, it faces intense competition from many large and small firms both in the domestic as well as in the international market. Since many of its competitors have a longer operating history, greater brand recognition, established customer and supplier relationships and greater financial resources, it could become difficult for the company to compete with them. Its Windows App Delivery solutions face competition from VMware’s Horizon View product. Its enterprise mobility management product line XenMobile faces competition from VMware, MobileIron,B BlackBerry and others. Citrix delivery networking product NetScaler faces competition from F5 Networks, Inc., Radware and A10 networks. In mobility application market, the company faces competition from Adobe Connect, Cisco, WebEx, TeamViewer, Microsoft Lync and Skype, BlueJeans, AT&T, BT, Intercall, PGi, RingCentral, Verizon and Vonage.  Intense competition could pose challenges to the company. Failure in handling such competition could adversely affect its financial performance and market position.","Sequence":"4"},{"Title":"Foreign Exchange Risks","Id":"284167","Type":"Threats","Description":"Citrix operates in many parts of the world and is exposed to fluctuations in foreign exchange rates. The company reports financials in the US dollar and therefore its revenue is exposed to volatility of the US dollar against other functional currencies. The company denominated its revenues in other currencies such as Australian dollar, Brazilian Real, British Pounds, Canadian dollars, Chinese renminbi, Danish Krone, Euro, Hong Kong dollars, Indian rupees, Japanese yen, Singapore dollars and Swiss francs. Major elements exposed to exchange rate risks include the company’s investments in overseas subsidiaries and affiliates and monetary assets and liabilities arising from business transactions in foreign currencies. To minimize risks from currency fluctuations, the company could involve in foreign exchange hedging activities by entering into foreign exchange forward contracts. However, there could be no assurance that such hedging activities or measures would limit the impact of movements in exchange rates on the company’s results of operations.","Sequence":"5"},{"Title":"Technological Changes","Id":"284166","Type":"Threats","Description":"The technology market is subject to rapid changes, and to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and increase its sales, the company needs to adapt to the rapidly changing business environment.","Sequence":"6"},{"Title":"Breach of Privacy and Security","Id":"340568","Type":"Threats","Description":"The company operates in an industry, where security and privacy of the information used in the transactions is major to the provision of services. The firm employs information security and forensics firms and advanced technologies to address issues related to the processing system security. Any unauthorized access to its processing system may adversely affect the company's business and lead to the loss of clients.","Sequence":"8"}],"strengths":[{"Title":"Extensive Sales Channel Partners ","Id":"284158","Type":"Strengths","Description":"The company markets and licenses its products and services through multi-channels worldwide. Its products and services are marketed and licensed through multi-channels such as value added resellers (VARs), system integrators (SIs), channel distributors, independent software vendors (ISVs), original equipment manufacturers (OEMs), and websites. The company’s SI partners include Accenture, Capgemini, Computer Science Corporation, Dimension Data, Fujitsu, Hewlett Packard, IBM Global Service and Wipro among others. Its ISV program has strong representation in targeted industries including telecommunications, healthcare, and financial services. Its channel partners include Microsoft, Epic Systems Corporation, SAP AG, ESRI, McKesson Corporation, Cerner Corporation, Oracle Corporation, and Siemens Medical Health Solutions, among many others. Also, it has multi-channel distribution agreement with Ingram Micro. Extensive channel network helps the company to serve various enterprises and hundreds of thousands of small businesses worldwide.","Sequence":"2"},{"Title":"Research and Development","Id":"284159","Type":"Strengths","Description":"Citrix research and development (R&D) activities focuses on the development of new products and core technologies and also to enhance the performance, functionality, reliability and flexibility of its solutions. In FY2016, the company incurred expenditure of US$489.2 million on its R&D activities, which accounted for 14.5% of the company’s total revenue. The company software development teams expertise spans across extensible markup language based software development, multi-tier web-based application development and deployment, SSL secure access, hypervisor technologies, networking technologies, VoIP based audio technology, web-based video technology and building SaaS. Such strong focus on R&D enabled the company to develop technologies such as Citrix HDX, Citrix Smart Access, NetScaler Software packet engine, NetScalern Core Technology, Xen Mobile, Citrix Internet Overlay Platform, Citrix PST/VoIP bridge and HD faces in GoToMeeting, GoTo Webinar and GoToTraining. ","Sequence":"2"},{"Title":"Technology Alliances ","Id":"284160","Type":"Strengths","Description":"Citrix has strong alliances with various companies globally in developing robust products and solutions. It signed partnership agreements with the players such as Microsoft, Google and Intel. The company also has alliances with Hewlett-Packard Company, Dell, IBM and Fujitsu which offer workspace services solutions and delivery networking products.  To complement its offerings, the company entered into partnership with companies such as SAP, Samsung, Nutanix and NVIDIA. Through Citrix Ready program, the company has verified over 27,000 products that work with Citrix technologies. Strong partnerships and alliances such as these facilitate the company in developing and offering critical end-use solutions.","Sequence":"2"}]}},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"company_data":{"source_link":["https://intelligence.kable.co.uk"],"summary":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"swot":{"weaknesses_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"opportunities_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"strengths_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"weaknesses":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"threats_summarized":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"opportunities":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"threats":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0},"strengths":{"downvote":0,"source_link":"https://intelligence.kable.co.uk","source_name":"kable","upvote":0}}},"company_name":"oracle"}};
        swot_html = '';
        for1_html = '';
        var org_data = {};
        var swot_data = {};
        if(swot_json.company_data.source_link){
            setSource('sec3',swot_json.company_data.source_link);
        }
        if (checkObject(swot_json.company_data) && checkObject(swot_json.company_data.swot)) {
          swot_data = swot_json;
          swot_json = swot_json.company_data;
          for(var key in swot_json.swot){
              if (swot_json.swot[key] && swot_json.swot[key] !== "") {

              if(key.indexOf("summarize") === -1){
                  org_data[key] = swot_json.swot[key];
                  continue;
              }
              for1_html = swotHtml(swot_json.swot[key]);
              var div_key = key.split("_")[0];
              $("#" + div_key).html(for1_html);
          }
          }
          localStorage.setItem('swot',JSON.stringify(swot_json.swot));


        }

        $(".readmore-limit").niceScroll();

    }
    function swotHtml(swot){
        var for2_html = '';
        var for1_html = '';
        for(var values in swot){
            if(swot[values].Title && swot[values].Description){
                for1_html += '<li>'+ swot[values].Title +'<ul class="swot-child"><li>'+ swot[values].Description +'</li></ul></li>';
            }
        }
        for2_html += '<ul class="swot-parent">' + for1_html + '</ul>';

        return for2_html;
    }

    function getParameterByName(name, url) {
        if (!url) {
          url = window.location.href;
        }
        name = name.replace(/[\[\]]/g, "\\$&");
        var regex = new RegExp("[?&]" + name + "(=([^&#]*)|&|#|$)"),
            results = regex.exec(url);
        if (!results) return null;
        if (!results[2]) return '';
        return decodeURIComponent(results[2].replace(/\+/g, " "));
    }



socket.on('connect', function(){
    var timestmp = new Date().getHours();
     console.log("connect")
    socket.emit('authenticate', {token: username , timestamp : timestmp});
    initial_flag = 1;
});



socket.on('disc_count', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
});

socket.on('reconnect', function() { //reconnect event
    //socket.emit('authenticate', {token: username , initial_flag : initial_flag });
});

socket.on('cli_connected', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
});

socket.on('resp_company', function(data) { //connected event
    console.log(data,"for mssssggg");
    if(data && data.length > 0){
        companySuggetions(data);

    }
    else{
        showAlert("<strong>Warning!</strong>&nbsp;No company name matched with your query, Please try again.");
        clearData();
    }
    $('#search_bar').removeClass('loading');
    $('#search_bar').prop('disabled',false);
    $('#search_button').show();
    $('#search_bar').attr('data-com_id',"");

});


socket.on('tata_not_found_to_ui', function(data) { //connected event
     $('.loader').hide();
     clearData();
    showAlert("<strong>No Data Found.<strong>");
});

function showAlert(msg){

    $('#msg').html(msg);
    $('.alert').fadeIn("slow");
    setTimeout(function(){
        $('.alert').fadeOut();
    },3000);
}

function enableTabs(tab,sec)
{
    $('#'+tab).removeClass('disabled');
    $('#'+tab+' a').attr('data-toggle','tab');
    if($('#'+tab).siblings(':not(.active)').length === 8){
        console.log("first tab",tab);
        $('#'+tab+' a').click();
    }
}

socket.on("tata_overview_to_ui", function(tata_overview){
    console.log(" overview ui", tata_overview);
    if(checkObject(tata_overview) && checkObject(tata_overview.company_data))
    {
        localStorage.setItem('company_overview',JSON.stringify(tata_overview));
        overview(tata_overview.company_data);
        tabFeedbackBtn("overview", true)
        setTimeout(function(){
            $('.loader').hide();
        },1000);
        enableTabs('overview','sec1');

    }else{
        enableTabs('overview','sec1');
        tabFeedbackBtn("overview", false)
    }

});


socket.on("tata_autocomplete", function(data){
    console.log(" auto company names", data);


});
function teststartegy() {
  var tata_strategy ={};
  tata_strategy['strategy_data'] = {"company_data":{"source":"https://www.sec.gov/Archives/edgar/data/877890/000087789016000184/ctxs12-31x201510xk.htm","data":[{"text":"Business","subtext":{"sub_heading":"Research And Development and Sales, Marketing And Services","subtext":[{"subtext":["We solicit extensive feedback concerning product development from customers, both directly from and indirectly through our channel distributors.","We believe that our software development teams and core technologies represent a significant competitive advantage for us.","Included in each of the business unit software development teams are individuals focused on research activities that include prototyping ways to integrate emerging technologies and standards into our product offerings, such as emerging Web services technologies, management standards and Microsoft's newest technologies.","Many groups within the software development teams have expertise in Extensible Markup Language, or XML, based software development, integration of acquired technology, multitier Webbased application development and deployment, SSL secure access, hypervisor technologies, cloud technologies, networking technologies, VoIPbased audio technology, Webbased video technology and building SaaS."],"heading":"Research And Development"},{"subtext":["We market and license our products and services through multiple channels worldwide, including selling through resellers and direct over the Web.","Our partner community comprises thousands of valueadded resellers known as Citrix Solution Advisors, VADs, cloud service providers, SIs, Independent Software Vendors, or ISVs and OEMs.","Distribution channels are managed by our worldwide sales and services organization.","Partners receive training and certification opportunities to support our portfolio of products, solutions and services."],"heading":"Sales, Marketing And Services"}]}},{"text":"Business Continued","subtext":{"sub_heading":"Competition","subtext":[{"subtext":["We sell our products in intensely competitive markets.","Some of our competitors and potential competitors have significantly greater financial, technical, sales and marketing and other resources than we do.","As the markets for our products and services continue to develop, additional companies, including those with significant market presence in the computer appliances, software and networking industries, could enter the markets in which we compete and further intensify competition.","In addition, we believe price competition could become a more significant competitive factor in the future."],"heading":"Competition"}]}}]},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"Business":{"id":"7","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""},"Business Continued":{"id":"7","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""}}};

  if(tata_strategy && tata_strategy.strategy_data && tata_strategy.strategy_data.company_data.source){
      setSource('sec4',tata_strategy.strategy_data.company_data.source);
  }
  if(tata_strategy && tata_strategy.strategy_data && tata_strategy.strategy_data.company_data){
      localStorage.setItem('strategy',JSON.stringify(tata_strategy.strategy_data));
      createStratergy(tata_strategy.strategy_data.company_data.data);

      setTimeout(function(){
      $('.loader').hide();
  },1000);
      enableTabs('strategy','sec4');
  }
}

socket.on("tata_strategy_to_ui", function(tata_strategy){
    console.log("ui-----------strategy", tata_strategy);
    if(tata_strategy && checkObject(tata_strategy.strategy_data) && checkObject(tata_strategy.strategy_data.company_data.source_link)){
        setSource('sec4',tata_strategy.strategy_data.company_data.source_link);
    }
    if(tata_strategy && checkObject(tata_strategy.strategy_data) && checkObject(tata_strategy.strategy_data.company_data)){
        tabFeedbackBtn("strategy", true)
        localStorage.setItem('strategy',JSON.stringify(tata_strategy.strategy_data));
        createStratergy(tata_strategy.strategy_data.company_data.data);

        setTimeout(function(){
        $('.loader').hide();
    },1000);
        enableTabs('strategy','sec4');
    } else{
        enableTabs('strategy','sec4');
        tabFeedbackBtn("strategy", false)
    }

});

socket.on("tata_swot_to_ui", function(tata_swot){
    console.log("tata_swot.swot_data::: ", tata_swot);
    if(tata_swot && tata_swot.swot_data){
        tabFeedbackBtn("swot", true)
        localStorage.setItem('swot_data',JSON.stringify(tata_swot));
        swot(tata_swot.swot_data);
        enableTabs('swot','sec3');
        setTimeout(function(){
        $('.loader').hide();
    },1000);
    }else{
        enableTabs('swot','sec3');
        tabFeedbackBtn("swot", false)
    }
});

socket.on("tata_finance_to_ui", function(tata_finance){
    console.log("tata_finance.finance_data::: ", tata_finance);
    if(checkObject(tata_finance) && checkObject(tata_finance.finance)){
      console.log("finance inner");
        tabFeedbackBtn("finance", true)
        finance(tata_finance.finance);
        localStorage.setItem('financial_overview',JSON.stringify(tata_finance.finance));
        setTimeout(function(){
        $('.loader').hide();
    },1000);
        enableTabs('finance','sec2');
    }else{
        enableTabs('finance','sec2');
        tabFeedbackBtn("finance", false)
    }
});

function testIct(){
  var ict_data = {};
  ict_data["ict_data"] = {"company_data":{"byFunction":[{"y":"12.04","name":"Communications"},{"y":"18.07","name":"Data centre"},{"y":"14.18","name":"Applications"},{"y":"0.8","name":"Total ICT Expenditure"},{"y":"11.93","name":"Management"},{"y":"15.13","name":"Network"},{"y":"13.88","name":"End-user computing"},{"y":"14.77","name":"Service desk"}],"bySegment":{"Consulting":{"subSegment":[{"name":"Systems planning & design consulting","value":"0.03"},{"name":"Disaster recovery & business continuity planning","value":"0.03"},{"name":"Training, education, and other consulting","value":"0.03"}],"value":"0.09"},"Hardware":{"subSegment":[{"name":"Infrastructure as a service","value":"0.01"},{"name":"Security","value":"0.02"},{"name":"Peripherals","value":"0.01"},{"name":"Network & communications","value":"0.02"},{"name":"Desktops/laptops/thin clients","value":"0.02"},{"name":"Servers","value":"0.02"},{"name":"Mobile devices","value":"0.02"},{"name":"Storage","value":"0.01"}],"value":"0.14"},"IT services":{"subSegment":[{"name":"Desktop services & user support","value":"0.02"},{"name":"Storage services","value":"0.02"},{"name":"Systems integration","value":"0.01"},{"name":"Other","value":"0.01"},{"name":"Hosting & data centre services","value":"0.02"},{"name":"Application services","value":"0.02"},{"name":"Security & privacy services","value":"0.02"}],"value":"0.12"},"Other":{"subSegment":[],"value":"0.06"},"Communications services":{"subSegment":[{"name":"Broadband","value":"0.02"},{"name":"Other","value":"0.003461"},{"name":"Network services","value":"0.02"},{"name":"Mobile data","value":"0.01"},{"name":"Fixed voice","value":"0.01"},{"name":"Conferencing services","value":"0.02"},{"name":"SD-WAN","value":"0.01"},{"name":"Mobile voice","value":"0.01"},{"name":"Managed & hosted IP PBX","value":"0.01"}],"value":"0.11"},"Software":{"subSegment":[{"name":"Software infrastructure","value":"0.02"},{"name":"Other","value":"0.01"},{"name":"IT Management software","value":"0.02"},{"name":"Enterprise applications","value":"0.03"},{"name":"Information management","value":"0.02"},{"name":"Security","value":"0.02"}],"value":"0.13"}},"byChannel":[{"y":"13.36","name":"IT services providers/consulting firms"},{"y":"13.82","name":"Local resellers of technology products"},{"y":"13.58","name":"Telcos"},{"y":"18.83","name":"Internal development and maintenance"},{"y":"17.03","name":"Technology(product)vendors(direct)"},{"y":"12.72","name":"Systems integrators"},{"y":"10.66","name":"Specialist outsourcers"},{"y":"0.8","name":"Total ICT Expenditure"}],"source":"http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=intex recreation corp.&n=1912469"},"company_name":"intex recreation","crawled_timestamp":"","source_name":"","replica":{"company_data":{"upvote":0,"downvote":0,"net_result":0,"id":"timestamp_1","source_name":"","source_link":""}}};

  // ict_data["ict_data"] = JSON.parse(ict_data["ict_data"]);

  if(ict_data && ict_data.ict_data && ict_data.ict_data.company_data && !$.isEmptyObject(ict_data.ict_data.company_data)){
      localStorage.setItem('ict',JSON.stringify(ict_data.ict_data));
      ict_data.ict_data = ict_data.ict_data.company_data;
      if(ict_data.ict_data.source){
          setSource('sec5',ict_data.ict_data.source);
      }


      if(ict_data.ict_data.byFunction && !$.isEmptyObject(ict_data.ict_data.byFunction))
      {
          createICTchart('byFunction', ict_data.ict_data.byFunction, '');

      } else{
          $('#byFunction').html('<p class="bg-danger" style="margin-top: 25%;">No Data Found.</p>');
      }
      if(ict_data.ict_data.byChannel && !$.isEmptyObject(ict_data.ict_data.byChannel)){
          createICTchart('byChannel', ict_data.ict_data.byChannel, '');
      } else{
           $('#byChannel').html('<p class="bg-danger" style="margin-top: 25%;">No Data Found.</p>');
      }
      if(ict_data.ict_data.bySegment && !$.isEmptyObject(ict_data.ict_data.bySegment)){
          createICTtable(ict_data.ict_data.bySegment);
      } else {

          $('#data_msg').html('<p classpdf bg-danger">No Data Found.</p>');
      }

      setTimeout(function(){
      $('.loader').hide();
  },1000);
     enableTabs('ict','sec5');
  }
}
socket.on("tata_ict_to_ui", function(ict_data){
    console.log("tata_ICT.: ", ict_data);

    if(ict_data && ict_data.ict_data && ict_data.ict_data.company_data && !$.isEmptyObject(ict_data.ict_data.company_data)){
        localStorage.setItem('ict',JSON.stringify(ict_data.ict_data));
        ict_data.ict_data = ict_data.ict_data.company_data;
        if(ict_data.ict_data.source_link){
            setSource('sec5',ict_data.ict_data.source_link);
        }

        tabFeedbackBtn("ict", true)
        if(ict_data.ict_data.byFunction && !$.isEmptyObject(ict_data.ict_data.byFunction))
        {
            createICTchart('byFunction', ict_data.ict_data.byFunction, '');

        } else{
            $('#byFunction').html('<p class="bg-danger" style="margin-top: 25%;">No Data Found.</p>');
        }
        if(ict_data.ict_data.byChannel && !$.isEmptyObject(ict_data.ict_data.byChannel)){
            createICTchart('byChannel', ict_data.ict_data.byChannel, '');
        } else{
             $('#byChannel').html('<p class="bg-danger" style="margin-top: 25%;">No Data Found.</p>');
        }
        if(ict_data.ict_data.bySegment && !$.isEmptyObject(ict_data.ict_data.bySegment)){
            createICTtable(ict_data.ict_data.bySegment);
        } else {

            $('#data_msg').html('<p classpdf bg-danger">No Data Found.</p>');
        }

        setTimeout(function(){
        $('.loader').hide();
    },1000);
        enableTabs('ict','sec5');
    }else{
        enableTabs('ict','sec5');
        tabFeedbackBtn("ict", false)
    }
});
function testpeople(){
  var people_data = {"people_data":{"source_name":"discover","source_link":["https://go.discoverydb.com/eui/#/company/5424"],"company_id":"b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=","replica":{"Sherif Mushiet":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_822"},"Michael Stahnke":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_901"},"Tony Sehgal":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_787"},"Lori Erickson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_559"},"Wade Bartolo":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_695"},"Jarlath Trainor":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_894"},"Efrem Edwards":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_847"},"William Marshall":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_875"},"Ignacio Michelena":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1048"},"Steve Lyszyk":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_636"},"Alberto Castellanos":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_711"},"Antonio Ruiz":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_923"},"Angelo Golluccio":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_921"},"Andres Candia Flores":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1027"},"John Frickle":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_855"},"Koen Lostrie":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_836"},"Bogdan Parvu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1032"},"Wendy Pobirk":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_566"},"Ferenc Ravasz":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_949"},"Jorgelina Inés Aydar Paz":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_835"},"Alex Howells":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_879"},"Narayan Sangam":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_778"},"Pierantonio Redaelli":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_989"},"Srinivas Chitrapu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_692"},"Larry Christensen":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_725"},"Jon Raper":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_672"},"Anatoli Ciolac":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_839"},"Kenneth Skov":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_897"},"Pius Sebastian":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_737"},"Chris Fox":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_706"},"Catalin Dominte":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_575"},"Jackie McGinness Leonard":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_892"},"Frank Catalfamo":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_714"},"Supreet Oberoi":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_651"},"Kevin Colohan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_971"},"Adrian Dan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_910"},"Natale Paonita":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_903"},"Mark Sunday":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_549"},"Naresh Narayanan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_819"},"Erwin Fajardo":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_947"},"John Curl":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1052"},"Becky Randall":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1031"},"Narasimha Gogineni":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_818"},"Diana Beches":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1039"},"Florina Calugaru":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_576"},"Cezar Enache":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_929"},"Andy Ogston":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_920"},"Brian Newberry":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_661"},"Matthew Andrew":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_776"},"Steve Enevold":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_635"},"Zach Hansen":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1082"},"Matthew O'Keefe":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_607"},"Nicolas Montero":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_863"},"Gerald Blalock":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_960"},"Stephen G. Bennett":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_658"},"Mark Mogan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_616"},"Liam Jermy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_858"},"Veronica Racoviteanu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1003"},"Kevin Johnson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_663"},"Philippe Brys":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_865"},"Diego Sánchez Cavalieri":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_768"},"Ernestina Tanasescu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1042"},"Michael Barsness":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_600"},"Mihaela Munteanu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1069"},"Daniel Datcu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_938"},"Corinne Etienne":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1036"},"Jason Delafe":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1051"},"Rob Hall":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_995"},"Marco Perugini":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1017"},"Pierre Defuans":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_866"},"Mikael Holmqvist":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_902"},"Cristina Porumb":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_936"},"John Marandola":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_583"},"Dhaval Giani":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1014"},"Dragos Gherasim":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_945"},"Anthony Pena":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_828"},"Devanathan Parthasarthy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1013"},"Oana Popescu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1059"},"Kevin Hoogland":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_857"},"Kyle Oleson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_972"},"Ramesh Hardasani":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_906"},"Gabriela Tofan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_954"},"Maarten Goossens":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_898"},"Vincent Shan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_609"},"Jonathan Deforge":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_856"},"Silvio Bazzano":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1066"},"Bennie Hayes":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_764"},"Troy Tazbaz":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_655"},"Sean Cukier":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1079"},"Andrei Puzderca":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_919"},"Christopher Fagiani":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_707"},"Todd James":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_653"},"John Devantier":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_657"},"Craig Kelly":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_640"},"Brad Mohler":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_674"},"Sanjaykumar Ratanpara":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_744"},"Cristian Manciu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_934"},"Alan Nugent":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_610"},"Michael Wineteer":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_860"},"Mayckel Sa":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1075"},"Harish Prabhakara":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_803"},"Davy De Wulf":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_941"},"Paul Gray":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_685"},"Andrei Ileanu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1025"},"Nelson Chan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_984"},"Zoltan Gyimesi":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1083"},"Jeff Bates":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_807"},"Natrajan Krishnamoorthi":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_820"},"Nicolae Cretu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_577"},"Ionut Cristea":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_964"},"Sharron Davies":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_783"},"David Miller":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_554"},"Sherry Mcginn":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1065"},"Vincent Leocorbo":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1004"},"Martin Esteves":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1057"},"Don Nalezyty":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_943"},"Joey Fadem":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_854"},"Flemming Korslund":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_889"},"Jackie Cox":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_805"},"Ram Gadde":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_740"},"Jim Vanwey":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_772"},"Stefano Zampieri":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_908"},"Martin Miles":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_815"},"Raj Raina":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_738"},"Lorena Chiu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_679"},"Laurie McCarter":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_603"},"Yunas Nadiadi":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_760"},"Maurits Blok":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_728"},"Stefan Ioja":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1000"},"Liviu Goldenberg":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_976"},"Justin Carpenter":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_968"},"Frank Carreiro":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_849"},"Elizabeth Rediske":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_713"},"Dale Sinor":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_885"},"Sobia Shaikh":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_838"},"Attila Balazs":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_840"},"Sonny Reyes":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_619"},"Saul Corona":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_870"},"Ron Feigen":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_627"},"Luc Dens":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1055"},"Dennis Haag":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_801"},"Susan Villalon":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_562"},"Carl Diliberto":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_842"},"Gautham Gavini":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_955"},"Ion Gabriel":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_963"},"Steven B. Janicki":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_597"},"Oana Enache":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_985"},"James Pothecary":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_794"},"Bev Glasser":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_623"},"Hector Alba":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_602"},"Paddy Toner":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_986"},"Phil Bradshaw":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_564"},"Luis Lay":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_727"},"Charles Velasco":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_799"},"Marie Baker":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1070"},"Ian Mcilwain":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_718"},"Scott Kramer":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_596"},"Laurent Salomon":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_973"},"Alfred Mayerhofer":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_912"},"Daniel Sotreanu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_940"},"Steve Messer":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_824"},"Bengt Samuelson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_644"},"Carmen Oana":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_927"},"Terry Brien":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_662"},"Diego La Capria":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_887"},"Leonardo Abdel Nour":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_812"},"Yen Tang":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_696"},"Albert Naets":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1071"},"Peter Lomax":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_905"},"Daniel Linehan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_641"},"Brennan P. Baybeck":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_582"},"Gabriel Constantinescu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1043"},"Neil Christian":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_732"},"Alberto Pieracci":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_878"},"Ben Nelson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_622"},"Anish Patel":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_698"},"Donald Lagasse":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_584"},"Avtar Sagoo":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_789"},"Matt Bedin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_681"},"Juan Marcelo Garay":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_833"},"Steve Wendt":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_572"},"Todd Marshall":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_826"},"Pierre Lecomte":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_990"},"Glen Rodrigues":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_595"},"Michael McParland":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_570"},"Manikandan Iyer":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_775"},"Mary Shannon":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_816"},"Brian Day":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_704"},"Lewis Dickinson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_975"},"Brian Chess":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_613"},"Bryan Ackerman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_765"},"Paul Ward":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_864"},"Annalisa Falche":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1029"},"Chris Quinn":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_930"},"Urkesh Shah":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1081"},"Julie Michaelson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_723"},"Theresa Bandy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_754"},"Diana Turcu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_942"},"Ian Wilson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_571"},"Brian Monroe":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_624"},"Ken Wells":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_676"},"Violeta Andrei":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1005"},"Claudia Baiu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_932"},"Angelo Squitieri":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1028"},"Ashish Sharma":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1030"},"Ajmal Syed":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_697"},"Alexandra Berbec":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_911"},"Hernan Polli":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_804"},"William Tang":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1010"},"Monika Doshi":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_647"},"Rick Detwiler":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_654"},"Scott Padgham":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_749"},"Dora Bordas":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_944"},"Daniel Octavian":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_939"},"Catherine Cochrane":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_790"},"John Topping":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_967"},"Sebastian Freiman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_907"},"Barshal Dhir":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_578"},"George Eliades":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_958"},"Bill Veigele":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_703"},"Mihai Toma":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_982"},"Cesar Arevalo":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1068"},"Gregory Ross":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_961"},"Ric Ginsberg":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_565"},"Michael Sachs":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_646"},"Venkatesh Bagepally":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_694"},"Renzo Zagni":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_594"},"Lee Gerakos":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_726"},"Ashok Manthina":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_593"},"Dirk Mattys":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_792"},"Nathan Hartley":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_664"},"Andreea Costache":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_917"},"Alina Nita":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1021"},"Don Cuddihy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_769"},"Martin Millmore":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_900"},"Lee Caviness":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_763"},"Claire Turner":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_931"},"Anand Harikrishnan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1023"},"Sushanta Chakraborty":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_784"},"Matthew Kettlewell":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_859"},"Malin Dan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_978"},"David Valentine":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_767"},"Reinier Mouton":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_992"},"Asif Siddique":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_621"},"Paul McAllister":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_779"},"Brandon Gresham":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_569"},"Chirag Andani":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_625"},"Tarun Mittal":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_684"},"Brian Taylor":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_614"},"Chris Nystrom":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_844"},"George Dimache":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_957"},"Jackie Wolfgang":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_793"},"Sylvia Harley":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_753"},"Jeremiah O'Shea":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_588"},"Brian Gruttadauria":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_605"},"Jon McCabe":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_811"},"Trent Dehart":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1001"},"Robert Mansfield":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_687"},"Marius Dinu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1056"},"Derek Bray":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_580"},"David Nicholls":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1038"},"Frank Scherie":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_952"},"Dawn Bosserman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_800"},"Terence Lintoco":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_786"},"Raluca Trifan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1061"},"Martin Dubois":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_585"},"Florentina Radulescu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_950"},"Cristiana Stroe":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_935"},"Jack Schaible":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_638"},"Quoc Hoang":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_637"},"Robert Muraru":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_996"},"Christian Weytens":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_884"},"Iulian Toma":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_966"},"Randall Wiley":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_555"},"Alexis Goltra":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_620"},"Steve Lowrey":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_581"},"Alex Tsukerman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_880"},"Stephen Hammond":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_683"},"Francois Marcoux":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_951"},"Charles Hoynowski":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_773"},"Adrian Robinson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_877"},"Travis Russell":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_756"},"Mandar Phalak":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_831"},"Bill Tarbox":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_553"},"Vipin Samar":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_656"},"Steven Gauvin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1080"},"Jon Handy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_774"},"Andrew Britton":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1012"},"Violeta Fulger":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1006"},"Saurav Lahiri":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_998"},"Chris Coldwell":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_843"},"Nestor Camilo":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_733"},"Anca Novac":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1024"},"Rachelle Gaerlan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_615"},"Rares Negrea":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1077"},"Christine Sarros":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_669"},"Madalina Frunza":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_977"},"Ejaz Hussain":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_770"},"Hans Alves":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1016"},"Bogdan Voinea":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_926"},"Anca Morosan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_915"},"Michael Van Bever":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_574"},"Eric Vioux":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_946"},"Shawn Jackson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_590"},"Paul Fox":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_821"},"Richard Smith":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_780"},"Kenneth Rosenmeyer":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_970"},"Justin Davidson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_724"},"Brian C. Lawlor":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_797"},"Steven Hom":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_560"},"Gary Cunninghame":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_715"},"Karoly Nikl":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1053"},"Chris Jennewine":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_666"},"Jeff Cox":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1072"},"Arun Padmanadhan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_699"},"Vlad Artenie":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1007"},"Steve Deal":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_785"},"Yves Cuyugan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_618"},"Dimitre Petrov":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_834"},"Steve Deitrick":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_634"},"Iuliana Diaconu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1049"},"Narcisa Corduban":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_983"},"Tina Dierks":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_587"},"Paul Mitchell":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_686"},"Adelina Ilie":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_909"},"Bauke Van Beurden":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_701"},"Shaibal Talukder":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_751"},"Jeff Dalton":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_771"},"Ken Fredriksen":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_969"},"Damu Kesavath":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_791"},"Chris Gavin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_626"},"Yvonne Tin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_876"},"Patrick Wagner":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_987"},"Venkatesh Hiware":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_757"},"Jonathan Cohen":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_552"},"Stephen Tenney":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_561"},"Troy Edwards":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_827"},"Stavros Ioannidis":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_873"},"Steve Vail":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_752"},"Sudhir Dureja":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_556"},"Sarah Cowell":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_746"},"Dragos Iosif":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1015"},"Sean Parks":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_999"},"Annette Lafrance":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_551"},"LaRae Bennett":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_678"},"Chris Armitage":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_705"},"Ryan Casupanan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_743"},"Jolie DeVilbiss":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_720"},"Costin Neagu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_933"},"Saurabh Pandey":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_748"},"Andrei Pascu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1026"},"Christopher Groscost":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_632"},"Spencer Chappell":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_691"},"Alfred King":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_761"},"Linda Pieters":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_617"},"Brian Bartels":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_841"},"Gary Swanson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1084"},"Mihai Rosca":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_629"},"Balasundara Raj":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_660"},"Anna Hoffman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_567"},"James Walsh":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_806"},"Stacy Ricco":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_872"},"Mario Popescu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_981"},"Sean Meighan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_690"},"Sean Fitzpatrick":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_750"},"Sweta Rani":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_874"},"Chandrasekhar (Sekhar) Palaniswamy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_665"},"Catalin Gheorghe":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_631"},"David Dave McCabe":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_747"},"Yvan Ayaay":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1011"},"Marie Persson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_899"},"Andre Tran":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_916"},"Peter Walklett":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_988"},"Tom Guillot":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_568"},"Heather Fleming":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1047"},"Ioan Preda":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_962"},"Vito Forte":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_759"},"Jeff Ramby":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_606"},"Karl Picard":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_830"},"Paul Pellegrino":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_557"},"Campbell Webb":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_550"},"Kishore Kondragunta":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_677"},"Ian Mclaughlan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_719"},"Linda Habecker":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_813"},"May Yuan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_729"},"Helga Land":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_890"},"Krithika Bhat":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_592"},"Ravi Mikkilineni":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_741"},"Thomas Jones":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_825"},"Saqib Malik":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_869"},"Jud Cooley":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_673"},"Ian Melvin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_891"},"Joachim Dietsch":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_895"},"Veronica Sacuiu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1067"},"Alina Cirstea":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_913"},"Robrecht Deboutte":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1078"},"Tititorn Semangern":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_755"},"Alistair Warner-Rowley":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_914"},"Matt Ruetz":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_832"},"Meenakshi Mehta":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1076"},"Robin Link":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_649"},"Frank DiPalma":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_601"},"Murali Krishna":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_862"},"Joshua Brickman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_721"},"Salil Gauri":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_688"},"Catalina Serban":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_928"},"Eric Donin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_848"},"Satya Dodda":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_689"},"Ellen Willemsen":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1040"},"Mike Ricigliano":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_731"},"Tammie Kim":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_668"},"Jan Vissers":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_893"},"Raja Ramaswamy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_739"},"Candi Becerra":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_591"},"David Boyll":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_708"},"Carlos Marasco":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_798"},"Cyril Sangan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_937"},"Roberto Morandi":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_997"},"Shawn Zudal":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_650"},"Prasanna Srinivasan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_648"},"Paul Rashleigh":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_904"},"Teodor Danila":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_630"},"Ciprian Ferenczi":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1034"},"Roger Collier":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1063"},"Remi Nolten":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1062"},"Erin Good Richards":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_586"},"Georgiana Bujor":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1045"},"Scott R. Pierce":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1064"},"Bart Vande Wiele":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_700"},"Craig Billesbach":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_845"},"Tino Scholman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_652"},"Jim Bangle":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_853"},"Bob Franks":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_829"},"Chintu Patel":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_573"},"Peter Bostrom":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_735"},"Nick Johnson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_734"},"David Kwan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_558"},"Irina Hotinceanu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_965"},"Gloria Cheng":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_599"},"Catalin Costea":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1033"},"Anindya Patthak":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_922"},"Tricia Wittsack":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1002"},"John Routh":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_671"},"Kandaswamy Umapathy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_675"},"Geandan Menisa":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_956"},"Andrzej Kaliski":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_882"},"Sonya Wells":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_823"},"Georgiana Radulescu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1046"},"Leng Tan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_611"},"Sukesh Kunjukrishna Pillai":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_693"},"Wilco Bruggeman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1009"},"Mike Neal":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_730"},"Alexandra Nassar":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_788"},"Sanjeev Khodaskar":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_745"},"Hans Fons":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_717"},"Bent Pedersen":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_925"},"Mark Larson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_589"},"Iuliana Ungureanu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1050"},"Cosmin Badin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1037"},"Renaud Manus":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_993"},"Dinesh Khot":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_709"},"Dan Holder":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_886"},"Justin Kinney":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1073"},"Matt Ranger":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1074"},"Tonatiuh Olascuaga":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_633"},"Cyndi Hause":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_598"},"Sebastian Sobczynski":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_871"},"Bart Willems":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_883"},"Christine Howell":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_667"},"Alexandra Draghici":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1020"},"Eugen Busu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_948"},"Robin Eames":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_868"},"Jerome Boutin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_808"},"Craig Yappert":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_670"},"Gabriel Pintescu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_850"},"Joeri Bouchet":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_810"},"Christian Silva-Netto":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_579"},"Nader Alacozy":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_817"},"Emma Thomas":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_888"},"Leo Yang":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_974"},"Scott Howard":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_781"},"Claudia Tauciuc":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1035"},"Deepak Gupta":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_642"},"Judith Wulf":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_722"},"Alex Rapoport":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_612"},"Jason Davis":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_852"},"James Bui":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_851"},"Ben Duan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_702"},"Ed Rankin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_802"},"Ben Hawkins":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_924"},"Mark Fordham":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_814"},"Nancy Sancho":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_777"},"Andras Beres":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_881"},"Mark Saunders":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_628"},"Allen Pippin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_762"},"Ron White":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_742"},"Ed Barquero":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_710"},"Kelly Arnholt":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_639"},"Brynn Fowler":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_766"},"Mike Horne":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_682"},"Marek Kaszycki":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_980"},"Plamen Statev":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_991"},"Sharon Liang":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_782"},"Ann Davis":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_796"},"Alvaro Schneider":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1022"},"Daniel Koehlinger":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_846"},"Gabor Bakos":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_953"},"Michael Owings":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_645"},"Alexandra Cimpeanu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1019"},"Matias Fernández Begueríe":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1058"},"Peter Buchan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_736"},"Mary-Ann Davidson":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_608"},"Vishal Saxena":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_758"},"George Silveanu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1044"},"Kinga Rapolti":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1054"},"Marcin Rostkowski":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_979"},"George Vacaru":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_959"},"Jesse Harding":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_809"},"Guy Hopkins":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_716"},"Adelina Balan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1018"},"Vlad Moise":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1008"},"Ed Blaw":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_712"},"Joel Aves":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_896"},"Andreea Rotaru":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_918"},"Olivia Castro":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_604"},"Jason Feldman":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_643"},"An-Tzu Chin":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_659"},"Richard Powell":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_994"},"Patrick Pisano":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1060"},"Robert Lieb":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_867"},"Emanuel Sarbu":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_1041"},"Mike Stokes":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_861"},"Rob Lomax":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_837"},"Martin Cotter":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_680"},"Joe Kyc":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_795"},"Thomas O'Riordan":{"source_name":"discover","upvote":0,"tab_name":"people","net_result":0,"source_link":["https://go.discoverydb.com/eui/#/company/5424"],"downvote":0,"id":"1501681491_563"}},"company_name":"oracle corporation","collection_name":"tata_people_collection","company_data":{"information_technology":{"city":"Redwood City","reportsToId":null,"title":"","country":"United States","twitterHandle":"","children":[{"city":"Redwood City","reportsToId":null,"title":"Senior VP & Chief Information Officer","country":"United States","id":118106,"twitterHandle":"","email":"mark.sunday@oracle.com","linkedInUrl":"","contact":"(650) 607-7450","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/8/1/b/b/f622b2.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","table":false,"fullName":"Mark Sunday","cxo":false,"children":[{"city":"Redwood City","reportsToId":118106,"title":"Senior VP, Product Development IT","country":"United States","id":126137,"twitterHandle":"","email":"campbell.webb@oracle.com","linkedInUrl":"","contact":"(650) 506-8203","image_url":"https://cdn1.aws.discoverydb.com/P/png/4/a/6/e/4/f536c9.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Campbell Webb","cxo":false,"children":[{"city":"Redwood City","reportsToId":126137,"title":"Vice President, Cloud Operations","country":"United States","id":318497,"twitterHandle":"","email":"jonathan.cohen@oracle.com","linkedInUrl":"","contact":"(650) 633-2748","image_url":"https://cdn1.aws.discoverydb.com/P/png/5/c/c/b/6/31d88d.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jonathan Cohen","cxo":false,"children":[{"city":"Redwood City","reportsToId":318497,"title":"Vice President, IT Business Operations","country":"United States","id":318454,"twitterHandle":"","email":"bill.tarbox@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/1/2/3/3/5/629d5c.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Bill Tarbox","cxo":false,"children":[],"geography":"North America"},{"city":"Coraopolis","reportsToId":318497,"title":"Senior Director, Product Development IT","country":"United States","id":318508,"twitterHandle":"","email":"david.miller@oracle.com","linkedInUrl":"","contact":"(412) 915-1849","image_url":"https://cdn1.aws.discoverydb.com/P/png/7/d/8/0/3/5c5e45.png","country_code":"US","address":"1550 Coraopolis Heights Road, Suite 400, Coraopolis, United States","department":"Information Technology","fullName":"David Miller","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":318497,"title":"Senior Director, PMO Product Development IT","country":"United States","id":318505,"twitterHandle":"","email":"randall.wiley@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/2/0/3/a/4/2ebf32.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Randall Wiley","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Fort Collins","reportsToId":126137,"title":"Vice President, IT Product Development","country":"United States","id":317126,"twitterHandle":"","email":"paul.pellegrino@oracle.com","linkedInUrl":"","contact":"(303) 334-7004","image_url":"https://cdn1.aws.discoverydb.com/P/png/a/8/c/8/4/a5acf9.png","country_code":"US","address":"3137 Silverwood Drive, Fort Collins, United States","department":"Information Technology","fullName":"Paul Pellegrino","cxo":false,"children":[{"city":"Redwood City","reportsToId":317126,"title":"Director, Global IT Field Support Operations (Americas)","country":"United States","id":118111,"twitterHandle":"","email":"david.kwan@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/jpg/e/8/8/7/8/376c16.jpg","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"David Kwan","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317126,"title":"Director, Global WAN Planning","country":"United States","id":317187,"twitterHandle":"","email":"steve.hom@oracle.com","linkedInUrl":"","contact":"(650) 607-7014","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/9/9/8/9/ca4689.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Steven Hom","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317126,"title":"Director, Global IT Service Platforms","country":"United States","id":317269,"twitterHandle":"","email":"susan.villalon@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/9/b/8/7/6ad2e9.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Susan Villalon","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Fort Collins","reportsToId":126137,"title":"Vice President, Strategic IT Planning","country":"United States","id":126149,"twitterHandle":"","email":"wendy.pobirk@oracle.com","linkedInUrl":"","contact":"(303) 334-7202","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/6/3/b/8/0b754b.png","country_code":"US","address":"3137 Silverwood Drive, Fort Collins, United States","department":"Information Technology","fullName":"Wendy Pobirk","cxo":false,"children":[{"city":"Redwood City","reportsToId":126149,"title":"Senior Manager, Global IT Strategy, Planning & Business Management","country":"United States","id":126195,"twitterHandle":"","email":"anna.hoffman@oracle.com","linkedInUrl":"","contact":"(650) 633-7549","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/4/e/2/8/8cd58b.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Anna Hoffman","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":118106,"title":"Vice President, Cloud Operations (Planning & Scalability)","country":"United States","id":126143,"twitterHandle":"","email":"brandon.gresham@oracle.com","linkedInUrl":"","contact":"(650) 607-7414","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/c/a/6/1/14b385.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Brandon Gresham","cxo":false,"children":[{"city":"Redwood City","reportsToId":126143,"title":"Vice President, Employee Experience & Support","country":"United States","id":126146,"twitterHandle":"","email":"michael.mcparland@oracle.com","linkedInUrl":"","contact":"(801) 787-5446","image_url":"https://cdn1.aws.discoverydb.com/P/png/5/e/4/1/f/dac6cb.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Michael McParland","cxo":false,"children":[{"city":"Waltham","reportsToId":126146,"title":"Senior Director, Global Network Operations","country":"United States","id":317078,"twitterHandle":"","email":"ian.wilson@oracle.com","linkedInUrl":"","contact":"(781) 442-2378","image_url":"https://cdn1.aws.discoverydb.com/P/png/8/e/f/5/f/163d2a.png","country_code":"US","address":"77 4th Avenue, Waltham, United States","department":"Information Technology","fullName":"Ian Wilson","cxo":false,"children":[],"geography":"North America"},{"city":"Westminster","reportsToId":126146,"title":"Senior Director, Global Systems Support","country":"United States","id":784685,"twitterHandle":"","email":"steve.wendt@oracle.com","linkedInUrl":"","contact":"(303) 272-2510","image_url":"https://cdn1.aws.discoverydb.com/P/png/2/b/b/d/c/7464b4.png","country_code":"US","address":"10075 Westmoor Drive, Suite 105, Westminster, United States","department":"Information Technology","fullName":"Steve Wendt","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":126143,"title":"Senior Director, Cloud Services","country":"United States","id":317141,"twitterHandle":"","email":"derek.bray@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/4/5/0/5/96e274.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Derek Bray","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":126143,"title":"Senior Director, Global IT Tooling & Automation","country":"United States","id":317122,"twitterHandle":"","email":"steve.lowrey@oracle.com","linkedInUrl":"","contact":"(301) 473-7702","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/a/f/f/e/56b292.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Steve Lowrey","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":118106,"title":"Vice President, Enterprise Network Services","country":"United States","id":317182,"twitterHandle":"","email":"jeremiah.oshea@oracle.com","linkedInUrl":"","contact":"(415) 609-9440","image_url":"https://cdn1.aws.discoverydb.com/P/png/d/9/6/5/b/54f672.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jeremiah O'Shea","cxo":false,"children":[{"city":"Redwood City","reportsToId":317182,"title":"Director, Network & Security Operations","country":"United States","id":317131,"twitterHandle":"","email":"mark.larson@oracle.com","linkedInUrl":"","contact":"(303) 272-2290","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/5/f/5/b/f4d1d6.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Mark Larson","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317182,"title":"Director, Communication Infrastructure Service Design","country":"United States","id":317133,"twitterHandle":"","email":"shawn.jackson@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/0/a/c/2/e24611.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Shawn Jackson","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317182,"title":"Lead Manager, Global Wireline Procurement","country":"United States","id":169962,"twitterHandle":"","email":"candi.becerra@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/9/1/c/f/b54551.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Candi Becerra","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"}],"geography":"North America"},{"city":"Cambridge","reportsToId":null,"title":"Chief Technology Officer, Converged Cloud Infrastructure","country":"United States","id":4985927,"twitterHandle":"","email":"brian.gruttadauria@oracle.com","linkedInUrl":"","contact":"(617) 386-1225","image_url":"https://cdn1.aws.discoverydb.com/P/png/e/6/9/7/7/136347.png","country_code":"US","address":"One Main Street, Floor 6 & 7, Cambridge, United States","department":"Information Technology","fullName":"Brian Gruttadauria","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":null,"title":"Chief Technology Officer, Converged Infrastructure & Cloud","country":"United States","id":4985947,"twitterHandle":"","email":"jeff.ramby@oracle.com","linkedInUrl":"","contact":"","image_url":"images/icon-person1.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jeff Ramby","cxo":false,"children":[],"geography":"North America"}],"linkedInUrl":"","contact":"","image_url":"images/company1.jpg","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"","fullName":"Oracle Corporation","root":true,"email":"","geography":"North America"},"human_resources":{"city":"Redwood City","reportsToId":null,"title":"","country":"United States","twitterHandle":"","children":[{"city":"Redwood City","reportsToId":null,"title":"Senior VP & Chief Information Officer","country":"United States","id":118106,"twitterHandle":"","email":"mark.sunday@oracle.com","linkedInUrl":"","contact":"(650) 607-7450","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/8/1/b/b/f622b2.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","table":false,"fullName":"Mark Sunday","cxo":false,"children":[{"city":"Redwood City","reportsToId":118106,"title":"Senior VP, Product Development IT","country":"United States","id":126137,"twitterHandle":"","email":"campbell.webb@oracle.com","linkedInUrl":"","contact":"(650) 506-8203","image_url":"https://cdn1.aws.discoverydb.com/P/png/4/a/6/e/4/f536c9.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Campbell Webb","cxo":false,"children":[{"city":"Redwood City","reportsToId":126137,"title":"Vice President, Cloud Operations","country":"United States","id":318497,"twitterHandle":"","email":"jonathan.cohen@oracle.com","linkedInUrl":"","contact":"(650) 633-2748","image_url":"https://cdn1.aws.discoverydb.com/P/png/5/c/c/b/6/31d88d.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jonathan Cohen","cxo":false,"children":[{"city":"Redwood City","reportsToId":318497,"title":"Vice President, IT Business Operations","country":"United States","id":318454,"twitterHandle":"","email":"bill.tarbox@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/1/2/3/3/5/629d5c.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Bill Tarbox","cxo":false,"children":[],"geography":"North America"},{"city":"Coraopolis","reportsToId":318497,"title":"Senior Director, Product Development IT","country":"United States","id":318508,"twitterHandle":"","email":"david.miller@oracle.com","linkedInUrl":"","contact":"(412) 915-1849","image_url":"https://cdn1.aws.discoverydb.com/P/png/7/d/8/0/3/5c5e45.png","country_code":"US","address":"1550 Coraopolis Heights Road, Suite 400, Coraopolis, United States","department":"Information Technology","fullName":"David Miller","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":318497,"title":"Senior Director, PMO Product Development IT","country":"United States","id":318505,"twitterHandle":"","email":"randall.wiley@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/2/0/3/a/4/2ebf32.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Randall Wiley","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Fort Collins","reportsToId":126137,"title":"Vice President, IT Product Development","country":"United States","id":317126,"twitterHandle":"","email":"paul.pellegrino@oracle.com","linkedInUrl":"","contact":"(303) 334-7004","image_url":"https://cdn1.aws.discoverydb.com/P/png/a/8/c/8/4/a5acf9.png","country_code":"US","address":"3137 Silverwood Drive, Fort Collins, United States","department":"Information Technology","fullName":"Paul Pellegrino","cxo":false,"children":[{"city":"Redwood City","reportsToId":317126,"title":"Director, Global IT Field Support Operations (Americas)","country":"United States","id":118111,"twitterHandle":"","email":"david.kwan@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/jpg/e/8/8/7/8/376c16.jpg","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"David Kwan","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317126,"title":"Director, Global WAN Planning","country":"United States","id":317187,"twitterHandle":"","email":"steve.hom@oracle.com","linkedInUrl":"","contact":"(650) 607-7014","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/9/9/8/9/ca4689.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Steven Hom","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317126,"title":"Director, Global IT Service Platforms","country":"United States","id":317269,"twitterHandle":"","email":"susan.villalon@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/9/b/8/7/6ad2e9.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Susan Villalon","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Fort Collins","reportsToId":126137,"title":"Vice President, Strategic IT Planning","country":"United States","id":126149,"twitterHandle":"","email":"wendy.pobirk@oracle.com","linkedInUrl":"","contact":"(303) 334-7202","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/6/3/b/8/0b754b.png","country_code":"US","address":"3137 Silverwood Drive, Fort Collins, United States","department":"Information Technology","fullName":"Wendy Pobirk","cxo":false,"children":[{"city":"Redwood City","reportsToId":126149,"title":"Senior Manager, Global IT Strategy, Planning & Business Management","country":"United States","id":126195,"twitterHandle":"","email":"anna.hoffman@oracle.com","linkedInUrl":"","contact":"(650) 633-7549","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/4/e/2/8/8cd58b.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Anna Hoffman","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":118106,"title":"Vice President, Cloud Operations (Planning & Scalability)","country":"United States","id":126143,"twitterHandle":"","email":"brandon.gresham@oracle.com","linkedInUrl":"","contact":"(650) 607-7414","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/c/a/6/1/14b385.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Brandon Gresham","cxo":false,"children":[{"city":"Redwood City","reportsToId":126143,"title":"Vice President, Employee Experience & Support","country":"United States","id":126146,"twitterHandle":"","email":"michael.mcparland@oracle.com","linkedInUrl":"","contact":"(801) 787-5446","image_url":"https://cdn1.aws.discoverydb.com/P/png/5/e/4/1/f/dac6cb.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Michael McParland","cxo":false,"children":[{"city":"Waltham","reportsToId":126146,"title":"Senior Director, Global Network Operations","country":"United States","id":317078,"twitterHandle":"","email":"ian.wilson@oracle.com","linkedInUrl":"","contact":"(781) 442-2378","image_url":"https://cdn1.aws.discoverydb.com/P/png/8/e/f/5/f/163d2a.png","country_code":"US","address":"77 4th Avenue, Waltham, United States","department":"Information Technology","fullName":"Ian Wilson","cxo":false,"children":[],"geography":"North America"},{"city":"Westminster","reportsToId":126146,"title":"Senior Director, Global Systems Support","country":"United States","id":784685,"twitterHandle":"","email":"steve.wendt@oracle.com","linkedInUrl":"","contact":"(303) 272-2510","image_url":"https://cdn1.aws.discoverydb.com/P/png/2/b/b/d/c/7464b4.png","country_code":"US","address":"10075 Westmoor Drive, Suite 105, Westminster, United States","department":"Information Technology","fullName":"Steve Wendt","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":126143,"title":"Senior Director, Cloud Services","country":"United States","id":317141,"twitterHandle":"","email":"derek.bray@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/4/5/0/5/96e274.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Derek Bray","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":126143,"title":"Senior Director, Global IT Tooling & Automation","country":"United States","id":317122,"twitterHandle":"","email":"steve.lowrey@oracle.com","linkedInUrl":"","contact":"(301) 473-7702","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/a/f/f/e/56b292.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Steve Lowrey","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":118106,"title":"Vice President, Enterprise Network Services","country":"United States","id":317182,"twitterHandle":"","email":"jeremiah.oshea@oracle.com","linkedInUrl":"","contact":"(415) 609-9440","image_url":"https://cdn1.aws.discoverydb.com/P/png/d/9/6/5/b/54f672.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jeremiah O'Shea","cxo":false,"children":[{"city":"Redwood City","reportsToId":317182,"title":"Director, Network & Security Operations","country":"United States","id":317131,"twitterHandle":"","email":"mark.larson@oracle.com","linkedInUrl":"","contact":"(303) 272-2290","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/5/f/5/b/f4d1d6.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Mark Larson","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317182,"title":"Director, Communication Infrastructure Service Design","country":"United States","id":317133,"twitterHandle":"","email":"shawn.jackson@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/0/a/c/2/e24611.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Shawn Jackson","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317182,"title":"Lead Manager, Global Wireline Procurement","country":"United States","id":169962,"twitterHandle":"","email":"candi.becerra@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/9/1/c/f/b54551.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Candi Becerra","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"}],"geography":"North America"},{"city":"Cambridge","reportsToId":null,"title":"Chief Technology Officer, Converged Cloud Infrastructure","country":"United States","id":4985927,"twitterHandle":"","email":"brian.gruttadauria@oracle.com","linkedInUrl":"","contact":"(617) 386-1225","image_url":"https://cdn1.aws.discoverydb.com/P/png/e/6/9/7/7/136347.png","country_code":"US","address":"One Main Street, Floor 6 & 7, Cambridge, United States","department":"Information Technology","fullName":"Brian Gruttadauria","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":null,"title":"Chief Technology Officer, Converged Infrastructure & Cloud","country":"United States","id":4985947,"twitterHandle":"","email":"jeff.ramby@oracle.com","linkedInUrl":"","contact":"","image_url":"images/icon-person1.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jeff Ramby","cxo":false,"children":[],"geography":"North America"}],"linkedInUrl":"","contact":"","image_url":"images/company1.jpg","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"","fullName":"Oracle Corporation","root":true,"email":"","geography":"North America"},"finance":{"city":"Redwood City","reportsToId":null,"title":"","country":"United States","twitterHandle":"","children":[{"city":"Redwood City","reportsToId":null,"title":"Senior VP & Chief Information Officer","country":"United States","id":118106,"twitterHandle":"","email":"mark.sunday@oracle.com","linkedInUrl":"","contact":"(650) 607-7450","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/8/1/b/b/f622b2.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","table":false,"fullName":"Mark Sunday","cxo":false,"children":[{"city":"Redwood City","reportsToId":118106,"title":"Senior VP, Product Development IT","country":"United States","id":126137,"twitterHandle":"","email":"campbell.webb@oracle.com","linkedInUrl":"","contact":"(650) 506-8203","image_url":"https://cdn1.aws.discoverydb.com/P/png/4/a/6/e/4/f536c9.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Campbell Webb","cxo":false,"children":[{"city":"Redwood City","reportsToId":126137,"title":"Vice President, Cloud Operations","country":"United States","id":318497,"twitterHandle":"","email":"jonathan.cohen@oracle.com","linkedInUrl":"","contact":"(650) 633-2748","image_url":"https://cdn1.aws.discoverydb.com/P/png/5/c/c/b/6/31d88d.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jonathan Cohen","cxo":false,"children":[{"city":"Redwood City","reportsToId":318497,"title":"Vice President, IT Business Operations","country":"United States","id":318454,"twitterHandle":"","email":"bill.tarbox@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/1/2/3/3/5/629d5c.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Bill Tarbox","cxo":false,"children":[],"geography":"North America"},{"city":"Coraopolis","reportsToId":318497,"title":"Senior Director, Product Development IT","country":"United States","id":318508,"twitterHandle":"","email":"david.miller@oracle.com","linkedInUrl":"","contact":"(412) 915-1849","image_url":"https://cdn1.aws.discoverydb.com/P/png/7/d/8/0/3/5c5e45.png","country_code":"US","address":"1550 Coraopolis Heights Road, Suite 400, Coraopolis, United States","department":"Information Technology","fullName":"David Miller","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":318497,"title":"Senior Director, PMO Product Development IT","country":"United States","id":318505,"twitterHandle":"","email":"randall.wiley@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/2/0/3/a/4/2ebf32.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Randall Wiley","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Fort Collins","reportsToId":126137,"title":"Vice President, IT Product Development","country":"United States","id":317126,"twitterHandle":"","email":"paul.pellegrino@oracle.com","linkedInUrl":"","contact":"(303) 334-7004","image_url":"https://cdn1.aws.discoverydb.com/P/png/a/8/c/8/4/a5acf9.png","country_code":"US","address":"3137 Silverwood Drive, Fort Collins, United States","department":"Information Technology","fullName":"Paul Pellegrino","cxo":false,"children":[{"city":"Redwood City","reportsToId":317126,"title":"Director, Global IT Field Support Operations (Americas)","country":"United States","id":118111,"twitterHandle":"","email":"david.kwan@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/jpg/e/8/8/7/8/376c16.jpg","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"David Kwan","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317126,"title":"Director, Global WAN Planning","country":"United States","id":317187,"twitterHandle":"","email":"steve.hom@oracle.com","linkedInUrl":"","contact":"(650) 607-7014","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/9/9/8/9/ca4689.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Steven Hom","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317126,"title":"Director, Global IT Service Platforms","country":"United States","id":317269,"twitterHandle":"","email":"susan.villalon@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/9/b/8/7/6ad2e9.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Susan Villalon","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Fort Collins","reportsToId":126137,"title":"Vice President, Strategic IT Planning","country":"United States","id":126149,"twitterHandle":"","email":"wendy.pobirk@oracle.com","linkedInUrl":"","contact":"(303) 334-7202","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/6/3/b/8/0b754b.png","country_code":"US","address":"3137 Silverwood Drive, Fort Collins, United States","department":"Information Technology","fullName":"Wendy Pobirk","cxo":false,"children":[{"city":"Redwood City","reportsToId":126149,"title":"Senior Manager, Global IT Strategy, Planning & Business Management","country":"United States","id":126195,"twitterHandle":"","email":"anna.hoffman@oracle.com","linkedInUrl":"","contact":"(650) 633-7549","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/4/e/2/8/8cd58b.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Anna Hoffman","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":118106,"title":"Vice President, Cloud Operations (Planning & Scalability)","country":"United States","id":126143,"twitterHandle":"","email":"brandon.gresham@oracle.com","linkedInUrl":"","contact":"(650) 607-7414","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/c/a/6/1/14b385.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Brandon Gresham","cxo":false,"children":[{"city":"Redwood City","reportsToId":126143,"title":"Vice President, Employee Experience & Support","country":"United States","id":126146,"twitterHandle":"","email":"michael.mcparland@oracle.com","linkedInUrl":"","contact":"(801) 787-5446","image_url":"https://cdn1.aws.discoverydb.com/P/png/5/e/4/1/f/dac6cb.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Michael McParland","cxo":false,"children":[{"city":"Waltham","reportsToId":126146,"title":"Senior Director, Global Network Operations","country":"United States","id":317078,"twitterHandle":"","email":"ian.wilson@oracle.com","linkedInUrl":"","contact":"(781) 442-2378","image_url":"https://cdn1.aws.discoverydb.com/P/png/8/e/f/5/f/163d2a.png","country_code":"US","address":"77 4th Avenue, Waltham, United States","department":"Information Technology","fullName":"Ian Wilson","cxo":false,"children":[],"geography":"North America"},{"city":"Westminster","reportsToId":126146,"title":"Senior Director, Global Systems Support","country":"United States","id":784685,"twitterHandle":"","email":"steve.wendt@oracle.com","linkedInUrl":"","contact":"(303) 272-2510","image_url":"https://cdn1.aws.discoverydb.com/P/png/2/b/b/d/c/7464b4.png","country_code":"US","address":"10075 Westmoor Drive, Suite 105, Westminster, United States","department":"Information Technology","fullName":"Steve Wendt","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":126143,"title":"Senior Director, Cloud Services","country":"United States","id":317141,"twitterHandle":"","email":"derek.bray@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/4/5/0/5/96e274.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Derek Bray","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":126143,"title":"Senior Director, Global IT Tooling & Automation","country":"United States","id":317122,"twitterHandle":"","email":"steve.lowrey@oracle.com","linkedInUrl":"","contact":"(301) 473-7702","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/a/f/f/e/56b292.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Steve Lowrey","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"},{"city":"Redwood City","reportsToId":118106,"title":"Vice President, Enterprise Network Services","country":"United States","id":317182,"twitterHandle":"","email":"jeremiah.oshea@oracle.com","linkedInUrl":"","contact":"(415) 609-9440","image_url":"https://cdn1.aws.discoverydb.com/P/png/d/9/6/5/b/54f672.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jeremiah O'Shea","cxo":false,"children":[{"city":"Redwood City","reportsToId":317182,"title":"Director, Network & Security Operations","country":"United States","id":317131,"twitterHandle":"","email":"mark.larson@oracle.com","linkedInUrl":"","contact":"(303) 272-2290","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/5/f/5/b/f4d1d6.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Mark Larson","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317182,"title":"Director, Communication Infrastructure Service Design","country":"United States","id":317133,"twitterHandle":"","email":"shawn.jackson@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/0/a/c/2/e24611.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Shawn Jackson","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":317182,"title":"Lead Manager, Global Wireline Procurement","country":"United States","id":169962,"twitterHandle":"","email":"candi.becerra@oracle.com","linkedInUrl":"","contact":"","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/9/1/c/f/b54551.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Candi Becerra","cxo":false,"children":[],"geography":"North America"}],"geography":"North America"}],"geography":"North America"},{"city":"Cambridge","reportsToId":null,"title":"Chief Technology Officer, Converged Cloud Infrastructure","country":"United States","id":4985927,"twitterHandle":"","email":"brian.gruttadauria@oracle.com","linkedInUrl":"","contact":"(617) 386-1225","image_url":"https://cdn1.aws.discoverydb.com/P/png/e/6/9/7/7/136347.png","country_code":"US","address":"One Main Street, Floor 6 & 7, Cambridge, United States","department":"Information Technology","fullName":"Brian Gruttadauria","cxo":false,"children":[],"geography":"North America"},{"city":"Redwood City","reportsToId":null,"title":"Chief Technology Officer, Converged Infrastructure & Cloud","country":"United States","id":4985947,"twitterHandle":"","email":"jeff.ramby@oracle.com","linkedInUrl":"","contact":"","image_url":"images/icon-person1.png","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"Information Technology","fullName":"Jeff Ramby","cxo":false,"children":[],"geography":"North America"}],"linkedInUrl":"","contact":"","image_url":"images/company1.jpg","country_code":"US","address":"500 Oracle Parkway, Redwood City, United States","department":"","fullName":"Oracle Corporation","root":true,"email":"","geography":"North America"}},"crawled_timestamp":1501661691}};

  ui_people_data = people_data.people_data;
  // TODO: json .parse in actual data
  if(people_data && checkObject(ui_people_data) && checkObject(ui_people_data.company_data)){
      localStorage.setItem('key_people',JSON.stringify(ui_people_data));
          peopleTabs(ui_people_data.company_data);
        //  orgChart(ui_people_data.company_data);
      setTimeout(function(){
      $('.loader').hide();
  },1000);
      enableTabs('people','sec6');
  }
}

// create tabs for people department
function peopleTabs(data){
  var html = "";
  var cnt = 0;
  var html_inner = "";
  var active_class="";
  html += '<div class="tabSec">';
    html += '<ul class="nav nav-tabs responsive center-block" role="tablist">';

      for (var key in data) {

        if(people_tab ==''){
            if(cnt==0){
                active_class = "active";
            } else {
                active_class = "";
            }   
            
        } else if(people_tab == "p_"+key){
            active_class = "active";
        } else {
            active_class = "";
        }
        
            html += '<li role="presentation" class="'+active_class+'"  id="sub_'+key+'" ><a href="#p_'+key+'" data-toggle="tab" class="sub_people" aria-controls="home" role="tab">'+heading_processor(key)+'</a></li>';
            html_inner += '<div role="tabpanel" class="tab-pane '+active_class+'" id="p_'+key+'"><p>'+key+'</p>';
       

        cnt ++;
        html_inner += '</div>';
      }

    html += '</ul>';
    html += '<div class="tab-content responsive">'+html_inner;

    html += '</div>';
    $("#key_peple").html("");
    $("#key_peple").html(html);
    for (var key in data) {
      orgChart([data[key]],"p_"+key);
    }
}


socket.on("tata_people_to_ui", function(people_data){
    console.log("people.data::: ", people_data);
    if(people_data){
        ui_people_data = JSON.parse(people_data);

           if(checkObject(ui_people_data) && checkObject(ui_people_data.people_data) && checkObject(ui_people_data.people_data.source_link)){
              setSource('sec6',ui_people_data.people_data.source_link);
          }


          // TODO: json .parse in actual data
          if( checkObject(ui_people_data) && checkObject(ui_people_data.people_data.company_data)){
            tabFeedbackBtn("people", true)
              localStorage.setItem('key_people',JSON.stringify(ui_people_data.people_data));
                //  orgChart(ui_people_data.people_data.company_data);
                 peopleTabs(ui_people_data.people_data.company_data);
              setTimeout(function(){
              $('.loader').hide();
          },1000);
              enableTabs('people','sec6');
          }
    }else{
        enableTabs('people','sec6');
        tabFeedbackBtn("people", false)
    }

});

function testrecent(){
  var recent_dev = {};
  recent_dev["recent_development_data"] = {"company_data":{"2017":["In February, Citrix Cloud, a cloud-based workspace services management platform of Citrix Systems, got selected by InTown Suites to safely manage apps and data. Source:http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329","In February, Citrix Systems merged and announced a spin-off of its GoTo family of service offerings to LogMeIn. Source:http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329","In January, Fujitsu helped New Zealand government agencies to secure work from anywhere on any device at any time with Citrix Solutions. Source:https://finance.yahoo.com/news/fujitsu-enables-workplace-transformation-zealand-211900606.html"]},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"0":{"id":"7","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""},"1":{"id":"7","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""}}};
  if(recent_dev && recent_dev.recent_development_data && !$.isEmptyObject(recent_dev.recent_development_data)){
      if(checkObject(recent_dev.recent_development_data.company_data)){
          createRecentDevelopmentTable(recent_dev.recent_development_data.company_data);

      localStorage.setItem('recent_development',JSON.stringify(recent_dev.recent_development_data));
      setTimeout(function(){
        $('.loader').hide();
      },1000);
      enableTabs('development','sec7');
    }
  }
}
socket.on("tata_recent_development_data_to_ui", function(recent_dev){
    console.log("tata_recent_development_data_to_ui .data::: ", recent_dev);
    if(recent_dev && recent_dev.recent_development_data && !$.isEmptyObject(recent_dev.recent_development_data)){
        if(checkObject(recent_dev.recent_development_data.company_data)){
            tabFeedbackBtn("development", true)
            createRecentDevelopmentTable(recent_dev.recent_development_data.company_data);

            localStorage.setItem('recent_development',JSON.stringify(recent_dev));
            setTimeout(function(){
              $('.loader').hide();
            },1000);
            enableTabs('development','sec7');
      }
    }else{
        enableTabs('development','sec7');
        tabFeedbackBtn("development", false)
    }

});


socket.on("tata_client_relation_socket_to_ui", function(client_relation){
    console.log("tata_client_relation_socket_to_ui .data::: ", client_relation);
     if(client_relation && client_relation.client_relation_data && !$.isEmptyObject(client_relation.client_relation_data)){
        tabFeedbackBtn("client_relations", true)
        createClientRelation(client_relation.client_relation_data);
        localStorage.setItem('client_relations',JSON.stringify(client_relation.client_relation_data));
        setTimeout(function(){
        $('.loader').hide();
    },1000);
       enableTabs('client_relations','sec9');

    }else{
        enableTabs('client_relations','sec9');
        tabFeedbackBtn("client_relations", false)
    }
});

function testgeo(){
    var geograph_data = {};
    geograph_data["geographic_presence_data"] = {"company_data":{"Europe":["AT","FR","IT","NL","PL","CH","GB"],"Africa":["ZA"],"Asia":["IN","JP","SG"],"North America":["CA","MX","US"],"source_link":["http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329","http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329"],"South America":["AR","BR","CL","CO"],"Australia Oceania":["AU"],"Other":["HK"]},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"company_data":{"Europe":{"BE":{"upvote":0,"downvote":0,"source_name":"","source_link":"","id":"","net_result":0},"DE":{"upvote":0,"downvote":0,"source_name":"","source_link":"","id":"","net_result":0},"IE":{"upvote":0,"downvote":0,"source_name":"","source_link":""},"RO":{"upvote":0,"downvote":0,"source_name":"","source_link":""}},"Africa":{"MA":{"upvote":0,"downvote":0,"source_name":"","source_link":""}},"Asia":{"CN":{"upvote":0,"downvote":0,"source_name":"","source_link":""},"IN":{"upvote":0,"downvote":0,"source_name":"","source_link":""},"JP":{"upvote":0,"downvote":0,"source_name":"","source_link":""},"PK":{"upvote":0,"downvote":0,"source_name":"","source_link":""}},"North America":{"CR":{"upvote":0,"downvote":0,"source_name":"","source_link":""},"US":{"upvote":0,"downvote":0,"source_name":"","source_link":""}}}}};
    if(geograph_data && geograph_data.geographic_presence_data && !$.isEmptyObject(geograph_data.geographic_presence_data)){
      localStorage.setItem('geographical_presence',JSON.stringify(geograph_data.geographic_presence_data));
        if(checkObject(geograph_data.geographic_presence_data.company_data)) {
          createGeographData(geograph_data.geographic_presence_data.company_data);

           setTimeout(function(){
           $('.loader').hide();
       },1000);
          enableTabs('geographical_presence','sec8');
       }
    }
}

socket.on("tata_geographic_presence_to_ui", function(geograph_data){
    console.log("tata_geographic_presence_to_ui .data::: ", geograph_data);
    if(geograph_data && checkObject(geograph_data.geographic_presence_data) && checkObject(geograph_data.geographic_presence_data.company_data)){
        tabFeedbackBtn("geographical_presence", true)
        createGeographData(geograph_data.geographic_presence_data.company_data);
        localStorage.setItem('geographical_presence',JSON.stringify(geograph_data));

        setTimeout(function(){
        $('.loader').hide();
    },1000);
       enableTabs('geographical_presence','sec8');
    }else{
        enableTabs('geographical_presence','sec8');
        tabFeedbackBtn("geographical_presence", false)
    }
});

socket.on("tata_download_link_to_ui", function(link){
    console.log("tata_download_link_to_ui .data::: ", link);
     if(link){
        createDownloadLink(link);
    }
});


function createInsightTable(table_json) {

    var table_html = '';
    var button_htm = `<div class="like-btn">
								<a href="" class="up-btn" data-value="financial_overview" data-key="insights" data-type="insights"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a>
								<a href="" class="down-btn" data-value="financial_overview" data-key="insights" data-type="insights"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a>
							</div>`
    for(var key in table_json){
        if (table_json[key] !== ''){

           table_html += '<tr><td><strong>'+ table_json[key] +'</strong></td></tr>';
        }
    }
    if (table_html) {
    var final_html = '<table><tbody>' + table_html + '</tbody></table>';
    var thead = '<div class="row" style="width:100%; margin-left:0%"><span><strong>Insights</strong></span>' + button_htm +'</div>';
    $('#finance-table-div').html(thead);
    $("#insight_table").html(final_html);
    }


} // client relation end


function finance(data){
    // var div_class = '';
     // data = {"source_name":"yahoo, kable","company_id":"b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=","replica":{"company_data":{"yearly":{"Income After Tax":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_14","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Total Revenue":{"source_name":"kable","upvote":0,"tab_name":"finance","id":"1501782315_15","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","downvote":0,"net_result":0},"Income Before Tax":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_16","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Cost of Revenue":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_17","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Gross Profit":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_18","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Net Income":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_19","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Operating Income":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_20","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0}},"source_name":["yahoo","kable"],"format":"THOUSANDS","source_link":["https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance"],"company_id":"b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=","currency":"STATEMENT","company_name":"oracle corporation","quarterly":{"Income After Tax":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_21","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Total Revenue":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_22","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Income Before Tax":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_23","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Cost of Revenue":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_24","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Gross Profit":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_25","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Net Income":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_26","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0},"Operating Income":{"source_name":"yahoo","upvote":0,"tab_name":"finance","id":"1501782360_27","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","downvote":0,"net_result":0}},"crawled_timestamp":"1501829389562","insights":{"insights":{"source_name":"yahoo, kable","upvote":0,"tab_name":"finance","id":"1501782360_1","source_link":"https://in.finance.yahoo.com/quote/orcl/financials?p=orcl, http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","downvote":0,"net_result":0}}}},"company_name":"oracle corporation","company_data":{"yearly":{"Income After Tax":[{"2015":"9938000"},{"2016":"8901000"},{"2017":"9335000"},{"text":"Income After tax for 2017 was 9335000"}],"Total Revenue":[{"2013":"37180.00"},{"2014":"38275.00"},{"2015":"38226.00"},{"2016":"37047.00"},{"2017":"37728.00"},{"text":"Total revenue in 2017 was 37728.00"}],"Income Before Tax":[{"2015":"12834000"},{"2016":"11442000"},{"2017":"11517000"},{"text":"Income before tax in 2017 was 11517000"}],"Cost of Revenue":[{"2015":"7532000"},{"2016":"7479000"},{"2017":"7469000"},{"text":"Cost of Revenue has decreased by 10000 from 2016 to 2017"}],"Gross Profit":[{"2015":"30694000"},{"2016":"29568000"},{"2017":"30259000"},{"text":"Gross Profit was 30259000 in 2017"}],"Net Income":[{"2015":"9938000"},{"2016":"8901000"},{"2017":"9335000"},{"text":"Net Income in 2017 was 9335000"}],"Operating Income":[{"2015":"13871000"},{"2016":"12604000"},{"2017":"12710000"},{"text":"Operating Income in 2017 was 12710000"}]},"source_name":["yahoo","kable"],"format":"THOUSANDS","source_link":["https://in.finance.yahoo.com/quote/orcl/financials?p=orcl","http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance"],"company_id":"b3JhY2xlIGNvcnBvcmF0aW9uX3JlZHdvb2QgY2l0eV91bml0ZWQgc3RhdGVzIG9mIGFtZXJpY2E=","currency":"STATEMENT","company_name":"oracle corporation","quarterly":{"Income After Tax":[{"Q3'2016":"1832000.0"},{"Q4'2016":"2032000.0"},{"Q1'2017":"2239000.0"},{"Q2'2017":"3232000.0"},{"text":"Income After Tax is 3232000.0 for Q2'2017."}],"Total Revenue":[{"Q3'2016":"8595000"},{"Q4'2016":"9035000"},{"Q1'2017":"9205000"},{"Q2'2017":"10893000"},{"text":"Total Revenue for the Q2'2017 quarter was 10893000 STATEMENT."}],"Income Before Tax":[{"Q3'2016":"2373000"},{"Q4'2016":"2685000"},{"Q1'2017":"2698000"},{"Q2'2017":"3761000"},{"text":"Income Before Tax for the Q2'2017 and Q1'2017 quarter was increased by 1063000STATEMENT"}],"Cost of Revenue":[{"Q3'2016":"1776000"},{"Q4'2016":"1797000"},{"Q1'2017":"1893000"},{"Q2'2017":"2003000"},{"text":"Cost of Revenue for the Q2'2017 quarter was 2003000 STATEMENT."}],"Gross Profit":[{"Q3'2016":"6819000"},{"Q4'2016":"7238000"},{"Q1'2017":"7312000"},{"Q2'2017":"8890000"},{"text":"Gross Profit is 8890000 for Q2'2017."}],"Net Income":[{"Q3'2016":"1832000"},{"Q4'2016":"2032000"},{"Q1'2017":"2239000"},{"Q2'2017":"3232000"},{"text":"Net Income for the Q2'2017 and Q1'2017 quarter was increased by 993000STATEMENT"}],"Operating Income":[{"Q3'2016":"2641000"},{"Q4'2016":"3037000"},{"Q1'2017":"2958000"},{"Q2'2017":"4074000"},{"text":"Operating Income for the company for the Q2'2017 quarter was 4074000 STATEMENT."}]},"crawled_timestamp":"1501829389562","insights":{"insights":["Minority interest was 435000 in year 2015","Interest expense is 451000 for Q4'2016.","Minority interest is 397000 for Q3'2016.","Earnings before interest and taxes for the company for the Q3'2016 quarter was 2789000 STATEMENT.","Net income from continuing ops in 2017 was 9335000","Non-recurring was 500000 in year 2016","Research development for the company for the Q3'2016 quarter was 1520000 STATEMENT.","Preferred stock and other adjustments was  in year 2015","Income tax expense for the company for the Q1'2017 quarter was 459000 STATEMENT.","Selling general and administrative is 2245000 for Q1'2017."]}},"crawled_timestamp":"1501829389562"};
    if(data.source_link){
        setSource('sec2',data.company_data.source_link);
    }
    localStorage.setItem('financial_overview',JSON.stringify(data));
    data = data.company_data;
    if(data.insights && checkObject(data.insights) && checkObject(data.insights.insights)) {
        createInsightTable(data.insights.insights);
    }
    if(data.yearly && !$.isEmptyObject(data.yearly)){
        if(data.quarterly && !$.isEmptyObject(data.quarterly)){
            div_class = "col-lg-6 col-md-6 col-sm-6";
        } else {
            div_class = "col-lg-12 col-md-12 col-sm-12";
        }
        createHtmlForFinancial('Annual Reports', data.yearly, 'anual_financial', 'annual', div_class);
       setTimeout(function(){
           createFinancialData(data.yearly, 'annual');
       },1000);
    }
   if(data.quarterly && !$.isEmptyObject(data.quarterly)){
         if(data.yearly && !$.isEmptyObject(data.yearly)){
            div_class = "col-lg-6 col-md-6 col-sm-6";
        } else {
            div_class = "col-lg-12 col-md-12 col-sm-12";
        }
        createHtmlForFinancial('Quarterly Reports', data.quarterly, 'quarterly_financial', 'quarterly', div_class);
        setTimeout(function(){
         createFinancialData(data.quarterly, 'quarterly');
        },1000);
   }
}


socket.on('ur_id', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
    myId = data.conId;
    var company = getParameterByName('company',window.location);
    var section = getParameterByName('section',window.location);
    var company_id = getParameterByName('id',window.location);
    var s_id = getParameterByName('sid',window.location);
    if(company && company_id){
        $('.loader').show();
          var date = new Date();
                var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                date = new Date(timestamp);
         var time_stamp = date.getTime();
                time_stamp = time_stamp /1000;
        var dataTosSend = {'company':company, 'timestamp': time_stamp ,"remote_ip":remote_ip,"_id":company_id,"url_id":s_id};
        $('#search_bar').val(company);
        $('#search_bar').attr('data-com_name',company);
        $('#search_bar').attr('data-com_id',company_id);

        if(section){

          var sec_mapping = {"company_overview":"overview","financial_overview":"finance","swot":"swot","strategy":"strategy","ict":"ict","key_people":"people","recent_development":"development","geographical_presence":"geographical_presence","client_relations":"client_relations"};
          var tab = sec_mapping[section];
          console.log("section",tab);
          $('#'+tab).removeClass('disabled');
          $('#'+tab+' a').attr('data-toggle','tab');
          $('#'+tab+' a').click();
        }
        //sendClickData(company_id);
        socket.emit('get_company', dataTosSend);
    } else {
        //$('.loader').hide();
        //showAlert("<strong>No Data Found.</strong>");
    }
});

function changeStats(stats) {
    var status = stats.status;
}

function sendClickData(data){
    var dataTosSend = {"_id":data, "remote_ip":remote_ip};
    socket.emit("message",dataTosSend);
}

function companySuggetions(data)
{
    html = "";
    for(row in data){
        var sub_html = '';
        if(data[row]._id &&  data[row].company_name){
            if(data[row].city){
                sub_html += data[row].city.charAt(0).toUpperCase() + data[row].city.slice(1) +' ,';
            }
            if(data[row].country){
                sub_html += '&nbsp;'+data[row].country.charAt(0).toUpperCase() + data[row].country.slice(1);
            }

            if(sub_html !== '')
            {
                html += '<li class="ui-li-select"  data-value="'+data[row]._id+'" data-name="'+data[row].company_name+'" >'+data[row].company_name+'&nbsp;-&nbsp;'+sub_html+'</li>';
            } else{
                html += '<li class="ui-li-select"  data-value="'+data[row]._id+'" data-name="'+data[row].company_name+'" >'+data[row].company_name+'</li>';
            }

        }
    }
    $(".ui-autocomplete").html(html);
    $(".ui-autocomplete").show();

    $(".ui-autocomplete").removeClass('ui-helper-hidden-accessible');
    $('.ui-autocomplete').css("max-height",'300px');
    $('.ui-autocomplete').niceScroll().resize();
    $(".ui-li-select").on('click',function(){
        $('#search_bar').val($(this).text());
        $('#search_bar').attr('data-com_id',$(this).attr('data-value'));
        $('#search_bar').attr('data-com_name',$(this).attr('data-name'));

        sendClickData($(this).attr('data-value'));
        insertParam({"company":$(this).attr('data-name'),"id":$(this).attr('data-value'),"sid":myId});
        clearData();

        $('.loader').show();
        $(".ui-autocomplete").addClass('ui-helper-hidden-accessible');

    });


}
function insertParam(urlObject)
{
    if (checkObject(urlObject)) {
      var url = window.location;
      url = url.href.split('?')[0];
      var kvp = '';
          for (var key in urlObject) {
            if (urlObject.hasOwnProperty(key)) {

              key = encodeURI(key); value = encodeURIComponent(urlObject[key]);
              kvp += key + '=' + value;
              if (key!="sid") {
                kvp += '&';
              }


              console.log(url);


               console.log("kvp",kvp);

              console.log(key + " -> " +urlObject[key]);
            }
          }
        history.pushState("", "", url+'?'+kvp);
    }



}



function clearData(){
    $('#overview_table').html('');
    $('#anual_financial').html('');
    $('#quarterly_financial').html('');
    $('#overlay_html').html('');
    $('#strengths').html('');
    $('#weaknesses').html('');
    $('#opportunities').html('');
    $('#threats').html('');
    $('#byFunction').html('');
    $('#addText_byFunction').html('');
    $('#data_msg').html('');
    $('#addText_byChannel').html('');
    $('#byChannel').html('');
    $('#first_table').html('');
    $('#second_table').html('');
    $('#key_peple').html('');
    $('#second_table').html('');
    $('#development_table').html('');
    $('#stratergy_div').html('<div class="item active"></div> <!--/slideSec-->');
    $(".ui-autocomplete").html('');
    $("#development_table").html('');
    $("#geographical_presence_graph").html('');
    $("#client_table").html('');
    $(".class_sec1").html('');
    $(".class_sec2").html('');
    $(".class_sec3").html('');
    $(".class_sec4").html('');
    $(".class_sec5").html('');
    $(".class_sec6").html('');
    $(".class_sec7").html('');
    $(".class_sec8").html('');
    $(".class_sec9").html('');
    $(".dwnld-btn").hide();
    $('#sec1').removeClass('active');
    $('#sec2').removeClass('active');
    $('#sec3').removeClass('active');
    $('#sec4').removeClass('active');
    $('#sec5').removeClass('active');
    $('#sec7').removeClass('active');
    $('#sec8').removeClass('active');
    $('#sec9').removeClass('active');

    var ar = ["overview","finance","swot", "strategy", "ict", "people", "development", "geographical_presence", "client_relations"];
    for(var row in ar){
        $('#'+ar[row]).addClass('disabled');
        $('#'+ar[row]).removeClass('active');
        $('#'+ar[row]+' a').removeAttr('data-toggle');
    }

}

function getBase64FromImageUrl(url) {
    var img = new Image();

    img.setAttribute('crossOrigin', 'anonymous');

    img.onload = function () {
        var canvas = document.createElement("canvas");
        canvas.width =this.width;
        canvas.height =this.height;

        var ctx = canvas.getContext("2d");
        ctx.drawImage(this, 0, 0);

        var dataURL = canvas.toDataURL("image/png");

        var url= dataURL.replace(/^data:image\/(png|jpg);base64,/, "");
    };
    return url;
}


function exportToPdf(){
    var pdfDoc = new jsPDF('p','px',[580, 630]);
     window.scrollTo(0, 0);
    //pdfDoc.addHTML($('#sec1')[0], 0, 50, {
    //  'background': '#fff',
    //   'margin':5,
    //},function(){});
    //
    pdfDoc.addHTML($('#sec6')[0], 0, 0, {
      'background': '#fff',
       'margin':5,
    },function(){pdfDoc.save('sample.pdf');});

     //html2canvas($("#sec1")[0], {
     //       allowTaint: true,
     //       onrendered: function(canvas) {
     //           var ctx = canvas.getContext('2d');
     //           var imgData = canvas.toDataURL("image/png", 1.0);
     //           var htmlH = $("#sec1").height() + 100;
     //           var width = canvas.width;
     //           var height = canvas.clientHeight;
     //
     //           pdfDoc.addImage(imgData, 'PNG', 20, 20, (530), (height));
     //       }
     //   });
    //html2canvas($("#sec6")[0], {
    //    allowTaint: true,
    //       onrendered: function(canvas) {
    //    var svgString = new XMLSerializer().serializeToString(document.querySelector('svg'));
    //
    //    var ctx = canvas.getContext("2d");
    //    var DOMURL = self.URL || self.webkitURL || self;
    //    var img = new Image();
    //    var svg = new Blob([svgString], {type: "image/svg+xml;charset=utf-8"});
    //    var url = DOMURL.createObjectURL(svg);
    //    img.onload = function() {
    //        ctx.drawImage(img, 0, 0);
    //        var png = canvas.toDataURL("image/png");
    //        document.querySelector('#png-container').innerHTML = '<img src="'+png+'"/>';
    //        DOMURL.revokeObjectURL(png);
    //    };
    //    img.src = url;
    //       }
    //});
    //
    // console.log($("#sec6")[0]);
    // setTimeout(function(){
    //     html2canvas($("#sec6")[0], {
    //        allowTaint: false,
    //        onrendered: function(canvas) {
    //            var ctx = canvas.getContext('2d');
    //            var imgData = canvas.toDataURL("image/png", 1.0);
    //
    //            var htmlH = $("#sec6").height() + 100;
    //            var width = canvas.width;
    //            var height = canvas.clientHeight;
    //
    //            pdfDoc.addImage(imgData, 'PNG', 20, 20, (530), (height));
    //        }
    //    });
    //},3000);
    //
    //
    //
    //setTimeout(function(){ pdfDoc.save('sample.pdf');  },5000);
    //



}

window.onresize = function(){ /*console.log("resizeddd!!!!!!");*/};


jQuery( document ).ready(function() {


    $(document).mouseup(function(e)
    {
        var container = $(".ui-autocomplete");
        // if the target of the click isn't the container nor a descendant of the container
        if (!container.is(e.target) && container.has(e.target).length === 0)
        {
            container.hide();
        } else {
             //$(".ui-autocomplete").show();
        }
    });

    $("#search_bar").val("");

    $('.nav-tabs li').on('click',function(){
        //$(".tab-pane").each(function () { $(this).highcharts().reflow()})
        $(window).trigger('resize');
        //$(".readmore-limit").niceScroll();

    });
    $('.ui-autocomplete').niceScroll();
    // added for apply scroll bar on fly
    $(".readmore-limit").mouseover(function() {
        $(".readmore-limit").getNiceScroll().resize();
    });
    $(document).on('mouseover',".slideSec-inner",function() {
        //$(".slideSec-inner").getNiceScroll().resize();
         $(".slideSec-inner").niceScroll().resize();
    });
    function sendChat() {
        var chatMsg = $("#search_bar").val();
        $('.alert').fadeOut();
        $('.dwnld-btn').hide();
        if (stats.status === true) {

            if($("#search_bar").attr('data-com_id') != ""){
                clearData();
                    sendClickData($('#search_bar').attr('data-com_id'));

                return;
            }

            if (chatMsg.trim() !== '') {
                $('#search_bar').addClass('loading');
                $('#search_bar').prop('disabled',true);
                $('#search_button').hide();
                $('.ui-autocomplete').addClass('ui-helper-hidden-accessible');
                var date = new Date();
                var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                date = new Date(timestamp);
                var time_stamp = date.getTime();
                time_stamp = time_stamp /1000;
                localStorage.setItem("init_time",time_stamp);
                var dataTosSend = {'query': chatMsg, 'timestamp': time_stamp, "remote_ip":remote_ip };

                socket.emit('message', dataTosSend);
                //$("#search_bar").val('');
            }
            else{
                showAlert("<strong>Warning!</strong> Please Enter Search String.");

            }
        } else {
            console.log("\n Communication status is offline!!!");
            //Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
        }
    }


    $('#search_bar').on('paste', function() {
        $('#search_bar').attr('data-com_id',"");
        $('#search_bar').attr('data-com_name',"");
    });
    $('#search_bar').on('keypress',function(event) {

        var keycode = event.keyCode || event.which;
        if(keycode == '13') {
            sendChat();
        } else {
            $('#search_bar').attr('data-com_id',"");
            $('#search_bar').attr('data-com_name',"");
        }
    });
    $('#search_button').click(function() {

        //exportToPdf();
        sendChat();

    });

});
