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
    if(source){
        $('#'+sec+' .source').show();
        var a_tag = $('#'+sec+' .source .source-span');
        a_tag.attr("href",source);
        a_tag.text(source);
    }

}

    function overview(table_json) {


        //table_json = {"partners":[],"founder":[],"overview":{"summarized_description":"this is a test description this is a test description this is a test description this is a test description this is a test description","website":"www.genpact.com","description":"Genpact Limited (Genpact) is a provider business process management and services. It offers a broad spectrum of business process, technology and knowledge services. These services include insurance, finance and accounting, collections and customer relations, procurement and supply chain management, analytics and research, IT infrastructure management, business consulting, enterprise risk consulting, transformation, and enterprise application services. Genpact offers these services to a wide range of markets including life sciences, manufacturing, consumer product goods, healthcare, infrastructure, capital markets, high tech, banking and financial services. The company has operations in 25 countries and serves over 700 clients around the world. Genpact is headquartered in Hamilton, Bermuda.","employees":"75,000","headquarter":"","founded":"1997","address":"Hamilton, Bermuda","geographic_presence":"Presence in Mexico, United States of America, Philippines, India, Bermuda, China, Hungary, Spain","industry_type":"Business Services","class":"Public"},"segments":null,"clients":[],"sources":["https://intelligence.kable.co.uk","https://my.insideview.com","https://en.wikipedia.org/"],"products":[],"owner":[],"key_financials":{"total_assets":"","revenue":"2,571","operating_income":"","gross_profit":"","fiscal_year_end":"December","net_income":""},"key_insights":""};


        table_html = '';
        if(table_json.sources){
            setSource('sec1',table_json.sources[0]);
        }
        for(var key in table_json.overview){
            if (table_json.overview[key] !== ''){
                if(key == "description"){
                    if(table_json.overview['summarized_description'] !== ''){

                        table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center" style="cursor: pointer;text-align: justify;" data-toggle="popover" title="'+heading_processor(key.toString())+'" data-content="'+table_json.overview[key]+'" >'+ table_json.overview['summarized_description'] +'</td></tr>';
                    }
                    else{
                        table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ table_json.overview[key] +'</td></tr>';
                    }
                }else if(key != "summarized_description"){

                    if(key == 'website')
                    {
                        var link = '<a href="http://'+table_json.overview[key]+'" >'+table_json.overview[key]+'</a>';
                        table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ link +'</td></tr>';
                    } else {
                        table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ table_json.overview[key] +'</td></tr>';
                    }

                }
            }
        }

        final_html = '<table><tbody>' + table_html + '</tbody></table>';
        $("#overview_table").html(final_html);
        $('[data-toggle="popover"]').popover({
        placement : 'bottom',
        trigger : 'hover',
        container: 'body'
    });

    } // overview end



    function createClientRelation(table_json) {


        //table_json = {"summarized_description":"this is a test description this is a test description this is a test description this is a test description this is a test description","website":"www.genpact.com","description":"Genpact Limited (Genpact) is a provider business process management and services. It offers a broad spectrum of business process, technology and knowledge services. These services include insurance, finance and accounting, collections and customer relations, procurement and supply chain management, analytics and research, IT infrastructure management, business consulting, enterprise risk consulting, transformation, and enterprise application services. Genpact offers these services to a wide range of markets including life sciences, manufacturing, consumer product goods, healthcare, infrastructure, capital markets, high tech, banking and financial services. The company has operations in 25 countries and serves over 700 clients around the world. Genpact is headquartered in Hamilton, Bermuda.","employees":"75,000","headquarter":"","founded":"1997","address":"Hamilton, Bermuda","geographic_presence":"Presence in Mexico, United States of America, Philippines, India, Bermuda, China, Hungary, Spain","industry_type":"Business Services","class":"Public"};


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

        //swot_json = {"sources": ["https://intelligence.kable.co.uk"], "swot": {"strengths_summarize":{"sasa":"asasas"}, "strengths": [{"Description": "Genpact\u2019s wide service offerings enable it to enhance its scalability to cater to the distinctive requirements of its clientele. The company offers a range of enterprise general and administrative, industry-specific and technology services that concentrate on the transactional, managerial, reporting and planning needs of its clients. The company provides business process management services to a variety of industries including automotive, banking and financial services, chemicals and specialty products, CPG and retail, healthcare-payer, healthcare-provider, hi-tech and electronics, insurance, manufacturing, oil and gas and energy, pharmaceuticals, and transportation and logistics industry. With broad industry domain expertise, the company provides most suitable solutions for the specific process requirements of its clients. The service portfolio of the company includes finance and accounting, procurement and supply chain, collections and customer service, human resource services, content services, IT infrastructure services, enterprise application services, analytics and research, risk management services, reengineering, insurance operational solutions, banking operational solutions, investment management, healthcare operational solutions, pharmaceutical operational solutions, retail and CPG operational solutions and automotive operational solutions. Such a broad service offerings drives the company\u2019s top-line performance.", "Sequence": "2", "Type": "Strengths", "Id": "267803", "Title": "Wide Range of Services"}, {"Description": "Genpact\u2019s strong client base has built its brand equity and helped the company in establishing itself as a leading provider of business process management and services, ensuring its future business prospects. The company succeeded in providing the clients\u2019 needs and requirements effectively. GE has been the company\u2019s loyal client since inception and accounted for 18.7% of its total revenue in FY2015. Currently, the company provides services to most of the GE\u2019s business units such as GE capital, aviation, energy management, oil and gas, renewables, healthcare, power and water, transportation, digital and corporate. The company offers services to over 700 clients spread across different industries and geographies. The company generated approximately US$2 billion revenue from global clients in 2015, which accounted for 81.3% of the its total revenue. Genpact offers services to nearly one fifth of the Global Fortune 500 companies which include Citigroup, GE, AstraZeneca, Nissan, Walgreens, Heineken, Honeywell, Merck, Wells Fargo, Boeing and GlaxoSmithKline. In FY2015, top 10 clients accounted for 36.9% of the company\u2019s total revenue. Therefore, strong client base helps the company in attracting larger business, while improving its top-line performance.", "Sequence": "2", "Type": "Strengths", "Id": "280359", "Title": "Strong Client Base"}, {"Description": "Genpact recorded a strong operating performance in FY2015, during which it recorded revenue of US$2.5 billion, with an annual growth of 8%, at a CAGR of 11.4% during FY2011-2015. The increase was primarily a result of growth in business process outsourcing services and depreciation of foreign currencies against the US dollar. The company\u2019s operating margin was 13.2% in FY2015, which was marginally higher than its operating margin of 13% in FY2014. Its return on equity (ROE) was 18.4% during the review period, significantly higher than its ROE of 14.9% in the previous year. A strong operating performance helps enhance investor confidence and improve the company\u2019s growth prospects.", "Sequence": "3", "Type": "Strengths", "Id": "280361", "Title": "Strong Operating Performance"}], "threats": [{"Description": "Genpact operates in a highly competitive, fragmented and dynamic market. It faces competition from firms that offer products and services similar to those being offered by the company. In addition, the company also competes with its clients\u2019 in-house capabilities to perform competitive functions. Genpact competes on factors such as customer relationships, service quality, price, breadth and depth of process and technology expertise, global delivery capclickabilities, knowledge of industries served and marketing and sales capabilities. Few of the competitors of the company are large companies with greater financial and other resources than Genpact. The company\u2019s key competitors include Wipro Limited, Tata Consultancy Services Limited, Infosys Limited, Accenture Plc, Bayer Business Services GmbH, and ExlService Holdings, Inc. Rising competition could make it difficult for the company to attract and retain customers and the market share of the company could be severely affected. Intense competition could have negative impact on the company\u2019s operations as any failure to compete effectively in areas such as pricing, services and quality could negatively impact the revenue and overall performance of the company.", "Sequence": "2", "Type": "Threats", "Id": "20656", "Title": "Intense Competition"}, {"Description": "Unfavorable changes in foreign currency exchange rates are likely to increase the expenses for the company. Genpact has operations in 25 countries and recorded 87.6% of its total sales from international customers during FY2015. The non-US$ currencies\u2019 such as INR, AUD, CNY and JPY appreciation over US$ or vice versa could incur additional costs to the company, as well as increase capital expenditures in US$ terms. This may impact the company's competitive position against its close competitors such as Wipro Limited and Infosys Limited, in turn affecting its profitability.", "Sequence": "2", "Type": "Threats", "Id": "22376", "Title": "Foreign Currency Fluctuations"}, {"Description": "The technology market is subject to rapid changes, and, to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and in order to increase its sales, the company needs to adapt to the rapidly changing business environment.", "Sequence": "6", "Type": "Threats", "Id": "12816", "Title": "Rapidly Changing Technology"}], "opportunities": [{"Description": "Strategic acquisitions will expand the market reach of the company, which in turn will drive its top-line performance. In September 2015, the company signed an agreement to acquire Endeavour Software Technologies Private Limited, a mobile digital solutions provider in Austin, Texas and Bangalore, India. This acquisition will expand the company\u2019s operations in the US and India. This will also add mobile consulting, architecture and design, implementation, and testing services to the company\u2019s service portfolio. Earlier, in August 2015, the company acquired the U.K. OpenWealth platform from Citibank, N.A. for a value of US$3.4 million. This acquisition will set up the company\u2019s presence in wealth platform market. Such acquisitions will strengthen the company\u2019s portfolio of information technology consulting services and are likely to enhance Genpact\u2019s business across the US and the UK. ", "Sequence": "1", "Type": "Opportunities", "Id": "267808", "Title": "Strategic Acquisitions "}, {"Description": "Strong business partnerships can help companies to benefit from synergies. Genpact has collaborated with several companies to support its development. In April 2016, the company collaborated with BPI Technologies Corporation to offer gross-to-net sales (GTN) automation services across forecasting, price impact modeling, data validation, accrual management, and reconciliation functions to biotech, pharmaceutical and medical device companies. In February 2016, the company announced that it would partner with NASCO to offer digital solutions to the US healthcare market. In December 2015, the company partnered with Arria NLG to change the way of how financial services companies, banks, and other enterprises leverage automation and execute complex business reporting processes. These partnerships can support the sharing of best practices, reduce expenses and ensure that contract deadlines are met.", "Sequence": "1", "Type": "Opportunities", "Id": "280360", "Title": "Business Expansion Initiatives"}], "weaknesses": [{"Description": "The declining cash position could be a major cause of concern to the company. As of December 2015, the company had cash and short term investments of US$452.7 million compared to US$463.5 million in the previous year, representing an annual decline of 2.3%. Furthermore, the cash and short term investments declined by 19.4% from FY2013 to FY2014. This resulted in the company recording negative cash flow from financing and investing activities of US$319.4 million in FY2015. Therefore, declining cash position illustrates the company\u2019s failure to secure capital requirements.\n", "Sequence": "3", "Type": "Weaknesses", "Id": "267806", "Title": "Declining Cash Position"}]}, "summary": "Genpact is a provider of business processes management services. Strong operating performance, wide range of services and strong client base are its key strengths, even as declining cash position remains an area of concern. Going forward, foreign currency fluctuations, rapidly changing technology and intense competition may affect the company\u2019s business and profitability. However, strategic acquisitions and business expansion initiatives may present new growth opportunities for the company."};

        swot_html = '';
        for1_html = '';
        var org_data = {};
        if(swot_json.sources){
            setSource('sec3',swot_json.sources[0]);
        }
        for(var key in swot_json.swot){
            if(key.indexOf("summarize") === -1){
                org_data[key] = swot_json.swot[key];
                continue;
            }
            for1_html = swotHtml(swot_json.swot[key]);
            var div_key = key.split("_")[0];
            $("#" + div_key).html(for1_html);
        }

        localStorage.setItem('swot',JSON.stringify(org_data));

    //$('.readmore-limit').dotdotdot({
    //});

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
    console.log(" overview ui", tata_overview.overview_data);
    if(tata_overview && tata_overview.overview_data)
    {
        localStorage.setItem('company_overview',JSON.stringify(tata_overview.overview_data));
        overview(tata_overview.overview_data);
        setTimeout(function(){
            $('.loader').hide();
        },1000);
        enableTabs('overview','sec1');
    }

});


