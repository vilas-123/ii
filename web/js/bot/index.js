'use strict';

var serverIp = '';
var serverPort = '';
var username = '';
var initial_flag = 0;
var title_page = '';
var title_header = '';
var button_list = false;
var bot_id_name = "";
var show_comp_name = "";
var show_person_name = "";
var show_product_name = "";
var show_product_comp_name = "";
var logo_path = "";
var data_json = "";
var replica_json = "";
var company_id = "";
var c_id = "";
// history variables
var limit = 10;
var timestamp = 0;
var scroll_flag = false;
var productionServer = 1;
var filterYearChange = false;
var timeCounter;
var currentTime;
var flashMsgDisplayed = false;
$.ajax({
    type: 'GET',
    url: '../../ui_config_bot.json',
    dataType: 'json',
    success: function(config) {
        serverIp = config.serverip;
        serverPort = config.serverport;
        username = config.bot_name;
        title_page = config.title_page;
        title_header = config.title_header;
    },
    async: false
});

    if(productionServer == 1){
      var typingHtml = '<div class="typing " style="float:left; clear:both; padding-right:20px;"><div class="typingBot typingAsmi"><!--<img src="images/bot/icon1.png">--></div><div class="bubbles"><div class="bubble bubble1"></div><div class="bubble bubble2"></div><div class="bubble bubble3"></div><div class="bubble bubble4"></div></div><!--<img src="images/bot/typing.gif">--></div>';
    }else if(productionServer == 0){
      var typingHtml = '<div class="typing" style="float:left; clear:both; padding-right:20px;"><div class="typingBot typingInsights"><!--<img src="images/bot/icon1.png">--></div><div class="bubbles"><div class="bubble bubble1"></div><div class="bubble bubble2"></div><div class="bubble bubble3"></div><div class="bubble bubble4"></div></div><!--<img src="images/bot/typing.gif">--></div>';
    }


var serverUrl = "http://" + serverIp + ":" + serverPort;
//serverUrl = "wss://asmiuat.com"
// serverUrl = "http://35.230.19.148:8054";
var socket = io.connect(serverUrl,{transports:['websocket']});

var stats = {status: true, nlpbot: 0, bot: 0 , light: 0};
var myId = '';

var req = new XMLHttpRequest();
req.open('GET', document.location, false);
req.send(null);
var headers = req.getAllResponseHeaders().toLowerCase();
var remote_ip = "default-user";
if (headers.split("\n").length > 4) {

    remote_ip = headers.split("\n")[4].replace("access-control-allow-origin: ", "").trim().split(":");
    remote_ip = remote_ip[remote_ip.length -1];
    // console.log(remote_ip)
}

var inverter = 1;
var start = 0;

try{
    window.speechRecognizer = new webkitSpeechRecognition();
}catch(err){
        // console.log(err);
}


var flag_source = false;
var source_type = {"shareholding_pattern":"", "plant_locations":""};

//Loadmore buttons
var load_btn_number = 0;


function clearHtml() {
    $('.right_sec').hide();
    $('#anual_financial').html('');
    $('#quarterly').html('');
    $('#byFunction').html('');
    $('#byChannel').html('');
    $('#bySegment').html('');
    $('#addText_byChannel').html('');
    $('#addText_byFunction').html('');
    $('#addText_bySegment').html('');
    $('#intent_chart').html('');
    $('#development_table').html('');
    $('#vendor_data').html("");
    $('#tweets_info_retwit').hide();
    $('#tweets_info_retwit').html("");
    $('#tweets_info_hashtag').hide();
    $('#tweets_info_hashtag').html("");
    $('#word_cloud').hide();
    $('#word_cloud').html();
    $('#vendor_data').hide();
    $('#subsidiary').hide();
    $('#finance_chart').hide();
    $('#finance_chart').html("");
    $('#subsidiary').html("");
    $('#ict_country').hide();
    $('#select_country').html("");
    $('.contact-table-div').hide();
    $('#contact_table').html("");

    // important!!!! dont remove -- not a same element as above
    $('.development-table-div').hide();

    $('#recent_development').hide();
    //$('.logo_middle').html('');
    $('.source_links').html('');
    $('.swot-sec').hide();
    $('#strengths').html("");
    $('#weaknesses').html("");
    $('#opportunities').html("");
    $('#threats').html("");
    $('.strengths').hide();
    $('.weaknesses').hide();
    $('.opportunities').hide();
    $('.threats').hide();
    $('.strategy_sect').hide();
    $('#stratergy_div').html('<div class="item active"></div> <!--/item-->');

    $(".keyfact-table").hide();
    $("#overview_table").html("");
    $(".overview_table").hide();
    $('#the-canvas').html('');
    $('#pdf_show').hide();
    $('.keyPeople_wrapper').html('');
    $('.keyPeople_wrapper').hide();
    $('#helping_content').hide();

    $('#ICP').html('');
    $('.ICP').hide();
    $('#revenue_list').html('');
    $('.revenueBox').hide();
    $('.sharedAssets').hide();
    $('#sharedAssets').html('');
    $('.SFDC_Snapshot').hide();
    $('#SFDC_table').html('');
    $('#sharedAssets_products').html('');
    localStorage.removeItem('sharedObject');
    localStorage.removeItem('selected_sfdc');
    $('#no_unique_products').html('');
    $('#count').html('');
    $('#total_MRC').html('');
    $('#revenue_SFDC_analysis').html('');
    $('.heatmap_company_info').hide();
    $('#heat_company').text('');
    $('#comp_type').text('');
    $('#region').text('');
    $('#rtm').text('');
    $('#globalFootprint').text('');
    $('#clientSiteStats').text('');
    $('.news_box').hide();
    $('.currentaIntent').hide();
    $('.keyPeople_heatmap').hide();
    $('#currentaIntent').text('');
    $('.news_list ').text('');
    $('.keyPeple_heatMap_container').text('');
    $('.heatmap_btn').hide();
    $('.heatmap_tabs_content').hide();
    $('#heat_byFunction').html('');
    $('#heat_byChannel').html('');
    $('.heat_byFunction').hide();
    $('.heat_byChannel').hide();
    $('.SFDC_Analysis').hide();
    $('#filter_01').html('');
    $('#filter_02').html('');
    $('#filter_year').html('');
    filterYearChange = false;
    $('.heatmap_btn').removeClass('active');
    $('#totalRevenue').html('');
    $('#revenueChart').html('');
    $('#revenue_legend').html('');
    $('#avrg_win_ratio').html('');
    $('.sfdc_ratio').hide();
    $('.help_tab_content').hide();
    $('.frequent').show();
    $('.geo_table').hide();
    $('#geo_table').html('');
    $('.helpTabs').removeClass('active');
    $('#frequent').addClass('active');

    //added for research tab
    flag_source = false;
    source_type = {"shareholding_pattern":"", "plant_locations":""};
    $('#accordion').hide();
    $('#research_tab_data').html("");
    $("#product_crisil").find("a").attr("data-toggle", "");
    $("#product_crisil").find(".panel-collapse").removeClass("in");
    $("#product_crisil").find("a").css("cursor", "default");
    $("#product_crisil").find(".like-btn").hide();
    $('.keyPeople_doc').hide();
    $('.keyPeople_doc').attr('href', '');
  }


  function setSource(tab_data){
    if (tab_data && tab_data.source_link){
        // console.log("tab_data", tab_data);
        var source_links = "Source Link(s): ";
        for (var link_index in tab_data.source_link){

            var slink = (tab_data.source_link)[link_index];

            if (!(slink.indexOf("http://") !==-1 || slink.indexOf("https://") !==-1)) {
                var prefix = "http://";
                if (slink.indexOf("www.") ==-1) {
                    prefix+= "www."
                }
                if (slink) {
                    slink = prefix+slink;
                }

            }
            if (slink) {
                var source_number = parseInt(link_index)+1;
                source_links += '<a href="' +slink+ '" target="_blank"> source'+ source_number +'</a>&nbsp;&nbsp;&nbsp;';
            }
        }

        $(".source_links").html(source_links);
    }
  }

  function statusToShow(){
    var status = stats.status;
    if (status == true) {
      $('.status').removeClass('online , offline');
      $('.content').find('.message-wrapper').last().find('.circle-wrapper').find('.status').addClass('online');
    }else if (status == false){
      $('.status').removeClass('online , offline');
      $('.content').find('.message-wrapper').last().find('.circle-wrapper').find('.status').addClass('offline');
  }
  }

