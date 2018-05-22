var serverIp = '';
var serverPort = '';
var username = '';
var bot_id_name = "";
var offset = 0;
var limit = 10;
var comapny_name  = '';
var people_tab="";
var filterYearChange = false;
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
// console.log("serverIp", serverPort);
var serverUrl = "http://" + serverIp + ":" + serverPort;

    // serverUrl = "http://35.230.19.148:8054";


var socket = io.connect(serverUrl,{transports:['websocket']});

// console.log("-----------------------",serverUrl);
// serverUrl = "https://asmiuat.com";
var socket = io.connect(serverUrl,{transports:['websocket']});

var stats = {status: true, nlpbot: 0, bot: 0};
var myId = '';

// var req = new XMLHttpRequest();
// req.open('GET', document.location, false);
// req.send(null);
// var headers = req.getAllResponseHeaders().toLowerCase();
var remote_ip = "default-user";
// if (headers.split("\n").length > 4) {
//     console.log(headers)
//     remote_ip = headers.split("\n")[4].replace("access-control-allow-origin: ", "").trim().split(":");
//     remote_ip = remote_ip[remote_ip.length -1];
//     console.log(remote_ip)
// }

/*
* this function gets clients timezone
* params --
* return timezone
*/
function getTimeZone(){
  return jstz.determine().name();
}

 var map_dct_tab_sec= {
            "overview" : "sec1", "finance" : "sec2", "swot" : "sec3",
            "strategy" : "sec4", "ict" : "sec5", "people" : "sec6",
            "development" : "sec7", "geographical_presence" : "sec8", "client_relations" : "sec9", "vendor": "sec10","sharepoint":"sec11", "crisil":"sec12", "heatMap":"sec13"
    }
    var map_dct_tab = {
            "overview" : "overview", "finance" : "finance", "swot" : "swot",
            "strategy" : "strategy", "ict" : "ict", "people" : "people",
            "development" : "recent_development", "geographical_presence" : "geographical_presence", "client_relations" : "client_relation","vendor":"vendor","crisil":"research","sharepoint":"sharepoint", "heatMap":"heatmap"

        }

// var collapse = ["company_overview_crisil", "recent_news_crisil", "product_crisil", "shareholding_pattern", "financial_results", "expansion_details", "technology", "plant_locations", "plant_crisil", "financial_analysis"];
var collapse = ["company_overview_crisil", "recent_news_crisil", "product_crisil", "shareholding_pattern", "financial_results", "expansion_details", "technology", "plant_locations", "financial_analysis"];
function sharePointFeedback(feedback_val){
    var choice = $('#feedback_text').attr('data-link');
    //var Id = $('#feedback_text').attr('data-qid');
    var query = $('#search_bar').val();
    var hyper_link = $('#feedback_text').attr('data-link');
    var tabName = $('#feedback_text').attr('data-value');
    //var pptx = $('#feedback_text').attr('data_file');
    var source_name = $('#source_url').val();
    var company_name = $('#search_bar').attr('data-com_name');
    var company_id = $('#search_bar').attr('data-com_id');
    var key_points = $('#key_points').val();
    // console.log("---------------",feedback_text)
   if (choice && hyper_link){
      var data = {  "user_id":"",
                    // "query_id": QId,
                    "query": query,
                    "hyper_link": hyper_link,
                    "source": source_name,
                    "source_name": "sharepoint",
                    "downvote": "0",
                    "id": hyper_link,
                    "sentiment":choice ,
                    "upvote": "0",
                    "feedback_text": feedback_val,
                    "net_result" : "0",
                    "tab_name": tabName,
                    "company_name" : company_name,
                    "key_name" : "sharepoint",
                    "key_points" : key_points,
                    "company_id" : company_id}


      // console.log("share ------", data);
      socket.emit('get_sharepoint_feedbak_bot',data);

      $('.alert-success').fadeIn("slow");
      $(this).prop("disabled",true);
      setTimeout(function(){
          $('.alert-success').fadeOut();
          $('#source_url').val('');
          $('#key_points').val('');
          $('#feedback_submit').prop("disabled",false);
          $('#feedback_modal').modal('toggle');
          resetAttributes();
      },500);
     }
}

 // swapnilg overview
function tabFeedbackBtn(tab_name, not_empty_data) {

    // console.log('tab_name: ', tab_name, 'not_empty_data: ', not_empty_data);

    var sec_name = map_dct_tab_sec[tab_name];
    var tab_orig_name = map_dct_tab[tab_name]

    var fdbkbtn_html = "<input type ='button' class='tabfeedback_btn' id = "+map_dct_tab[tab_name]+" data-val = "+tab_orig_name+" data-type = 'btn_feedback'  value='Send Feedback'>"

    var class_sec = ".class_" + sec_name;

        $(class_sec).html("")
        $(class_sec).html('<div style="float:right;">'+fdbkbtn_html+'</div><a href="" download  class=" btn btn-info dwnld-btn">Download</a>')


      if(!not_empty_data){

        if(tab_name == 'client_relations'){
        
          $(class_sec).siblings().hide();
          var er_html = '<div class="alert alert-danger alert-dismissible" role="alert"><span>Data Not Found.</span></div><div style="clear:both; width:100%; margin-bottom:20px;"></div>';
          $(class_sec).html('<div style="float:right;">'+fdbkbtn_html+'</div><a href="" download  class=" btn btn-info dwnld-btn">Download</a>'+er_html);
          
          // console.log('client_else++++++++++++');
          
          $('.client_sfdc').parent().show();
          $('.client_sfdc').show();

        }else{
          $(class_sec).siblings().hide();
          var er_html = '<div class="alert alert-danger alert-dismissible" role="alert"><span>Data Not Found.</span></div><!--<a href="" download  class=" btn btn-info dwnld-btn">dwnld-btn</a>-->';
          $(class_sec).append(er_html);
        }        
          
                
      } else {
        $(class_sec).siblings().show();
      }

}

/*
* this function creates html table for given data
* params data {}
* return string (html of table)
*/
function createTable(data, divId, offset){
  var html = '';
  // data = data[0];
  var  no_of_tablerow = 0;

  if (checkObject(data)) {

    if (offset <= 0) {
      // create headings
      var headings = data[0];
      delete data[0];
        if (checkObject(headings) && !offset) {
          var hd_class_name  = '';
          html += '<thead><tr>';
          html += '<th style="padding-left: 20px;">No</th>';
          for(var row in headings){
            if (headings[row]) {
              html += '<th class="'+hd_class_name+'">'+heading_processor(headings[row])+'<div class="dropdown"></div></th>';

            }
          }
          html += '</tr></thead>';
        }
    }

      // create row
        html += '<tbody id="tableList">';
        // var cnt = offset + 1;
        var cnt = 1;
        var sh_cnt = cnt;

        // for(row in data){
        //   console.log("sh_cnt" , sh_cnt);
        //   html += createRow(data[row], sh_cnt);
        //   cnt++;
        //   no_of_tablerow++;
        // }

        for(row in data){

          if (cnt < 10) {
            sh_cnt = "0"+cnt;
          } else {
            sh_cnt = cnt;
          }
          html += createRow(data[row], sh_cnt);
          cnt++;
          no_of_tablerow++;
          //console.log("aaa" , no_of_tablerow);
        }

        html += '</tbody></table>';

    }

    return html;
}


function createRow(data, sh_cnt){
  //console.log("Data", data);
  var html = '';
  html += '<tr><td style="padding-left: 20px;">'+sh_cnt+'<div class="dropdown"><a class="dropdown-toggle table_acrion_btn" data-toggle="dropdown"></a><div class="dropdown-menu"><a class="dropdown-item deleteRow" href="javascript:void(0);">Delete entire row</a></div></div></td>';
  var rw_class_name = "";
  var rw_html = '';
  var rw_key = '';
  var myId = '';

  for(var sub_row in data){

    //console.log("++++data",sub_row);
    if (data[sub_row]) {

      rw_html = data[sub_row];
      rw_key = sub_row;
      rw_class_name = "";

      if(sub_row == "my_id"){
        myId = data[sub_row];
      }

      html += '<td class="'+rw_class_name+'">'+rw_html+'</td>';

      // html += '<td class="'+rw_class_name+'">'+'<input type="text" value="'+rw_html+'" style="width:auto; border:0px; background-color: transparent;"></input>'+'</td>';
    }else{
      html += '<td class="'+rw_class_name+'">'+'--'+'</td>';
    }

  }

  html += '</tr>';
  return html;
  //console.log("----" , no_of_tablerow % 15);

}

function tableForGivenData(data, divId){

  var html = createTable(data, divId , 0);
  $('#' + divId).html(html);
  console.log("################", divId);
}

function tableForShareholding(data){
    var html = "";
    if (checkObject(data)) {
      html += '<div class="table-responsive">';
      html += '<table class="table table-striped" id="shareholding_data_table">';
      html += '</table>';
      html+= '</div>';
      $('#shareholding_pattern_list').html(html)
      var html = createTable(data, "shareholding_data_table" , 0);
      $('#shareholding_data_table').append(html);
    }
}

function tableForPlantLocations(data){
  // console.log('DDDDDDDDDDDDDD', data)
    var html = "";
    if (checkObject(data)) {
      html += '<div class="table-responsive">';
      html += '<table class="table table-striped" id="plantlocation_data_table">';
      html += '</table>';
      html+= '</div>';
      $('#plant_locations_list').html(html)
      var html = createTable(data, "plantlocation_data_table" , 0);
      $('#plantlocation_data_table').append(html);
    }
}


function tableForShareholdingHeading(data)
{
       var html = "";
       var cnt = 0;
       var html_inner = "";
  if (checkObject(data)) {
    for(var row in data){
        html = "";
        html += '<h5>'+row+'</h5>';
        $('#shareholding_pattern_list').append(html);
        for (var sub_row in data[row]) {
          cnt++;
            html_inner = "";
            html_inner += '<h6>'+sub_row+'</h6>';
            html_inner += '<div class="table-responsive">';
            html_inner += '<table class="table table-striped" id="shareholding_table_'+cnt+'">';
            html_inner += '<thead><tr>';
            html_inner += '<th rowspan="3" style="padding-left: 20px;">No</th>';
            html_inner += '<th rowspan="3">CATEGORY OF SHAREHOLDER</th>';
            html_inner += '<th rowspan="3">NO. OF SHARE-HOLDERS</th>';
            html_inner += '<th rowspan="3">TOTAL NO. OF SHARES</th>';
            html_inner += '<th rowspan="3">TOTAL NO. OF SHARES HELD IN DEMATERIALIZED FORM</th></tr>';
            html_inner += '<tr><th colspan="2">TOTAL SHAREHOLDING AS A % OF TOTAL NO. OF SHARES</th>';
            html_inner += '<th colspan="2">SHARES PLEDGED OR OTHERWISE ENCUMBERED</th></tr>';

            html_inner += '<tr><th>AS A % OF (A+B)</th>';
            html_inner += '<th>AS A % OF (A+B+C)</th>';
            html_inner += '<th>NUMBER OF SHARES</th>';
            html_inner += '<th>AS A % OF TOTAL NO. OF SHARES</th></tr>';
            html_inner += '</table>';
            html_inner+= '</div>';
            $('#shareholding_pattern_list').append(html_inner);
            var html1 = createTable(data[row][sub_row], "shareholding_table_"+cnt , 1);
            $("#shareholding_table_"+cnt).append(html1);
        }
    }
  }
}

