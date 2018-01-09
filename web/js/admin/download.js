
var offset = 0;

/*
* this function creates table for given data of to account searches
* params data object
* return none
*/

function setData(data){
  console.log("clearData");

  $("#fileDownloaded_table").parents('.col-xs-12').find(".loaderOverlay").show();
  clearData();
  // setTimeout(function(){$("#fileDownloaded_table").find(".loader").hide();}, 1000);
  console.log("downloadData", data);
  if (checkObject(data)) {

    setTimeout(function(){
        // $("#fileDownloaded_table").siblings(".loaderOverlay").hide();
        // $("#fileDownloaded_table").siblings(".errorOverlay").hide();

        $("#fileDownloaded_table").parents('.col-xs-12').find(".loaderOverlay").hide();
        $("#fileDownloaded_table").parents('.col-xs-12').find(".errorOverlay").hide();

      }, 1000);
    var old_offset = offset;
    offset = offset + data.length;
    var html = createTable(data, 'fileDownloaded_table', old_offset);
   // console.log(html);
   if (old_offset <= 0) {

        $('#fileDownloaded_table').html(html);
   } else {


      $('#fileDownloaded_table').append(html);
   }

  } else {

    if (offset>0) {
      $('.dataOver').show();
    }
    setTimeout(function(){

      // $("#fileDownloaded_table").siblings(".loaderOverlay").hide();
      $("#fileDownloaded_table").parents('.col-xs-12').find(".loaderOverlay").hide();
      //$('.dataOver').hide();

      if (offset<=0) {
          $("#fileDownloaded_table").html("");
          // $("#fileDownloaded_table").siblings(".errorOverlay").show();
          $("#fileDownloaded_table").parents('.col-xs-12').find(".errorOverlay").show();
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
    $("#fileDownloaded_table").find(".loader").show();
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


  socket.on('download_log',function(data){
      console.log("asdasdasdasdasd ",data);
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
