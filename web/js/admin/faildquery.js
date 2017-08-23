

/*
* this function creates table for given data of to account searches
* params data object
* return none
*/

function setData(data){


  $('#failedQuery_table').siblings(".loaderOverlay").show();

  if (checkObject(data)) {

    setTimeout(function(){
        $("#failedQuery_table").siblings(".loaderOverlay").hide();
        $("#failedQuery_table").siblings(".errorOverlay").hide();
      }, 1000);
    var html = createTable(data);
   // console.log(html);
    $('#failedQuery_table').html(html);
  } else {
    setTimeout(function(){
              $("#failedQuery_table").siblings(".loaderOverlay").hide();
              $("#failedQuery_table").siblings(".errorOverlay").show();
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
      "limit":10,
      "offset":0
    };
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
  submitFilters();
  socket.on('failed_query',function(data){
      //console.log("asdasdasdasdasd ",data);
      setData(data);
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

  //for text input event
  $("#userType").on("change",function(event){
        submitFilters();
  });
});
