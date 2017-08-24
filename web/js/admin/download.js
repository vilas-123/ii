

/*
* this function creates table for given data of to account searches
* params data object
* return none
*/

function setData(data){

  setTimeout(function(){$("#fileDownloaded_table").find(".loader").hide();}, 1000);
  if (checkObject(data)) {

    var html = createTable(data);
    console.log(html);
    $('#fileDownloaded_table').html(html);
  } else {
    showAlert ("fileDownloaded_table");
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
    socket.emit("get_download_log",filter);

}
$(document).ready(function(){
  submitFilters();
  socket.on('download_log',function(data){
      console.log("asdasdasdasdasd ",data);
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
