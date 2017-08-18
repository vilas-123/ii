/*
*Add all feedback related functionality here
*/

/*


/*
* this function creates filters
* params --
*/

function submitFilters() {
    var filter = {
      "company":"",
      "userIds":[],
      "fromDate":0,
      "toDate":0,
      "socketId":"",
      "limit":10,
      "offset":0
    };
    if ($('#text_input').val()) {
        filter['company'] = $('#text_input').val();
    }
    if ($('#employee_type').val()) {
        // TODO: get employee list using table for of now it will be static
        filter['type'] = $('#employee_type').val();
    }
    if ($('#from_date').val() && $('#to_date').val()) {
      filter['fromDate'] = $('#from_date').val();
      filter['toDate'] = $('#to_date').val();
    }
    filter["timezone"] = getTimeZone();
    socket.emit("get_feedback_dashboard",filter);

}

function createFeedback(data){
  var html = createTable(data);
  $('#feedback_table').html(html);
}


$(document).ready(function(){

  // first call for the feedback
  submitFilters();
  /*******Socket events start************************************************-----------------------------------------*/
    socket.on('receive_feedback_dashboard', function(data){
      // TODO: process data here
      console.log("got feedback from server",data);
      if (checkObject(data)) {
          $('#feedback_table').html("");
          createFeedback(data);
      } else {
          // $('#feedback_table').html('<p class="bg-danger">No Data Found.</p>');
          // $('#data_msg').html();
      }


    });
  /*******Socket events end************************************************-----------------------------------------*/

  // initiaze dates
  $('.input-daterange').datepicker({
      todayBtn: "linked",
      format:"dd/mm/yyyy",
      autoclose: true,
      clearBtn: true
  });


  // TODO: need to remove after intigration
  // createFeedback(data);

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
  $('#from_date').datepicker()
    .on('changeDate', function(e) {
        // `e` here contains the extra attributes
        if($('#to_date').val()){
            submitFilters();
        }
  });
  $('#to_date').datepicker()
    .on('changeDate', function(e) {
        // `e` here contains the extra attributes
        if($('#from_date').val()){
            submitFilters();
        }
  });



});
