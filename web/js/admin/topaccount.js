/*
*
* this file contains functionality for to account searches page
*/



/*
* this function creates table for given data of to account searches
* params data object
* return none
*/

function setData(data){

  $('#topAccount_searches_table').siblings(".loaderOverlay").show();
  if (checkObject(data)) {

    setTimeout(function(){
        $("#topAccount_searches_table").siblings(".loaderOverlay").hide();
        $("#topAccount_searches_table").siblings(".errorOverlay").hide();
      }, 1000);

    //console.log("ttttttttttt",data);
    var html = createTable(data);
    //console.log(html);
    $('#topAccount_searches_table').html(html);
  } else {
    // TODO: add msg here
     setTimeout(function(){
              $("#topAccount_searches_table").siblings(".loaderOverlay").hide();
              $("#topAccount_searches_table").siblings(".errorOverlay").show();
            } , 1000); 
  }
}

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
    //console.log("kjsddhff sddfkjsaddfhsd");
    socket.emit("get_topaccount_dashboard",filter);

}

$(document).ready(function(){
  submitFilters();
  socket.on('send_topaccount_dashboard',function(data){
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
