/*added for graph functionality*/


/*
* this function find outs current protocol
* params --
* return protocol
*/
function getProtocol(){
  return window.location.protocol;
}

/*
* this function gets clients timezone
* params --
* return timezone
*/
function getTimeZone(){
  return jstz.determine().name();
}

/*
* this function sets msg
* params text, time string
* return none
*/

function safeTextAppend(text, time, flag) {
  var $content = $("#content");
  if (flag) {
    $content.find('.message-wrapper').first().find('.text-wrapper').html(urlify(text) + '<div style="" class="time-div"></div><div class="rightCorner"></div>');
    $content.find('.message-wrapper'). first().find('.time-div').html(time);
  } else {
    $content.find('.message-wrapper').last().find('.text-wrapper').html(urlify(text) + '<div style="" class="time-div"></div><div class="rightCorner"></div>');
    $content.find('.message-wrapper').last().find('.time-div').html(time);
  }

}



/*
 * send load history of msgs from server
 * params null
 * return null
 */

function createChats(data){
  if (checkObject(data)) {

    scroll_flag = true;
    if($(".space-div").length)
        $(".space-div").remove();
    // console.log("===",timestamp);
    if (timestamp > 0) {
      if(!jQuery(".scroll-div").length)
          jQuery("#content").find(".message-wrapper:first").addClass("scroll-div");

    }
    timestamp = data.timestamp;
    if (data.data) {


      data = data.data;
      for(var row in data){
         var msg = {};
         if (data[row].answers) {
             for (var sub_row=0; sub_row < data[row].answers.length; sub_row++) {
               msg['text'] = data[row].answers[sub_row].answer;
               msg['aid'] = data[row].answers[sub_row].aid;
               msg['time'] = data[row].answers[sub_row].answertime;

               buildAppend(msg, 'bot', 1);
             }
         }
         msg['text'] = data[row].query;
         msg['qid'] = data[row].qid;
         msg['time'] = data[row].querytime;
         buildAppend(msg, 'user', 1);


      }

      scrollToDiv();
  }

  }

}




function scrollToDiv(){
   scroll_flag = true;
  if ($('.scroll-div').length) {
    // console.log("----------",$('.scroll-div').offset().top);
    $('#content').animate({
           scrollTop:$('.scroll-div').offset().top - 100 },
           10);
    $("#content").find(".scroll-div").removeClass("scroll-div");
  }
 else {
   console.log("scroll", $("#content").prop("scrollHeight"));

    setTimeout(function(){ $('#content').scrollTop($("#content").prop("scrollHeight")); }, 360);

}
}

/*
 * show notification count
 * params count intiger
 * return none
 */
 function HandleNotification(data){
      var html = "";
      var latestCount = 0;
    if (checkObject(data)) {
        var count = data.notification_data.length;
        // $('.notification').attr('title' , '');
        // $('.notification_no').show();
        // var old_cnt = parseInt($('.notification_no').html());
        // $('.notification_no').html(count + old_cnt);
        if($(".space-div").length)
            $(".space-div").remove();

          if(!jQuery(".scroll-div").length)
              jQuery("#content").find(".message-wrapper:last").addClass("scroll-div");

        for (var i = 0; i < data.notification_data.length; i++) {
            // console.log("dataaaa",data.notification_data[i]);
            buildAppend({ text:data.notification_data[i].notification, time: data.notification_data[i].time },'bot', 0);
        }

        // if(count> 0){
        //   $('.newNotification').show();
        // }


        // setTimeout(function(){
        //   $('.newNotification').hide();
        //   $('.notification_no').html("0");
        //   $('.notification_no').hide();
        // }, 5000);

    }

    if ($('.scroll-div').length) {
    var pos = $("#content").find('.scroll-div').offset().top - $("#content").find('.scroll-div').parent().offset().top + $("#content").find('.scroll-div').parent().scrollTop();
      $('#content').animate({
             scrollTop: pos - 150},
             10);
      $("#content").find(".scroll-div").removeClass("scroll-div");
    }
      // $('.newNotification').on('click', function(){
      //   $(this).hide();
      //   $('.notification_no').html("0");
      //   $('.notification_no').hide();
      //   $('.notification').attr('title' , '0 notifications');
      // });



    }

/*
 * get current time for append msgs
 * params null
 * return curent time string
 */
function getCurrentTime(){
  var date = new Date();
   var timestamp = date.toLocaleString('en-US', { hour: 'numeric',minute:'numeric', hour12: true });
   return timestamp;
}

function buildAppend(message, type, flag) {
  var buildHTML = new BuildHTML();
  var $content = $('#content');
  var msgHtml = ''
  if (type == "bot") {
    if (message.text.trim()) {
        msgHtml = '<div class="bot-chat"><div class="well inner-bot-chat">' + message.text + '</div></div>';
    }
    message.text  = msgHtml
    if (flag) {
      $content.prepend(buildHTML.them(message.text));
    } else {
      $content.append(buildHTML.them(message.text));
    }
    // console.log("text",message);
    if (message.time) {
        safeTextAppend(message.text, message.time, flag);
    } else {
        safeTextAppend(message.text, getCurrentTime(), flag);
    }

    // animateText();
  } else {
    if (flag) {
        $content.prepend(buildHTML.me(message.text));
    } else {
        $content.append(buildHTML.me(message.text));
    }

    if (message.time) {
        safeTextAppend(message.text, message.time, flag);
    } else {
        safeTextAppend(message.text, getCurrentTime(), flag);
    }
    // animateText();
  }

}


