/* this file contains common functionality for admin panel*/
var socket;
/*
* this function checks if object or array is empty
* params object or array
* return boolean false if empty otherwise false
*/
function checkObject(object){

    if(object){
        if(object instanceof Object){
            return $.isEmptyObject(object) ? false : true;
        }
        else if(object instanceof Array){
            return object.length > 0 ? true : false;
        }
    } else {

        return false;
    }
}
/*
* this function converts string into capitalize also replce '_' with ' '
* params string
* return string
*/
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
* this is an common ready event for socket connection
* params --
* return --
*/
$(document).ready(function(){

  var protocol = getProtocol();

  var hdn_element = $("#host_port");

  var host = hdn_element.attr("data-host");

  var port = hdn_element.attr("data-port");

  if (host && port) {
    // TODO: add error msg here
  }
  try {
      socket = io.connect(host + ":" + port);
  } catch (e) {
    // TODO: handle error;
  }

  // initiaze dates
  $('.input-daterange').datepicker({
      todayBtn: "linked",
      format:"dd/mm/yyyy",
      autoclose: true,
      clearBtn: true
  });

  
  // $('.pg-div').twbsPagination({
  //      totalPages: 35,
  //      visiblePages: 7,
  //      onPageClick: function (event, page) {
  //         //  $('#page-content').text('Page ' + page);
  //      }
  //  });

  $(document).on('click','.plus',function(e){
      e.preventDefault();
      var url = $(this).attr("data-url");
      if (url) {
          window.location = url;
      }
  });

});

/*
* this function creates html table for given data
* params data {}
* return string (html of table)
*/
function createTable(data){
  var html = '';
  if (checkObject(data)) {
    // create headings
    var headings = Object.keys(data[0]);
      if (checkObject(headings)) {
        var hd_class_name  = '';
        html += '<thead><tr>';
        html += '<th style="padding-left: 20px;">No</th>';
        for(row in headings){
          if (headings[row] == "sentiment") {
              hd_class_name = "centiments";
          } else {
              hd_class_name = "";
          }
          if (headings[row]) {
                html += '<th class="'+hd_class_name+'">'+heading_processor(headings[row])+'</th>';
          }
        }
        html += '</tr></thead>';

      // create row
        html += '<tbody>';
        var cnt = 1;
        var sh_cnt = '';''
        for(row in data){
          if (cnt < 10) {
            sh_cnt = "0"+cnt;
          } else {
            sh_cnt = cnt;
          }
          html += '<td style="padding-left: 20px;">'+sh_cnt+'</td>';
          var rw_class_name = "";
          var rw_html = '';
          for(sub_row in data[row]){
            if (data[row][sub_row]) {
              rw_html = data[row][sub_row];
              if (sub_row == "sentiment") {
                  rw_class_name = "centiments";
                  if (data[row][sub_row] == "0") {
                      rw_html = '<img src="images/admin/icon/thumps-down.png" alt="like"/>';
                  } else {
                      rw_html = '<img src="images/admin/icon/thumpsup.png" alt="like"/>';
                  }

              } else if (sub_row == "feedback") {
                  rw_class_name = "feedbackRow";
              }
              else {
                  rw_class_name = "";
              }

              html += '<td class="'+rw_class_name+'">'+rw_html+'</td>';
            }
          }
          cnt++;
          html += '</tr>';
        }
        html += '</tbody>';
      }
    }
    return html;
}

function tableForGivenData(data, key , divId){
    var html = createTable(data[key]);
    $('#' + divId).html(html);
  }




/*
* data for feedback table
*/
