var serverIp = '';
var serverPort = '';
var username = '';
var bot_id_name = "";

var comapny_name  = '';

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
  var people_data = {"company_data":[{"address":"","table":false,"fullName":"XO Communications","children":[{"reportsToId":1,"title":"Senior VP & Chief Information Officer","children":[{"reportsToId":895059,"title":"Director, IT Network Service Assurance Systems","children":[{"reportsToId":20151,"title":"Senior Manager, Information Technology","children":[{"reportsToId":20152,"title":"Project Manager, Information Technology","children":[],"email":"lesley.j.schmidt@xo.com","contact":"(972) 578-6453","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/e/6/b/3/c/31bb5f.png","fullName":"LesleySchmidt","id":255312},{"reportsToId":20152,"title":"Senior Systems Integrator","children":[],"email":"Khurush.Shabbeer@xo.com","contact":"(972) 578-6478","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/d/9/9/4/7/afd98a.png","fullName":"Khurush Shabbeer","id":20142}],"email":"gregory.s.williams@xo.com","contact":"(972) 516-5389","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/8/7/1/b/b/a3e0b1.png","fullName":"Greg Williams","id":20152},{"reportsToId":20151,"title":"Senior Manager, Network Surveillance Systems","children":[{"reportsToId":456017,"title":"Senior IT Engineer","children":[],"email":"chris.a.dennis@xo.com","contact":"(972) 578-6887","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/5/9/7/c/b1825d.png","fullName":"Chris Dennis","id":255314}],"email":"scott.horton@xo.com","contact":"(972) 516-5565","address":"2100 S Interstate 35, Austin, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/4/7/c/b/c/8a8d06.png","fullName":"Scott Horton","id":456017},{"reportsToId":20151,"title":"Project Manager, Information Technology","children":[],"email":"","contact":"(732) 593-4156","address":"2147 State Route 27, Edison, New Jersey, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/f/3/6/c/3/2b99dd.png","fullName":"Peter Roth","id":734761}],"email":"ramana.kumar@xo.com","contact":"(972) 516-5672","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/jpg/2/b/e/a/3/c8ef48.jpg","fullName":"Ramana Kumar ","id":20151},{"reportsToId":895059,"title":"Executive Director, Application Development","children":[{"reportsToId":455944,"title":"Senior Manager, IT Sales & Customer Management","children":[{"reportsToId":255309,"title":"IT Business Analyst","children":[],"email":"","contact":"(972) 578-6804","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/2/2/c/9/9/9993d4.png","fullName":"Brian Laabs","id":734759},{"reportsToId":255309,"title":"Senior System Analyst","children":[],"email":"clemishia.hubbard@xo.com","contact":"(972) 516-5578","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/d/7/3/4/a/1c4c29.png","fullName":"Clemishia Hubbard","id":255336}],"email":"madhava.r.vadavala@xo.com","contact":"(972) 516-5376","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/1/2/a/c/6/8429cd.png","fullName":"Madhava Vadavala","id":255309},{"reportsToId":455944,"title":"Senior Manager, OSS Integration","children":[],"email":"ronnie.giddens@xo.com","contact":"(972) 578-6757","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/3/6/4/b/e/395864.png","fullName":"Ronnie Giddens","id":255313}],"email":"","contact":"(972) 578-6410","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/1/9/4/d/a/e52365.png","fullName":"Dennis Scott","id":455944},{"reportsToId":895059,"title":"Director, IT Services","children":[{"reportsToId":20153,"title":"Senior Manager, IT Production Support","children":[{"reportsToId":255311,"title":"Manager, IT Software Development & Software Support","children":[],"email":"robert.mihailovich@xo.com","contact":"(972) 578-6771","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/d/f/2/b/d/6a6b91.png","fullName":"Robert (RJ) Mihailovich","id":455922},{"reportsToId":255311,"title":"Systems Analyst","children":[],"email":"brett.ballowe@xo.com","contact":"(972) 578-6393","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/4/c/6/c/c/03f93c.png","fullName":"Brett Ballowe","id":255356},{"reportsToId":255311,"title":"Senior System Analyst","children":[],"email":"junaid.najamuddin@xo.com","contact":"(972) 578-6464","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/9/4/5/9/b/1dcc07.png","fullName":"Junaid Najamuddin","id":255360}],"email":"paul.allen@xo.com","contact":"(972) 578-6419","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/f/5/2/c/c/cf2ca3.png","fullName":"Paul Allen","id":255311},{"reportsToId":20153,"title":"Senior Manager, IT Development","children":[{"reportsToId":20134,"title":"IT Systems Analyst","children":[],"email":"","contact":"(972) 578-6414","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/8/4/6/2/2/9a86e1.png","fullName":"Jackie McGrady","id":734762},{"reportsToId":20134,"title":"IT Business Analyst","children":[],"email":"michelle.ewton@xo.com","contact":"(972) 578-6423","address":"1300 W Mockingbird Lane, Dallas, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/f/e/7/7/e/cfcdbf.png","fullName":"Michelle Ewton","id":453532}],"email":"Phil.Jones@xo.com","contact":"(972) 578-3709","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/e/a/b/b/a/5a0c08.png","fullName":"Phillip (Phil) Jones","id":20134}],"email":"david.c.chapates@xo.com","contact":"(972) 578-6432","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/6/3/1/3/3/2e89ef.png","fullName":"David Chapates","id":20153}],"email":"noel.wong@xo.com","contact":"(972) 578-6560","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/f/0/c/d/2/1c6526.png","fullName":"Noel Wong","id":895059},{"reportsToId":1,"title":"Senior Manager, IT Operations","children":[{"reportsToId":455992,"title":"Unix Administrator","children":[],"email":"john.p.czekaj@xo.com","contact":"(972) 516-5449","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/1/a/5/6/e/3cc20b.png","fullName":"John Czekaj","id":255342},{"reportsToId":455992,"title":"Unix Administrator","children":[],"email":"kenneth.kowalski@xo.com","contact":"(972) 516-5443","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/e/5/b/4/b/239881.png","fullName":"Ken Kowalski","id":255338},{"reportsToId":455992,"title":"Unix & Backup Administrator","children":[],"email":"ronald.l.freeman@xo.com","contact":"(972) 578-6831","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/c/d/8/1/7/9766d6.png","fullName":"Ron Freeman","id":255347}],"email":"randy.strother@xo.com","contact":"(972) 516-5357","address":"1300 W Mockingbird Lane, Dallas, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/f/1/5/9/e/7c6c69.png","fullName":"Randy Strother","id":455992},{"reportsToId":1,"title":"Senior Manager, IT Operations","children":[{"reportsToId":453530,"title":"System Administrator","children":[],"email":"richard.beyer@xo.com","contact":"(972) 516-5532","address":"1300 W Mockingbird Lane, Dallas, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/1/b/e/4/9/2697ca.png","fullName":"Richard (Rick) Beyer","id":453528},{"reportsToId":453530,"title":"Senior Systems Engineer","children":[],"email":"batchley@xo.com","contact":"(972) 509-2392","address":"2700 Summit Avenue, Plano, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/2/3/3/5/b/eae8d1.png","fullName":"Brad Atchley","id":255344}],"email":"bryan.k.singleton@xo.com","contact":"(972) 578-3703","address":"2100 S Interstate 35, Austin, Texas, United States","department":"Information Technology","image_url":"https://cdn1.aws.discoverydb.com/P/png/d/e/6/6/6/5646a7.png","fullName":"Bryan Singleton","id":453530}],"reportsToId":null,"title":"","id":1,"contact":"","image_url":"images/company1.jpg","department":"","email":""}],"company_name":"xo communications","flag":0,"crawled_timestamp":"","source_name":"","replica":{"Khurush Shabbeer":{"id":"10","net_result":0,"downvote":0,"upvote":20,"source_name":"","source_link":""}}};
  if(people_data && people_data.company_data.source){
      setSource('sec6',people_data.company_data.source);
  }
  ui_people_data = people_data;
  // TODO: json .parse in actual data
  if(people_data && ui_people_data && ui_people_data.company_data.length > 0){
      localStorage.setItem('key_people',JSON.stringify(ui_people_data));
         orgChart(ui_people_data.company_data);
      setTimeout(function(){
      $('.loader').hide();
  },1000);
      enableTabs('people','sec6');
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
                 orgChart(ui_people_data.people_data.company_data);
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