// set finance data for graph in ui
function setFinannce(outer_keys, inner_keys, tab_data, data){
  if(outer_keys.length > 0 ){
      if (outer_keys[0] == "yearly"){
          for (var k in tab_data.yearly){
              if (inner_keys.indexOf(k) == -1) {
                  delete tab_data.yearly[k]
              }
          }
          callYearly(data, tab_data);
      }else if (outer_keys[0] == "quarterly") {
          for (var k in tab_data.quarterly){
              if (!inner_keys.indexOf(k) == -1) {
                  delete tab_data.yearly[k]
              }
          }

          callQuarterly(data, tab_data);
      } else if (outer_keys[0] == "country_pie_dict") {
          if (checkObject(data.data_json) && checkObject(data.data_json.country_pie_dict)) {
            createNormalPie(data.data_json.country_pie_dict, "Country Wise Revenue", "finance_chart")
          }


      }
       else {
          for (var k in tab_data.yearly){
              if (!inner_keys.indexOf(k) == -1) {
                  delete tab_data.yearly[k]
              }
          }

          callYearly(data, tab_data);
      }
  }else{

      for (var k in tab_data.yearly){
          if (!inner_keys.indexOf(k) == -1) {
              delete tab_data.yearly[k]
          }
      }

      callYearly(data, tab_data);
  }

  setSource(tab_data);
}

function countrySelector(data, all_flag){
      var html = "";
      if(checkObject(data)){
        // console.log(data);
        if (all_flag) {
            html += '<option value="all" selected >All</option>';
        }

        for(var row in data){
            var select = '';
            if (!all_flag && row == 0) {
                select = "selected";
            }
            html += '<option value="'+data[row].country_name+'" '+select+'>'+data[row].country_name+'</option>';
        }
      }
      return html;
    }

    function createCountrySelector(data, all_flag){
      var html ="";
      $('#ict_country').show();
      html = countrySelector(data, all_flag);
      $('#select_country').append(html);

      // $('.selectpicker').selectpicker('refresh');
    }

function checkCountry(data, all_flag){
  if (checkObject(data) && checkObject(data.data_json) && data.data_json.country_segment_list) {
    localStorage.setItem('ict',JSON.stringify(data));
    createCountrySelector(data.data_json.country_segment_list, all_flag);
  } else {
    $('#ict_country').hide();
    $('#select_country').html("");
  }
}

function setIct(outer_keys, inner_keys, tab_data, all_flag){

  if (outer_keys.length > 0) {
      if (outer_keys.indexOf("bySegment") != -1) {
          var chart_created = false;
          if (checkObject(tab_data.bySegment)) {
            for (var k in tab_data.bySegment){

                if (inner_keys.indexOf(k) != -1) {

                    if (checkObject(tab_data.bySegment[k].subSegment)){
                        console.log("===>>", tab_data.bySegment[k].subSegment);
                        //var returned_data = converPercentageFormat(tab_data.bySegment[k].subSegment)
                        createICTchart('bySegment', tab_data.bySegment[k].subSegment, k);
                        chart_created = true;
                    }

                }
            }
          }

          if (!chart_created) {
              if (checkObject(tab_data.byFunction)){
                  createICTchart('byFunction', tab_data.byFunction, '');
              }
              if (checkObject(tab_data.byChannel)){
                  createICTchart('byChannel', tab_data.byChannel, '');
              }


          }
      }else{
          if (outer_keys.indexOf("byFunction") != -1 && checkObject(tab_data.byFunction)) {
              createICTchart('byFunction', tab_data.byFunction, '');
          }

          if (outer_keys.indexOf("byChannel") != -1 && checkObject(tab_data.byChannel) ) {
              createICTchart('byChannel', tab_data.byChannel, '');
          }
      }
  }else{
      if (checkObject(tab_data.byFunction)) {
          createICTchart('byFunction', tab_data.byFunction, '');
      }

  }
  setSource(tab_data);
}

// function createRecentDevelopmentTable(data){
//   $('.right_sec').show();
//   if (checkObject(data)) {

//     var html_div = '';
//     var keys = Object.keys(data)
//     keys.sort().reverse()

//     console.log("in recet");
//     for(var ind in keys){
//         var rowspan = 0;
//         var year = keys[ind]

//     var cnt = 0;
//       if (checkObject(data[year])) {
//         if(data[year] instanceof Object){

//             if (year == "intent_data_graph") {
//                 continue;
//             }
//               rowspan = data[year].length;

//               html_div += '<tr>';
//               html_div += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+heading_processor(year)+'</td>';
//               rowspan += 1;
//               for ( var i = 0 ; i < data[year].length; i++){
//               //for ( var i =  data[year].length -1 ; i >= 0; i--){
//                   if(cnt > 0){
//                       html_div += '<tr>';
//                   }
//                   var str = '';
//                   if(data[year][i].indexOf("Source") !== -1){

//                       var link = data[year][i].split(/Source\s?:\s?/);

//                       //if(link[1].indexOf("kable") !== -1){
//                            //str = link[0]+'&nbsp;Source:[kable]';
//                       //} else {
//                            str = link[0]+'<br>Source: <a href="'+link[1]+'" target="_blank">'+link[1]+'</a>';
//                       //}