socket.on("tata_autocomplete", function(data){
    console.log(" auto company names", data);
    if(tata_overview)
    {

        (tata_overview.overview_data);

    }

});

socket.on("tata_strategy_to_ui", function(tata_strategy){
    console.log("ui-----------strategy", tata_strategy);
    if(tata_strategy && tata_strategy.strategy_data && tata_strategy.strategy_data.source){
        setSource('sec4',tata_strategy.strategy_data.source);
    }
    if(tata_strategy && tata_strategy.strategy_data && tata_strategy.strategy_data.data){
        createStratergy(tata_strategy.strategy_data.data);
        localStorage.setItem('strategy',JSON.stringify(tata_strategy.strategy_data));
        setTimeout(function(){
        $('.loader').hide();
    },1000);
        enableTabs('strategy','sec4');
    }

});

socket.on("tata_swot_to_ui", function(tata_swot){
    console.log("tata_swot.swot_data::: ", tata_swot.swot_data);
    if(tata_swot && tata_swot.swot_data){
        swot(tata_swot.swot_data);
        enableTabs('swot','sec3');
        setTimeout(function(){
        $('.loader').hide();
    },1000);
    }
});

socket.on("tata_finance_to_ui", function(tata_finance){
    console.log("tata_finance.finance_data::: ", tata_finance.finance);
    if(tata_finance && tata_finance.finance){
        finance(tata_finance.finance);
        localStorage.setItem('financial_overview',JSON.stringify(tata_finance.finance));
        setTimeout(function(){
        $('.loader').hide();
    },1000);
        enableTabs('finance','sec2');
    }
});



