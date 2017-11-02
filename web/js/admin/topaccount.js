/*
*
* this file contains functionality for to account searches page
*/
var offset = 0;


/*
* this function creates table for given data of to account searches
* params data object
* return none
*/

function setData(data){

  // $('#topAccount_searches_table').siblings(".loaderOverlay").show();
  $("#topAccount_searches_table").parents('.col-xs-12').find(".loaderOverlay").show();
  clearData();
  if (checkObject(data)) {

    setTimeout(function(){
        // $("#topAccount_searches_table").siblings(".loaderOverlay").hide();
        // $("#topAccount_searches_table").siblings(".errorOverlay").hide();
        $("#topAccount_searches_table").parents('.col-xs-12').find(".loaderOverlay").hide();
        $("#topAccount_searches_table").parents('.col-xs-12').find(".errorOverlay").hide();
      }, 1000);

    //console.log("ttttttttttt",data);
    var old_offset = offset;
    offset = offset + data.length;
    var html = createTable(data , 'topAccount_searches_table', old_offset);
    //console.log(html);
    console.log("++++",old_offset);


    if (old_offset <= 0) {
        $('#topAccount_searches_table').html(html);
    } else {

       $('#topAccount_searches_table').append(html);

    }
  } else {

      if (offset>0) {
      $('.dataOver').show();
    }
      setTimeout(function(){
              // $("#topAccount_searches_table").siblings(".loaderOverlay").hide();
              $("#topAccount_searches_table").parents('.col-xs-12').find(".loaderOverlay").hide();
              if (offset<=0) {
                $('#topAccount_searches_table').html("");
                // $("#topAccount_searches_table").siblings(".errorOverlay").show();
                $("#topAccount_searches_table").parents('.col-xs-12').find(".errorOverlay").show();
              }
            } , 1000);
  }
}

function submitFilters() {
    var filter = {
      "fromDate":'',
      "toDate":'',
      "socketId":"",
      "limit":20,
      "offset":offset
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


  socket.on('send_topaccount_dashboard',function(data){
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