//                   } else{
//                       str = data[year][i];
//                   }
//                   // var str1 = '<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="recent_development"  data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
//                   html_div += '<td class="v-align " >'+str+'</td>';
//                   html_div += "</tr>";
//                   cnt = cnt +1;
//               }


//         }
//       }

//     }
//     if (html_div) {
//       //console.log(html_div);
//       $('#development_table').show();
//       $('.development-table-div').show();
//       $('#development_table').html(html_div);
//     }

//   }

// }


// function createRecentDevelopmentTable(data){
//     $('.right_sec').show();
//     var html_div = '';
//     var keys = Object.keys(data)
//     keys.sort().reverse()

//     for(var ind in keys){
//         var rowspan = 0;
//         var year = keys[ind]
//     var cnt = 0;
//         if(data[year] instanceof Object){
     
//             if (year == "intent_data_graph") {
//               if (checkObject(data[year])) {
//                     convertDataForIntentChart(data[year]);
//               }

//             } else {
//               rowspan = data[year].length;

//               html_div += '<tr>';
//               html_div += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+heading_processor(year)+'</td>';
//               rowspan += 1;
//               for ( var i = 0 ; i < data[year].length; i++){
//               //for ( var i =  data[year].length -1 ; i >= 0; i--){
//                   if(cnt > 0){
//                       html_div += '<tr>';
//                   }
//                   var str = '';
//                   if(data[year][i].indexOf("Source") !== -1){

//                       var link = data[year][i].split(/Source\s?:\s?/);            
//                            str = link[0]+'<br>Source: <a href="'+link[1]+'" target="_blank">'+link[1]+'</a>';           
//                   } else{
//                       str = data[year][i];
//                   }
//                   var str1 = '<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="recent_development"  data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
//                   html_div += '<td class="v-align " >'+str+str1+'</td>';
//                   html_div += "</tr>";
//                   cnt = cnt +1;
//               }
//             }

//         }
//     }
//     if (html_div) {
//       //console.log(html_div);
//       $('#development_table').show();
//       $('.development-table-div').show();
//       $('#development_table').html(html_div);
//     }
// }


function createRecentDevelopmentTable(data){
    $('.right_sec').show();
    var html_div = '';
    var keys = Object.keys(data)
    keys.sort().reverse()

    for(var ind in keys){
        var rowspan = 0;
        var year = keys[ind]
    var cnt = 0;
        if(data[year] instanceof Object){
     
            if (year == "intent_data_graph") {
              if (checkObject(data[year])) {
                    convertDataForIntentChart(data[year]);
              }

            } else {
              rowspan = data[year].length;

              html_div += '<tr>';
              html_div += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+heading_processor(year)+'</td>';
              rowspan += 1;
              for ( var i = 0 ; i < data[year].length; i++){
              //for ( var i =  data[year].length -1 ; i >= 0; i--){
                  if(cnt > 0){
                      html_div += '<tr>';
                  }
                  var str = '';
                  if(data[year][i].indexOf("Source") !== -1){

                      var link = data[year][i].split(/Source\s?:\s?/);            
                           str = link[0]+'<br>Source: <a href="'+link[1]+'" target="_blank">'+link[1]+'</a>';           
                  } else{
                      str = data[year][i];
                  }
                  var str1 = '<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="recent_development"  data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                  html_div += '<td class="v-align " >'+str+str1+'</td>';
                  html_div += "</tr>";
                  cnt = cnt +1;
              }
            }

        }
    }
    if (html_div) {
      //console.log(html_div);
      $('#development_table').show();
      $('.development-table-div').show();
      $('#development_table').html(html_div);
    }
}


function setContacts(outer_keys, inner_keys, data){

		if(checkObject(data) && checkObject(data.contacts)){
			var html_div = '';
      $('.right_sec').show();

      console.log('contacts+++', data);

    for(var row in data.contacts){


		var cnt = 0;



      html_div += '<tr>';
				html_div += '<td class="v-align grey-bg">'+data.contacts[row].name+'</td>';
				html_div += '<td class="v-align grey-bg">'+data.contacts[row].position+'</td>';
				html_div += '<td class="v-align grey-bg">'+data.contacts[row].email+'</td>';
				html_div += '<td class="v-align grey-bg">'+data.contacts[row].mobile+'</td>';
				html_div += '<td class="v-align grey-bg">'+data.contacts[row].address+'</td>';
				html_div += '<td class="v-align grey-bg">'+data.contacts[row].fax+'</td>';
			      html_div += '</tr>';



    }

    $('#contact_table').show();
    $('.contact-table-div').show();
    $('#contact_table').html(html_div);
		}


}



function setRecentDevelopment(outer_keys, inner_keys, data){
    if (checkObject(data)) {
      console.log("developmentData" , data);

      if (inner_keys.indexOf("intent_data") === -1 && inner_keys.indexOf("recent_development") !== -1) {
            if (data.hasOwnProperty("intent_data_graph")){
              delete data.intent_data_graph;
            }
            if (data.hasOwnProperty("intent_data")){
              delete data.intent_data;
            }
          }
      console.log("developmentData after deleting" , data);
            for(var row in data){
              if (inner_keys.indexOf("intent_data") !== -1 && row == "intent_data_graph") {
                  convertDataForIntentChart(data[row]);
                  return;
              }
            }
        createRecentDevelopmentTable(data);
        console.log("developmentData__" , data);

        setSource(data);
    }
}
function create_inner_accordian3(data3 , k , vendername , category, c_key, v_key){
					var html ="";
					var i= 0;
					if(checkObject(data3)){
						html += "<div class='panel-group' id='product_list_"+vendername+category+k+"'>"
						for (var key in data3){
							console.log("----" , key);
              var bn_key = c_key+'vendorList__'+v_key+'product_list__'+key;
              var btn = '<div class="like-btn"><a href="" class="up-btn" data-value="company_overview" data-key="subsidiary"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="vendor" data-key="'+bn_key+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
							html += "<div class='panel panel-default'>"
							html += "<div class='panel-heading'><h4 class='panel-title'><a data-toggle='collapse' data-parent='#product_list_"+vendername+category+k+"' href='#"+cleanId(data3[key])+"'>"+data3[key]+" </a>"+btn+"</h4></div>"
							html += "<div id='"+cleanId(data3[key])+"' class='panel-collapse collapse'>";

							html += "</div></div>";
							i++;
						}
						html += "</div>"
					}
					return html;

					}