socket.on("tata_ict_to_ui", function(ict_data){
    console.log("tata_ICT.: ", ict_data);

    if(ict_data && ict_data.ict_data && !$.isEmptyObject(ict_data.ict_data)){
        if(ict_data.ict_data.source){
            setSource('sec5',ict_data.ict_data.source);
        }
        localStorage.setItem('ict',JSON.stringify(ict_data.ict_data));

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
});

socket.on("tata_people_to_ui", function(people_data){
    console.log("people.data::: ", people_data);
    ui_people_data = JSON.parse(people_data.people_data)
    if(people_data && people_data.source){
        setSource('sec6',people_data.source);
    }
    if(people_data && ui_people_data && ui_people_data.length > 0){
        localStorage.setItem('key_people',JSON.stringify(ui_people_data));
         orgChart(ui_people_data);
        setTimeout(function(){
        $('.loader').hide();
    },1000);
        enableTabs('people','sec6');
    }
});


socket.on("tata_recent_development_data_to_ui", function(recent_dev){
    console.log("tata_recent_development_data_to_ui .data::: ", recent_dev.recent_development_data);
    if(recent_dev && recent_dev.recent_development_data && !$.isEmptyObject(recent_dev.recent_development_data)){
        createRecentDevelopmentTable(recent_dev.recent_development_data);
        localStorage.setItem('recent_development',JSON.stringify(recent_dev.recent_development_data));
        setTimeout(function(){
        $('.loader').hide();
    },1000);
        enableTabs('development','sec7');
    }

});


socket.on("tata_client_relation_socket_to_ui", function(client_relation){
    console.log("tata_client_relation_socket_to_ui .data::: ", client_relation);
     if(client_relation && client_relation.client_relation_data && !$.isEmptyObject(client_relation.client_relation_data)){
        createClientRelation(client_relation.client_relation_data);
        localStorage.setItem('client_relations',JSON.stringify(client_relation.client_relation_data));
        setTimeout(function(){
        $('.loader').hide();
    },1000);
       enableTabs('client_relations','sec9');
    }
});

socket.on("tata_geographic_presence_to_ui", function(geograph_data){
    console.log("tata_geographic_presence_to_ui .data::: ", geograph_data.geographic_presence_data);
     if(geograph_data && geograph_data.geographic_presence_data && !$.isEmptyObject(geograph_data.geographic_presence_data)){
        createGeographData(geograph_data.geographic_presence_data);
        localStorage.setItem('geographical_presence',JSON.stringify(geograph_data.geographic_presence_data));
        setTimeout(function(){
        $('.loader').hide();
    },1000);
       enableTabs('geographical_presence','sec8');
    }
});

socket.on("tata_download_link_to_ui", function(link){
    console.log("tata_download_link_to_ui .data::: ", link);
     if(link){
        createDownloadLink(link);
    }
});



function finance(data){
    var div_class = '';
    if(data.source){
        setSource('sec2',data.source);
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
    if(company){
        $('.loader').show();
          var date = new Date();
                var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                date = new Date(timestamp);
         var time_stamp = date.getTime();
                time_stamp = time_stamp /1000;
        var dataTosSend = {'company':company, 'timestamp': time_stamp ,"remote_ip":remote_ip};
        $('#search_bar').val(company);
        $('#search_bar').attr('data-com_name',company);

        if(section){

          var sec_mapping = {"company_overview":"overview","financial_overview":"finance","swot":"swot","strategy":"strategy","ict":"ict","key_people":"people","recent_development":"development","geographical_presence":"geographical_presence","client_relations":"client_relations"};
          var tab = sec_mapping[section];
          console.log("section",tab);
          $('#'+tab).removeClass('disabled');
          $('#'+tab+' a').attr('data-toggle','tab');
          $('#'+tab+' a').click();
        }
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
        insertParam("company",$(this).attr('data-name'));
        clearData();

        $('.loader').show();
        $(".ui-autocomplete").addClass('ui-helper-hidden-accessible');

    });


}
function insertParam(key, value)
{
    key = encodeURI(key); value = encodeURI(value);

    kvp = key + '=' + value;
    var url = window.location;
    console.log(url);
    url = url.href.split('?')[0];
     console.log("kvp",kvp);

    history.pushState("", "", url+'?'+kvp);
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
