$(document).ready(function() {
    // Configure/customize these variables.
    var showChar = 200;  // How many characters are shown by default
    var ellipsestext = "...";
    var moretext = "show more";
    var lesstext = "show less";
    var flag = false;
    // auto complete fuctionality start
    // TODO: add alphabatical json rendring
    var bestMatches = new Bloodhound({
        datumTokenizer: Bloodhound.tokenizers.whitespace,
        queryTokenizer: Bloodhound.tokenizers.whitespace,
        prefetch: '../companieslist.json',

    });
    $('.typeahead').typeahead({
        hint: false,
        highlight: true,
        minLength: 4
      },
      {
        name: 'compList',
        source: bestMatches

    });
      // auto complete fuctionality stop

    //avoid disabled tabs
    $('.disabled a').on('click',function(e){
        e.preventDefault();
    });
    $('[data-toggle="popover"]').popover({
        placement : 'top',
        trigger : 'hover'
    });
    $(document).on('slid.bs.carousel', function(){
        $(".slideSec-inner").niceScroll().resize();

    });



//tab feedback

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
        e.preventDefault();
        resetAttributes();
        $('#feedback_text').val('');
        var like_class = $(this).prop('class');
        if(like_class == 'up-btn'){
            $('#feedback_text').attr('data-choice',1);
        } else {
            $('#feedback_text').attr('data-choice',0);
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


    $('#feedback_submit').on('click',function(){

        $('#feedback_form').find(':submit').click();
    });


    $('#feedback_form').on('submit',function(e){
        e.preventDefault();
        var feedback_val="";
        feedback_val = $('#feedback_text').val();
        var source = $('#source_url').val();
        var fdbk_type = $('.modal-title').attr('modal-type');
        $('#feedback_text').val("");

        console.log("fdbk_type", fdbk_type);

        if (fdbk_type && fdbk_type == "tab_feedback") {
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
                          "flag" : "tab_feedback",
                          "socket_id" : sid}
            }
            if (checkObject(data)) {
                if (feedback_val) {
                    socket.emit('get_tab_feedback',data);
                    $('.alert-success').fadeIn("slow");
                }

                $(this).prop("disabled",true);
                setTimeout(function(){
                    $('.alert-success').fadeOut();
                    $('#feedback_submit').prop("disabled",false);
                    $('#feedback_modal').modal('hide');
                    resetAttributes();
                },200);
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
                          data["data"] = get_data;
                      } else {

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
    // geograph();
    // testIct();
    // finance();
    // enableTabs('finance','sec2');
    // testpeople();
    //testrecent();
    //enableTabs('swot','sec3');
    // testgeo();
    // teststartegy();
    //createDownloadLink();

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
                    $("#overlay_html").niceScroll();
                flag = true;
                } else {
                    $("#overlay_html").niceScroll().resize();

                }
                //$('.readmore-limit').each(function(){
                //     $(this).trigger("destroy.dot");
                //});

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


function createStratergy(data){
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
                        html +=	'<div class="slideSec-inner">';
                        html += '<p>'+data[row].subtext.sub_heading+'</p>';
                        html += '<ul class="swot-parent slideSec-parent">';
                    for(var sub_row in data[row].subtext.subtext){

                            html += '<li>'+data[row].subtext.subtext[sub_row].heading;
                                    var list = data[row].subtext.subtext[sub_row].subtext;
                                    html += '<ul class="swot-child">';
                                    for(var line in list){
                                        html += '<li>'+list[line]+'</li>';
                                    }
                                    html +=	'</ul>';
                                html += '</li>';
                    }
                        html += '</ul>';


                html += '</div> <!--/slideSec-inner-->';
            html += '</div> <!--/slideSec-->';
        html += '</div> <!--/item-->';
    }

    $('#stratergy_div').html(html);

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


function createRecentDevelopmentTable(data){

    var html_div = '';
    var keys = Object.keys(data)
    keys.sort().reverse()

    console.log("in recent",data);

    for(var ind in keys){
        var rowspan = 0;
        var year = keys[ind]

		var cnt = 0;

        if(data[year] instanceof Object){

            //if(data[row].subSegment.length > 0) {
            rowspan = data[year].length;

            html_div += '<tr>';
            html_div += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+year+'</td>';
            rowspan += 1;
            for ( var i =  data[year].length -1 ; i >= 0; i--){

                if(cnt > 0){
                    html_div += '<tr>';
                }
                var str = '';
                if(data[year][i].indexOf("Source") !== -1){

                    var link = data[year][i].split(/Source\s?:\s?/);

                    //if(link[1].indexOf("kable") !== -1){
                         //str = link[0]+'&nbsp;Source:[kable]';
                    //} else {
                         str = link[0]+'&nbsp;Source: <a href="'+link[1]+'" target="_blank">'+link[1]+'</a>';
                    //}

                } else{
                    str = data[year][i];
                }
                var str1 = '<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-key="'+year+"_"+i+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="recent_development"  data-key="'+year+"_"+i+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                html_div += '<td class="v-align " >'+str+str1+'</td>';
                html_div += "</tr>";
                cnt = cnt +1;
            }
        }
    }
    //console.log(html_div);
    $('#development_table').html(html_div);

}


function createFinancialData(yearly, type)
{
    console.log(yearly);
    var cnt = 0;
    for(var row in yearly){
         var all_data = [];
         var xdata = [];
         var text = '';
        for (var sub_row in yearly[row]){
            for (var key in yearly[row][sub_row]){
              var n_key = key;
               if (key !== "text"){
                    if (key.indexOf("'") !== -1) {
                      n_key = key.split("'")[0];
                    };
                   all_data.push({label:n_key, value:parseFloat(yearly[row][sub_row][key])});
                   
               }else{
                   text = yearly[row][sub_row][key];
               }

           }
        }
        finacialChart(row, all_data, cnt, type, text);
        cnt = cnt + 1;
    }
}
function createHtmlForFinancial(title, data, div_id, type, div_class)
{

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
        html +=	'<div class="col-lg-6 col-md-6 col-sm-6">';
            html += '<div class="annual-graphSec">';
                html += '<h4 class="title">'+row+'</h4>';
                html += '<div class="like-btn"><a href="" class="up-btn" data-key="'+row+'" data-type="'+sub_type+'" data-value="financial_overview"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="financial_overview" data-key="'+row_key+'" data-type="'+sub_type+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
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
    $('#'+div_id).removeClass("col-lg-6 col-md-6 col-sm-12");
    $('#'+div_id).addClass(div_class);
    $('#'+div_id).html(html);


}



function createICTchart(type, data, title)
{
        console.log(data);

        var dataLen = data.length;
        var main_title = '';
        for (i = 0; i < dataLen; i += 1) {
        if(data[i].name && data[i].name == "Total ICT Expenditure"){
            total =  data[i].y;
            main_title = data[i].name;
            continue;
        }
        if(data[i].name == "Technology(product)vendors(direct)")
        {
            data[i].name = "Technology(product) vendors(direct)";
        }
        var gtitle = ''
        if(type == 'byFunction'){
            gtitle = "Expenditure By Function";
        } else {
            gtitle = "Expenditure By Channel";
        }
      };


        var w = 550,
                h = 350,
                r = 100,
                radius = 100,
                inner = 70,
                color = d3.scale.category20c();            

            var total = d3.sum(data, function (d) {
                return d3.sum(d3.values(d));
            });

            var vis = d3.select("#"+ type)
                .append("svg:svg")
                .data([data])
                .attr("width", w)
                .attr("height", h)
                .append("svg:g")
                .attr("transform", "translate(" + r * 1.1 + "," + r * 1.1 + ")")

            var textHeading = vis.append("text")
                .attr("dy", ".35em")
                .style("text-anchor", "middle")
                .attr("class", "chartHeading")
                .text(gtitle)
                .attr("y", -190)
                .attr("x", -10);

            var textTop = vis.append("text")
                .attr("dy", ".35em")
                .style("text-anchor", "middle")
                .attr("class", "textTop")
                .text("Total ICT Expenditure")
                .attr("y", -10),
                textBottom = vis.append("text")
                    .attr("dy", ".35em")
                    .style("text-anchor", "middle")
                    .attr("class", "textBottom")
                    .text(total.toFixed(2) + "m")
                    .attr("y", 10);

            var arc = d3.svg.arc()
                .innerRadius(inner)
                .outerRadius(r);

            var arcOver = d3.svg.arc()
                .innerRadius(inner + 5)
                .outerRadius(r + 5);

            var pie = d3.layout.pie()
                .value(function (d) {
                return d.y;
            });

            var arcs = vis.selectAll("g.slice")
                .data(pie)
                .enter()
                .append("svg:g")
                .attr("class", "slice")
            //     .on("mouseover", function (d) {
            //     d3.select(this).select("path").transition()
            //         .duration(200)
            //         .attr("d", arcOver)

            //     textTop.text(d3.select(this).datum().data.name)
            //         .attr("y", -10);
            //     textBottom.text(d3.select(this).datum().data.y)
            //         .attr("y", 10);
            // })
            //     .on("mouseout", function (d) {
            //     d3.select(this).select("path").transition()
            //         .duration(100)
            //         .attr("d", arc);

            //     textTop.text("Total ICT Expenditure")
            //         .attr("y", -10);
            //     textBottom.text(total.toFixed(2) + "m");
            // });

            arcs.append("svg:path")
                .attr("fill", function (d, i) {
                return color(i);
            })
                .attr("d", arc);


             //POLYLLINES 

            vis.append("g").attr("class", "labelName");
            var text = vis.select(".labelName").selectAll("text")
              .data(pie(data), function(d){ 
                console.log("rrrrrrr",d);
                return d.data.name });

            text.enter()
            .append("text")
            .attr("dy", ".35em")
            .text(function(d) {
                console.log("tttt",d);
                return (d.data.name+": "+d.data.y);
            });

        function midAngle(d){
            return d.startAngle + (d.endAngle - d.startAngle)/2;
        }

    text
        .transition().duration(1000)
        .attrTween("transform", function(d) {
            this._current = this._current || d;
            var interpolate = d3.interpolate(this._current, d);
            this._current = interpolate(0);
            return function(t) {
                var d2 = interpolate(t);
                var pos = outerArc.centroid(d2);
                pos[0] = radius * (midAngle(d2) < Math.PI ? 1 : -1);
                return "translate("+ pos +")";
            };
        })
        .styleTween("text-anchor", function(d){
            this._current = this._current || d;
            var interpolate = d3.interpolate(this._current, d);
            this._current = interpolate(0);
            return function(t) {
                var d2 = interpolate(t);
                return midAngle(d2) < Math.PI ? "start":"end";
            };
        })
        .text(function(d) {
            return (d.data.name+": "+d.data.y );
        });

        var insertLinebreaks = function (d) {
    var el = d3.select(this);
    var words = d.data.name.split(' ');
    el.text('');

    for (var i = 0; i < words.length; i++) {
        var tspan = el.append('tspan').text(words[i]);
        if (i > 0)
            tspan.attr('x', 0).attr('dy', '15');
    }
};



       


    text.exit()
        .remove();
            

            // var arc = d3.vis.arc()
            //     .outerRadius(radius * 0.8)
            //     .innerRadius(radius * 0.4);

            var outerArc = d3.svg.arc()
                .innerRadius(radius * 1.7)
                .outerRadius(radius * 1);

            
            vis.append("g").attr("class", "lines");


            var polyline = vis.select(".lines").selectAll("polyline")
                .data(pie(data), function(d){ return d.data.name });

            polyline.enter().append("polyline");

                polyline.attr("points", function(d) {
                var pos = outerArc.centroid(d);
                pos[0] = radius * 0.95 * (midAngle(d) < Math.PI ? 1 : -1);
            
                return [arc.centroid(d), outerArc.centroid(d), pos];
            });

          //////////////////////////////////

//     var colors = Highcharts.getOptions().colors;
//     var browserData = [];
//     var dataLen = data.length;
//     var total = 0.0;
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
//     } else {
//         gtitle = "Expenditure By Channel";
//     }
//     // add browser data
//     browserData.push({
//         name: data[i].name,
//         y: parseFloat(data[i].y),
//         color: colors[i]
//     });

// }

// // Create the chart
// Highcharts.chart({


//     chart: {
//         renderTo:type,
//         type: 'pie',
//         height:300,
//         spacing: [0,0,0,0],


//     },

//     legend:{
//         enabled:false
//     },

//     title: {
//         text:gtitle,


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
//         size: '75%',
//         innerSize: '75%',
//         dataLabels: {
//             enabled: true,
//             style: {
//                 width: '80px'
//             },
//         },
//         showInLegend: true





//     }]
// },function(chart) { // on complete
//         var textX = chart.plotLeft + (chart.plotWidth  * 0.5);
//         var textY = chart.plotTop  + (chart.plotHeight * 0.5);



//         var span = '<span id="pieChartInfoText_'+type+'" style="position:absolute; text-align:center; padding-left: 10px;">';
//         span += '<span style="font-size: 18px;text-align:center;">'+total+'</span><br>';
//         span += '<span style="font-size: 13px; text-align:centre;">'+main_title+'</span>';
//         span += '</span>';
//         $('.highcharts-legend').remove();
//         $("#addText_"+type).html(span);
//         span = $('#pieChartInfoText_'+type);
//         if(type == "byFunction"){
//             span.css('left', textX + (span.width() * -0.15));
//             span.css('top', textY + (span.height() * 1.6));
//         } else{
//             span.css('left', (textX + (span.width() ))*2.44);
//             span.css('top', textY + (span.height() * 1.6));
//         }



//     });

}



function orgChart(treeData){

  console.log(treeData);
//    treeData = [
//    {
//        "reportsToId": null,
//        "contact": "",
//        "image_url": "images/company1.jpg",
//        "title": "",
//        "department": "",
//        "fullName": "Oracle Financial Services Software",
//        "address": "",
//        "children": [
//            {
//                "reportsToId": 1,
//                "title": "Senior Director, Clinical Warehouse & Analytics",
//                "children": [],
//                "email": "jonathan.palmer@oracle.com",
//                "contact": "",
//                "address": "399 Thornall Street, Edison, New Jersey, United States",
//                "department": "Information Technology",
//                "image_url": "images/icon-person1.png",
//                "fullName": "Jonathan Palmer",
//                "id": 2022537
//            },
//            {
//                "reportsToId": 1,
//                "title": "Senior Director, IT Strategy & Insights (EMEA)",
//                "children": [],
//                "email": "khaled.x.alsaleh@oracle.com",
//                "contact": "",
//                "address": "First International Financial Center, G Block, Mumbai, Maharashtra, India",
//                "department": "Information Technology",
//                "image_url": "https://cdn1.aws.discoverydb.com/P/png/f/f/3/c/9/95546a.png",
//                "fullName": "Khaled Alsaleh",
//                "id": 2021716
//            },
//            {
//                "reportsToId": 1,
//                "title": "Senior Director, Global Information Technology",
//                "children": [],
//                "email": "mike.horne@oracle.com",
//                "contact": "",
//                "address": "399 Thornall Street, Edison, New Jersey, United States",
//                "department": "Information Technology",
//                "image_url": "https://cdn1.aws.discoverydb.com/P/png/9/9/e/7/f/39a955.png",
//                "fullName": "Mike Horne",
//                "id": 2022511
//            }
//        ],
//        "id": 1,
//        "email": ""
//    }
//];
    var company_name = $('#search_bar').attr('data-com_name');
    var url = "/people?company="+company_name;

    // *** Set up the SVG

    var margin = {
        top: 50,
        right: 120,
        bottom  : 20,
        left: 50
      },
      width = 1400 - margin.right - margin.left,
      height = 1200 - margin.top - margin.bottom;

    var i = 0,
      duration = 750,
      root;

    var tree = d3.layout.tree()
    .separation(function(a, b) { return ((a.parent == root) && (b.parent == root)) ? 5 : 5; })
      .size([width, height]);

    var diagonal = d3.svg.diagonal()
      .projection(function(d) {
        return [d.x, d.y];
      });
    $("#key_peple").html("");
    var svg = d3.select("#key_peple").append("svg")
      .attr("width", width + margin.right + margin.left)
      .attr("height", height + margin.top + margin.bottom)
      .attr("vertical-align","top")
      .append("g")
      .attr("transform", "translate(" + margin.left + "," + margin.top + ")");
    var nodesLayer = svg.append('g').attr('id', 'nodes-layer');


    root = treeData[0];

    root.x0 = 0;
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

      // Compute the new tree layout.
      var nodes = tree.nodes(root).reverse(),
        links = tree.links(nodes);
      // Normalize for fixed-depth.
      nodes.forEach(function(d) {
        d.y = d.depth * 150;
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
        .attr('id', 'clip-circle')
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
        .attr('clip-path', 'url(#clip-circle)').on("mouseover",hover_div).on("mouseout",mouse_out).on("click", click);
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
                return getBase64FromImageUrl("images/upvote.png");
              })
              .attr("x", "-30px")
              .attr("y", "55px")
              .attr("width", "40px")
              .attr("data-value","key-people")
              .attr("data-status","1")
              .attr("display",function(d){ return d.depth ? "" : 'none'})
              .attr("data-key",function(d){return d.fullName;})
              .attr("height", "30px").on("click", function(d) {
                  resetAttributes();
                    $('#feedback_text').attr('data-choice',1);
                    $('#feedback_text').attr('data-key',d.fullName);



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
                .attr("data-key",function(d){return d.fullName;})
                .attr("height", "30px").on('click',function(d){
                  resetAttributes();
                  $('#feedback_text').attr('data-choice',0);
                  $('#feedback_text').attr('data-key',d.fullName);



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




function finacialChart(row, data, cnt, type, text){

  console.log("++",type,data, text);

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

          var color = '';
            if(type == 'annual'){
                color = '';
            } else {
                color = '#48C9B0';
            }


            var chartdIV = d3.select("#" + type+'_'+cnt);

            chartdIV.append("div")
                .attr("class", "GraphTitle")                
                // .attr("y", -20)
                // .attr("x",(width / 2))
                .style("text-anchor", "middle")
                .text(text);


            var margin = {
                top: 40,
                right: 10,
                bottom: 50,
                left: 55
            },
            width = 240 - margin.left - margin.right,
                height = 280 - margin.top - margin.bottom;

            var x = d3.scale.ordinal()
                .rangeRoundBands([0, width], .5);

            var y = d3.scale.linear()
                .range([height, 0]);

            var xAxis = d3.svg.axis()
                .scale(x)
                .orient("bottom");

            var yAxis = d3.svg.axis()
                .scale(y)
                .orient("left")
                .tickFormat(d3.format(".2s"));

            var svg = d3.select("#" + type+'_'+cnt).append("svg")
                .attr("width", width + margin.left + margin.right)
                .attr("height", height + margin.top + margin.bottom)
                .append("g")
                .attr("transform", "translate(" + margin.left + "," + margin.top + ")")

            x.domain(data.map(function (d) {
                return d.label;
            }));
            y.domain([0, d3.max(data, function (d) {
                return d.value;
            }) + (d3.max(data, function (d) {
                return d.value
            }) / 10)]);

            svg.append("g")
                .attr("class", "grid")
                .call(make_y_axis()
                .tickSize(-width, 0, 0)
                .tickFormat(""))

            svg.selectAll(".bar")
                .data(data)
                .enter().append("rect")
                .attr("class", "bar")
                // .style("fill" , color)  
                .style({'fill': color , 'stroke' : color})            
                .attr("x", function (d) {
                return x(d.label);
            })
                .attr("width", x.rangeBand())
                .attr("y", function (d) {
                return y(d.value);
            })
                .attr("height", function (d) {
                return height - y(d.value);
            })
                .append("title")
                .text(function (d) {
                return d.label + ": " + d.value;
            });

            svg.append("g")
                .attr("class", "gridLine")
                .call(make_y_axis()
                .tickSize(-width, 0, 0)
                .tickFormat(""))
                // .append("text")
                // .attr("class", "GraphTitle")                
                // .attr("y", -20)
                // .attr("x", 70)
                // .style("text-anchor", "middle")
                // .text(text);

            svg.append("g")
                .attr("class", "x axis")
                .attr("transform", "translate(0," + height + ")")
                .call(xAxis)
                .selectAll("text")
                .style("text-anchor", "end")
                .attr("dx", "-1.6em")
                .attr("dy", "-0.35em")
                .attr("transform", function (d) {
                return "rotate(-90)"
            })

            svg.append("g")
                .attr("class", "y axis")
                .call(yAxis)
                .append("text")
                .attr("transform", "rotate(-90)")
                .attr("y", 6)
                .attr("dy", ".71em")
                .style("text-anchor", "end")
                // .text("Y-Axis Label");

            // svg.append("text")
            //     .attr("class", "GraphTitle")                
            //     .attr("y", -20)
            //     .attr("x",(width / 2))
            //     .style("text-anchor", "middle")
            //     .text(text);            



            function make_y_axis() {
                return d3.svg.axis()
                    .scale(y)
                    .orient("left")
                    .ticks(15)
            }
}

function createGeographData(data){


    //data = {'Europe': ['FR', 'IE', 'PL', 'ES'], 'Other': ['SE ASIA'], 'Asia': ['CN']};
    var graph = []
    for(key in data){
       var graph_data = {};

        if(key != "Other" & key.trim() != "source_link"){
            if (data[key] && data[key] !== "") {
              for(sub_key in data[key]){

                  graph.push({'code':data[key][sub_key],'z':30});
              }
            }


        } else {
            if(key == "source_link") {
                 if(data[key]){
                    console.log(data[key]);
                    setSource('sec8',data[key]);
                }
            }
        }
    }
   geograph(graph);

}

function geograph(data){
    console.log("datta",data);
    //var data = [{code: "AF", z: 30},
    //            {code: "IN", z: 30},
    //            ];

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
        var table_html = '';
        var i = 1;
        // table_html += '<tr class="geo-row"><td class="geo-td"><strong>Presence</strong></td><td class="text-center geo-td">Feedback</td></tr>';
        for(var key in chart.series[1].data){
            if(i==1){

               table_html += '<tr class="geo-row">';
            }
            if (chart.series[1].data[key]){

               table_html += '<td class="geo-hd" >'+ chart.series[1].data[key].name +'</td><td class="text-center geo-td"><div class="like-btn"><a href="" class="up-btn" data-value="geographical_presence" data-key="'+chart.series[1].data[key].code+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="geographical_presence" data-key="'+chart.series[1].data[key].code+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div></td>';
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
