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
  if (checkObject(data)) {
    var html = createTable(data);
    $('#topAccount_searches_table').html(html);
  } else {
    // TODO: add msg here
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
    if ($('#employee_type').val()) {
        // TODO: get employee list using table for of now it will be static
        filter['type'] = $('#employee_type').val();
    }
    if ($('#from_date').val() && $('#to_date').val()) {
      filter['fromDate'] = $('#from_date').val();
      filter['toDate'] = $('#to_date').val();
    }
    filter["timezone"] = getTimeZone();
    console.log("kjsddhff sddfkjsaddfhsd");
    socket.emit("get_topaccount_dashboard",filter);

}

$(document).ready(function(){

  socket.on('send_topaccount_dashboard',function(data){
      setData(data);
  });
  submitFilters();
});