//function tableForFinanceMoney()
//{
//  if (checkObject(data)) {
//    html += '<div class="table-responsive">';
//    html += '<table class="table table-striped" id="finance_results_table">';
//    html += '</table>';
//    html+= '</div>';
//    $('#financial_results_list').append(html)
//    var html = createTable(data, "finance_results_table" , 0);
//    $('#finance_results_table').append(html);
//  }
//}


function tableForFinanceMoney(data)
{
   var html = "";
  if (checkObject(data)) {
    html += '<div class="table-responsive">';
    html += '<table class="table table-striped" id="finance_results_table">';
    html += '</table>';
    html+= '</div>';
    $('#financial_results_list').append(html)
    var html = createTable(data, "finance_results_table" , 0);
    $('#finance_results_table').append(html);
  }
}


function tableForFinanceAnalysis(data)
{
   var html = "";
  if (checkObject(data)) {
    html += '<div class="table-responsive">';
    html += '<table class="table table-striped" id="finance_analyst_table">';
    html += '</table>';
    html+= '</div>';
    $('#financial_analysis_list').append(html)
    var html1 = createTable(data, "financial_analysis" , 0);
    $('#finance_analyst_table').append(html1);
  }
}


function tableForFinance(data){
var html = "";
if (checkObject(data.yearly)) {
  html += '<div class="table-responsive">';
  html += '<h5>Yearly</h5>';
  html += '<table class="table table-striped" id="finance_yearly_table">';
  html += '</table>';
  html+= '</div>';
  $('#financial_results_list').html(html)
  var html = createTable(data.yearly, "finance_yearly_table" , 0);
  $('#finance_yearly_table').append(html);
}
if (checkObject(data.quarterly)) {
  html += '<div class="table-responsive">';
  html += '<h5>Quarterly</h5>';
  html += '<table class="table table-striped" id="finance_quarterly_table">';
  html += '</table>';
  html+= '</div>';
  $('#financial_results_list').append(html)
  var html = createTable(data.quarterly, "finance_quarterly_table" , 0);
  $('#finance_quarterly_table').append(html);
}

}





