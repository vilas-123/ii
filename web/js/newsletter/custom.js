var offset = 0;
var limit  = 10;
var prev_offset = 0;
var socket;

$(document).ready(function(){
  // $('#example').DataTable();


var protocol = getProtocol();

var hdn_element = $("#host_port");


var host = hdn_element.attr("data-host");

var port = hdn_element.attr("data-port");

if (host && port) {
  // TODO: add error msg here
}
try {
    socket = io.connect(host + ":"+ port,{transports:['websocket']});
} catch (e) {
  // TODO: handle error;
}
  $(document).on('click','.prev_btn' ,function(e){
  e.preventDefault();
  if ($(this).css('cursor') == "not-allowed") {
      return;
  }
  if (prev_offest >= limit){
      offest = prev_offest - limit;
      callForNewsletterList();
  }
});

$(document).on('click','.next_btn' ,function(e){
  e.preventDefault();
  if ($(this).css('cursor') == "not-allowed") {

      return;
  }
      callForNewsletterList();
});


$(document).on('click',"#search_chat",function(e){
        e.preventDefault();
          offset = 0;
        callForNewsletterList();

    });


  var citynames = new Bloodhound({
    datumTokenizer: Bloodhound.tokenizers.obj.whitespace('name'),
    queryTokenizer: Bloodhound.tokenizers.whitespace,
    prefetch: {
    url: 'assets/citynames.json',
      filter: function(list) {
        return $.map(list, function(cityname) {
          return { name: cityname }; });
      }
    }
  });
  citynames.initialize();

  $('#autoComplete_user').tagsinput({
      typeaheadjs: {
      name: 'citynames',
      displayKey: 'name',
      valueKey: 'name',
      source: citynames.ttAdapter()
      }
  });

  $('#autoComplete_Company').tagsinput({
      typeaheadjs: {
      name: 'citynames',
      displayKey: 'name',
      valueKey: 'name',
      source: citynames.ttAdapter()
      }
  });
  socket.on("connect",function(){
      callForNewsletterList();
  });
  socket.on("newsletter_list", function(data){
    console.log("lllllllll",data);
     createTable(data);
  });
});


/*
* get newsletter list
* params --
* return data object
*/
  function callForNewsletterList(){
      var search_txt = $("#search_chat_txt").val() ? $("#search_chat_txt").val() : "";
       socket.emit('get_newsletter',{ "name":search_txt,'limit':limit, 'offset':offset, timezone:getTimeZone()});
  }

  /*
  * check object
  * params object
  * return boolean
  */
  function checkObject(object){
      if(object){
        if(object instanceof Array) {
              return object.length > 0 ? true : false;
          }
          else if(object instanceof Object){
            return $.isEmptyObject(object) ? false : true;
          }
      } else {

          return false;
      }
    }

    /*
    * this function find outs current protocol
    * params --
    * return protocol
    */
    function getProtocol(){
      return window.location.protocol;
    }

    /*
    * this function gets clients timezone
    * params --
    * return timezone
    */
    function getTimeZone(){
      return jstz.determine().name();
    }




    /*
    * format time for local timezone
    */
    function getFormattedDate(tstamp){

      var dte = new Date(tstamp).toLocaleString(undefined, {
    	   day: 'numeric',
    	   month: 'numeric',
    	   year: 'numeric',
    	   hour: '2-digit',
    	   minute: '2-digit',
         hour12: true
       });
       return dte;
    }

    /*
    *  create html table
    */

    function createTable(data){

      if (checkObject(data) && checkObject(data.data)) {
        var sr_no = offset + 1;
        prev_offset = offset;
        var html = '';
        var data_length = data.data.length;
        offset = offset + data_length;
        if (offset >= data.count) {
            console.log("hererere");
            $('.next_btn').css('cursor', 'not-allowed');
        } else {
          $('.next_btn').css('cursor', 'pointer');
        }

        if (prev_offset == 0) {
            $('.prev_btn').css('cursor', 'not-allowed');
        } else {
          $('.prev_btn').css('cursor', 'pointer');
        }
          for (var i = 0; i < data_length; i++) {

            html += '<tr>';
                html += '<td>'+sr_no+'</td>';
                html += '<td>'+data.data[i].name+'</td>';
                html += '<td>'+data.data[i].createdOn+'</td>';
                html += '<td>'+data.data[i].updatedOn+'</td>';
                html += '<td><ul class="survey_action">';
                var status = '';
                if (data.data[i].status == "publish") {
                    status = 'checked';
                }
                html += '<li><label class="switch"><input type="checkbox" '+status+' class="status_btn" data-on="Enabled" data-off="Disabled" data-id='+data.data[i].id+'><span class="slider round"></span></label></li>';
                html += '<li><a href="javascript:void(0)" class="btn delete" data-id='+data.data[i].id+' ><i class="fa fa-trash"></i> Delete</a></li>';
                html += '<li><a href="javascript:void(0)" class="btn edit" data-id='+data.data[i].id+' ><i class="fa fa-edit"></i>Edit</a></li>';
                html += '<li><a href="javascript:void(0)" data-toggle="modal" data-id='+data.data[i].id+' data-target="#news_view" class="btn publish"><i class="fa fa-eye"></i>View</a></li>';
                html += '</ul></td>';
            html += '</tr>';
            sr_no = sr_no +1;
          }
          $('#newsletter_body').html(html);
      } else {
        $('#newsletter_body').html("");
      }
    }
