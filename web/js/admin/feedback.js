/*
*Add all feedback related functionality here
*/

var offset = 0;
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
      "limit":20,
      "offset":offset,
      "flag":"by_all"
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
    $('#feedback_table').siblings(".loaderOverlay").show();

}

function createFeedback(data){
  var html = createTable(data);
  $('#feedback_table').html(html);
}


$(document).ready(function(){

  // first call for the feedback
  submitFilters();


  // added for scroll to bottom for all apges
    $('.scrollbox3').enscroll({
        showOnHover: true,
        verticalTrackClass: 'track3',
        verticalHandleClass: 'handle3'
    }).bind('scroll', function() {
      // load history on scroll

      var scrollTop    = this.scrollTop;
      var scrollHeight = $(this).prop("scrollHeight");
      // console.log( scrollHeight, scrollTop, $('.track3').height());

    if(scrollHeight <= (scrollTop + $('.track3').height())){

      submitFilters();
    }
    });

  /*******Socket events start************************************************-----------------------------------------*/
    socket.on('receive_feedback_dashboard', function(data){
      // TODO: process data here
      //console.log("got feedback from server",data);



      if (checkObject(data)) {



          //console.log("ttttttttttt",data);
          var old_offset = offset;
          offset = offset + data.length;
          var html = createTable(data , 'feedback_table', old_offset);
          //console.log(html);


          if (old_offset <= 0) {
              $('#feedback_table').html(html);
          } else {

             $('#feedback_table').append(html);
          }


          setTimeout(function(){
        $("#feedback_table").siblings(".loaderOverlay").hide();
        $("#feedback_table").siblings(".errorOverlay").hide();
      }, 1000);

      } else {

          setTimeout(function(){
              $("#feedback_table").siblings(".loaderOverlay").hide();
                if (offset<=0) {
                    $('#feedback_table').html("");
                    $("#feedback_table").siblings(".errorOverlay").show();
                }
            } , 1000);
      }


    });
  /*******Socket events end************************************************-----------------------------------------*/




  // TODO: need to remove after intigration
  // createFeedback(data);

  //for text input event
  $("#text_input").on("keypress",function(event){
    var keycode = event.keyCode || event.which;
    if(keycode == '13') {
      if ($(this).val() && $(this).val().trim() !== '') {
          offset = 0;
          submitFilters();
      }

    }
  });

  //for user type change event
  $("#employee_type").on("change",function(event){
      offset = 0;
        submitFilters();
  });

  $('#from_date').datepicker()
    .on('changeDate', function(e) {
        // `e` here contains the extra attributes
        if($('#to_date').val()){
          offset = 0;
            submitFilters();
        }
  });
  $('#to_date').datepicker()
    .on('changeDate', function(e) {
        // `e` here contains the extra attributes
        if($('#from_date').val()){
          offset = 0;
            submitFilters();
        }
  });



});
