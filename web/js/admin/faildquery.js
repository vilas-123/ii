
var offset = 0;

/*
* this function creates table for given data of to account searches
* params data object
* return none
*/

function setData(data){


  $("#failedQuery_table").parents('.col-xs-12').find(".loaderOverlay").show();
  clearData();
  console.log("clearData");

  if (checkObject(data)) {

    setTimeout(function(){
        // $("#failedQuery_table").siblings(".loaderOverlay").hide();
        // $("#failedQuery_table").siblings(".errorOverlay").hide();
        $("#failedQuery_table").parents('.col-xs-12').find(".loaderOverlay").hide();
        $("#failedQuery_table").parents('.col-xs-12').find(".errorOverlay").hide();
      }, 1000);
    var old_offset = offset;
    offset = offset + data.length;
    var html = createTable(data, 'failedQuery_table', old_offset);
   // console.log(html);
   if (old_offset <= 0) {

        $('#failedQuery_table').html(html);
   } else {

      $('#failedQuery_table').append(html);
   }


      console.log("offset for adata", offset);
  } else {
    

    if (offset>0) {
      $('.dataOver').show();
    }
    setTimeout(function(){

              $("#failedQuery_table").parents('.col-xs-12').find(".loaderOverlay").hide();
              if (offset<=0) {
                  $('#failedQuery_table').html("");
                  // $("#failedQuery_table").siblings(".errorOverlay").show();
                  $("#failedQuery_table").parents('.col-xs-12').find(".errorOverlay").show();
              }

            } , 1000);
  }
}

/*
* this function used for send all fiters and request data frm server
* params data object
* return none
*/
function submitFilters() {
    var filter = {
      "fromDate":'',
      "toDate":'',
      "socketId":"",
      "limit":20,
      "offset":offset
    };
    $("#feedback_table").siblings(".loaderOverlay").show();
    // if ($('#text_input').val()) {
    //     filter['company'] = $('#text_input').val();
    // }
    if ($('#userType').val()) {
        // TODO: get employee list using table for of now it will be static
        filter['type'] = $('#userType').val();
    }
    if ($('#from_date').val() && $('#to_date').val()) {
      filter['fromDate'] = $('#from_date').val();
      filter['toDate'] = $('#to_date').val();
    }
    filter["timezone"] = getTimeZone();
    socket.emit("get_failed_query",filter);

}
$(document).ready(function(){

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
  });;




  submitFilters();
  socket.on('failed_query',function(data){
      //console.log("asdasdasdasdasd ",data);
      setData(data);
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

  //for text input event
  $("#userType").on("change",function(event){
      offset = 0;
        submitFilters();
  });
});