function create_inner_accordian(data2 , j , category, c_key){
  console.log("vendors++++" ,data2 );
			var html ="";
			if(checkObject(data2)){
          var k = 0;
          html += "<div class='panel-group' id='vendor_list_"+category+j+"'>";
            var arrow = "<span class='glyphicon  glyphicon-chevron-down'></span>";
          for (var key in data2){
            html += "<div class='panel panel-default'>"
            html += "<div class='panel-heading'><h4 class='panel-title'><a data-toggle='collapse' data-parent='#vendor_list_"+category+j+"' href='#"+cleanId(data2[key]["vendor_name"])+"'>"+data2[key]["vendor_name"]+" "+arrow+"</a></h4></div>"
            html += "<div id='"+cleanId(data2[key]["vendor_name"])+"' class='panel-collapse collapse'><div class='panel-body'id='"+cleanId(data2[key]["vendor_name"])+"_body"+"'>"



            html += create_inner_accordian3(data2[key]["product_list"] , k , cleanId(data2[key]["vendor_name"]) , category , c_key, key);
            html += "</div></div></div>";
            k++;
          }
          html += "</div>"


			}
			return html;

			}

function cleanId(a){
    return a.replace(new RegExp("[ >/\(\)\-\.\,]", 'g'), "_");
}
function create_accordian (data){
var html = "";
$('.right_sec').show();

if(checkObject(data)){
	console.log("cccc");

	html += "<h5>Category List</h5>";
	html += "<div class='panel-group' id='category_list'>"
  var arrow = "<span class='glyphicon  glyphicon-chevron-down'></span>";
	var j = 0;
	for (var key in data){
		if(data[key]["category"]){
			html += "<div class='panel panel-default'>"
			html += "<div class='panel-heading'><h4 class='panel-title'><a data-toggle='collapse' data-parent='#category_list' href='#"+cleanId(data[key]["category"])+"'>"+data[key]["category"]+" "+arrow+"</a></h4></div>"
			html += "<div id='"+cleanId(data[key]["category"])+"' class='panel-collapse collapse'><div class='panel-body' id='"+cleanId(data[key]["category"])+"_body"+"'>"

			html += create_inner_accordian(data[key]["vendorList"] , j , cleanId(data[key]["category"]), key);
			html += "</div></div></div>";
			j++;
		}
	}

	html += "</div>"
}
return html;

}

function call_accordian(data , divId){
	var html ="";

	html = create_accordian(data);
  $(divId).show();
	$(divId).html(html);
}
function setVendor(outer_keys, inner_keys, data){
  if (checkObject(data) && checkObject(data.company_data)) {
      call_accordian(data.company_data , "#vendor_data");
      setSource(data);
  }

}

var createSubsideryHtml  = function(data , parent, btn_html){
 var html = "";
 for (var key in data){
   if(data[key]){
     html += "<div class='panel panel-default' id='"+parent+"_parent'>";
     var togle = "";
     var arrow = "";
     if (checkObject(data[key].children)) {
         togle = "data-toggle='collapse'";
         arrow = "<span class='glyphicon  glyphicon-chevron-down'></span>";
     }

     html += "<div class='panel-heading accordion-toggle'><h4 class='panel-title'><a "+togle+" data-parent='#"+parent+"_parent' href='#"+data[key].duns+"'>"+data[key].name+" "+arrow+"</a>"+btn_html+"</h4>  </div>"
     html += "<div id='"+data[key].duns+"' class='panel-collapse collapse'><div class='panel-body'id='"+data[key].duns+"_body"+"'>"
     if (checkObject(data[key].children)) {


         html += createSubsideryHtml(data[key].children, data[key].duns, '');

     }

     html += "</div></div></div>";

   }

}
return html;
}

function createSubsidery(data, btn_html){
var html = "";
if(checkObject(data)){
  $('.right_sec').show();

	html += "<h5>Subsidiary</h5>";
	html += "<div class='panel-group' id='subsidiary_list'>";
  html += createSubsideryHtml(data, 'subsidiary_list', btn_html);
	html += "</div>"
}

$('#subsidiary').show();
$('#subsidiary').html(html);

}


function createDescription(table_json){
    if(checkObject(table_json.overview)) {
          $('.right_sec').show();
          $(".overview_table").show();
          var table_html = '';
          for(var key in table_json.overview){
              if (table_json.overview[key] && table_json.overview[key] !== ''){


                  btn_html = '<div class="like-btn"><a href="" class="up-btn" data-value="company_overview" data-key="'+key+'"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="company_overview" data-key="'+key+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';

                    if(key == "description"){

                      table_html += '<tr><td><strong>'+ heading_processor(key.toString()) +'</strong></td><td class="text-center">'+ table_json.overview[key] + btn_html +'</td></tr>';

                    }



              }
          }
           final_html = '<table><tbody>' + table_html + '</tbody></table>';
              $("#overview_table").html(final_html);


        }
}