function changeStats(stats) {
    var status = stats.status;
    // console.log("going ot change status")
    if (status == true) {
        $(".communications_status").attr("src","images/bot/status.png");

    } else {
        $(".communications_status").attr("src","images/bot/red-dot.png");

    }

    statusToShow();
}


socket.on('profile_status',function(data){
  // console.log('asdfasdfasdfa', data);
if(data.removed_company_id){
  $('.subscribed_comp').find('[com-id="'+data.removed_company_id+'"]').remove();
  if($('.subscribed_comp table tbody').children('tr').length == 0){
    html += '<div class="profileInfo_container"><div class="clear"></div><p>No company subscribed for newsletter</p></div>';
  }

}else{
  if($('.subscribed_comp table tbody').children('tr').length == 1){
    console.log('++++++++++++');
    $('.subscribed_comp table').remove();
  }  
}
});


function setProfile (data){
  console.log('data',data);
  var html = '';
  if(checkObject(data)){

  html = '<div class="profileInfo_container">';

  html += '<div class="clear"></div>';

  if(checkObject(data.subs_comp)){
    html+= '<h5>Newsletter Subscriptions</h5><div class="subscribed_comp scrollbox3"><table class="table"><tbody>';
    for(var row in data.subs_comp){
      html += '<tr com-id="'+row+'"><td>'+data.subs_comp[row]+'<div class="profile_loader"><img src="images/bot/heatLoader.gif"></div></td><td style="width:12px;"><a href="javascript:void(0)" com-id="'+row+'" user-id ="'+data.userId+'" class="remove_subscribed_comp"><i class="fa fa-times"></i></a></td></tr>';
    }
    html+= '</tbody></table></div>';
  }else{
     html += '<div class="subscribed_comp scrollbox3"><table class="table"><tbody><tr class="no_comp"><td><p>No company subscribed for newsletter</p></tr></td></tbody></table></div>';
   }
  html += '</div>';
}
  $('#profile').html(html);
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


  function callYearly(data, tab_data) {
        if(data.quarterly && !$.isEmptyObject(data.quarterly)){
            var div_class = "col-xs-12";
        } else {
            var div_class = "col-xs-12";
        }
        createHtmlForFinancial('Annual Reports', tab_data.yearly, 'anual_financial', 'annual', div_class);
        createFinancialData(tab_data.yearly, "annual", tab_data.currency,  tab_data.format);
  }

  function callQuarterly(data, tab_data) {
        if(data.yearly && !$.isEmptyObject(data.yearly)){
            var div_class = "col-xs-12";
        } else {
            var div_class = "col-xs-12";
        }
        createHtmlForFinancial('Quarterly Reports', tab_data.yearly, 'quarterly', 'quarterly', div_class);
        createFinancialData(tab_data.quarterly, "quarterly", tab_data.currency, tab_data.format);
  }




    function converPercentageFormat(data_to_convert) {
        if (data_to_convert instanceof Array){
            var final_sum = 0;
            for (var ind in data_to_convert){
                if (data_to_convert[ind].name == "Total ICT Expenditure") { continue }
                final_sum += parseInt(data_to_convert[ind].value);
            }

            if (final_sum) {
                for(var index in data_to_convert){
                    if (data_to_convert[ind].name == "Total ICT Expenditure") { continue }
                    data_to_convert[index].value = (parseFloat(data_to_convert[index].value)/final_sum)*100;
                }
            }
        }else{
            data_to_convert = []
        }
        return data_to_convert
    }

socket.on('receivedAddrsList', function(data){
   renderAddrList(data);
  });

socket.on('connect', function(){
    var timestmp = new Date().getHours();
    socket.emit("connected",{});
    var company_id = '';
    var tab_name = '';
    company_id = getParameterByName("companyId") ? getParameterByName("companyId") : '';
    tab_name = getParameterByName("tabName") ? getParameterByName("tabName") : '' ;
    if (initial_flag != 1) {
        var timezone = getTimeZone();
        socket.emit('initial_msg_send', {token: username , timestamp : timestmp , initial_flag : initial_flag, timezone:timezone, company_id : company_id, tab_name : tab_name});
    }

    initial_flag = 1;
});
 function patternClean(data){
    data = data.replace("/<[\s\w=\"\/]*>/",'')
    return data;
 }



function botFeedback(feedback_val){
    var choice = $('#feedback_text').attr('data-choice');
    var tab_name = $('#feedback_text').attr('data-sec');
    var key_name = $('#feedback_text').attr('data-key');
    var key_points = $('#key_points').val();
    var source = $('#source_url').val();
    if (choice && tab_name && key_name) {
      var data = { "operation_value":choice,  "tab_name": tab_name, "key_name": key_name,
                      "feedback_text": feedback_val, "user_id": "", "company_id": company_id,
                      "data_json": data_json, "replica_json": replica_json, "key_points":key_points, "source":source }

      // console.log("data", data)
      socket.emit('bot_feedback_data_from_ui',data);
      // console.log("emitted data", data);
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

function urlify(text, channel) {


  // console.log("\n urlify text = ",text);
  var urlRegex = /(https?:\/\/[^<\s]+)/g;
  if ( text.indexOf("<img src=") !== -1){
      return text;
  }else{
      return text.replace(urlRegex, function(url) {
          if (url.indexOf("tatacommunications.sharepoint.com") !== -1) {
              return '<a href="' + url.trim() + '" target="_blank" class="sharepoint_link" style="color:blue;">' + 'Go to sharepoint' + '</a>';
          }else if (url.indexOf("get the Report") !== -1) {
              return '<a class = "dwnld-btn" href="' + url.trim() + '" target="_blank" style="color:blue;">' + 'Click here to download report' + '</a>';
          }
          else if (channel && channel == "light") {
              return '<a href="' + url.trim() + '" target="_blank" style="color:blue;">' + url.trim() + '</a>';
          }
          else {
              return '<a href="' + url.trim() + '" target="_blank" style="color:blue;">' + url.trim() + '</a>';
            //   return '<a href="' + url.trim() + '" target="_blank" style="color:blue;">' + 'Click Here' + '</a>';
          }

      });
  }
}
function sharePointFeedback(feedback_val){
    var choice = $('#feedback_text').attr('data-choice');
    var QId = $('#feedback_text').attr('data-qid');
    var query = $('#feedback_text').attr('data-query');
    var hyper_link = $('#feedback_text').attr('data-link');
    var pptx = $('#feedback_text').attr('data_file');
    var company_name = $('#feedback_text').attr('data-company');
    var company_id = $('#feedback_text').attr('data-companyid');
    // console.log("---------------",feedback_text)
    if (choice && QId && query && hyper_link && pptx){
      var data = {  "user_id":"",
                    "query_id": QId,
                    "query": query,
                    "hyper_link": hyper_link,
                    "source_name": "sharepoint" ,
                    "downvote": "0",
                    "id": pptx,
                    "sentiment":choice ,
                    "upvote": "0",
                    "feedback_text": feedback_val,
                    "net_result" : "0",
                    "company_name" : company_name,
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

socket.on('ur_id', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
    myId = data.conId;
});

socket.on('disconnect', function(msg) { //disconnect event
    stats = {status: false};
    changeStats(stats);
});
socket.on('get_heatmap_filterdata', function(data) { //disconnect event
    var temp_data = {data:data};
    createSFDC_analysis(temp_data, '#SFDC_analysis');
});


socket.on('download_selected_ppt_bot', function(data) { //disconnect event
  // console.log("In event");
  // console.log("data.linkOutSide", data);
  $('.sel-ppt-btn').text('Select');

    if(data && data.link) {
      // console.log("data.link", data.link);


        // console.log("ppt downloaded");
        var popup = window.open(data.link, '_blank');
        setTimeout(function(){ popup.close()},1000);
        $('#pdfIcon').hide();
        $('#pdfContainer').hide();
        count_f = 0;


   }else {
        // console.log("empty link");
        $('#ppt_error').show();
         setTimeout(function(){
           $('#ppt_error').hide();
         }, 2000);
   }


});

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


function removeName(sid, context_name) {
    // console.log("socket id removal  happens: ", sid,context_name);
    socket.emit('remove_context_name', sid, context_name);
}

function _classCallCheck(instance, Constructor) { if (!(instance instanceof Constructor)) { throw new TypeError("Cannot call a class as a function"); } }

var Messenger = function () {
  function Messenger() {
    _classCallCheck(this, Messenger);

    this.messageList = [];
    this.deletedList = [];

    this.me = 1; // completely arbitrary id
    this.them = 5; // and another one

    this.onRecieve = function (message) {
      return console.log('Recieved: ' + message.text);
    };
    this.onSend = function (message) {
      return console.log('Sent: ' + message.text);
    };
    this.onDelete = function (message) {
      return console.log('Deleted: ' + message.text);
    };
  }

  Messenger.prototype.send = function send() {
    var text = arguments.length <= 0 || arguments[0] === undefined ? '' : arguments[0];

    text = this.filter(text);

    if (this.validate(text)) {
      var message = {
        user: this.me,
        text: text,
        time: new Date().getTime()
      };

      this.messageList.push(message);

      this.onSend(message);
    }
  };

  Messenger.prototype.recieve = function recieve() {
    var text = arguments.length <= 0 || arguments[0] === undefined ? '' : arguments[0];

    text = this.filter(text);

    if (this.validate(text)) {
      var message = {
        user: this.them,
        text: text,
        time: new Date().getTime()
      };

      this.messageList.push(message);

      this.onRecieve(message);
    }
  };

  Messenger.prototype.delete = function _delete(index) {
    index = index || this.messageLength - 1;

    var deleted = this.messageLength.pop();

    this.deletedList.push(deleted);
    this.onDelete(deleted);
  };

  Messenger.prototype.filter = function filter(input) {
    var output = input.replace('bad input', 'good output'); // such amazing filter there right?
    return output;
  };

  Messenger.prototype.validate = function validate(input) {
    return !!input.length; // an amazing example of validation I swear.
  };

  return Messenger;
}();


/*
 * view pdf in web page as slide
 * params url of pdf
 * return null
 */


function viewPdf(url, file_name, type){
  if (url) {

    try {
      $('.right_sec').show();
      // $(".logo_middle").addClass("logoTop")
      // var data_file = $(this).attr("data_file");
      $("#pdf_show").show();
      // var url = '23Aug2016_Tata Steel_Stock Analysis Study.pdf';
      // set pageNum to select button
      $('.sel-ppt-btn').show();
      $('.sel-ppt-btn').attr('data-page',file_name);
      $('.sel-ppt-btn').attr('data-path',url);


      $('#next').attr('data-path',url);
      $('#prev').attr('data-path',url);

      if (type == "normal") {
          $('.sel-ppt-btn').hide();
      }

      // The workerSrc property shall be specified.
      PDFJS.workerSrc = 'js/pdf.worker.js';
      $('#the-canvas').remove();

        $('.canvas_container').append("<canvas id='the-canvas'></canvas>");

      var pdfDoc = null,
        pageNum = 1,
        pageRendering = false,
        pageNumPending = null,
        scale = 0.90,
        canvas = document.getElementById('the-canvas');
        // console.log(canvas);
        var ctx = canvas.getContext('2d');
      	var renderTask;
      	$('.pdf_loader').show();


        $('.pdfControls').hide();
	      $('.canvas_container').hide();


      /**
      * Get page info from document, resize canvas accordingly, and render page.
      * @param num Page number.
      */
      function renderPage(num) {



      pageRendering = true;
      // Using promise to fetch the page
      pdfDoc.getPage(num).then(function(page) {
	      $('.pdf_loader').hide();
        $('.pdfControls').show();
      	$('.canvas_container').show();
      	if(renderTask){
      	    renderTask.cancel();
        }

        var viewport = page.getViewport(scale);
        canvas.height = viewport.height;
        canvas.width = viewport.width;

        // Render PDF page into canvas context
        var renderContext = {
          canvasContext: ctx,
          viewport: viewport
        };
        renderTask = page.render(renderContext);

        // Wait for rendering to finish
        renderTask.promise.then(function() {
          pageRendering = false;
          if (pageNumPending !== null) {
            // New page rendering is pending
            renderPage(pageNumPending);
            pageNumPending = null;
          }
        });
      });

      // Update page counters
      document.getElementById('page_num').textContent = pageNum;
      // set pageNum to select button
      $('.sel-ppt-btn').attr('data-page-no',pageNum);
      $('#next').attr('data-page-no',pageNum);
      $('#prev').attr('data-page-no',pageNum);

      selectDeselectPage(url, pageNum);
      }

      /**
      * If another page rendering in progress, waits until the rendering is
      * finised. Otherwise, executes rendering immediately.
      */
      function queueRenderPage(num) {
      if (pageRendering) {
        pageNumPending = num;
      } else {
        renderPage(num);
      }
      }

      /**
      * Displays previous page.
      */
      function onPrevPage() {
      if (pageNum <= 1) {
        return;
      }
      pageNum--;
      // console.log("pageNumber: ", pageNum);
      queueRenderPage(pageNum);
      }
      document.getElementById('prev').removeEventListener('click', onPrevPage);
      document.getElementById('prev').addEventListener('click', onPrevPage);

      /**
      * Displays next page.
      */
      function onNextPage() {
      if (!pdfDoc || pageNum >= pdfDoc.numPages) {
        return;
      }
      pageNum++;
      // console.log("pageNumber: ", pageNum);
      queueRenderPage(pageNum);

      }
      document.getElementById('next').removeEventListener('click', onNextPage);
      document.getElementById('next').addEventListener('click', onNextPage);

      /**
      * Asynchronously downloads PDF.
      */
      var main_url = url.split('#');
      var url2 = main_url[0];
      $('.download_current_Pdf').attr("file-name", url2);
      PDFJS.getDocument(url2).then(function(pdfDoc_) {
      pdfDoc = pdfDoc_;
      document.getElementById('page_count').textContent = pdfDoc.numPages;
      var highlight_pgno ;
      if (main_url && main_url[1]) {
          var pg_no = main_url[1].split("=");
          if (pg_no && pg_no[1]) {
              highlight_pgno = parseInt(pg_no[1]);
          }
      }

      // Initial/first page rendering
      if (highlight_pgno) {
          pageNum = highlight_pgno;
          renderPage(highlight_pgno);
      } else {
          renderPage(pageNum);
      }

      });
    } catch (e) {
        $('.pdf_loader').hide();
        $('.pdf_errorMessage').show();
        // console.log("error in page rendring",e);
        // TODO: add error msg here
    }
  }

}

var BuildHTML = function () {
  function BuildHTML() {
    _classCallCheck(this, BuildHTML);

    this.messageWrapper = 'message-wrapper';

    if(productionServer == 1){

      this.circleWrapper = 'circle-wrapper circle-asmin';

    }else if(productionServer == 0){

      this.circleWrapper = 'circle-wrapper circle-insights';
    }

    // this.circleWrapper = 'circle-wrapper';
    this.textWrapper = 'text-wrapper';

    this.meClass = 'me';
    this.themClass = 'them';
  }
//<div class="time">2.00 PM</div>
  BuildHTML.prototype._build = function _build(text, who) {

    return '<div class="' + this.messageWrapper + ' ' + this[who + 'Class'] + '">\n              <div class="' + this.circleWrapper + ' animated"><div class="status"></div></div>\n              <div class="' + this.textWrapper + '"></div>\n            <div class="clear"></div></div>';
  };

  BuildHTML.prototype.me = function me(text) {
    return this._build(text, 'me');
  };

  BuildHTML.prototype.them = function them(text) {
    return this._build(text, 'them');
  };

  return BuildHTML;
}();

  clearHtml();

  //  setTimeout(function(){
  //     viewPdf('23Aug2016_Tata Steel_Stock Analysis Study.pdf#page=2', 'test', 'test');
  //  }, 2000);

  // $("#pdf_show").html("");

  $(document).on("click", ".iframe_open", function(){
    clearHtml();
    $('.right_sec').show();
    $(".logo_middle").addClass("logoTop")
    var data_file = $(this).attr("data_file");
    var data_type = $(this).attr("data_type");
    var file_name = $(this).text();
    viewPdf(data_file, file_name, data_type);
    // $("#pdf_show").html("");
    // $("#pdf_show").show();
    // setTimeout(function(){
        // $("#pdf_show").attr("src", data_file);
    // }, 1000);
  });







  function create_PDF_cart(data){
    console.log("CartPPPTdata", data);
   var html = '';
   // data = JSON.parse(data);
  if(checkObject(data)) {
    console.log("PPTdata exist..............");

    html += '<div class="pdfContaier">';
    var key;
    for(var row in data){
      if(checkObject(data[row])){
        key = Object.keys(data[row]);
        //html += '<ul>';
        for(var sub_row in key) {
          console.log("data[row][key[sub_row]] :", data[row][key[sub_row]]);

          if(checkObject(data[row][key[sub_row]])){
            $('#pdfIcon').show();
            var file_name = key[sub_row].split("/");
            html +=  '<ul><li class="pdfName">'+file_name[file_name.length -1].split("#")[0]+'</li>';
            html +=  '<li class="selectedPageNo">'+data[row][key[sub_row]].join(', ')+'</li><li class="pdfPagesActions" data-path="'+key[sub_row]+'"><a href="javascript:void(0)" class="clearPages">Clear</a></li></ul>';
          }else{
            console.log("PPTdata key  does notexist..............");
            $('#pdfIcon').hide();
          }
        }
      }else{
        console.log("PPTdata ROW does notexist..............");
        $('#pdfIcon').hide();
        $('.pdfCartContainer').hide();
      }

    }

    html +=  '</div><div class="trngle_01"></div><div class="trngle_02"></div>';


  }else{
    console.log("PPTdata does notexist..............");
    $('#pdfIcon').hide();
    $('.pdfCartContainer').hide();
  }

  $('#PDF_container').html(html);
}



/*
*this function created
*to check select or Deselct page
*of rendered pdf/ppt
*/
function selectDeselectPage(dataPath, pageNumber){
  var selected_file = dataPath;
  var selected_page = pageNumber;
  var ppt_data = localStorage.getItem("ppt_data");
  ppt_data = JSON.parse(ppt_data);

  // console.log("selected_file++++++++++++ ", selected_file);
  // console.log("selected_page++++++++++++", selected_page);
  // console.log("ppt_data++++++++++++", ppt_data);

  try {

    if (ppt_data) {
            if(checkObject(ppt_data)) {

                create_PDF_cart(ppt_data);

                for (var i = 0; i < ppt_data.length; i++) {
                  // console.log("ppt_data[i][selected_file]: ",ppt_data[i][selected_file]);

                  if (checkObject(ppt_data[i][selected_file])) {
                      // add only if not present in list
                      // console.log("Isfdkasdkfj");
                      if (ppt_data[i][selected_file].indexOf(selected_page) === -1) {
                      // console.log("NotExist");
                          $('.sel-ppt-btn').html('Select');
                      }else{
                          // console.log("Exist");
                          $('.sel-ppt-btn').html('Deselect');
                      }

                  } else {
                    console.log("Elseeeeeeeeeeeeee");
                      $('.sel-ppt-btn').html('Select');
                  }
                }

            } else {
                $('.sel-ppt-btn').html('Select');
            }

    } else {
      console.log("Out");
        $('.sel-ppt-btn').html('Select');
    }

  } catch (e) {
      // console.log("error in parse ppt",e);
  }

}


/*
 * get current time for
 * flash message
 * display
 */
function getCurrentTimeInMilliseconds(){
  var date = new Date();
   var timestamp = date.getTime();
   return timestamp;
}

var items = Array("<h1>Did you know</h1><p>You can select different pages across PowerPoint presentations and download them as one file.</p>", "<h1>Did you know</h1><p>You can use @sharepoint followed by your query to view the knowledge base of insights. Eg. @sharepoint Oracle.</p>", "<h1>Did you know</h1><p>You can use @product followed by the product name to get information regarding that product. Eg. @product Cisco Spark</p>");

function showingFlashMsgs(){
  
  // setInterval(function(){
    // console.log("timeCounter: ", timeCounter , "flashMsgDisplayed: ", flashMsgDisplayed, "________________________");
    var html = '';
    var currentTime = getCurrentTimeInMilliseconds();
    if(currentTime - timeCounter > 60000 && flashMsgDisplayed == false){
      $('.flashMsges').show();
      flashMsgDisplayed = true;
      var item = items[Math.floor(Math.random()*items.length)];
      html += item;
      html += '<div class="checkbox"><label style="color:#8c8c8c;"><input type="checkbox" value="" id="doNotShowFlashMsg">Do not show me again</label></div>';
      $('.flash_content').html(html);

      setTimeout(function(){
        // console.log("setTimeOut called..............................");
        $('.flashMsges').hide();
        flashMsgDisplayed = false;
        timeCounter = getCurrentTimeInMilliseconds();
      }, 30000);

    }

  // }, 1);

}



var count_f = 0;
$(document).ready(function () {

    $(document).on('click', '.loade_more_btns:not(".disabled")',function(){
      var html = loadMoreBtuttons();
      if ($('.loade_more_btns').length) {
        $('.loade_more_btns').parent().append(html);
      }
      $(this).remove();
    });

// showingFlashMsgs();
var FlashMsgCalling = setInterval(showingFlashMsgs, 1);

timeCounter = getCurrentTimeInMilliseconds();
$(document).on('click', '.close_flashMsg',function(){
    $('.flashMsges').hide();
    flashMsgDisplayed = false;
    timeCounter = getCurrentTimeInMilliseconds();
    if($('#doNotShowFlashMsg').prop('checked') == true){
      clearInterval(FlashMsgCalling);
    }
});

// $(document).on('change', '#doNotShowFlashMsg',function(){
//   if($('#doNotShowFlashMsg').prop('checked') == true){
//     clearInterval(FlashMsgCalling);
//     $('.flashMsges').hide();
//   }
// });     

// var profileData = {
//   'name': 'Sanjeev Nair2',
//   'userId': '2425252352sfs',
//   'profileImg':'/image url.jpg',
//   'subs_comp':{'1245d00qewr':'comp1', '2245d600qewr':'comp2', '3245d400qewr':'comp3'}
// }

// setProfile(profileData);

$(document).on('click','.remove_subscribed_comp', function(e){
  e.preventDefault();
  $(this).parents('tr').find('.profile_loader').show();
  var subscirbed_comps = [];
  $(this).parents('tbody').find('tr').each(function(){
    subscirbed_comps.push($(this).attr('com-id'));
    // console.log('++++++',$(this).attr('com-id'));
  });

  var compToRemove = $(this).attr('com-id');
  subscirbed_comps = jQuery.grep(subscirbed_comps, function(value) {
    return value != compToRemove;
  });

  var data_to_Send = {};
  data_to_Send['user_id'] = $(this).attr('user-id');
  data_to_Send['subscribed_company_ids'] = subscirbed_comps;
  console.log('removedArray', data_to_Send);
  socket.emit('updated_subscribed_companies', data_to_Send);
});





     $('.download_current_Pdf').on('click', function(e){
           e.stopPropagation();
           e.preventDefault();
           var url = $(this).attr("file-name");
           if(url) {
                var popup = window.open(url, '_blank');
                setTimeout(function(){popup.close()},10000);
           }

        });

     $('.mic').click(function() {

        if (inverter === 0){
            inverter = 1;
            // $("#mic_off").show();
            // $("#mic_on").hide();
            $('.circleMic').hide();
            $('.circleMic').removeClass('zoomIn');
            startConverting(start = 0);
            // console.log("stopped recognition");

        }else{
            inverter = 0;
            // $("#mic_off").hide();
            // $("#mic_on").show();
            $('.circleMic').show();
            $('.circleMic').addClass('zoomIn');
            // console.log("mic on");
            //startConverting(start = 1);
            startConverting1(start = 1);
        }

    });




  $(window).on('click', function(){
           $('#pdfContainer').hide();
           count_f=0;
  });

  $('#pdfContainer').on('click', function(e){
           e.stopPropagation();
           e.preventDefault();
  });


  // added for demo only
  $('#pdfContainer').on('click','.download_pdf',function(event){
      var ppt = JSON.parse(localStorage.getItem("ppt_data"));

      if (checkObject(ppt)) {
          socket.emit("download_selected_ppt",ppt);
          localStorage.removeItem("ppt_data");
          // ppt = [{}];
          // localStorage.setItem("ppt_data",JSON.stringify(ppt));
          // console.log("downloaded PPT: ", ppt)
      }

  });



  //pdf data integration and transactions

    $('#pdfIcon').on('click', function(event){
      event.stopPropagation();
      event.preventDefault();
            if(count_f==0){
                  $('#pdfContainer').show();
                  count_f=1;
            }else if(count_f==1){
                  $('#pdfContainer').hide();
                  count_f=0;
            }

    });

    $('#closePdfContainer').on('click' , function(){
                  $('#pdfContainer').hide();
                  count_f=0;
      });




/******
*this function is for
*clearing selected
*number of pages
*in pdf cart contain er
*******/

  $('#pdfContainer').on("click", ".clearPages", function(){
    // alert('asdf');
    var selected_file = $(this).parent('li').attr('data-path');
    var ppt_data = localStorage.getItem("ppt_data");
    // $(this).parent('li').siblings('li.selectedPageNo').html('-');
    // $(this).parents('ul').remove();
    // console.log("selected_file: ", selected_file);
    try {
    if (ppt_data) {

            ppt_data = JSON.parse(ppt_data);
            if (checkObject(ppt_data)) {
              // console.log('pptData Exist: ', ppt_data);
                for (var i = 0; i < ppt_data.length; i++) {
                  // console.log('For loop', ppt_data[i][selected_file]);

                  if (checkObject(ppt_data[i][selected_file])) {
                    // console.log('__________', ppt_data[i][selected_file]);
                    // ppt_data[i][selected_file] = [];
                    // console.log("cleared: ", ppt_data[i][selected_file]);
                    delete ppt_data[i][selected_file];

                  }
                }

            }
            localStorage.setItem("ppt_data",JSON.stringify(ppt_data));
            create_PDF_cart(ppt_data);

    }
  } catch (e) {
      // console.log("error in parse ppt",e);
  }

  create_PDF_cart(ppt_data);
  var currentPdf_path = $('.sel-ppt-btn').attr('data-path');
  var currentPdf_selected_page = parseInt($('.sel-ppt-btn').attr("data-page-no"));
  selectDeselectPage(currentPdf_path, currentPdf_selected_page);

  });

  // event for select ppt slide
  $(document).on("click", ".sel-ppt-btn", function(){

    var selected_file = $(this).attr("data-path");
    var selected_page = parseInt($(this).attr("data-page-no"));
    var ppt_data = localStorage.getItem("ppt_data");
    // console.log('ppt_data+++++++', ppt_data);
    try {
    if (ppt_data) {

            ppt_data = JSON.parse(ppt_data);
            if (checkObject(ppt_data)) {

                for (var i = 0; i < ppt_data.length; i++) {

                  if (checkObject(ppt_data[i][selected_file])) {
                      // add only if not present in list
                      // console.log("Original_Array: ", ppt_data[i][selected_file]);

                      if (ppt_data[i][selected_file].indexOf(selected_page) === -1) {
                          ppt_data[i][selected_file].push(selected_page);
                          $('.sel-ppt-btn').text('Deselect');
                          // console.log("Array_Added: ", ppt_data[i][selected_file]);
                      }else{

                        var y = ppt_data[i][selected_file];
                        var removeItem = selected_page;
                          y = jQuery.grep(y, function(value) {
                            return value != removeItem;
                          });
                          ppt_data[i][selected_file] = y;

                          $('.sel-ppt-btn').text('Select');
                          // console.log("extracted_Array: ", ppt_data[i][selected_file]);
                      }

                  } else {
                      ppt_data[i][selected_file] = [selected_page];
                      $('.sel-ppt-btn').text('Deselect');
                  }
                }

            } else {
                ppt_data[i][selected_file] = [selected_page];
            }

    } else {
        ppt_data = [];
        ppt_data[0] = {};
        ppt_data[0][selected_file] = [selected_page];
        $('.sel-ppt-btn').text('Deselect');
    }

  } catch (e) {
      // console.log("error in parse ppt",e);
  }

  if (checkObject(ppt_data)) {
    // TODO: add to menu
    // console.log("data of ppt",ppt_data);
    create_PDF_cart(ppt_data);
    localStorage.setItem("ppt_data",JSON.stringify(ppt_data));

  }
  });

  $('#content').on('scroll', function(){
      // console.log("pos",$(this).scrollTop());
      if ($(this).scrollTop() == 0 && !scroll_flag) {
        var params = {"limit": limit, "timestamp": timestamp, "timezone": getTimeZone()};
        socket.emit("get_chat_log",params);
      } else {
          scroll_flag = false;
      }
  });

  var messenger = new Messenger();
  var buildHTML = new BuildHTML();

  var $input = $('#input');
  var $send = $('#send');
  var $content = $('#content');
  var $inner = $('#inner');
  var myclick = $('#myclick');


  function safeText(text, time) {
    $content.find('.message-wrapper').last().find('.text-wrapper').html(text + '<div style="" class="time-div"></div><div class="rightCorner"></div>');
    $content.find('.message-wrapper').last().find('.time-div').html(time);
    $content.find('.them').last().find('.text-wrapper').addClass('bounceIn').addClass('animated');
    $content.find('.me').last().find('.text-wrapper').addClass('bounceIn').addClass('animated');
    statusToShow();
  }

  function animateText() {
    //setTimeout(function () {
    //  $content.find('.message-wrapper').last().find('.text-wrapper').addClass('animated fadeIn');
    //}, 350);
  }




  function scrollBottom(old_offset) {
        // console.log("scroll to bottom",old_offset);
        if ($("#content").find(".me").length) {
          var pos = $("#content").find('.me').last().offset().top - $("#content").find('.me').last().parent().offset().top + $("#content").find('.me').last().parent().scrollTop();
          jQuery($content).animate({
            scrollTop: pos
          }, 1);
        }


      }
  socket.on('initial_msg', function(initial_msg){
      // console.log("\n initial_msg = ", initial_msg);

      messenger.recieve(initial_msg.response_text);

      if(initial_msg.profile_data){
        setProfile(initial_msg.profile_data);
      }

      // added for get history from server
      var params = {"limit": limit, "timestamp": timestamp, "timezone": getTimeZone()};
      socket.emit("get_chat_log",params);
  });

  // get history
  socket.on('send_chat_log', function(data){
    // console.log("chat logs",data);
    if (checkObject(data) && checkObject(data.user_chat)) {
        createChats(data.user_chat);
    }
    // after get history get notifications
    setTimeout(function(){
          resetRadio();
      socket.emit("get_notifications", {t_zone:getTimeZone()});
    }, 500);

  });

  function buildSent(message) {
    // console.log('sending: ', message.text);
    var old_offset = $("#content").prop('scrollHeight');
    $content.append(buildHTML.me(message.text));
    safeText(message.text, getCurrentTime());
    animateText();


    $(".typing").remove();
    $content.append(typingHtml);

    setTimeout(function () {
     scrollBottom(old_offset);},50);

  }


  var HiddenDivHeight = 0;
  function buildRecieved(message) {
    $(".typing").remove();
    // console.log('recieving: ', message.text.length);

    $('.hiddenDiv').append(message.text);
    HiddenDivHeight = $('.hiddenDiv').height();
    // console.log('hiddenHeight' , HiddenDivHeight);

    var msgHtml = ''
    if(HiddenDivHeight > 320) {
        if (message.text.trim()) {
            msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat" style="height: 320px; overflow:hidden">' + message.text + '</div><a href="" class="readMoreBtn">Read More..</a></div>';
            // if(owner === 'Bot'){
            // msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<span class="time-stamp">' + time_stamp + '</span></div></div>';
            // }
            // else{
            //     msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + msgText + '<span class="agent-name">'+owner+'</span><span class="time-stamp">' + time_stamp + '</span></div></div>';
            // }
        }
    }else{
           msgHtml ='<div class="bot-chat"><div class="well inner-bot-chat">' + message.text + '</div></div>';
           myclick = $('#myclick');
    }
    message.text  = msgHtml;
    $('.hiddenDiv').html('');
    var old_offset = $("#content").prop('scrollHeight');
    $content.append(buildHTML.them(message.text));
    safeText(message.text, getCurrentTime());
    animateText();


    setTimeout(function () {
         scrollBottom(old_offset);},50);

  }
  inital();
 // resize textbox
  function resize_all(){
       var ht = $('#input').outerHeight() ;
       jQuery('.bottom').css('height', ht + 5);
       jQuery('#send').css('bottom', ((ht * 50)/100) - 17);
       jQuery('#mic').css('bottom', ((ht * 50)/100) - 13);
     }
     autosize(jQuery('#input')).on('autosize:resized', function(){
            // console.log('textarea height updated');
            resize_all();
          });
          function inital(){
                jQuery('.bottom').css('height', 61);
                jQuery('#send').css('bottom', 11);
                jQuery('#mic').css('bottom', 14);
                jQuery('#input').css('height', 61);
              }
  function sendMessage() {
    var text = $input.val().replace(/\n/, '');
    inital();
    if (stats.status === true) {

      if (text.trim() !== '') {

        var date = new Date();
        var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
        date = new Date(timestamp);
        var time_stamp = date.getTime();
        time_stamp = time_stamp /1000;

        var dataTosSend = {'query': text, 'timestamp': time_stamp, 'channel':'ui', "remote_ip":remote_ip};

        socket.emit('message_bot', dataTosSend);
        //messenger.send(text);
        $input.val('');

        $input.val($input.val().replace(/^\s*(\n)\s*$/, ''));
        $input.focus();
        resetRadio();
        $("input.company_list").attr("disabled", true);
        //$("#msgbox").append(typingHtml);
      }
    } else {
      inital();
      $input.val('');

      $input.val($input.val().replace(/^\s*(\n)\s*$/, ''));
      $input.focus();
      // console.log("\n Communication status is offline!!!");
      //Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
    }
  }

  messenger.onSend = buildSent;
  messenger.onRecieve = buildRecieved;



  function loadMoreBtuttons(){
  var button_data = localStorage.getItem('not_button_json');
  var htmlArr = button_data.split('<br>');
  var btn_html = "";
  // console.log('CCCCCCCCCCCCCCCCCcc', htmlArr);
  var i=load_btn_number;
    var arrayLength = load_btn_number+ 10;
    if(arrayLength > htmlArr.length){
      arrayLength = htmlArr.length;
    }
    if (i<arrayLength) {
        for(i; i<arrayLength; i++){
        btn_html += htmlArr[i]+'<br>';
        //load_btn_number = load_btn_number+1;
      // console.log("loadbtn_number", load_btn_number);
        }
    }

    if(htmlArr.length > load_btn_number+10){
      // btn_html.replace('<a href="javascript:void(0)" class="loade_more_btns">Load more buttons</a>', '');
      btn_html += '<a href="javascript:void(0)" class="loade_more_btns">Load more options</a>';
    }
    load_btn_number = load_btn_number + 10;


  // console.log('splitArray', html);
  // console.log("loadbtn_number", load_btn_number);
  return btn_html;
}


  function receiveMessage(received_obj) {
    // console.log('received_obj', received_obj);

    if (checkObject(received_obj)) {
      if (received_obj.notification_data) {
          HandleNotification(received_obj);
      } else {
	if (received_obj.hasOwnProperty("suggestions") && received_obj.suggestions === true && received_obj.hasOwnProperty("company_suggestions") && !received_obj.company_suggestions){
           messenger.recieve(received_obj.response_text);

       }else if (received_obj.hasOwnProperty("suggestions") && received_obj.suggestions === true && received_obj.hasOwnProperty("company_suggestions") && received_obj.company_suggestions){
           localStorage.setItem('not_button_json', received_obj.response_text);
           var html = loadMoreBtuttons();
           messenger.recieve(html);

        }else{
            if (received_obj.answer_text) {
                if (received_obj.type && received_obj.type == "user") {
                    messenger.send(received_obj.answer_text);
                } else {
                    var channel;
                    if (received_obj.channel) {
                        channel = received_obj.channel;
                    }
                    messenger.recieve(urlify(received_obj.answer_text, channel));
                }

            } else {
                var channel;
                if (received_obj.channel) {
                    channel = received_obj.channel;
                }
                messenger.recieve(urlify(received_obj.response_text, channel));
            }
        }
      }
    }


  }




  function sendChatVoice(chat_text) {
        // console.log("send-chat");
        var text = chat_text;
        if (stats.status === true) {

          if (text.trim() !== '') {

            var date = new Date();
            var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
            date = new Date(timestamp);
            var time_stamp = date.getTime();
            time_stamp = time_stamp /1000;

            var dataTosSend = {'query': text, 'timestamp': time_stamp, 'channel':'ui', "remote_ip":remote_ip};

            socket.emit('message_bot', dataTosSend);
            //messenger.send(text);
            $input.val('');
            $input.focus();
            $("input.company_list").attr("disabled", true);
            //$("#msgbox").append(typingHtml);
          }
        } else {
          // console.log("\n Communication status is offline!!!");
          //Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
        }
    }



  function startConverting (start) {
        start = start ? start : 0;
        window.speechRecognizer.continuous = true;
        window.speechRecognizer.interimResults = true;
        // console.log("previous message >>>>>>>>>>>");
        window.speechRecognizer.lang = 'hi';
        // console.log("starting speech");
        if('webkitSpeechRecognition' in window && start === 1){
            var finalTranscripts = '';

            window.speechRecognizer.onresult = function(event){
                var interimTranscripts = '';
                for(var i = event.resultIndex; i < event.results.length; i++){
                    var transcript = event.results[i][0].transcript;
                    transcript.replace("\n", "<br>");
                    if(event.results[i].isFinal){
                        finalTranscripts += transcript;
                    }else{
                        interimTranscripts += transcript;
                    }
                }
                // console.log("====="+finalTranscripts);
                if(finalTranscripts.length !== 0){
                    sendChatVoice(finalTranscripts);
                    // console.log(finalTranscripts);
                    finalTranscripts = '';
                }
            };
            window.speechRecognizer.onspeechend = function() {
                window.speechRecognizer.stop();
                // $("#mic_off").show();
                // $("#mic_on").hide();

                $('.circleMic').hide();
                $('.circleMic').removeClass('zoomIn');
                inverter = 1;
                // console.log('Speech has stopped being detected');

            };
            window.speechRecognizer.onerror = function (event) {
                window.speechRecognizer.stop();
                // $("#mic_off").show();
                // $("#mic_on").hide();

                $('.circleMic').hide();
                $('.circleMic').removeClass('zoomIn');
                inverter = 1;

                // console.log("error: ",event.error);
            };
            window.speechRecognizer.start();

        }else{
            window.speechRecognizer.stop();
            //r.innerHTML = 'Your browser is not supported. If google chrome, please upgrade!';
            // console.log("Either you have stopped recognition or Your browser is not supported. If google chrome, please upgrade!");
        }
    }

    function startConverting1 (start) {
        //window.speechRecognizer.continuous = true;
        start = start ? start : 0;
        window.speechRecognizer.interimResults = true;
        // console.log("previous message >>>>>>>>>>>");
        window.speechRecognizer.lang = 'en-IN';
        // console.log("starting speech");
        if('webkitSpeechRecognition' in window && start === 1){
            var finalTranscripts = '';

            window.speechRecognizer.onresult = function(event){
                var interimTranscripts = '';
                for(var i = event.resultIndex; i < event.results.length; i++){
                    var transcript = event.results[i][0].transcript;
                    transcript.replace("\n", "<br>");
                    if(event.results[i].isFinal){
                        finalTranscripts += transcript;
                    }else{
                        interimTranscripts += transcript;
                    }
                }
                // console.log("=====from english"+finalTranscripts);
                if(finalTranscripts.length !== 0){
                    sendChatVoice(finalTranscripts);
                    // console.log(finalTranscripts);
                    finalTranscripts = '';
                }
            };
            window.speechRecognizer.onspeechend = function() {
                window.speechRecognizer.stop();
                // $("#mic_off").show();
                // $("#mic_on").hide();
                $('.circleMic').hide();
                $('.circleMic').removeClass('zoomIn');
                inverter = 1;
                // console.log('Speech has stopped being detected');

            };
            window.speechRecognizer.onerror = function (event) {
                window.speechRecognizer.stop();
                // $("#mic_off").show();
                // $("#mic_on").hide();

                $('.circleMic').hide();
                $('.circleMic').removeClass('zoomIn');
                inverter = 1;
                // console.log("error: ",event.error);
            };
            window.speechRecognizer.start();

        }else{
            window.speechRecognizer.stop();
            //r.innerHTML = 'Your browser is not supported. If google chrome, please upgrade!';
            // console.log("Either you have stopped recognition or Your browser is not supported. If google chrome, please upgrade!");
        }
    }


 //  setTimeout(function () {
 //   ////messenger.recieve('Lorem Ipsum is simply dummy text of the printing and typesetting industry.');
 //   messenger.recieve(`Profile details :  ([(br)])Position: Senior Vice President/CIO at Oracle<br>Name: Mark Sunday<br>Executive Summary: Mark Sunday is chief information officer and senior vice president at Oracle. He is responsible for providing the global communications, computing, and security infrastructure that enables Oracle's internal business operations; as well as a variety of hosting and education services for Oracle customers.and education services for Oracle customers.and education services for Oracle customers.and education services for Oracle customers.<br>kjbhjkb kjbhjkhbkjgkjh kjkjhkjh kjh kjhjkh jkhkj hkjh kjhkjh kj hjkh jkh kjhjk hjk`);
 // }, 2000);

  //setTimeout(function () {
  //  messenger.recieve('Or maybe just give it a like!');
  //}, 7500);

  // $input.focus();

  $send.on('click', function (e) {
    sendMessage();
  });


  // $('.mic').on('click', function (e) {
  //   startConverting();
  // });

  $input.on('keyup', function (e) {
    var key = e.which || e.keyCode;

    if (key === 13) {
      // enter key
      e.preventDefault();
      sendMessage();
    }
  });

// socket.on('help_show', function(data) { //connected event
//       console.log("Help_data" ,data);
//       if(data.help_flag){
//         $('.right_sec').show();
//         $('#helping_content').show();
//       }
//     });


  socket.on('resp_message_bot', function(data) {

    // $("#pdf_show").attr("src", "").html("");
    // $("#pdf_show").hide();
     // console.log("-**-*-*-*-*-*-*-*-*-*-*-*-**-*-*-*", data);
    receiveMessage(data)


    clearHtml();


//to display help content on right hand side when user type help
    if (data.help_flag) {
      // console.log("+++++++++ key true");
      $('.right_sec').show();
      $('#helping_content').show();
    }
    if (data.wait_flag) {

            $(".typing").remove();
            $('.content').append(typingHtml);
    }

    if (data.hasOwnProperty("data_json")) {
      data_json = data.data_json;
    }else{
        data_json = "";
    }

    if (data.hasOwnProperty("replica_json")) {
        replica_json = data.replica_json;
    }else{
        replica_json = "";
    }

    if (data.hasOwnProperty("company_id")) {
        company_id = data.company_id;
    }else{
        company_id = "";
    }

    if (data.hasOwnProperty("attributes") && checkObject(data.attributes) && data.attributes.json_type !== "undefined") {


        $(".logo_middle").addClass("logoTop")
        //if (logo_path){ $(".right-logo-section").append("<img src='"+logo_path+"' style='width:70px;height:70px;'></img>")     }

        // console.log("inside graph");
        var outer_keys = data.attributes.attributes_data.outer_keys;
        var inner_keys = data.attributes.attributes_data.inner_keys;
        var tab_data = data.data_json;
        // console.log(typeof(outer_keys), typeof(inner_keys))
        if ((inner_keys == undefined || inner_keys.length ==0) && (outer_keys == undefined || outer_keys.length == 0 )) {
            $(".logo_middle").removeClass("logoTop");
        }
        dataParser(data);

    }else if(!data.help_flag){
        clearHtml()

        $(".logo_middle").removeClass("logoTop");
    }


  });


  socket.on('contexts_name_to_ui', function(data){
    // console.log("contex start");
    var redis_obj;
    var sid;
    if (data && data.redis_data && data.session_id) {
      redis_obj = data.redis_data;
      sid = data.session_id;
    }


    if(redis_obj.company_dict && redis_obj.company_dict[0] && redis_obj.company_dict[0].id)
     {
      c_id = redis_obj.company_dict[0].id;
     }
    // console.log("====>", redis_obj)
    if(redis_obj){
    var company_name = redis_obj.company_name;
    var person_name = redis_obj.person_name;
    var product_name = redis_obj.product_name;
    var product_comp_name = redis_obj.product_comp_name;
    logo_path = redis_obj.logo_path;

    // console.log("\n company_name = ", show_person_name);
    // console.log("\n person_name_val = ", person_name);
    // console.log("\n logoPath = ", logo_path);

    if (!company_name){
        $(".logo_middle1").html("");
        $(".logo_left").html("");
    }
    if (company_name !== show_comp_name ) {
        show_comp_name = company_name

        $("#comp_btn_out").remove();
        if (company_name) {
            // console.log("comp context: ", logo_path);
            $(".logo_middle1").html("");
            $(".logo_left").html("");

            if (logo_path){
              $(".logo_middle1").append("<img src='"+logo_path+"' style='margin;auto;width:105px;'></img>");
              $(".logo_left").append("<img src='"+logo_path+"' style='margin;auto;width:105px;'></img>");
            }

          $(".filter-wrap").append('<div class="btn-flat2" id="comp_btn_out" ><span>'+company_name+'</span><span  id="comp_btn_inner" data-value="'+sid+'" class="close"><a href="javascript:void(0);">&#215;</a></span></div>');
          load_btn_number = 0;
          // console.log('$$$$$$$$$$$$$$$', load_btn_number);
          $(".loade_more_btns").attr('disabled', true).addClass('disabled');
        }
    }


    if (person_name !== show_person_name) {
        show_person_name = person_name;
        if ($("#prsn_btn_out").length) {
          $("#prsn_btn_out").remove();
        }
        if (person_name) {

            $(".filter-wrap").append('<div class="btn-flat2" id="prsn_btn_out" ><span>'+person_name+'</span><span  id="prsn_btn_inner" data-value="'+sid+'" class="close"><a href="javascript:void(0);">&#215;</a></span></div>')
        }

    }

    if (product_name !== show_product_name) {
        show_product_name = product_name;
        if ($("#prdct_btn_out").length) {
            $("#prdct_btn_out").remove();
        }

        if (product_name) {

            $(".filter-wrap").append('<div class="btn-flat2" id="prdct_btn_out" ><span>'+product_name+'</span><span  id="product_btn_inner" data-value="'+sid+'" class="close"><a href="javascript:void(0);">&#215;</a></span></div>')
        }

    }

    if (product_comp_name !== show_product_comp_name) {
        show_product_comp_name = product_comp_name;
        if ($("#customer_btn_out").length) {
          $("#customer_btn_out").remove();

        }
        if (product_comp_name) {

            $(".filter-wrap").append('<div class="btn-flat2" id="customer_btn_out" ><span>'+product_comp_name+'</span><span  id="customer_btn_inner" data-value="'+sid+'" class="close"><a href="javascript:void(0);">&#215;</a></span></div>')
        }

    }

    // console.log("\n contexts_name_to_ui part over ");
    }

  });

  $(document).on('click','#myclick', function(){
    if($(this).siblings('#mydiv').hasClass("smallChat")) {
        $(this).siblings('#mydiv').removeClass("smallChat");
        $(this).html("read less");
    } else {
        $(this).siblings('#mydiv').addClass("smallChat");
        $(this).html("read more");
    }
  });
  $(document).on('change','#select_country',  function(){
      var data = {};
      if ($(this).val()) {
        getSelectedIct($(this).val());


      }
  });

  $(document).on('click','#comp_btn_inner', function(){
        var val = $(this).attr('data-value');
        $("#comp_btn_out").remove();
        logo_path = "";
        clearHtml();
        show_comp_name = "";
        removeName(val, "company_name");
        if ($("#prsn_btn_out").length){
            $("#prsn_btn_out").remove();
        }
        $('.logo_middle1 , .logo_left').html('');

  });

  $(document).on('click','#prsn_btn_inner', function(){
        var val = $(this).attr('data-value');
        $("#prsn_btn_out").remove();
        show_person_name = "";
        removeName(val, "person_name");
        $('.logo_middle1 , .logo_left').html('');
  });


  $(document).on('click','#product_btn_inner', function(){
        var val = $(this).attr('data-value');
        $("#prdct_btn_out").remove();
        show_product_name = "";
        removeName(val, "product_name");
        $('.logo_middle1 , .logo_left').html('');
  });

  $(document).on('click','#customer_btn_inner', function(){
        var val = $(this).attr('data-value');
        $("#customer_btn_out").remove();
        show_product_comp_name = "";
        removeName(val, "product_comp_name");
        $('.logo_middle1 , .logo_left').html('');
  });

  $('.dwnld-btn').on('click',function(e){

     var source = window.location.href;
     var link = $(this).attr('href');
     socket.emit('log_download',{"page":source, "link": link});

   });

  $(document).on('click','.company_list', function(){
        var comp_data = $(this).attr('comp-data');
        var comp_name = $(this).attr('comp-name');
        var selection_type = $(this).attr('selection-type');
        var value = $(this).attr('data-value');

        // console.log(comp_data, comp_name,selection_type);
        var header_text = "";
        var date = new Date();
        var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
        date = new Date(timestamp);
        var time_stamp = date.getTime();
        time_stamp = time_stamp /1000;
        clearHtml()
        var timezone = getTimeZone();
        var dataTosSend = {'query': comp_name,'btn_data':comp_data, 'timestamp': time_stamp,'channel':'ui', "remote_ip":remote_ip, "selection_type" : selection_type, "time_zone":timezone};
        if (value){
            dataTosSend['mapping_value'] = value
        }
        socket.emit('message_bot', dataTosSend);

        var company_header_text = ["I'm really glad to know that you are looking for ","I'd be glad to help you for collecting information about "];
        var classifier_header_text = ["I would be glad to answer your query related to ","Tata ASMI Bot will be glad to answer your question regarding the ","I will be glad to assist your query related to ","I'm really glad to know that you are looking for "];

        if (selection_type == "company") {
            header_text = company_header_text[Math.floor(Math.random()*company_header_text.length)];
            }
        if (selection_type == "classifier") {
            header_text = classifier_header_text[Math.floor(Math.random()*classifier_header_text.length)];
            }

        //send required value of selected proactive question
        if (selection_type == "proactive_question" && value) {
        //    messenger.send(value);
        }
        else{
        //    messenger.send(comp_name);
        }
        $("input.company_list").attr("disabled", true);
        //$(".typing").remove();
        //$content.append(typingHtml);

  });

});
