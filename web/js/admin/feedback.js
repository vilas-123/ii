/*
*Add all feedback related functionality here
*/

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
        html += '<th>No</th>';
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
          html += '<td>'+sh_cnt+'</td>';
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

$(document).ready(function(){
  // initiaze dates
  $('.input-daterange').datepicker({
      todayBtn: "linked",
      format:"dd/mm/yyyy"
  });
  var data = [{"feedback":"this is test feedback this is test feedback this is test feedback his is test feedback  this is test feedback this is test feedback this is test feedback",
              "analyst":"Swapnil",
              "date":"01-08-2017",
              "time":"08:00 AM",
              "sentiment":"0"},
              {"feedback":"this is test feedback this is test feedback this is test feedback ",
                          "analyst":"Swapnil",
                          "date":"01-08-2017",
                          "time":"08:00 AM",
                          "sentiment":"0"},
                          {"feedback":"this is test feedback this is test feedback this is test feedback ",
                                      "analyst":"Swapnil",
                                      "date":"01-08-2017",
                                      "time":"08:00 AM",
                                      "sentiment":"1"}
            ];
  function createFeedback(data){
    var html = createTable(data);
    $('#feedback_table').html(html);
  }
  createFeedback(data);

  //for text input event
  $("#text_input").on("keypress",function(event){
    var keycode = event.keyCode || event.which;
    if(keycode == '13') {
      if ($(this).val() && $(this).val().trim() !== '') {
          submitFilters();
      }

    }
  });

  //for user type change event
  $("#employee_type").on("change",function(event){
        submitFilters();
  });

  //for text input event
  $("#employee_type").on("change",function(event){
        submitFilters();
  });

});