function createProductResponse(keypeople){
    console.log("++++product" , keypeople);
    $('.right_sec').show();
    $('.keyPeople_wrapper').show();
    $('.keyPeople_wrapper').html(keypeople);
}

function createKeyPeople(keypeople){
    console.log("++++keyPeoplDate" , keypeople);
    $('.right_sec').show();
    $('.keyPeople_wrapper').show();
    $('.keyPeople_wrapper').html(keypeople);
}

// function createKeyPeople_new(data){
//     console.log("++++keyPeoplDate" , data);
//     $('.right_sec').show();
//     $('.keyPeople_new').show();
//     var html = '';
//     if(checkObject(data)){
//       console.log("");
//       html += '<div class="panel-group" id="accordion1"></div><div class="panel panel-default"> \
//                       <div class="panel-heading">  \                         
//                         <div class="people_container">\
//                         <div class="peopleInfo_container">\
//                           <div class="people_photo"></div>\
//                           <div class="people_info">\
//                             <div class="people_name">Lorrence (Larry) Ellison </div>\
//                             <div class="people_designation">Executive Chairman of the board & chief Technology Officer Finanace</div>\
//                             <div class="people_location">Newyork, USA</div>\
//                           </div>\
//                           <a href="javascript:void(0)" class="newKeypeople_flag" title="downvote"><i class="fa fa-flag"></i></a>\
//                         </div>\
//                         <div class="people_more_info">\
//                           <div class="reportingTeam" data-toggle="collapse" data-parent="#accordion1" href="#collapse3"><div class="teamIcon"><img src="images/bot/teams.png" /></div>Reporting Team <span><i class="fa fa-angle-down"></i></span></div>\
//                           <div class="connect_media">\                            
//                             <a href="javascript:void(0)" class="linkedin_newKey"><i class="fa fa-linkedin"></i>&nbsp;&nbsp;Connect on Linkedin</a>\
//                             <a href="javascript:void(0)" class="twitter_newKey"><i class="fa fa-twitter"></i>&nbsp;&nbsp;Connect on Twitter</a>\
//                           </div>\
//                         </div>\
//                         <div class="clear"></div> \                       
//                         </div>\
//                         </div>\
// \
//                         <div id="collapse3" class="panel-collapse collapse">\
//                             <div class="panel-body">Panel 3</div>\
//                       </div>\
//                   </div>';
//     } 
//     //return html;
//     $('.keyPeople_new').html(html);
// }

function getSelectedIct(name){
  var data = localStorage.getItem('ict');

  if (data) {
      data = JSON.parse(data);
      console.log("OOOOO",data);
      if (name == "all") {
          if (checkObject(data) && checkObject(data.data_json)) {
            var ict_data = {};

            $("#pieChartInfoText_byFunction").remove();
            $("#pieChartInfoText_byChannel").remove();
            setIct(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json, true);

          }
      } else {
        if (checkObject(data) && checkObject(data.data_json.country_segment_list) ) {
            var ict_data = {};
            for(var row in data.data_json.country_segment_list){
                if(data.data_json.country_segment_list[row].country_name == name){
                  ict_data = data.data_json.country_segment_list[row].company_data;
                  $("#pieChartInfoText_byFunction").remove();
                  $("#pieChartInfoText_byChannel").remove();
                  setIct(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, ict_data, false);
                }
            }

        }
      }

  }

}

function setIctData(outer_keys, inner_keys, tab_data, all_flag){
    if (all_flag) {
          setIct(outer_keys, inner_keys, tab_data, all_flag);
    } else {
        if (checkObject(tab_data.country_segment_list) && checkObject(tab_data.country_segment_list[0])) {
            setIct(outer_keys, inner_keys, tab_data.country_segment_list[0], all_flag);
        }

    }
}