function convertDataForIntentChart(data){
  var categories_data =  [];
  var series_data = [];
  var c20 = d3.scale.category20();
  var margin = {"top":10, "bottom":50, "left":80, "right":120};
  $('#intent_chart').show();
  var act_width = $( '#intent_chart').actual( 'outerWidth' );
  // console.log("================",data);
  var cnt = 0;
  for (var row in data) {
    //console.log("_____________",data[row]);
        var sub_series = {};
        sub_series["key"] = heading_processor(row);
        sub_series["values"] = [];
        if (cnt <= 3) {
            if (cnt == 0) {
                sub_series['mean'] = 50;
            };
          sub_series["visible"] = true;
        } else {
          sub_series["visible"] = false;
        }
        sub_series["color"] = c20(cnt);
        var count = 0;
      for(var sub_row in data[row]){
        //console.log(data[row][sub_row],"========", row);
        categories_data.push(data[row][sub_row].week);
        sub_series["values"].push({x: count, y:data[row][sub_row].score, label:data[row][sub_row].week});
        count ++;

      }
      cnt++;
    series_data.push(sub_series);

  }
  // console.log("data---------",series_data);
  $('#intent_chart').html("");
  $('#intent_chart').append('<h4 style="text-align: center;">Weekly Intent Chart</h4>');

  createSvg('intent_chart', '450px', act_width);
  nv.addGraph(function() {
      chart = nv.models.lineChart((act_width - margin.right - margin.left))
          .options({
              duration: 300,
              useInteractiveGuideline: false,

          })

      .margin(margin)
    ;

      chart.xAxis
          .axisLabel("")
          .tickFormat(function(d) {  return categories_data[d]})
      ;
      chart.yAxis
          .tickSize(10)
          .axisLabel('')
          .tickSize(10)
        .ticks(10)
        .tickFormat(function(d){
          if (d == 50) {
              return "Engagement Point"
          }
        })

      ;





      d3.select('#intent_chart_svg')
         .datum(series_data)
         .transition().duration(500)
           .call(chart)
           .each("end", function() {
              // console.log("innnnnn---------------");

                d3.select('#intent_chart_svg .nv-y').selectAll('line').filter(function(d){
                     return d ==  50;
                 }).style('stroke','#2C6596').style('stroke-width',3).style("stroke-dasharray", ("3, 3"));
                // var rotateTranslate = d3.svg.transform().rotate(-90).translate(103, -16);
                d3.select('#intent_chart_svg .nv-y').selectAll('text').attr("transform", "translate(-16,-113)rotate(-90)")
                 d3.select("#intent_chart_svg g.nv-legendWrap").selectAll("g.nv-series")
                   .filter(function(d) { return d.visible == false; })
                   .each(function(d) {
                       this.dispatchEvent(new Event("click"));
                   });
           });;


      nv.utils.windowResize(chart.update);

      return chart;
  });

    d3.select("#intent_chart_svg  .nv-legendWrap").selectAll(".nv-series")
                    .filter(function(d) { return d.visible == false; })
                    .each(function(d) {
                      // console.log("innn dispatched");
                        this.dispatchEvent(new Event("click"));
    });


//   Highcharts.chart('intent_chart', {
//     chart:{
//       height: 400,
//     },
//     title: {
//         text: 'Weekly Intent Chart'
//     },
//
//     subtitle: {
//         text: ''
//     },
//
//     yAxis: {
//         title: {
//             text: ''
//         }
//     },
//     credits: {
//        enabled: false
//    },
//     legend: {
//         layout: 'vertical',
//         align: 'right',
//         verticalAlign: 'middle'
//     },
//     xAxis: { categories: categories_data},
//
//
//
//     series: series_data
//
// });



  };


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
      // console.log("source+++++++", source);
      var html = '';
      var str_link = '';
      for (var i = 0; i < source.length; i++) {
        if((source[i].indexOf('http://intelligence.kable.co.uk') !== -1) || (source[i].indexOf('https://client-beta.pivotal.iq') !== -1) || (source[i].indexOf('https://technology.globaldata.com') !== -1)){
           //source[i] = source[i].replace('http://intelligence.kable.co.uk','https://technology.globaldata.com');
           source[i] = "";
        }
	if (sec === "sec6" && typeof source[i] !== "undefined" && source[i].length > 0 ){
            if((source[i][0].indexOf('http://intelligence.kable.co.uk') !== -1) || (source[i][0].indexOf('https://client-beta.pivotal.iq') !== -1) || (source[i][0].indexOf('https://technology.globaldata.com') !== -1)){
           source[i][0] = source[i][0].replace('http://intelligence.kable.co.uk','https://technology.globaldata.com');
           source[i][0] = "";
        }
        }

	if (source[i]){
    // console.log("blank");
          html += '<a class="" href="'+source[i]+'" target="_blank">'+source[i]+'</a>';
      }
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
    function checkExistance(company_id,companies_id){
      for(var i=0; i<companies_id.length; i++)
        if(companies_id[i] == company_id) return true;
      return false;
    }
    function getCurrentCompany() {
       var id = $('#search_bar').attr('data-com_id');
       return id;
    }

    function overview(table_json) {
        //table_json = {"company_data":{"partners":[],"overview":{"website":"www.citrix.com","summarized_description":"(Citrix) is a provider of virtualization, networking and cloud infrastructure solutions. Its solutions include workspaces services, delivery networking products, communications cloud and workflow cloud products. The company markets and licenses its products directly to customers, over the web, and through system integrators in addition to value-added resellers, value-added distributors, OEMs and service providers.","description":"Citrix Systems, Inc. (Citrix) is a provider of virtualization, networking and cloud infrastructure solutions. It undertakes the designing, development and marketing of technology solutions that enable information technology (IT), services to be securely delivered on demand. Its solutions include workspaces services, delivery networking products, communications cloud and workflow cloud products. The company markets and licenses its products directly to customers, over the web, and through system integrators in addition to value-added resellers, value-added distributors, OEMs and service providers. The company, along with its subsidiaries and representative offices, operates in Americas, Europe, the Middle East and Africa; and Asia-Pacific. Citrix is headquartered in Fort Lauderdale, Florida, the US.","founder":"Ed Iacobucci","employees":"9,600","headquarter":"Fort Lauderdale, United States Of America","founded":"1989","address":"851 West Cypress Creek Road, Fort Lauderdale, United States Of America, 33309","geographic_presence":"Located in Hong Kong, India, Switzerland, United States of America","industry_type":"","class":"Public"},"segments":"","clients":[],"sources":["http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=citrix systems, inc.&n=329","http://en.wikipedia.org/?curid=309948"],"products":["application delivery industry, virtualization software (daas), saas, cloud, and networking"],"owner":[],"key_financials":{"total_assets":"us$5,481.438 million (2015)","revenue":"3,418","operating_income":"us$350.085 million (2015)","gross_profit":"","fiscal_year_end":"December","net_income":""},"key_insights":""},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"company_data":{"partners":[],"founder":[],"source_link":[""],"segments":"","clients":[],"sources":["https://intelligence.kable.co.uk","https://en.wikipedia.org/"],"products":[],"overview":{"website":{"downvote":0,"upvote":0,"source_name":"","source_link":"","id":"1","net_result":0},"summarized_description":{"downvote":0,"upvote":0,"id":"3","net_result":0,"source_name":"","source_link":""},"description":{"id":"5","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""},"employees":{"id":"7","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""},"headquarter":{"id":"8","downvote":0,"net_result":0,"upvote":0,"source_name":"","source_link":""},"founded":{"id":"10","net_result":0,"downvote":0,"upvote":20,"source_name":"","source_link":""},"address":{"id":"12","downvote":0,"upvote":0,"net_result":0,"source_name":"","source_link":""},"geographic_presence":{"downvote":0,"upvote":0,"id":"13","net_result":0,"source_name":"","source_link":""},"industry_type":{"downvote":0,"upvote":0,"id":"14","net_result":0,"source_name":"","source_link":""},"class":{"net_result":0,"downvote":0,"id":"15","upvote":-5,"source_name":"","source_link":""}},"owner":[],"key_financials":{"total_assets":"","revenue":"37,047","operating_income":"","gross_profit":"","fiscal_year_end":"May","net_income":""},"key_insights":""},"company_name":"oracle"}}
        var overview_data = table_json;
        if(!checkObject(table_json)) return; //return if no data
        // $('#checkbox_overview').closest(".tabs_checkbox").css('visibility','visible');
        $('#checkbox_overview').closest(".tabs_checkbox").css('display','block');
        var table_html = '';
        var btn_html = '<div class="like-btn"><a href="" class="up-btn" data-value="company_overview"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="company_overview"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
        if(checkObject(table_json.source_link)){
            setSource('sec1',table_json.source_link);
        }
        if(checkObject(table_json.overview)) {

          for(var key in table_json.overview){
              if (table_json.overview[key] && table_json.overview[key] !== ''){

                  if (typeof table_json.overview[key] === "Array") {
                      if (key == "founder" || key == "geographic_presence") {
                          continue;
                      }
                      if (table_json.overview[key].length < 0) {
                          continue;
                      }
                  }
                  btn_html = '<div class="like-btn"><a href="" class="up-btn" data-value="company_overview" data-key="'+key+'"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="company_overview" data-key="'+key+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                  if (key == "subsidiary") {
                    if (checkObject(table_json.overview[key])) {
                        createSubsidery([table_json.overview[key]], btn_html);
                    }
                  } else {
                    if(key == "description"){
                        if(table_json.overview['summarized_description'] !== '' ){

                            // table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center" style="cursor: pointer;text-align: justify;" data-toggle="popover" title="'+heading_processor(key.toString())+'" data-content="'+table_json.overview[key]+'" >'+ table_json.overview['summarized_description'] + btn_html +'</td></tr>';
                            table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center" style="text-align: justify;">'+ table_json.overview['summarized_description'] +' <a href="javascript:void(0);" data-toggle="modal" data-target="#description">read&nbsp;more...</a><br/>'+ btn_html +'</td></tr>';
                            $('#whole_description').html(table_json.overview[key]);
                            $('#descriptionTitle').html(heading_processor(key.toString()));
                        }
                        else{
                            table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ table_json.overview[key] + btn_html +'</td></tr>';
                        }
                    }else if(key != "summarized_description" ){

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
        $('#checkbox_client_relations').closest(".tabs_checkbox").css('display','block');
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
            $('#checkbox_swot').closest(".tabs_checkbox").css('display','block');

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
            if( swot[values].Description){
                var title = swot[values].Title ? swot[values].Title : '';
                for1_html += '<li>'+ title +'<ul class="swot-child"><li>'+ swot[values].Description +'</li></ul></li>';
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

socket.on('receivedAddrsList', function(data){
   renderAddrList(data);
  });

socket.on('connect', function(){
    var timestmp = new Date().getHours();
     // console.log("connect")
    socket.emit("connected",{});
    initial_flag = 1;
});


//to display textarea comment on research tab
socket.on('show_research_comment', function(data){
    $('#comment').val(data);
});



// socket.on('disc_count', function(data) { //connected event
//     stats = data.stats;
//     changeStats(stats);
// });

socket.on('reconnect', function() { //reconnect event
    //socket.emit('authenticate', {token: username , initial_flag : initial_flag });
});

socket.on('server_connected', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
});

socket.on('resp_company', function(data) { //connected event
    // console.log(data,"for mssssggg");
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
    // $('#search_bar').attr('data-com_id',"");
    // $('#search_bar').attr('data-com_name',"");
    // $('#search_bar').attr('data-resolve',"");

});


socket.on('tata_not_found_to_ui', function(data) { //connected event
     $('.loader').hide();
     clearData();
    showAlert("<strong>No Data Found.<strong>");
});


socket.on("tata_heatmap_data_to_ui", function(tata_heatmap){
     // console.log("ui-----------heatmap", tata_heatmap);
    if (checkObject(tata_heatmap)) {

      $('.client_sfdc_content').show().css('display','flex');
      if($('.class_sec9').find('.alert').length){
        $('.class_sec9 .alert').remove();
      }
      var company_to_show = getCurrentCompany()
      var company_knock = tata_heatmap.company_id;

      // console.log("heatMap_company_knock:", company_knock , "company_to_show:",company_to_show);

      if (!company_to_show || company_to_show == company_knock){
       // console.log("*************-------IN HEAT MAP-------**********************");
       tabFeedbackBtn("heatMap", true);

       $('#checkbox_heatMap').closest(".tabs_checkbox").css('display','block');

        if(tata_heatmap.data && tata_heatmap.data.current_intent){
          current_intent(tata_heatmap, '#currentaIntent');
        }

        if(tata_heatmap.data && tata_heatmap.data.icp_products){
          createHeatMapList(tata_heatmap, '#ICP');
        }
        if(tata_heatmap.data && tata_heatmap.data.shared_assets){
          createSharedAssets(tata_heatmap, '#sharedAssets');
        }
        if(tata_heatmap.data && tata_heatmap.data.key_people && tata_heatmap.data.key_people.key_records){
          createHeatKeyPeople(tata_heatmap, '.keyPeple_heatMap_container');
        }
        if(tata_heatmap.data && tata_heatmap.data.news){
          createNewsList(tata_heatmap, '.news_list');
        }
        if(tata_heatmap.data && tata_heatmap.data.revenue_dist){
          createRevenueList(tata_heatmap, '.revenue_list');
        }
        if(tata_heatmap.company_name){
          heatMap_companyInfo(tata_heatmap);
        }


          if(tata_heatmap.data.sfdc_snapshot && checkObject(tata_heatmap.data.sfdc_snapshot)){
            $('.middle-col_2').hide();
            $('.middle-col').show();
            $('.bottom_row').show().css('display','flex');
            createSFDC_Snapshot(tata_heatmap, '.SFDC_table');

          }

          if(tata_heatmap.data.sfdc_analysis && checkObject(tata_heatmap.data.sfdc_analysis)){
            // console.log('Innnnnnnnnnnnnnnnnn');
            $('.middle-col_2').hide();
            $('.middle-col').show();
            $('.bottom_row').show().css('display','flex');
            createSFDC_analysis(tata_heatmap, '#SFDC_analysis');
          }



        setTimeout(function(){
                $('.loader').hide();
            },1000);
        enableTabs('heatMap','sec13', false);

      }

    } else{
        enableTabs('heatMap','sec13', false);
        tabFeedbackBtn("heatMap", false);
        if($('#client_table').children().length == 0 && !$('.class_sec9').find('.alert').length){
          $('.class_sec9').find('.dwnld-btn').after('<div class="alert alert-danger alert-dismissible" role="alert"><span>Data Not Found.</span></div>');
        };
        
    }
});


function showAlert(msg){

    $('#msg').html(msg);
    $('.alert').fadeIn("slow");
    setTimeout(function(){
        $('.alert').fadeOut();
    },3000);
}

function enableTabs(tab,sec, flag)
{
    // if(flag == true){
    //   $('#'+tab).removeClass('disabled');
    //   //$('#'+tab).addClass('active');
    // }else{
    //   $('#'+tab).addClass('disabled');
    //   //$('#'+tab).removeClass('active');
    // }

    $('#'+tab).removeClass('disabled');
    $('#'+tab+' a').attr('data-toggle','tab');
    $('#search_bar').removeClass('loading');
    //$('#search_bar').prop('disabled',true);
    $('#search_button').show();


    $('#'+tab+' a').attr('data-toggle','tab');
// console.log("tabLength",$('#'+tab).siblings(':not(.active)').length);
    if($('#'+tab).siblings(':not(.active)').length === 12 && flag){
          // console.log("first tab",tab);
          $('#'+tab+' a').click();
      }

}

socket.on("tata_overview_to_ui", function(tata_overview){
    // console.log(" overview ui", tata_overview);
    var company_to_show = getCurrentCompany();
    // console.log("*************-------OVERVIEW----------**********************",company_to_show,tata_overview["company_id"],(!company_to_show || company_to_show == tata_overview["company_id"]));
    if(checkObject(tata_overview) && checkObject(tata_overview.company_data))
    {
      if(!company_to_show || company_to_show == tata_overview["company_id"]){
        // console.log("*************-------IN-------**********************");
          $('#checkbox_overview').closest(".tabs_checkbox").css('display','block');
          localStorage.setItem('company_overview',JSON.stringify(tata_overview));
          overview(tata_overview.company_data);
          tabFeedbackBtn("overview", true)
          setTimeout(function(){
              $('.loader').hide();
          },1000);
          enableTabs('overview','sec1', true);
      }
    }else{
        enableTabs('overview','sec1', false);
        tabFeedbackBtn("overview", false)
    }

});



socket.on("tata_sharepoint_to_platform", function(tata_sharepoint){
    // console.log(" sharepoint ui*******************************===", tata_sharepoint);
    var company_to_show = getCurrentCompany();
    //console.log("*************-------SHAREPOINT----------**********************",company_to_show,tata_overview["company_id"],(!company_to_show || company_to_show == tata_overview["company_id"]));

    // console.log("*************-------OVERVIEW----------**********************",company_to_show,tata_sharepoint["company_id"],(!company_to_show || company_to_show == tata_sharepoint["company_id"]));
    if(checkObject(tata_sharepoint) && checkObject(tata_sharepoint.data))
    {
      if(!company_to_show || company_to_show == tata_sharepoint["company_id"]){

      // if(!company_to_show || company){
        // console.log("*************-------IN-------********************** sharepoint");
          $('#checkbox_sharepoint').closest(".tabs_checkbox").css('display','block');
          //localStorage.setItem('company_overview',JSON.stringify(tata_sharepoint));
          create_sharepoint_list(tata_sharepoint.data);

          setTimeout(function(){
              $('.loader').hide();
          },1000);
          tabFeedbackBtn("sharepoint", true)
          enableTabs('sharepoint','sec11', true);
      }
    }else{
        //enableTabs('sharepoint','sec11', false);
        //tabFeedbackBtn("overview", false)
    }


});



socket.on("tata_autocomplete", function(data){
    // console.log(" auto company names", data);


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
      enableTabs('strategy','sec4', true);
  }
}

socket.on("tata_strategy_to_ui", function(tata_strategy){
    // console.log("ui-----------strategy", JSON.stringify(tata_strategy));
    if(tata_strategy && checkObject(tata_strategy.strategy_data) && checkObject(tata_strategy.strategy_data.company_data.source_link)){
        setSource('sec4',tata_strategy.strategy_data.company_data.source_link);
    }

    if(tata_strategy && checkObject(tata_strategy.strategy_data) && checkObject(tata_strategy.strategy_data.company_data.data)){
        var company_to_show = getCurrentCompany()
        var company_knock = tata_strategy.strategy_data["company_id"]
        // console.log("*************-------STRATEGY-------**********************",company_to_show,company_knock,(!company_to_show || company_to_show == company_knock));
        if (!company_to_show || company_to_show == company_knock){
            // console.log("*************-------IN-------**********************");
                $('#checkbox_strategy').closest(".tabs_checkbox").css('display','block');

                tabFeedbackBtn("strategy", true)
                localStorage.setItem('strategy',JSON.stringify(tata_strategy.strategy_data));
                createStratergy(tata_strategy.strategy_data.company_data.data);

                setTimeout(function(){
                $('.loader').hide();
            },1000);
                enableTabs('strategy','sec4', true);
        }
    } else{
        enableTabs('strategy','sec4', false);
        tabFeedbackBtn("strategy", false)
    }

});

socket.on("tata_swot_to_ui", function(tata_swot){
    // console.log("tata_swot.swot_data::: ", tata_swot);
    if(tata_swot && tata_swot.swot_data){
        var company_to_show = getCurrentCompany()
        var company_knock = tata_swot["company_id"]
        // console.log("*************-----SWOT---------**********************",company_to_show,company_knock,(!company_to_show || company_to_show == company_knock));
        if (!company_to_show || company_to_show == company_knock){
            // console.log("*************-------IN-------**********************");
            tabFeedbackBtn("swot", true)
            localStorage.setItem('swot_data',JSON.stringify(tata_swot));
            swot(tata_swot.swot_data);
            enableTabs('swot','sec3', true);
            setTimeout(function(){
            $('.loader').hide();
            },1000);
        }
    }else{
        enableTabs('swot','sec3', false);
        tabFeedbackBtn("swot", false)
    }
});

socket.on("tata_finance_to_ui", function(tata_finance){
    // console.log("tata_finance.finance_data::: ", tata_finance);
    if(checkObject(tata_finance) && checkObject(tata_finance.finance) && checkObject(tata_finance.finance.company_data)){
      var company_to_show = getCurrentCompany()
      var company_knock = tata_finance.finance["company_id"]
      // console.log("*************------FINANCE--------**********************",company_to_show,company_knock,(!company_to_show || company_to_show == company_knock));
      if (!company_to_show || company_to_show == company_knock){
          // console.log("*************-------IN-------**********************");

          $('#checkbox_finance').closest(".tabs_checkbox").css('display','block');

            // console.log("finance inner");
            tabFeedbackBtn("finance", true)
            finance(tata_finance.finance);
            localStorage.setItem('financial_overview',JSON.stringify(tata_finance.finance));
            setTimeout(function(){
            $('.loader').hide();
        },1000);
            enableTabs('finance','sec2', true);
      }
    }else{
        enableTabs('finance','sec2', false);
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
        alert('inside');
          createICTchart('byFunction', ict_data.ict_data.byFunction, '');
          $('.heat_byFunction .container_loader').hide();
          createHeatmap_ICTchart('heat_byFunction', ict_data.ict_data.byFunction, '');

      } else{
          $('#byFunction').html('<p class="bg-danger" style="margin-top: 25%;">No Data Found.</p>');
          $('.heat_byFunction .container_loader').hide();
          $('.heat_byFunction').html('<div class="dataNotFound">No data Found</div>');
      }
      if(ict_data.ict_data.byChannel && !$.isEmptyObject(ict_data.ict_data.byChannel)){
          createICTchart('byChannel', ict_data.ict_data.byChannel, '');
      } else{
           $('#byChannel').html('<p class="bg-danger" style="margin-top: 25%;">No Data Found.</p>');
      }
      if(ict_data.ict_data.bySegment && !$.isEmptyObject(ict_data.ict_data.bySegment)){
          createICTtable(ict_data.ict_data.bySegment);
      } else {

          $('#data_msg').html('<p class="bg-danger">No Data Found.</p>');
      }

      setTimeout(function(){
      $('.loader').hide();
  },1000);
     enableTabs('ict','sec5', true);
  }
}

function getSelectedIct(name){
  var data = localStorage.getItem('ict');

  if (data) {
      data = JSON.parse(data);
      // console.log("OOOOO",data);
      if (name == "all") {
          if (checkObject(data) && checkObject(data.company_data)) {
            var ict_data = {};

            ict_data['ict_data'] = data.company_data;
            $("#pieChartInfoText_byFunction").remove();
            $("#pieChartInfoText_byChannel").remove();
            setICT(ict_data);

          }
      } else {
        if (checkObject(data) && checkObject(data.company_data.country_segment_list) ) {
            var ict_data = {};
            for(var row in data.company_data.country_segment_list){
                if(data.company_data.country_segment_list[row].country_name == name){
                  ict_data['ict_data'] = data.company_data.country_segment_list[row].company_data;
                  $("#pieChartInfoText_byFunction").remove();
                  $("#pieChartInfoText_byChannel").remove();
                  setICT(ict_data);
                }
            }

        }
      }

  }

}
socket.on("tata_ict_to_ui", function(ict_data){
    // console.log("tata_ICT.: ", ict_data);

    if(ict_data && ict_data.ict_data && ict_data.ict_data.company_data && !$.isEmptyObject(ict_data.ict_data.company_data)){
      var company_to_show = getCurrentCompany()
      // console.log("*************------ICT--------**********************",company_to_show,ict_data.ict_data["company_id"],(!company_to_show || company_to_show == ict_data.ict_data["company_id"]));
      if (!company_to_show || company_to_show == ict_data.ict_data["company_id"]){
          // console.log("*************-------IN-------**********************");
            $('#checkbox_ict').closest(".tabs_checkbox").css('display','block');

            localStorage.setItem('ict',JSON.stringify(ict_data.ict_data));
            ict_data.ict_data = ict_data.ict_data.company_data;
            var all_flag = true;
            if (checkObject(ict_data.ict_data) && !checkObject(ict_data.ict_data.byChannel) && !checkObject(ict_data.ict_data.byFunction) && !checkObject(ict_data.ict_data.bySegment) && checkObject(ict_data.ict_data.country_segment_list)) {
                all_flag = false;
            }
            if (checkObject(ict_data.ict_data.country_segment_list) ) {
                createCountrySelector(ict_data.ict_data.country_segment_list, all_flag);
            }else {
              $('#ict_country').hide();
              $('#select_country').html("");
            }
            var ic_data = {};

            if (all_flag) {
                ic_data['ict_data'] = ict_data.ict_data;
            } else {
              // set first company
              if (checkObject(ict_data.ict_data.country_segment_list[0]) && checkObject(ict_data.ict_data.country_segment_list[0].company_data)) {
                    ic_data['ict_data'] = ict_data.ict_data.country_segment_list[0].company_data;
              }

            }
            setICT(ic_data);
            if(ict_data.ict_data.source_link){
                setSource('sec5',ict_data.ict_data.source_link);
            }
            if (ict_data.ict_data.country_list) {

            }

            tabFeedbackBtn("ict", true)

            setTimeout(function(){
            $('.loader').hide();
        },1000);
            enableTabs('ict','sec5', true);
      }
    }else{
        $('.heat_byFunction .container_loader').hide();
        $('#heat_byFunction').html('<div class="dataNotFound">No data Found</div>');
        $('.heat_byChannel .container_loader').hide();
       $('#heat_byChannel').html('<div class="dataNotFound">No data Found</div>');
        enableTabs('ict','sec5', false);
        tabFeedbackBtn("ict", false);
        $('.heat_byFunction .container_loader').hide();
        $('#heat_byFunction').html('<div class="dataNotFound">No data Found</div>');
        $('.heat_byChannel .container_loader').hide();
       $('#heat_byChannel').html('<div class="dataNotFound">No data Found</div>');

    }
});

function setICT(ict_data) {


  if(ict_data.ict_data.byFunction && !$.isEmptyObject(ict_data.ict_data.byFunction))
  {
      createICTchart('byFunction', ict_data.ict_data.byFunction, '');
      $('.heat_byFunction .container_loader').hide();
      createHeatmap_ICTchart('heat_byFunction', ict_data.ict_data.byFunction, '');

  } else{
      $('#byFunction').html('<p class="bg-danger" style="margin-top: 25%;">No Data Found.</p>');
      $('.heat_byFunction .container_loader').hide();
      $('#heat_byFunction').html('<div class="dataNotFound">No data Found</div>');

  }
  if(ict_data.ict_data.byChannel && !$.isEmptyObject(ict_data.ict_data.byChannel)){
      createICTchart('byChannel', ict_data.ict_data.byChannel, '');
      $('.heat_byChannel .container_loader').hide();
      createHeatmap_ICTchart('heat_byChannel', ict_data.ict_data.byChannel, '');

  } else{
       $('#byChannel').html('<p class="bg-danger" style="margin-top: 25%;">No Data Found.</p>');
       $('.heat_byChannel .container_loader').hide();
       $('#heat_byChannel').html('<div class="dataNotFound">No data Found</div>');
  }
  if(ict_data.ict_data.bySegment && !$.isEmptyObject(ict_data.ict_data.bySegment)){
      createICTtable(ict_data.ict_data.bySegment);
  } else {

      $('#data_msg').html('<p classpdf bg-danger">No Data Found.</p>');
  }
}
function testpeople(){


  ui_people_data = people_data.people_data;
  // TODO: json .parse in actual data
  if(people_data && checkObject(ui_people_data) && checkObject(ui_people_data.company_data)){
            $('#checkbox_people').closest(".tabs_checkbox").css('display','block');

      localStorage.setItem('key_people',JSON.stringify(ui_people_data));
          peopleTabs(ui_people_data.company_data);
        //  orgChart(ui_people_data.company_data);
      setTimeout(function(){
      $('.loader').hide();
  },1000);
      enableTabs('people','sec6', true);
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


        if (key == "tedd") {
            key = "TEDD";
        }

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
            html_inner += '<div role="tabpanel" class="tab-pane '+active_class+'" id="p_'+key+'">';


        cnt ++;
        html_inner += '</div>';
      }

    html += '</ul>';
    html += '<div class="tab-content responsive">'+html_inner;

    html += '</div>';
    $("#key_peple").html("");
    $("#key_peple").html(html);
    for (var key in data) {
     var p_key = '';
     if (key == "tedd") {
            p_key = "TEDD";
        } else {
            p_key = key;
        }
      orgChart([data[key]],"p_"+p_key);
    }
}


socket.on("tata_people_to_ui", function(people_data){
    // console.log("people.data::: ", people_data);
    if(people_data){
        ui_people_data = JSON.parse(people_data);

           if(checkObject(ui_people_data) && checkObject(ui_people_data.people_data) && checkObject(ui_people_data.people_data.source_link)){
              setSource('sec6',ui_people_data.people_data.source_link);
          }


          // TODO: json .parse in actual data
          if( checkObject(ui_people_data) && checkObject(ui_people_data.people_data.company_data)){
            var company_to_show = getCurrentCompany()
            var company_knock = ui_people_data.people_data["company_id"]
            // console.log("*************------PEOPLE--------**********************",company_to_show,company_knock,(!company_to_show || company_to_show == company_knock));
            if (!company_to_show || company_to_show == company_knock){
                // console.log("*************-------IN-------**********************");
                tabFeedbackBtn("people", true)
                 $('#checkbox_people').closest(".tabs_checkbox").css('display','block');
                  localStorage.setItem('key_people',JSON.stringify(ui_people_data.people_data));
                    //  orgChart(ui_people_data.people_data.company_data);
                     peopleTabs(ui_people_data.people_data.company_data);
                  setTimeout(function(){
                  $('.loader').hide();
              },1000);
                  enableTabs('people','sec6', true);
            }

          }else{
            enableTabs('people','sec6', false);
            tabFeedbackBtn("people", false);
          }
    }else{
        enableTabs('people','sec6', false);
        tabFeedbackBtn("people", false);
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
      enableTabs('development','sec7', true);
    }
  }
}
socket.on("tata_recent_development_data_to_ui", function(recent_dev){
    // console.log("tata_recent_development_data_to_ui .data::: ", recent_dev);
    if(recent_dev && recent_dev.recent_development_data && !$.isEmptyObject(recent_dev.recent_development_data)){

        if(checkObject(recent_dev.recent_development_data.company_data)){
          var company_to_show = getCurrentCompany()
          var company_knock = recent_dev["company_id"]
          // console.log("*************------RECENT DEV--------**********************",company_to_show,company_knock,(!company_to_show || company_to_show == company_knock));
          if (!company_to_show || company_to_show == company_knock){
              // console.log("*************-------IN-------**********************");
                tabFeedbackBtn("development", true)
                createRecentDevelopmentTable(recent_dev.recent_development_data.company_data);
                 $('#checkbox_development').closest(".tabs_checkbox").css('display','block');
                localStorage.setItem('recent_development',JSON.stringify(recent_dev));
                setTimeout(function(){
                  $('.loader').hide();
                },1000);
                enableTabs('development','sec7', true);
          }
      }
    }else{
        enableTabs('development','sec7', false);
        tabFeedbackBtn("development", false)
    }

});


socket.on("tata_client_relation_socket_to_ui", function(client_relation){
    // console.log("tata_client_relation_socket_to_ui .data::: ", client_relation);
     if(client_relation && client_relation.client_relation_data && !$.isEmptyObject(client_relation.client_relation_data)){
        var company_to_show = getCurrentCompany()
        var company_knock = client_relation.client_relation_data["company_id"]
        // console.log("*************------CLIENT RELATION--------**********************",company_to_show,company_knock,(!company_to_show || company_to_show == company_knock));
        if (!company_to_show || company_to_show == company_knock){
            // console.log("*************-------IN-------**********************");

            $('#checkbox_client_relations').closest(".tabs_checkbox").css('display','block');

            tabFeedbackBtn("client_relations", true)
            createClientRelation(client_relation.client_relation_data);
            localStorage.setItem('client_relations',JSON.stringify(client_relation.client_relation_data));
            setTimeout(function(){
            $('.loader').hide();
            },1000);
               enableTabs('client_relations','sec9', true);
        }

    }else{
        enableTabs('client_relations','sec9', false);
        tabFeedbackBtn("client_relations", false);        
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
          enableTabs('geographical_presence','sec8', true);
       }
    }
}

socket.on("tata_geographic_presence_to_ui", function(geograph_data){
    // console.log("tata_geographic_presence_to_ui .data::: ", geograph_data);
    if(geograph_data && checkObject(geograph_data.geographic_presence_data) && checkObject(geograph_data.geographic_presence_data.company_data)){
      var company_to_show = getCurrentCompany()
      var company_knock = geograph_data["company_id"]
      // console.log("*************------GEOGRAPHIC--------**********************",company_to_show,company_knock,(!company_to_show || company_to_show == company_knock));
      if (!company_to_show || company_to_show == company_knock){
          // console.log("*************-------IN-------**********************");
            $('#checkbox_geographical_presence').closest(".tabs_checkbox").css('display','block');
            tabFeedbackBtn("geographical_presence", true)
            createGeographData(geograph_data.geographic_presence_data.company_data);
            localStorage.setItem('geographical_presence',JSON.stringify(geograph_data));

            setTimeout(function(){
            $('.loader').hide();
        },1000);
           enableTabs('geographical_presence','sec8', true);
      }
    }else{
        enableTabs('geographical_presence','sec8', false);
        tabFeedbackBtn("geographical_presence", false)
    }
});

socket.on("tata_download_link_to_ui", function(link){
    // console.log("tata_download_link_to_ui .data::: ", link);
     if(link){
        createDownloadLink(link);
    }
});

socket.on("tata_vendor_data_to_ui", function(data){
    // console.log("tata_vendor_data_to_ui .data::: ", data);
     if(checkObject(data)){
        if (checkObject(data.company_data.company_data)) {
            var company_to_show = getCurrentCompany()
            var company_knock = data["company_id"]
            // console.log("*************------VENDOR--------**********************",company_to_show,company_knock,(!company_to_show || company_to_show == company_knock));
            if (!company_to_show || company_to_show == company_knock){
            // console.log("*************-------IN-------**********************");
                $('#checkbox_vendor').closest(".tabs_checkbox").css('display','block');
              enableTabs('vendor','sec10', true);
             call_accordian(data.company_data.company_data , "#vendor_data");
             tabFeedbackBtn("vendor", true);
             localStorage.setItem('vendor',JSON.stringify(data));
             setTimeout(function(){
             $('.loader').hide();
            },1000);
            }
       } else {
        enableTabs('vendor','sec10', false);
         tabFeedbackBtn("vendor", false);
       }

    } else {
        enableTabs('vendor','sec10', false);
       tabFeedbackBtn("vendor", false);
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
    $('#insight_table').html("");
    $('#finance-table-div').html("");
    if (table_html) {
    var final_html = '<table><tbody>' + table_html + '</tbody></table>';

    var thead = '<div class="row" style="width:100%; margin-left:0%"><span><strong>Insights</strong></span>' + button_htm +'</div>';
    $('#finance-table-div').html(thead);
    $("#insight_table").html(final_html);
    }


} // client relation end




function finance(data){

    // var div_class = '';
    // data = {"company_data":{"yearly":{"Income After Tax":{"2015":"319.36","2014":"251.72","2016":"536.11","2013":"339.52","2012":"352.55"},"Total Revenue":{"2015":"3275.59","2014":"3142.86","2016":"3418.27","2013":"2918.43","2012":"2586.12"},"Income Before Tax":{"2015":"311.88","2014":"275.71","2016":"616.76","2013":"387.89","2012":"410.23"},"Cost of Revenue":{"2015":"614.36","2014":"620.22","2016":"558.41","2013":"502.80","2012":"404.14"},"Gross Profit":{"2015":"2661.23","2014":"2522.64","2016":"2859.85","2013":"2415.64","2012":"2181.99"},"Net Income":{"2015":"319.36","2014":"251.72","2016":"536.11","2013":"339.52","2012":"352.55"},"Operating Income":{"2015":"350.09","2014":"302.31","2016":"649.16","2013":"387.72","2012":"390.78"}},"format":"MILLION","currency":"USD","source":"http://intelligence.kable.co.uk/Company/Summary/citrix_systems_inc#Finance","company_name":"citrix systems, inc.","quarterly":{"Income After Tax":{"Q1'2017":"70.33","Q3'2016":"131.90","Q2'2016":"204.36","Q4'2016":"199.85"},"Total Revenue":{"Q1'2017":"662.68","Q3'2016":"841.25","Q2'2016":"1668.66","Q4'2016":"908.36"},"Income Before Tax":{"Q1'2017":"120.03","Q3'2016":"147.26","Q2'2016":"248.33","Q4'2016":"221.17"},"Cost of Revenue":{"Q1'2017":"102.46","Q3'2016":"136.85","Q2'2016":"283.41","Q4'2016":"138.15"},"Gross Profit":{"Q1'2017":"560.22","Q3'2016":"704.40","Q2'2016":"1385.24","Q4'2016":"770.20"},"Net Income":{"Q1'2017":"27.62","Q3'2016":"131.90","Q2'2016":"204.36","Q4'2016":"199.85"},"Operating Income":{"Q1'2017":"122.64","Q3'2016":"153.83","Q2'2016":"264.04","Q4'2016":"231.29"}}},"company_name":"citrix systems","crawled_timestamp":"","source_name":"","replica":{"company_data":{"yearly":{"Income After Tax":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Total Revenue":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Income Before Tax":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Cost of Revenue":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Gross Profit":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Net Income":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Operating Income":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""}},"format":"MILLION","source_link":["http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance"],"currency":"USD","company_name":"oracle corporation","quarterly":{"Income After Tax":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Total Revenue":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Income Before Tax":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Cost of Revenue":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Gross Profit":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Net Income":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""},"Operating Income":{"downvote":"","source_link":"http://intelligence.kable.co.uk/Company/Summary/oracle_corporation#Finance","source_name":"kable","upvote":""}}}}};
    if(data.company_data.source_link){
        setSource('sec2',data.company_data.source_link);
    }
    localStorage.setItem('financial_overview',JSON.stringify(data));
    data = data.company_data;
     // data.yearly = {};
    var currency = data.currency;
    var format = data.format;
    if(data.insights && checkObject(data.insights) && checkObject(data.insights.insights)) {
        createInsightTable(data.insights.insights);
    } else {
        $('#insight_table').html("");
        $('#finance-table-div').html("");
    }
    // console.log("yearly_quarterly",data.yearly , data.quarterly);

    if(data.yearly && !$.isEmptyObject(data.yearly)){
        if(data.quarterly && !$.isEmptyObject(data.quarterly)){
            div_class = "col-lg-6 col-md-6 col-sm-6";
        } else {
            div_class = "col-lg-12 col-md-12 col-sm-12";
        }

        // if(!data.quarterly || $.isEmptyObject(data.quarterly)){
        //   $('.quartrly_report').hide();
        //   $('.annu_report').addClass('selected');
        //   $('#anual_financial').show();
        // }


        // div_class = "col-lg-12 col-md-12 col-sm-12";
        createHtmlForFinancial('Annual Reports', data.yearly, 'anual_financial', 'annual', div_class);
       setTimeout(function(){
           createFinancialData(data.yearly, 'annual', currency, format);
       },1000);
    }
   if(data.quarterly && !$.isEmptyObject(data.quarterly)){
         if(data.yearly && !$.isEmptyObject(data.yearly)){
            div_class = "col-lg-6 col-md-6 col-sm-6";
        } else {
            div_class = "col-lg-12 col-md-12 col-sm-12";
        }

        // if(!data.yearly || $.isEmptyObject(data.yearly)){
        //   $('.annu_report').hide();
        //   $('.quartrly_report').addClass('selected');
        //   $('#quarterly_financial').show();
        // }

        // div_class = "col-lg-12 col-md-12 col-sm-12";
        createHtmlForFinancial('Quarterly Reports', data.quarterly, 'quarterly_financial', 'quarterly', div_class);
        setTimeout(function(){
            createFinancialData(data.quarterly, 'quarterly', currency, format);
        },1000);
   }
   if (checkObject(data.country_pie_dict)) {
          createNormalPie(data.country_pie_dict,"Country Wise Revenue", "country_pie");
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
          // console.log("section",tab);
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

    setTimeout(function(){
        getNotification();
    }, 500);
});

function createSelectedCompany(data) {
  html = '';

  if(checkObject(data)){
    html += '<span style="font-weight:500; display:inline-block; padding-right: 10px;">Selected Company:</span>';
    html += '<div class="selectCompContainer"><div class="comp_country_city">';
    if(data.company_name){
      html += '<span class="company" data-attr ="'+data.resolved_company_name+'">'+data.company_name+'</span>';
    }

    if(data.city){
      html += ', <span class="city">'+data.city+'</span>';
    }

    if(data.country){
      html += ', <span class="country">'+data.country+'</span>';
    }

    html += '</div><a href="#" class="deselectCompany" id="deselect_Company">x</a></div>';
  }
  $('#selec_Comp').html(html);

  $('#search_bar').removeClass('loading');

}

function searchValComp(data) {


  if(data.id && data.company_name){
    $('#search_bar').attr('data-com_id', data.id);
    $('#search_bar').attr('data-com_name', data.company_name);
    insertParam({"company":data.company_name,"id":data.id,"sid":myId});
  }
}

socket.on('set_company_platform', function(data){
  // console.log("======>",data)
  // console.log("resolved----------",data.resolved_company_name);
  createSelectedCompany(data);
  searchValComp(data);
});


function getNotification(){
  socket.emit("get_notifications", {t_zone:getTimeZone(), limit:limit, offset: offset});
}

/*
* get notification fron server
*/
socket.on('platform_notifications', function(data) {
  // console.log("platform_notifications", data);
    if (checkObject(data) && checkObject(data.notification_data)) {
      scroll_flag = true;
        timestamp = data.notification_data.timestamp;
        if (data.flag) {
            newsNotification(data.notification_data.data, 0);
        } else {
           newsNotification(data.notification_data.data, 1);
        }
    }
});

function enableCollapse(tab)
{

    if($('#'+tab).siblings(':not(.active)').length === 11 && flag){
          // console.log("first tab",tab);
          $('#'+tab+' a').click();
      }

}


/*
* get crisil tab data
*/

var flag_source = false;
var source_type = {"shareholding_pattern":"", "plant_locations":""};


// socket.on('tata_company_overview_crisil', function(data) {
// console.log('+++++++++++++', data);

//     var html = "";   
//     $('#product_crisil').find('.panel-collapse').removeClass('in');
//     $('#shareholding_pattern').find('.panel-collapse').removeClass('in');
//     $('#financial_results').find('.panel-collapse').removeClass('in');
//     $('#expansion_details').find('.panel-collapse').removeClass('in');
//     $('#technology').find('.panel-collapse').removeClass('in');
//     $('#plant_locations').find('.panel-collapse').removeClass('in');
//     $('#financial_analysis').find('.panel-collapse').removeClass('in');
    
//     $('#excelTable').html('');
//     $('#shareholding_pattern_list').html('');
//     $('#financial_results_list').html('');
//     $('#expansion_details_list').html('');
//     $('#technology_list').html('');
//     $('#plant_locations_list').html('');
//     $('#financial_analysis_list').html('');


//     var company_to_show = getCurrentCompany();

//     if (checkObject(data) && (!company_to_show || company_to_show == data['company_id'])) {
//       tabFeedbackBtn("crisil", true); 
//         setTimeout(function(){
//               $('.loader').hide();
//           },1000);

//         $('#checkbox_crisil').closest(".tabs_checkbox").css('display','block');
        
//         if (checkObject(data.company_overview)) {
//               if (data.company_overview.description) {
//                   activateAcordian("company_overview_crisil");
//                   // localStorage.setItem('company_overview_crisil',JSON.stringify(tata_overview));
//                   $("#company_overview_description").html("<p>" + data.company_overview.description + "</p>");
//               }
//         }

//         if (checkObject(data.recent_news)) {
//                   activateAcordian("recent_news_crisil");
//                   createRecentNews(data.recent_news);
//         }
      
//         if (checkObject(data.product) && checkObject(data.product.table_list)) {
//             console.log('000000000000000000', data.product.table_list);
//                   activateAcordian("product_crisil");               
//                   localStorage.setItem('product_crisil',JSON.stringify(data));
//                   tableForGivenData(data.product.table_list, "excelTable");
//         }

//         if (checkObject(data.plant_locations_list)) {
         
//                   source_type["plant_locations"] = "moneycontrol";
//                   activateAcordian("plant_locations");
//                   localStorage.setItem('plant_locations',JSON.stringify(data));
//                   $("#plant_locations_list").html("");
//                   tableForPlantLocations(data.plant_locations_list)
//         }

//         if (data.plant_locations) {
//             if(source_type["plant_locations"] !== "moneycontrol") {

//                   activateAcordian("plant_locations");
//                   localStorage.setItem('plant_locations',JSON.stringify(data));
//                    html = '<iframe id="plant_locations_frame" src="/loadhtml?filehtml='+data.plant_locations+'"></iframe>';
//                   $("#plant_locations_list").html(html);
//             }
//         }

//         if (data.shareholding_pattern) {
//             if(source_type["shareholding_pattern"] !== "moneycontrol") {
//                 activateAcordian("shareholding_pattern");                    

//                 localStorage.setItem('shareholding_pattern',JSON.stringify(data));
//                   html = '<iframe id="shareholding_pattern_frame" src="/loadhtml?filehtml='+data.shareholding_pattern+'"></iframe>';
//                   $("#shareholding_pattern_list").html(html);
//             }

//         }

//         if (checkObject(data.shareholding_pattern_table)) {
//             if(source_type["shareholding_pattern"] !== "moneycontrol") {
//                   activateAcordian("shareholding_pattern");
//                   $("#shareholding_pattern_list").html("");
//                   localStorage.setItem('shareholding_pattern',JSON.stringify(data));

//                   tableForShareholding(data.shareholding_pattern_table);
//             }
//         }

//         if (checkObject(data.shareholding_pattern_table_heading)) {
//                 source_type["shareholding_pattern"] = "moneycontrol";
//                   activateAcordian("shareholding_pattern");
//                   $("#shareholding_pattern_list").html("");
//                   localStorage.setItem('shareholding_pattern',JSON.stringify(data));

//                   tableForShareholdingHeading(data.shareholding_pattern_table_heading);

//         }

//         if (checkObject(data.financial_results_table)) {
//                   flag_source = true;
//                   activateAcordian("financial_results");
//                   $("#financial_results_list").html("");
//                   localStorage.setItem('financial_results',JSON.stringify(data));

//                   tableForFinanceMoney(data.financial_results_table);


//         }

//          if (data.financial_results && !flag_source) {
//                 activateAcordian("financial_results");
//                 localStorage.setItem('financial_results',JSON.stringify(data));

//                 if (data.financial_results.yearly || data.financial_results.quarterly) {
//                     tableForFinance(data.financial_results);
//                 } else {
//                   var html = "";
//                   html = '<iframe id="financial_results_frame" src="/loadhtml?filehtml='+data.financial_results+'"></iframe>';
//                   $("#financial_results_list").html(html);
//                 }
//         }

//          if (checkObject(data.financial_analysis_table)) {
//                   activateAcordian("financial_analysis");
//                   $("#financial_analysis_list").html("");
//                   localStorage.setItem('financial_analysis',JSON.stringify(data));

//                   tableForFinanceAnalysis(data.financial_analysis_table);
//         }
      
//         if (data.expansion_data) {
//                   activateAcordian("expansion_details");
//                   localStorage.setItem('expansion_details',JSON.stringify(data));
//                   html = "";
//                   html = '<iframe id="fexpansion_details_frame" src="/loadhtml?filehtml='+data.expansion_data+'"></iframe>';

//                   $("#expansion_details_list").html(html);
//         }

//         if (data.technology_data) {
//                   activateAcordian("technology");
//                   localStorage.setItem('technology',JSON.stringify(data));

//                   html = "";
//                   html = '<iframe id="technology_list_frame" src="/loadhtml?filehtml='+data.technology_data+'"></iframe>';

//                   $("#technology_list").html(html);
//         }

//         if (checkObject(data.point_of_view)) {
//             $('#comment').val(data.point_of_view.view);
//         }

//         enableTabs('crisil','sec12', false);

//     }
// });


socket.on('tata_company_overview_crisil_Products', function(data) {
console.log('Products+++++++++++++', data);

    var html = "";   
    deActivateAcordian('product_crisil');
    $('#excelTable').html('');    
   
    var company_to_show = getCurrentCompany();

    if (checkObject(data) && (!company_to_show || company_to_show == data['company_id'])) {
        tabFeedbackBtn("crisil", true); 
        setTimeout(function(){
              $('.loader').hide();
          },1000);

        $('#checkbox_crisil').closest(".tabs_checkbox").css('display','block');            
      
        if (checkObject(data.product) && checkObject(data.product.table_list)) {
            // console.log('000000000000000000', data.product.table_list);
                  activateAcordian("product_crisil");               
                  localStorage.setItem('product_crisil',JSON.stringify(data));
                  tableForGivenData(data.product.table_list, "excelTable");
        }

        if (checkObject(data.point_of_view)) {
            $('#comment').val(data.point_of_view.view);
        }

        enableTabs('crisil','sec12', true);
    }
});



socket.on('tata_company_overview_crisil_ShareholdingPattern', function(data) {
console.log('ShareholdingPattern+++++++++++++', data);
console.log('source_type+++++++++++++', source_type);

    var html = "";   
    deActivateAcordian('shareholding_pattern');       
    $('#shareholding_pattern_list').html('');
   
    var company_to_show = getCurrentCompany();

    if (checkObject(data) && (!company_to_show || company_to_show == data['company_id'])) {
        tabFeedbackBtn("crisil", true); 
        setTimeout(function(){
              $('.loader').hide();
          },1000);

        $('#checkbox_crisil').closest(".tabs_checkbox").css('display','block');                        

        if (data.shareholding_pattern) {
            if(source_type["shareholding_pattern"] !== "moneycontrol") {
                activateAcordian("shareholding_pattern");                    
                $("#shareholding_pattern_list").html("");
                localStorage.setItem('shareholding_pattern',JSON.stringify(data));
                  html = '<iframe id="shareholding_pattern_frame" src="/loadhtml?filehtml='+data.shareholding_pattern+'"></iframe>';
                  $("#shareholding_pattern_list").html(html);
            }

        }

        if (checkObject(data.shareholding_pattern_table)) {
            if(source_type["shareholding_pattern"] !== "moneycontrol") {
                  activateAcordian("shareholding_pattern");
                  $("#shareholding_pattern_list").html("");
                  localStorage.setItem('shareholding_pattern',JSON.stringify(data));

                  tableForShareholding(data.shareholding_pattern_table);
            }
        }

        if (checkObject(data.shareholding_pattern_table_heading)) {
                source_type["shareholding_pattern"] = "moneycontrol";
                  activateAcordian("shareholding_pattern");
                  $("#shareholding_pattern_list").html("");
                  localStorage.setItem('shareholding_pattern',JSON.stringify(data));

                  tableForShareholdingHeading(data.shareholding_pattern_table_heading);

        }
    
        if (checkObject(data.point_of_view)) {
            $('#comment').val(data.point_of_view.view);
        }

        enableTabs('crisil','sec12', true);
    }
});



socket.on('tata_company_overview_crisil_FinancialResults', function(data) {
console.log('FinancialResults+++++++++++++', data);

    var html = "";      
    deActivateAcordian('financial_results');
    $('#financial_results_list').html('');

    var company_to_show = getCurrentCompany();

    if (checkObject(data) && (!company_to_show || company_to_show == data['company_id'])) {
        tabFeedbackBtn("crisil", true); 
        setTimeout(function(){
              $('.loader').hide();
          },1000);
        $('#checkbox_crisil').closest(".tabs_checkbox").css('display','block');            

        if (checkObject(data.financial_results_table)) {
                  flag_source = true;
                  activateAcordian("financial_results");
                  $("#financial_results_list").html("");
                  localStorage.setItem('financial_results',JSON.stringify(data));

                  tableForFinanceMoney(data.financial_results_table);
        }

         if (data.financial_results && !flag_source) {
                activateAcordian("financial_results");
                localStorage.setItem('financial_results',JSON.stringify(data));

                if (data.financial_results.yearly || data.financial_results.quarterly) {
                    tableForFinance(data.financial_results);
                } else {
                  var html = "";
                  html = '<iframe id="financial_results_frame" src="/loadhtml?filehtml='+data.financial_results+'"></iframe>';
                  $("#financial_results_list").html(html);
                }
        }
        
        if (checkObject(data.point_of_view)) {
            $('#comment').val(data.point_of_view.view);
        }

        enableTabs('crisil','sec12', true);

    }
});


socket.on('tata_company_overview_crisil_ExpansionDetails', function(data) {
console.log('ExpansionDetails+++++++++++++', data);

    var html = "";
    deActivateAcordian('expansion_details');
    $('#expansion_details_list').html('');
    
    var company_to_show = getCurrentCompany();

    if (checkObject(data) && (!company_to_show || company_to_show == data['company_id'])) {
        tabFeedbackBtn("crisil", true); 
        setTimeout(function(){
              $('.loader').hide();
          },1000);

        $('#checkbox_crisil').closest(".tabs_checkbox").css('display','block');                  
        if (data.expansion_data) {
                  activateAcordian("expansion_details");
                  localStorage.setItem('expansion_details',JSON.stringify(data));
                  html = "";
                  html = '<iframe id="fexpansion_details_frame" src="/loadhtml?filehtml='+data.expansion_data+'"></iframe>';
                  $("#expansion_details_list").html(html);
        }

        if (checkObject(data.point_of_view)) {
            $('#comment').val(data.point_of_view.view);
        }
        enableTabs('crisil','sec12', true);
    }
});


socket.on('tata_company_overview_crisil_Technology', function(data) {
console.log('Technology+++++++++++++', data);

    var html = "";   
    deActivateAcordian('technology');
    $('#technology_list').html('');
    
    var company_to_show = getCurrentCompany();

    if (checkObject(data) && (!company_to_show || company_to_show == data['company_id'])) {
      console.log('entered');
        tabFeedbackBtn("crisil", true); 
        setTimeout(function(){
              $('.loader').hide();
          },1000);
        $('#checkbox_crisil').closest(".tabs_checkbox").css('display','block');            
      
        if (data.technology_data) {
                  activateAcordian("technology");
                  localStorage.setItem('technology',JSON.stringify(data));
                  html = "";
                  html = '<iframe id="technology_list_frame" src="/loadhtml?filehtml='+data.technology_data+'"></iframe>';
                  $("#technology_list").html(html);
        }
        
        if (checkObject(data.point_of_view)) {
            $('#comment').val(data.point_of_view.view);
        }

        enableTabs('crisil','sec12', true);
    }
});


socket.on('tata_company_overview_crisil_PlantLocations', function(data) {
console.log('PlantLocations+++++++++++++', data);

    var html = "";   
    deActivateAcordian('plant_locations');
    $('#plant_locations_list').html('');
    
    var company_to_show = getCurrentCompany();

    if (checkObject(data) && (!company_to_show || company_to_show == data['company_id'])) {
        tabFeedbackBtn("crisil", true); 
        setTimeout(function(){
              $('.loader').hide();
          },1000);
        $('#checkbox_crisil').closest(".tabs_checkbox").css('display','block');            
    
        if (checkObject(data.plant_locations_list)) {
         
                  source_type["plant_locations"] = "moneycontrol";
                  activateAcordian("plant_locations");
                  localStorage.setItem('plant_locations',JSON.stringify(data));
                  $("#plant_locations_list").html("");
                  tableForPlantLocations(data.plant_locations_list)
        }

        if (data.plant_locations) {
            if(source_type["plant_locations"] !== "moneycontrol") {

                  activateAcordian("plant_locations");
                  localStorage.setItem('plant_locations',JSON.stringify(data));
                   html = '<iframe id="plant_locations_frame" src="/loadhtml?filehtml='+data.plant_locations+'"></iframe>';
                  $("#plant_locations_list").html(html);
            }
        }

        if (checkObject(data.point_of_view)) {
            $('#comment').val(data.point_of_view.view);
        }
        enableTabs('crisil','sec12', true);
    }
});


socket.on('tata_company_overview_crisil_FinancialAnalysis', function(data) {
console.log('FinancialAnalysis+++++++++++++', data);

    var html = "";       
    deActivateAcordian('financial_analysis');   
    $('#financial_analysis_list').html('');
   
    var company_to_show = getCurrentCompany();

    if (checkObject(data) && (!company_to_show || company_to_show == data['company_id'])) {
      
      // console.log('000000000000000000000000000000000000000');
        tabFeedbackBtn("crisil", true); 
        setTimeout(function(){
              $('.loader').hide();
          },1000);
        $('#checkbox_crisil').closest(".tabs_checkbox").css('display','block');                        

         if (checkObject(data.financial_analysis_table)) {
          // console.log('QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ');
                  activateAcordian("financial_analysis");
                  $("#financial_analysis_list").html("");
                  localStorage.setItem('financial_analysis',JSON.stringify(data));
                  tableForFinanceAnalysis(data.financial_analysis_table);
        }

        if (checkObject(data.point_of_view)) {
            $('#comment').val(data.point_of_view.view);
        }

        enableTabs('crisil','sec12', true);
    }
});



function createRecentNews(data){

    var html_div = '';
    var keys = Object.keys(data)
    keys.sort().reverse()

    //console.log("in recent",data);

    for(var ind in keys){
        var rowspan = 0;
        var year = keys[ind]

		var cnt = 0;

        if(data[year] instanceof Object){

            //if(data[row].subSegment.length > 0) {

              rowspan = data[year].length;
              html_div += '<ul>';
              rowspan += 1;
              //for ( var i = 0 ; i < 10; i++){
              for ( var i =0;  i < data[year].length ; i++){

                      html_div += '<li>';

                  var str = '';
                  if(data[year][i].indexOf("Source") !== -1){

                      var link = data[year][i].split(/Source\s?:\s?/);

                      //if(link[1].indexOf("kable") !== -1){
                           //str = link[0]+'&nbsp;Source:[kable]';
                      //} else {
                           str = link[0]+'<br>Source: <a href="'+link[1]+'" target="_blank">'+link[1]+'</a>';
                      //}

                  } else{
                      str = data[year][i];
                  }

                  html_div += str + '</li>';
                  cnt = cnt +1;
              }
              html_div += '<ul>';

        }
    }
    //console.log(html_div);
    $('#recent_news_crisil_list').html(html_div);

}



function activateAcordian(id){
    $("#"+id).find("a").attr("data-toggle", "collapse");
    $("#"+id).find("a").css("cursor", "pointer");    
    // $("#"+id).find(".panel-collapse").addClass('in');
    $("#"+id).find(".panel-collapse").collapse('show');
    $("#"+id).find(".like-btn").show();
}


function deActivateAcordian(id){
    $("#"+id).find("a").removeAttr("data-toggle");
    $("#"+id).find("a").css("cursor", "default");    
    // $("#"+id).find(".panel-collapse").removeClass('in');
    $("#"+id).find(".panel-collapse").collapse('hide');;
    $("#"+id).find(".like-btn").hide();
}




function changeStats(stats) {
    var status = stats.status;
}

function sendClickData(data, name, resolvedComp){
    var dataTosSend = {"_id":data, "company": name, "remote_ip":remote_ip , "resolved_company" : resolvedComp};
    // console.log("resolvedDataToSend", dataTosSend);
    socket.emit("message",dataTosSend);
}



function companySuggetions(data)
{
    html = "";
    for(row in data){
        var sub_html = '';
        var sub_name = '';
        if(data[row]._id &&  data[row].company_name){
            if(data[row].city){
              sub_html += data[row].city.charAt(0).toUpperCase() + data[row].city.slice(1) +' ,';
              sub_name += data[row].city.charAt(0).toUpperCase() + data[row].city.slice(1) +',';
            }
            if(data[row].country){
              sub_html += '&nbsp;'+data[row].country.charAt(0).toUpperCase() + data[row].country.slice(1);
                sub_name += ' '+data[row].country.charAt(0).toUpperCase() + data[row].country.slice(1);
            }

            if(sub_html !== '')
            {
                html += '<li class="ui-li-select"  data-value="'+data[row]._id+'" data-name="'+data[row].company_name+","+sub_name+'" data-resolve="'+data[row].resolved_company_name+'">'+data[row].company_name+'&nbsp;-&nbsp;'+sub_html+'</li>';
            } else{
                html += '<li class="ui-li-select"  data-value="'+data[row]._id+'" data-name="'+data[row].company_name+'" data-resolve="'+data[row].resolved_company_name+'">'+data[row].company_name+'</li>';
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
        $('#search_bar').attr('data-resolve',$(this).attr('data-resolve'));


        sendClickData($(this).attr('data-value'),$(this).attr('data-name'), $(this).attr('data-resolve'));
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


              // console.log(url);


               // console.log("kvp",kvp);

              // console.log(key + " -> " +urlObject[key]);
            }
          }
        history.pushState("", "", url+'?'+kvp);
    }



}

function clearLocalStorage(){
    var ar = ["swot","company_overview","strategy", "financial_overview", "ict", "key_people", "recent_development", "client_relations", "geographical_presence", "init_time","swot_data", "vendor", "product_crisil", "plant_locations", "shareholding_pattern", "financial_results", "expansion_details", "technology"];
    for(var row in ar){
       localStorage.removeItem(ar[row]);
    }
}


function clearData(){
    $('#overview_table').html('');
    $('#descriptionTitle').html('');
    $('#whole_description').html('');
    $('#anual_financial').html('');
    $('#quarterly_financial').html('');
    $('#overlay_html').html('');
    $('#strengths').html('');
    $('#weaknesses').html('');
    $('#subsidiary').html('');
    $('#vendor_data').html('');
    $('#intent_chart').html('');
    $('#select_country').html('');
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
    $("#country_pie").html('');
    $("#geographical_presence_graph").html('');
     $("#sharepoint_doc_list").html('');
    $("#client_table").html('');
    $("#sharepoint_doc_list").html('');
    $(".class_sec1").html('');
    $(".class_sec2").html('');
    $(".class_sec3").html('');
    $(".class_sec4").html('');
    $(".class_sec5").html('');
    $(".class_sec6").html('');
    $(".class_sec7").html('');
    $(".class_sec8").html('');
    $(".class_sec9").html('');
    $(".class_sec10").html('');
    $(".class_sec11").html('');
    $('.selectCompContainer').html('');
    $('.company').attr('data-attr' , '');
    $(".dwnld-btn").hide();
    $("#ict_country").hide();
    $('#sec1').removeClass('active');
    $('#sec2').removeClass('active');
    $('#sec3').removeClass('active');
    $('#sec4').removeClass('active');
    $('#sec5').removeClass('active');
    $('#sec7').removeClass('active');
    $('#sec8').removeClass('active');
    $('#sec9').removeClass('active');

    $('#sec10').removeClass('active');
    $('#sec11').removeClass('active');

    $('#sec12').removeClass('active');
    $('#sec13').removeClass('active');

    $('#ICP').html('');
    $('.revenue_list').html('');
    $('#sharedAssets').html('');
    $('.SFDC_table').html('');
    $('#sharedAssets_products').html('');
    localStorage.removeItem('sharedObject');
    localStorage.removeItem('selected_sfdc');
    $('.no_unique_products').html('');
    $('.count').html('');
    $('.total_MRC').html('');
    $('.revenue_SFDC_analysis').html('');
    $('#heat_company').text('');
    $('#comp_type').text('');
    $('#region').text('');
    $('#rtm').text('');
    $('#globalFootprint').text('');
    $('#clientSiteStats').text('');
    $('#currentaIntent').text('');
    $('.news_list ').text('');
    $('.keyPeple_heatMap_container').text('');
    $('#heat_byFunction').html('');
    $('#heat_byChannel').html('');
    $('.filter_01').html('');
    $('.filter_02').html('');
    $('.filter_year').html('');
    filterYearChange = false;
    $('.client_sfdc').hide();
    $('.client_sfdc_content').hide();
    $('.container_loader').show();
    $('.totalRevenue').html('');
    $('.middle-col_2').show();
    $('.middle-col').hide();
    $('.bottom_row').hide();
    $('.keyPeople_doc').hide();
    $('.keyPeople_doc').attr('href', '');

    var checkboxContainer = $(".tabs_checkbox");

    // checkboxContainer.css('visibility' , 'hidden');
    checkboxContainer.css('display' , 'block');
    selected_tab_list = [];

    $('.swot-sec-overlay').fadeOut();
    $('.swot-sec-overlay').removeClass('animated zoomIn');
    $('.swot-sec-overlay').addClass('animated zoomOut');

    var ar = ["overview","finance","swot", "strategy", "ict", "people", "development", "geographical_presence", "client_relations", "vendor", "sharepoint", "crisil", "heatMap"];
    for(var row in ar){
        $('#'+ar[row]).addClass('disabled');
        $('#'+ar[row]).removeClass('active');
        $('#'+ar[row]+' a').removeAttr('data-toggle');
        $('#'+ar[row]+ ' .source .source-span').html("");
        $('#checkbox_'+ar[row]).prop('checked',false);
        selected_tab_list = [];
    }
    // for crisil tab
    for (var row in collapse){
        $("#"+collapse[row]).find("a").attr("data-toggle", "");
        // $("#"+collapse[row]).find(".panel-collapse").removeClass("in");
      	$("#"+collapse[row]).find(".panel-collapse").collapse('hide');
        $("#"+collapse[row]).find("a").css("cursor", "default");
        $("#"+collapse[row]).find(".like-btn").hide();
    }
    $("#excelTable").html('');
    $("#recent_news_crisil_list").html('');
    $("#company_overview_description").html('');
    $("#financial_results_list").html('');
    $("#shareholding_pattern_list").html('');
    $("#plant_locations_list").html('');
    $("#financial_analysis_list").html('');

    flag_source = false;
    source_type = {"shareholding_pattern":"", "plant_locations":""};


    $("#save_comment").text("Edit");
    $("#comment").val("");
    $('#comment').attr('readonly', true);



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

    pdfDoc.addHTML($('#sec6')[0], 0, 0, {
      'background': '#fff',
       'margin':5,
    },function(){pdfDoc.save('sample.pdf');});



}

window.onresize = function(){ /*console.log("resizeddd!!!!!!");*/};



function checkOnlyAlphaNumeric(str){
  var myRe = /[0-9a-z\*\@\$]/g;
  var myArray = myRe.exec(str);
  if (myArray) {
      return true;
  } else {
      return false;
  }
}

jQuery( document ).ready(function() {


$('ul.tabs_for_report li a').on('click',function(){
  var tabId = $(this).attr('data-attr');
  // console.log("tabId", tabId)
  $('ul.tabs_for_report li a').removeClass('selected');
  $(this).addClass('selected');
  $('.report_tab').hide();
  $(tabId).show();
});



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
        $('.swot-sec-overlay').fadeOut();
        $('.swot-sec-overlay').removeClass('animated zoomIn');
        $('.swot-sec-overlay').addClass('animated zoomOut');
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

    $(document).on('click','#save_comment', function(e){
      e.preventDefault();
      $('#pointofview_error').fadeOut();
      $('.alert-success3').fadeOut();
      if ($(this).text() == "Save") {
        $('#comment').attr('readonly', true);
        $('#comment').focus();
        var comment = $('#comment').val();
        if (comment) {
          $(this).text("Edit");
          // $('#comment').attr('readonly', false);
          //if (checkOnlyAlphaNumeric(comment)) {
          var company_to_show = getCurrentCompany();

          var datatoSend = {"comment": comment, "companyId": company_to_show};
          socket.emit('analyst_comment' , datatoSend);
            $('.alert-success3').fadeIn("slow");
            setTimeout(function(){
              $('.alert-success3').fadeOut();
            }, 4000);
        } else {
            $('#comment').attr('readonly', false);
            $('#pointofview_error').fadeIn("slow");
            setTimeout(function(){
              $('#pointofview_error').fadeOut();
            }, 4000);
        }

      } else {
          $(this).text("Save");
          $('#comment').attr('readonly', false);
      }

      //} else {

      //}


    });

    $(document).on('click','#edit_comment', function(){
      $('#comment').attr('readonly', false);
      $('#comment').focus();

    });

    function sendChat() {
        clearData();
        $('.tt-menu').hide();
        var chatMsg = $("#search_bar").val();

        $('.alert').fadeOut();
        $('.dwnld-btn').hide();
        if (stats.status === true) {

            if($("#search_bar").attr('data-com_id') != "" && $("#search_bar").attr('data-com_name')){
                clearData();
                // console.log("sending from here-----");
                    sendClickData($('#search_bar').attr('data-com_id'),$("#search_bar").attr('data-com_name'), $('#search_bar').attr('data-resolve'));

                return;
            }

            if (chatMsg.trim() !== '') {
                $('#search_bar').addClass('loading');
                //$('#search_bar').prop('disabled',true);
                $('#search_button').hide();
                $('.ui-autocomplete').addClass('ui-helper-hidden-accessible');
                var date = new Date();
                var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                date = new Date(timestamp);
                var time_stamp = date.getTime();
                time_stamp = time_stamp /1000;

                var dataTosSend = {'query': chatMsg, 'timestamp': time_stamp, "remote_ip":remote_ip };
                clearLocalStorage();
                localStorage.setItem("init_time",time_stamp);
                socket.emit('message', dataTosSend);
                //$("#search_bar").val('');
            }
            else{
                showAlert("<strong>Warning!</strong> Please Enter Search String.");

            }
        } else {
            // console.log("\n Communication status is offline!!!");
            //Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
        }
    }


    $('#search_bar').on('paste', function() {
        $('#search_bar').attr('data-com_id',"");
        $('#search_bar').attr('data-com_name',"");
        $('#search_bar').attr('data-resolve',"");
    });
    $('#search_bar').on('keypress',function(event) {

        var keycode = event.keyCode || event.which;
        if(keycode == '13') {
            sendChat();

        } else {
            $('#search_bar').attr('data-com_id',"");
            $('#search_bar').attr('data-com_name',"");
            $('#search_bar').attr('data-resolve',"");
        }
    });
    $('#search_button').click(function() {

        //exportToPdf();
        sendChat();

    });




});