function dataParser(data){
  switch (data.attributes.json_type) {
    case "finance":
          setFinannce(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json, data)
      break;
      case "ict":
            var all_flag = true;
            if (checkObject(data.data_json) && !checkObject(data.data_json.byChannel) && !checkObject(data.data_json.byFunction) && !checkObject(data.data_json.bySegment) && checkObject(data.data_json.country_segment_list)) {
                all_flag = false;
            }
            setIctData(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json, all_flag);

            checkCountry(data, all_flag);
        break;
        case "recent_development":
              setRecentDevelopment(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
        break;
        case "vendor_landscape":
              setVendor(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json);
        break;
        case "overview":
              setOverview(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json);
        break;
        case "twitter_analysis":
              setTwitter(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
        break;
			case "contacts_list":
              setContacts(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
        break;
      case "swot":
              setSwot(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
        break;
      case "strategy":
              setStrategy(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
        break;
      case "key_people":
          setKeyPeople(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
          console.log("key_people_case");
      break;

      case "geography":
          setGeograph(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
      break;

      case "product":
          setProductResponse(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
      break;
      case "research":
          setResearchResponse(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
      break;

    default:

  }

}


function setStrategy(outer_keys, inner_keys, data){
    if (checkObject(data)) {
        createStratergy(data.data);
    }
}
function setGeograph(outer_keys, inner_keys, data){
    if (checkObject(data)) {
        createGeographData(data);
        console.log("geographData" , data);
    }
}


//geographic presence
  function createGeograph(data){
    $('.right_sec').show();
    $('.geo_table').show();
    console.log("geoData" , data);
  if (checkObject(data)) {
    //console.log("geoData" , data);
   var table_html = '';
   var i = 1;
   for(var key in data){
       if(i==1){

          table_html += '<tr class="geo-row">';
       }
       if (data[key]){

          table_html += '<td class="geo-hd countryTd" data-attr="'+data[key].code+'">'+ data[key].name +'</td><td class="text-center geo-td"><div class="like-btn"><a href="" class="up-btn" data-value="geographical_presence" data-key="'+data[key].code+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="geographical_presence" data-key="'+data[key].code+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div></td>';
       }
       i++;
       if (i==2) {
           table_html+='</tr>';
           i=1;
       }

   }
   var final_html = '<table><tbody>' + table_html + '</tbody></table>';
   $("#geo_table").html(final_html);
 }

}


function createGeographData(data){

console.log('geo_data++++++++++++++++', data);

   //data = {'Europe': ['FR', 'IE', 'PL', 'ES'], 'Other': ['SE ASIA'], 'Asia': ['CN']};
   var graph = []
   for(key in data){
      var graph_data = {};

       if(key != "Other" & key.trim() != "source_link"){
           if (data[key] && data[key] !== "") {
             for(sub_key in data[key]){

                 graph.push({'name':data[key][sub_key].name, 'code':data[key][sub_key].code, 'latitude':data[key][sub_key].latitude, 'longitude':data[key][sub_key].longitude});
             }
           }


       } else {
           // if(key == "source_link") {
           //      if(data[key]){
           //         //console.log(data[key]);
           //         setSource('sec8',data[key]);
           //     }
           // }
       }
   }
  createGeograph(graph);

}


function setKeyPeople(outer_keys, inner_keys, data){
  //console.log("++++keyPeoplDate" , data);

    if (checkObject(data) && data.key_people_html_response){
      console.log("keyyyyyyyyyy");
        createKeyPeople(data.key_people_html_response);
        //createKeyPeople_new(data);
    }
}


function setProductResponse(outer_keys, inner_keys, data){
  //console.log("++++setProductResponse" , data);
    if (checkObject(data) && data.product_html_response){
      console.log("product...");
        createProductResponse(data.product_html_response);
    }
}



function setOverview(outer_keys, inner_keys, data){
  if (checkObject(data) && checkObject(data.overview)) {
      if (inner_keys.indexOf("subsidiary") !== -1) {
          if (checkObject(data.overview.subsidiary)) {
            setSource(data);
            createSubsidery([data.overview.subsidiary], '');
          }


      }
      if (inner_keys.indexOf("description") !== -1) {
          if (data.overview.description) {
            setSource(data);
            createDescription(data);
          }


      }
  }
}


function setSwot(outer_keys, inner_keys, data){
    if (checkObject(data)) {
          console.log("swot" , data);

          if (inner_keys.indexOf("strengths") != -1) {
              swot(data, 'strengths');

          }
          if (inner_keys.indexOf("opportunities") != -1) {
              swot(data, 'opportunities');
          }
          if (inner_keys.indexOf("weaknesses") != -1) {
              swot(data, 'weaknesses');
          }
          if (inner_keys.indexOf("threats") != -1) {
              swot(data, 'threats');
          }
    }
}

function setTwitter(outer_keys, inner_keys, data){
    if (checkObject(data)) {

          if (inner_keys.indexOf("most_retweeted") != -1) {

                   if (checkObject(data.most_retweeted)) {
                      createTwitterchart(heading_processor("most_retweeted"),data.most_retweeted, "tweets_info_retwit");

                   }

                }
								if (inner_keys.indexOf("hashtags_most_used") !== -1) {
                  if (checkObject(data.hashtags_most_used)) {
                     createTwitterchart(heading_processor("hashtags_most_used"),data.hashtags_most_used, "tweets_info_hashtag");
                  }
                }
								if (inner_keys.indexOf("word_cloud_link") !== -1) {
                    if (data.word_cloud_link) {
                        var html = '<h3 style="text-align: center; color: white;">Word Cloud<h3><img src="'+data.word_cloud_link+'" width="500"/>';
                        $("#word_cloud").html(html);

												$("#word_cloud").show();
                    }

                }



    }
}




function createTwitterchart(title, data, divId){

	$('.right_sec').show();
  $('#'+divId).show();
    // var colors = Highcharts.getOptions().colors;
    var browserData = [];
    var dataLen = data.length;
    var total = 0.0;
    var main_title = '';
    var i = 0;
    for (var row in data) {

    // add browser data
    browserData.push({
        name: row,
        y: parseFloat(data[row]),

    });
    i++;
  }

  // Create the chart
  // Highcharts.chart({
  //
  //
  //   chart: {
  //       renderTo:divId,
  //       type: 'pie',
  //       height:300,
  //       spacing: [0,0,0,0],
  //
  //
  //   },
  //
  //   legend:{
  //       enabled:false,
  //
  //   },
  //
  //   title: {
  //       text:title,
  //
  //
  //   },
  //
  //   yAxis: {
  //       title: {
  //           text: ''
  //       }
  //   },
  //   plotOptions: {
  //       pie: {
  //           allowPointSelect: true,
  //           shadow: false,
  //
  //       },
  //        point: {
  //                   events: {
  //                       mouseOver: function(event) {
  //                           this.slice(true);
  //                       },
  //                       mouseOut: function(event) {
  //                           this.slice(false);
  //                       }
  //                   }
  //        }
  //   },
  //   tooltip: {
  //   formatter: function() {
  //       return '</b><b>' + this.y + '%</b>';
  //
  //   }
  // },
  //    credits: {
  //       enabled: false
  //   },
  //   series: [{
  //
  //       name: '',
  //       data: browserData,
  //
  //       dataLabels: {
  //           enabled: true,
  //           style: {
  //               width: '80px'
  //           },
  //       },
  //       showInLegend: true
  //
  //
  //
  //
  //
  //   }]
  // });




  var act_width = $( '#'+divId).actual( 'outerWidth' );
  $('#'+divId).html("");
  $('#'+divId).append('<h4>'+title+'</h4>');
  createSvg(divId, '300px', act_width);
  //console.log("graaaaa", make_data);
  nv.addGraph(function() {
        var chart = nv.models.pieChart()
            .x(function(d) { return d.name })
            .y(function(d) { return d.y })
            .showTooltipPercent(true);
            chart.showLegend(false);
        d3.select("#"+divId+"_svg")
            .datum(browserData)
            .transition().duration(1200)
            //.attr('width', width)
            //.attr('height', height)
            .call(chart);
        // update chart data values randomly

        return chart;
    });
}


  function convertDataForIntentChart(data){

  $('.right_sec').show();
  $('.popOverlay').show();
  $('#intent_chart').show();

  var categories_data =  [];
  var series_data = [];
  var c20 = d3.scale.category20();
  var margin = {"top":10, "bottom":50, "left":80, "right":120};
  $('#intent_chart').show();
  var act_width = $( '#intent_chart').actual( 'outerWidth' ) -40;
  console.log("================",data);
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
  console.log("data---------",series_data);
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
              console.log("innnnnn---------------");

                d3.select('#intent_chart_svg .nv-y').selectAll('line').filter(function(d){
                     console.log("ticksss",d); return d ==  50;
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
                    .filter(function(d) {  console.log("dispatched"); return d.visible == false; })
                    .each(function(d) {
                      console.log("innn dispatched");
                        this.dispatchEvent(new Event("click"));
    });
  };


   function createNormalPie(data, title, divId){
    var make_data = [];
    for (var i = 0; i < data.length; i++) {
      make_data.push({"name": data[i].country_name, "y": data[i].revenue});
    }
    $('.right_sec').show();
    $('#finance_chart').show();
  //   console.log("graaaaa", make_data);
  //   $('#finance_chart').show();
  //   Highcharts.chart(divId, {
  //     chart: {
  //         plotBackgroundColor: null,
  //         plotBorderWidth: null,
  //         plotShadow: false,
  //         type: 'pie',
  //         height: 350
  //     },
  //     title: {
  //         text: title
  //     },
  //     tooltip: {
  //         pointFormat: '<b>{point.percentage:.1f}%</b>'
  //     },
  //     plotOptions: {
  //         pie: {
  //             allowPointSelect: true,
  //             cursor: 'pointer',
  //             dataLabels: {
  //                 enabled: true,
  //                 format: '<b>{point.name}</b>: {point.percentage:.1f} %',
  //                 style: {
  //                     color: (Highcharts.theme && Highcharts.theme.contrastTextColor) || 'black'
  //                 }
  //             }
  //         }
  //     },
  //     credits: {
  //         enabled: false
  //     },
  //     series: [{

  //         colorByPoint: true,
  //         data:make_data
  //     }]
  // });



  var act_width = $( '#'+divId).actual( 'outerWidth' );
  $('#'+divId).html("");
  $('#'+divId).append('<h4>'+title+'</h4>');
  createSvg(divId, '350px', act_width);
  //console.log("graaaaa", make_data);
  nv.addGraph(function() {
        var chart = nv.models.pieChart()
            .x(function(d) { return d.name })
            .y(function(d) { return d.y })
            .showTooltipPercent(true);
            chart.showLegend(false);
        d3.select("#"+divId+"_svg")
            .datum(make_data)
            .transition().duration(1200)
            //.attr('width', width)
            //.attr('height', height)
            .call(chart);
        // update chart data values randomly

        return chart;
    });

  }

  /*
  * for research tab
  */

  function setResearchResponse(outer_keys, inner_keys, data){
      if (checkObject(data)) {
            // console.log("swot" , data);

              activateAcordian("product_crisil");
              $('.right_sec').show();
            // if (checkObject(data.company_overview)) {
            //       if (data.company_overview.description) {
            //           activateAcordian("company_overview_crisil");
            //           // localStorage.setItem('company_overview_crisil',JSON.stringify(tata_overview));
            //           $("#company_overview_description").html("<p>" + data.company_overview.description + "</p>");
            //       }
            // }
            //
            // if (checkObject(data.recent_news)) {
            //           activateAcordian("recent_news_crisil");
            //           createRecentNews(data.recent_news);
            // }
            if (checkObject(data.product) && checkObject(data.product.table_list)) {

                      localStorage.setItem('product_crisil',JSON.stringify(data));
                      var html = '<div class="table-responsive"><table class="table table-striped" id="excelTable"></table></div>';
                      $('#research_tab_data').append(html);
                      $('#research_title').text("Product");
                      tableForGivenData(data.product.table_list, "excelTable");
            }
            if (checkObject(data.plant_locations_list)) {
                    source_type["plant_locations"] = "moneycontrol";
                    $('#research_title').text("Plant Locations");
                    var html = '<div id="plant_locations_list" class="renderPdf_container"></div>';
                    $('#research_tab_data').append(html);
                      localStorage.setItem('plant_locations',JSON.stringify(data));
                      tableForPlantLocations(data.plant_locations_list)
            }

            if (data.plant_locations) {
                if(source_type["plant_locations"] !== "moneycontrol") {
                    $('#research_title').text("Plant Locations");

                  var html = '<div id="plant_locations_list" class="renderPdf_container"></div>';
                  $('#research_tab_data').append(html);
                    //   activateAcordian("plant_locations");
                      //createRecentNews(data.plant_locations);

                      localStorage.setItem('plant_locations',JSON.stringify(data));

                       html = '<iframe id="plant_locations_frame" src="/loadhtml?filehtml='+data.plant_locations+'"></iframe>';
                      $("#plant_locations_list").html(html);
                }
            }

            if (data.shareholding_pattern) {
                if(source_type["shareholding_pattern"] !== "moneycontrol") {
                    $('#research_title').text("Shareholding Pattern");

                    var html = '<div id="shareholding_pattern_list" class="renderPdf_container"></div>';
                    $('#research_tab_data').append(html);
                    localStorage.setItem('shareholding_pattern',JSON.stringify(data));

                      html = '<iframe id="shareholding_pattern_frame" src="/loadhtml?filehtml='+data.shareholding_pattern+'"></iframe>';
                      $("#shareholding_pattern_list").html(html);

                }

            }

            if (checkObject(data.shareholding_pattern_table)) {
                if(source_type["shareholding_pattern"] !== "moneycontrol") {
                    $('#research_title').text("Shareholding Pattern");

                      var html = '<div id="shareholding_pattern_list" class="renderPdf_container"></div>';
                      $('#research_tab_data').append(html);
                      $("#shareholding_pattern_list").html("");
                      localStorage.setItem('shareholding_pattern',JSON.stringify(data));

                      tableForShareholding(data.shareholding_pattern_table);

                      // $("#shareholding_pattern_list").html(html);
                }
            }
            if (checkObject(data.shareholding_pattern_table_heading)) {
                    source_type["shareholding_pattern"] = "moneycontrol";
                    $('#research_title').text("Shareholding Pattern");
                    var html = '<div id="shareholding_pattern_list" class="renderPdf_container"></div>';
                    $('#research_tab_data').append(html);
                      $("#shareholding_pattern_list").html("");
                      localStorage.setItem('shareholding_pattern',JSON.stringify(data));

                      tableForShareholdingHeading(data.shareholding_pattern_table_heading);
                      // $("#shareholding_pattern_list").html(html);

            }

            if (checkObject(data.financial_results_table)) {
                      flag_source = true;
                      $('#research_title').text("Financial Results");
                      var html = '<div id="financial_results_list" class="renderPdf_container"></div>';
                      $('#research_tab_data').append(html);
                      $("#financial_results_list").html("");
                      localStorage.setItem('financial_results',JSON.stringify(data));
                      tableForFinanceMoney(data.financial_results_table);
            }

            if (data.financial_results && !flag_source) {
                    // activateAcordian("financial_results");
                    $('#research_title').text("Financial Results");
                    var html = '<div id="financial_results_list" class="renderPdf_container"></div>';
                    $('#research_tab_data').append(html);
                    localStorage.setItem('financial_results',JSON.stringify(data));

                    if (data.financial_results.yearly || data.financial_results.quarterly) {
                        tableForFinance(data.financial_results);
                    } else {
                      var html = "";
                      html = '<iframe id="financial_results_frame" src="/loadhtml?filehtml='+data.financial_results+'"></iframe>';
                      $("#financial_results_list").html(html);
                    }
            }

            if (data.expansion_data) {
                $('#research_title').text("Expansion Details");
                  var html = '<div id="expansion_details_list" class="renderPdf_container"></div>';
                  $('#research_tab_data').append(html);
                      localStorage.setItem('expansion_details',JSON.stringify(data));
                      html = "";
                      html = '<iframe id="fexpansion_details_frame" src="/loadhtml?filehtml='+data.expansion_data+'"></iframe>';

                      $("#expansion_details_list").html(html);
            }

            if (data.technology_data) {
                $('#research_title').text("Technology");
                      localStorage.setItem('technology',JSON.stringify(data));
                      var html = '<div id="technology_list" class="renderPdf_container"></div>';
                      $('#research_tab_data').append(html);
                      html = "";
                      html = '<iframe id="technology_list_frame" src="/loadhtml?filehtml='+data.technology_data+'"></iframe>';

                      $("#technology_list").html(html);
            }

      }
  }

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
    $('#accordion').show();
    $('#research_tab_data').html("");
    $("#"+id).find("a").attr("data-toggle", "collapse");
      $("#"+id).find("a").css("cursor", "pointer");
      //if ($("#"+id).siblings(':not(.active)') === 1 ) {
      //  $("#"+id).find("a").click();
      //}
      $("#"+id).find(".panel-collapse").collapse("show")

        $("#"+id).find(".like-btn").show();
  }

  function tableForGivenData(data, divId){

    var html = createTable(data, divId , 0);
    $('#' + divId).html(html);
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
