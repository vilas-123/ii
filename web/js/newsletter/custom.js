var offset = 0;
var limit  = 10;
var prev_offset = 0;
var news_offset = 0;
var limit  = 10;
var news_prev_offset = 0;
var socket;
var default_image = "/images/newsletter/news.jpg";
var timezone_option = '';


  var companyData = new Bloodhound({
      datumTokenizer: Bloodhound.tokenizers.whitespace,
      queryTokenizer: Bloodhound.tokenizers.whitespace,
      //prefetch: '../companieslist.json',
      remote:{
         wildcard: '%QUERY',
        url: 'http://35.230.19.148:7054/autocompletecompany?query=%QUERY',  //'%QUERY' Will be the user input value instead of
        filter: function(resp){ //The server may not be directly to the JSON array method returns the search results. If not specified, the search results in a path in JSON.
          return resp;
        }
      }

  });
  companyData.initialize();
  var userData = new Bloodhound({
      datumTokenizer: Bloodhound.tokenizers.whitespace,
      queryTokenizer: Bloodhound.tokenizers.whitespace,
      //prefetch: '../companieslist.json',
      remote:{
         wildcard: '%QUERY',
        url: 'http://35.230.19.148:7054/autocompleteuser?query=%QUERY',  //'%QUERY' Will be the user input value instead of
        filter: function(resp){ //The server may not be directly to the JSON array method returns the search results. If not specified, the search results in a path in JSON.
          return resp;
        }
      }

  });
  userData.initialize();
  $('#autoComplete_user').tagsinput({

    itemValue: 'emailid',
  itemText: 'emailid',
  typeaheadjs: {
    name: 'citynames',
    displayKey: 'emailid',
    highlight: true,
    minlength: 3,
    source: userData.ttAdapter()
  },
    freeInput: false
  });
  $('#autoComplete_Company').tagsinput({
    itemValue: 'id',
    itemText: 'company_name',
    typeaheadjs: {
      name: 'citynames',
      displayKey: 'company_name',
      highlight: true,
      minlength: 3,
      source: companyData.ttAdapter()
    },
    freeInput: false
  });

/*
* this function selects tags in tags input
* params value and selector of tags input
* return none
*/
function addtags(data, selector)
{
    $(selector).tagsinput("add", data);
}

/*
* this function reads file from url and creates review
* params none
* return none
*/

function readURL(input , id) {
     if (input.files && input.files[0]) {
         var reader = new FileReader();

         reader.onload = function (e) {
             $('#'+id ).attr('src', e.target.result);
         }

         reader.readAsDataURL(input.files[0]);
     }
}


 /*
 * this function reset news form
 * params none
 * return none
 */
function resetForm(){
  $("#news_form")[0].reset();
  $('.newsletter-submit').attr("data-id","")
  $("#time").val("");
  $("#title").val("");  
  $('#autoComplete_Company').tagsinput('removeAll');
  $('#autoComplete_user').tagsinput('removeAll');
}
function resetForm_newsletter_form(){  
  $("#newsletter_form")[0].reset();
  $("#newsletter_form").formValidation('resetForm', true);
  $('.newsletter-submit').attr("data-id","")  
  $("#title").val("");
  $("#time").val("");
  $("#timeZone").val("");
  $("#frequency").val("");
  $('#day_container').hide();
  $('#date_container').hide();
  $("#frequency_day").val("weekly_Monday");
  $("#frequency_date").val("monthly_1");
  // $('#autoComplete_Company').tagsinput('removeAll');
  // $('#autoComplete_user').tagsinput('removeAll'); 
}

/*
* this function reset news form
* params none
* return none
*/
function resetNewsForm(){
  $("#news_form")[0].reset();;
  $('#news-submit').attr("data-id","");
  $("#news_img").prop("src",default_image);
  // $('.newsletterHeading').text("Newletter Title");
  // $('.newsletterHeading').attr("data-newsletterId", "");
  $("#news_form_container").hide();
  $("#news_list_container_div").show();

}

/*
* this function sets selsted news data
* params news id
* return none
*/
function setSelectedNews(id){
    var list = getSelectedNews();
    if (checkObject(list)) {
        if (list.indexOf(id) !== -1) {

        } else {
          list.push(id);
        }
    } else {
      var list = [id];
    }
    localStorage.setItem("news_list",JSON.stringify(list));
}


/*
* this function sets selsted news data
* params news id
* return none
*/
function removeSelectedNews(id){
    var list = getSelectedNews();
    if (checkObject(list)) {
        if (list.indexOf(id) !== -1) {
            list.splice(list.indexOf(id), 1);
        } else {
          //list.push(id);
        }
        localStorage.setItem("news_list",JSON.stringify(list));
    }

}

/*
* this function sets selsted news data
* params news id
* return none
*/
function getSelectedNews(){
    var final_list = [];
    var list = localStorage.getItem("news_list");
    if (list) {
        final_list = JSON.parse(list);
    }
    return final_list;
}

/*
* this function shows selcted news data
* params news id
* return none
*/
function showSelectedCount(){
  var news_list  = getSelectedNews();

  if (news_list) {
      // for (var i = 0; i < news_list.length; i++) {

        $(".select_news").each(function(){
            if ($.inArray($(this).attr("data-id"),news_list) !== -1) {
                $(this).addClass("selected");
            }
        });
      // }
      $(".selected_no-of_newslettes").html('Selected News (<b>'+news_list.length+'</b>)');
      if (news_list.length > 0) {
        $(".preview_news").show();
      } else {
        $(".preview_news").hide();
      }
  } else {
    $(".selected_no-of_newslettes").html();
    $(".preview_news").hide();
  }
}

function dateLoop() {
    var text = "";
    var i;
    for (i = 1; i < 31; i++) {
        text += '<OPTION value="monthly_'+i+'">' + i + '</OPTION>';
    }
    // console.log("text: ", text);
    $('#frequency_date').append($(text));
  }

$(document).ready(function(){
  // $('#example').DataTable();
  dateLoop();
  //$('#myModal').modal({ keyboard: false });
  resetForm();
  resetNewsForm();
  resetForm_newsletter_form();

  localStorage.removeItem("news_list");
  $('#news_view').on('show.bs.modal', function (e) {
  var $invoker = $(e.relatedTarget);
  $('#news_msg').html("");
  $('#search_chat_txt_news').html("");
  news_offset = 0;
  news_prev_offset = 0;
  //localStorage.removeItem("news_list");
  manageLoader('news_view', 'show');
  var id = $invoker.attr("data-id");
  var name = $invoker.attr("data-name");
   console.log($invoker);
  if ($($invoker).hasClass("disabled-btn")) {
      e.preventDefault();
      e.stopPropagation();
  } else {
    console.log("idddd",  id);

    if (id) {
      $('.newsletterHeading').text(name);
      $('.newsletterHeading').attr("data-newsletterId", id);
       callForNewsList();

    }
  }

});

$(document).on('change', '#frequency',function(){
  var selectedVal = $('#frequency').val();
  // alert('asdf',selectedVal);
  if(selectedVal == 'weekly'){
    $('#day_container').show();
    $('#date_container').hide();
  }else if(selectedVal == 'monthly'){
    $('#day_container').hide();
    $('#date_container').show();
  }else{
    $('#date_container').hide();
    $('#day_container').hide();
  }
});


// $(document).on('change', '#timeZone',function(){
//   var gmtAdjustment = $('option:selected', this).attr('gmtAdjustment');
//   timezone_option = gmtAdjustment.replace('GMT','').replace(':','');
//    console.log("+++++++++++++++", timezone_option);
// });


  $('#myModal').on('hide.bs.modal', function (e) {
      ///console.log("=============");
      var $invoker = $(e.relatedTarget);

          resetForm();

  });
  $('#myModal').on('show.bs.modal', function (e) {
      ///console.log("=============");
      var $invoker = $(e.relatedTarget);
      if ($($invoker).hasClass("addNewsletter")) {
          resetForm_newsletter_form();
      }
      // resetForm();
  });
  $('#news_view').on('hide.bs.modal', function (e) {
      // console.log("=============");
      resetNewsForm();
      $('.newsletterHeading').text("Newletter Title");
      $('.newsletterHeading').attr("data-newsletterId", "");
      $(".category_btn").each(function(){
          $(this).removeClass("selected");
      });
      localStorage.removeItem("news_list");
  });
  $('#preview_modal').on('hide.bs.modal', function (e) {
      // console.log("=============");
      // resetNewsForm();
      // localStorage.removeItem("news_list");
      var id = $(this).attr("data-newsletterId");
      var name = $(this).attr("data-category");
      //news_offset = 0;
      //news_prev_offset = 0;
       
 
    //console.log("idddd",  id);

    if (id && name) {
       manageLoader('news_view', 'show');
      $('.newsletterHeading').text(name);
      $('.newsletterHeading').attr("data-newsletterId", id);
      $('#news_view').modal({backdrop: 'static', keyboard: false});
       callForNewsList();
    }

  });


var protocol = getProtocol();

var hdn_element = $("#host_port");


var host = hdn_element.attr("data-host");

var port = hdn_element.attr("data-port");

if (host && port) {
  // TODO: add error msg here
}
try {
    // serverUrl = "http://35.230.19.148:8054";
    // serverUrl = "http://192.168.1.122:8054";
    socket = io.connect(host+":"+port,{transports:['websocket']});
    // socket = io.connect(serverUrl,{transports:['websocket']});
} catch (e) {
  // TODO: handle error;
}
  $(document).on('click','.prev_btn' ,function(e){
    e.preventDefault();
    if ($(this).css('cursor') == "not-allowed") {
        return;
    }
    // console.log("jsagfkjasgfsdgfhsdgf",prev_offset, limit);
    if (prev_offset >= limit){
        offset = prev_offset - limit;
        callForNewsletterList();
    }
  });

  $(document).on('click','.prev_btn_news' ,function(e){
    e.preventDefault();
    if ($(this).css('cursor') == "not-allowed") {
        return;
    }
    // console.log("jsagfkjasgfsdgfhsdgf",prev_offset, limit);
    if (news_prev_offset >= limit){
        news_offset = news_prev_offset - limit;
        callForNewsList();
    }
  });
var siofu = new SocketIOFileUpload(socket);
//document.getElementById("news-submit").addEventListener("click", siofu.prompt, false);

// siofu.listenOnSubmit(document.getElementById("news-submit"), document.getElementById("news_image"));
$(document).on('click','.next_btn' ,function(e){
  e.preventDefault();
  if ($(this).css('cursor') == "not-allowed") {
      return;
  }
  callForNewsletterList();
});


$(document).on('click','.next_btn_news' ,function(e){
  e.preventDefault();
  if ($(this).css('cursor') == "not-allowed") {

      return;
  }
      callForNewsList();
});

$(document).on("click",".news_edit",function(e){
  e.preventDefault();
  var id = $(this).attr("data-id");
  if(id){
    var heading = $("#heading_"+id).text();
    var image = $("#news_img_"+id).prop("src");
    var description = $("#description_"+id).text();
    var link = $("#news_link_data_"+id).text();
    if (heading) {
      $('#news_heading').val(heading);
      $('#news_description').val(description);
      $('#news_img').prop("src", image);
      $("#news_link").val(link);
      $('#news-submit').attr("data-id", id);
      $("#news_list_container_div").hide();
      $("#news_form_container").show();

    }
  }

});

$(document).on("click",".add_news_btn", function(){
    resetNewsForm();
    $("#news_list_container_div").hide();
    $("#news_form_container").show();
});

$(document).on('submit','#news_form', function(e){
    e.preventDefault();
    // e.stopPropagation();
    // console.log("submitted");
    var heading = $('#news_heading').val();
    var description = $('#news_description').val();
    //$('#news_img').prop("src", image);
    var id =   $('#news-submit').attr("data-id") ? $('#news-submit').attr("data-id") : "";
    var link  = $("#news_link").val();
    // console.log("link", link);
    // console.log("file value", );
    var category =  getSelectedCategory() ? getSelectedCategory() : "";
    var newsletter_id = $('.newsletterHeading').attr("data-newsletterId");
    if (heading && description && $("#news_image").val()) {
      siofu.addEventListener("start", function(event){
        event.file.meta.news_link = link;
        event.file.meta.heading = heading;
        event.file.meta.description = description;
        event.file.meta.id = id;
        event.file.meta.category = category;
        event.file.meta.newsletter_id = parseInt(newsletter_id);
          //console.log("here", event.file);
        // event.file.meta.link = link;
      });
      if (document.getElementById('news_image').files && document.getElementById('news_image').files[0]) {
            var files = document.getElementById('news_image').files[0];
            // console.log("files", [files]);
            siofu.submitFiles([files]);
            resetNewsForm();
             $('#search_chat_txt_news').html("");
              news_offset = 0;
              news_prev_offset = 0;
            // callForNewsList();

      } else {
        resetNewsForm();
         $('#search_chat_txt_news').html("");
          news_offset = 0;
          news_prev_offset = 0;
        // callForNewsList();

      }
    } else {
        var image_url = default_image;
        console.log("===============",{heading : heading, description:description, id:id, link:link, "operation" : "add_edit_news", newsletter_id: newsletter_id, category: category, image_url:image_url});
        socket.emit("save_news", {heading : heading, description:description, id:id, link:link, "operation" : "add_edit_news", newsletter_id: parseInt(newsletter_id), category: category, image_url:image_url});
        resetNewsForm();
         $('#search_chat_txt_news').html("");
          news_offset = 0;
          news_prev_offset = 0;
        // callForNewsList();
    }

// return true;

});

$(document).on("click", '.edit_news_img', function(){
       $('#news_image').click();

});

$(document).on("click", ".category_btn", function(e){
  e.preventDefault();
  if ($(this).hasClass("selected")) {
     return;
  }
  news_offset = 0;
  news_prev_offset = 0;
           //$('#search_chat_txt_news').html("");

  $(".category_btn").removeClass("selected");
  $(this).addClass("selected");
  resetNewsForm();
  callForNewsList();
});

$(document).on("change","#news_image", function(e){

      readURL(this, "news_img");
});

$(document).on("click","#news_cancel", function(){
    resetNewsForm();
});

$(document).on('submit','#newsletter_form', function(e){
  e.preventDefault();
  console.log("submitted");
  var id =  $('.newsletter-submit').attr("data-id");
  var title = $("#title").val();
  var time = $("#time").val();
  var timeZone = $("#timeZone").val();
  var timeZoneID = $("#timeZone option:selected").attr('timeZoneId');
  var frequency = $("#frequency").val();
  var frqncy_day = $("#frequency_day").val();
  var frqncy_date = $("#frequency_date").val();
  var company_list = $("#autoComplete_Company").tagsinput('items');
  var user_list = $("#autoComplete_user").tagsinput('items');
  console.log(company_list);
  console.log(timeZoneID);
  if (title && time && company_list && user_list && timeZone && frequency && timeZoneID && company_list && user_list && checkObject(company_list) && checkObject(user_list)) {
    console.log("0000000000000000");

    if(frequency == 'weekly'){
      frequency = frqncy_day;
    }else if(frequency == 'monthly'){
      frequency = frqncy_date;
    }
      var send_data = {title : title, time: time, company_list: company_list, user_list: user_list, timezone: timeZone, frequency: frequency, timeZoneID:timeZoneID}
      // var send_data = {title : title, time: time, company_list: company_list, user_list: user_list}
      if (id) {
        send_data['flag'] = "update";
        send_data['id'] = parseInt(id);
        socket.emit("update_newsletter", send_data);
      } else {
        socket.emit("set_newsletter", send_data);
      }
      console.log('send_data:', send_data);
      resetForm_newsletter_form();
      $('#myModal').modal("hide");
  }
});

$(document).on('click','.delete', function(e){
    e.preventDefault();
    console.log($(this).attr('data-id'));
    var id = $(this).attr('data-id');
    if (id) {
      socket.emit("update_newsletter", {"flag":"delete", "id":id});
    }
});

$(document).on("click",".preview_news", function(){
    var news_list = getSelectedNews();
    if (checkObject(news_list)) {
      var newsletter_id = $('.newsletterHeading').attr("data-newsletterId");
      var category = getSelectedCategory() ? getSelectedCategory() : "";

      // console.log("hererererer");

      $("#news_view").modal("hide");
      // // store new list for
      // for (var i = 0; i < news_list.length; i++) {
      //   setSelectedNews(news_list[i]);
      // }
      manageLoader("preview_modal", 'show');
      $("#preview_modal").modal({backdrop: 'static', keyboard: false});
      socket.emit("preview_newsletter", {"operation":"preview_newsletter", "newsletter_id":parseInt(newsletter_id), "category":category, "news_ids":news_list});
    }
    // $("#preview_modal").modal("show");
});

$(document).on('click',".select_news",function(e){
    var id = $(this).attr("data-id");
    // console.log("==========================", id);
    if (id) {
      if($(this).hasClass("selected")){
          removeSelectedNews(id);
          $(this).removeClass("selected");
      } else {
          // console.log("----------------");
          $(this).addClass("selected");
          setSelectedNews(id);
      }
      showSelectedCount();

    }
});

  $(document).on('click',"#search_chat",function(e){
        e.preventDefault();
          offset = 0;
          prev_offset = 0;
        callForNewsletterList();


  });
  $(document).on('click',"#clear_chat",function(e){    
          offset = 0;
          prev_offset = 0;
          $('#search_chat_txt').val('');
        callForNewsletterList();  
        $(this).hide();      
  });

  $('#search_chat_txt').on('keypress',function(event) {
        var keycode = event.keyCode || event.which;
        if(keycode == '13') {
          offset = 0;
          prev_offset = 0;
          callForNewsletterList();
        }else if($('#search_chat_txt').val() && keycode !== '13'){
          $('#clear_chat').show();
          console.log("keyPressssssss");
        }
    });


  $(document).on('click',"#search_chat_news",function(e){
            e.preventDefault();
            news_offset = 0;
            news_prev_offset = 0;
            callForNewsList();

  });

  $(document).on('click',"#clear_chat_news",function(e){    
      news_offset = 0;
      news_prev_offset = 0;
      callForNewsList();
      $('#search_chat_txt_news').val('') ;
      $(this).hide();      
  }); 

  $('#search_chat_txt_news').on('keypress',function(event) {
        var keycode = event.keyCode || event.which;
        if(keycode == '13') {
            news_offset = 0;
            news_prev_offset = 0;
            callForNewsList();
        }else if($('#search_chat_txt_news').val() && keycode !== '13'){
          $('#clear_chat_news').show();
          console.log("keyPressssssss");
        }
    });

  $(document).on('click',".edit",function(e){
      console.log("her rererer");
      e.preventDefault();
      $("#newsletter_form").formValidation('resetForm', true);
      var id = $(this).attr('data-id');
      if (id) {
          socket.emit("get_news_by_id", {id:parseInt(id)});
      }

  });

  // $(document).on('click',".publish",function(e){
  //     console.log($(this).hasClass("disabled-btn"));
  //     if ($(this).hasClass("disabled-btn")) {
  //         // e.preventDefault();
  //         e.stopPropagation();
  //         return;
  //     } else {
  //         $('#news_view').modal("show");
  //     }
  // });

  $(document).on('click',"#preview_submit",function(e){
      e.preventDefault();
      // var news_list  = getSelectedNews();
      var newsletter_id = $('#preview_modal').attr("data-newsletterId");
      if (newsletter_id) {
          socket.emit("send_final_news",{newsletter_id:parseInt(newsletter_id)});
          localStorage.removeItem("news_list");
          $('#preview_modal').attr("data-newsletterId", "");
          $('#preview_modal').modal("hide");
      }
  });
  socket.on("connect",function(){
      offset = 0;
      prev_offset = 0;
      callForNewsletterList();
  });
  socket.on("newsletter_status", function(data){
      var id = data.newsletter_id;
      console.log("=============status",data);
      $("#manage_content_"+id).removeClass("disabled-btn");
      // TODO: add news letter name here in msg
      showAlert("content is avalable to newsletter", "success", "info_news_lists")
  });
  socket.on("newsletter_list", function(data){
    // console.log("lllllllll",data);
     createTable(data);
  });
  socket.on("news_list", function(data){
    console.log("in news list gdfsdfgsdfsdfhgdsfg", JSON.stringify(data));
    // hide loader on data
    manageLoader("news_view", "hide");
    manageLoader("preview_modal", 'hide');
    if (checkObject(data.category_list)) {
      createCategoryList(data.category_list);
    } 
    if (checkObject(data.news_data)) {
      var news_data = {"data":data.news_data, "count": data.count };
      // console.log(news_data);
      createNewsList(news_data);
        $('#news_msg').html("");
        showSelectedCount();
    } else {
        $('#news_list_container_div').html("");
        showAlert("No news found.", "info", "news_msg");
    }
    if (data.preview_newsletter) {

        createPreview(data.preview_newsletter);
        // store news list for regain newsletter status
        if (checkObject(data.news_ids)) {
          for (var i = 0; i < data.news_ids.length; i++) {
            setSelectedNews(data.news_ids[i]);
          }
        }
        if (data.newsletter_id) {
          $('#preview_modal').attr("data-newsletterId", data.newsletter_id)
        }
        if (data.category) {
          $('#preview_modal').attr("data-category", data.category)
        }

    }
  });
  socket.on("send_news_by_id", function(data){
      if (checkObject(data)) {
        console.log("data", data);
        $("#title").val(data.newsletter.name);
       $("#time").val(data.newsletter.time);
       
       //new added
       // $("#timeZone").val(data.newsletter.timezone);
       // $("#timeZone").val(data.newsletter.timeZoneID);
       $('#timeZone option[timeZoneId="' + data.newsletter.timeZoneID + '"]').prop('selected', true);
          
       if(data.newsletter.frequency){
        var frequency = data.newsletter.frequency;
        if(frequency.indexOf("_") !== -1){

          frequency = data.newsletter.frequency.split("_");
          if(frequency[0] && frequency[0] == 'weekly'){
            $("#frequency").val(frequency[0]);
            $('#day_container').show();
            $("#frequency_day").val(data.newsletter.frequency);
          }else if(frequency[0] && frequency[0] == 'monthly'){
            $("#frequency").val(frequency[0]);
            $('#date_container').show();
            $("#frequency_date").val(data.newsletter.frequency);
          }  

        }else{
          $("#frequency").val(data.newsletter.frequency);
        }
       }
        

      

       $('.newsletter-submit').attr("data-id", data.newsletter.id)
        if (checkObject(data.udata)) {
            for (var i = 0; i < data.udata.length; i++) {
              addtags(data.udata[i], "#autoComplete_user");
            }
        }
        if (checkObject(data.cdata)) {
            for (var i = 0; i < data.cdata.length; i++) {
              addtags(data.cdata[i], "#autoComplete_Company");
            }
        }
          $('#myModal').modal("show");
          $('.has-feedback').removeClass('has-success');
      }
  });



  socket.on("status_msg", function(data){
    // console.log("lllllllll",data);
    //  createTable(data)
    var type = data.type;
    var div = "info_news_list";
    switch (type) {
      case "insert":
            if (data.status) {
              // offset = 0;
              // socket.emit('get_newsletter',{ "name":"",'limit':limit, 'offset':0, timezone:getTimeZone()});
              showAlert("Newsletter created succesfully.", "success", div)
            } else {
              showAlert("Error in creation try again.", "error", div)
            }
        break;
        case "update":
              if (data.status) {
                // offset = 0;
                // socket.emit('get_newsletter',{ "name":"",'limit':limit, 'offset':0, timezone:getTimeZone()});
                showAlert("Newsletter updated succesfully.", "success", div)
              } else {
                showAlert("Error in updation try again.", "error", div)
              }
        break;
        case "delete":
              if (data.status) {
                // offset = 0;
                // socket.emit('get_newsletter',{ "name":"",'limit':limit, 'offset':0, timezone:getTimeZone()});
                showAlert("Newsletter deleted succesfully.", "success", div)
              } else {
                showAlert("Error in deletion try again.", "error", div)
              }
        break;
        case "news_insert":
            if (data.status) {
              showAlert("News added succesfully.", "success", "news_msg");
            } else {
              showAlert("News updated succesfully.", "success", "news_msg");
            }
            callForNewsList();
        break;

      default:

    }
    offset = 0;
    prev_offset = 0;
    socket.emit('get_newsletter',{ "name":"",'limit':limit, 'offset':0, timezone:getTimeZone()});
  });
});


/*
* get newsletter list
* params --
* return data object
*/
  function callForNewsletterList(){
    //console.log("called")
      var search_txt = $("#search_chat_txt").val() ? $("#search_chat_txt").val() : "";
       socket.emit('get_newsletter',{ "name":search_txt,'limit':limit, 'offset':offset, timezone:getTimeZone()});
  }

  /*
  * manage loader
  * params div_id, status = show,, hide
  * return none
  */
    function manageLoader(div, status){
      //console.log("called")
      var div_loader = $('#'+div).find('.loader');
      if (status == "show") {
        div_loader.show();
      } else {
        div_loader.hide();
      }
    }


  /*
  * get selected category
  * params --
  * return category name
  */
  function getSelectedCategory(){
      if ($(".news_category_filter").find(".selected")) {
        // console.log($(".news_category_filter").find(".selected").text());
        return $(".news_category_filter").find(".selected").text();
      }
      return "";
  }

  /*
  * get news list
  * params --
  * return data object
  */
    function callForNewsList(){

        var search_txt = $("#search_chat_txt_news").val() ? $("#search_chat_txt_news").val() : "";
        var category =  getSelectedCategory() ? getSelectedCategory() : "";
        var newsletter_id = $('.newsletterHeading').attr("data-newsletterId");
         console.log({ "name":search_txt,'limit':limit, 'offset':news_offset, newsletter_id: parseInt(newsletter_id), 'operation': "news_list", category: category});
         socket.emit('get_newslist',{ "name":search_txt,'limit':limit, 'offset':news_offset, newsletter_id: parseInt(newsletter_id), 'operation': "news_list", category: category});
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
    * this function creates alerts as per level
    * params msg type
    * return timezone
    */
    function showAlert(msg, type, div){
        var class_name = "";
        switch (type) {
            case "error":
            class_name = "alert-danger";
            break;
          case "warning":
            class_name = "alert-warning";
            break;
          case "info":
            class_name = "alert-info";
            break;
          case "success":
            class_name = "alert-success";
            break;
          default:

        }
        html = '<div class="alert '+class_name+' alert-dismissible" role="alert"><button type="button" class="close" data-dismiss="alert" aria-label="Close"><span aria-hidden="true">&times;</span></button>'+msg+'</div>'
        $('#'+div).html(html);
        if (type != "info") {
          setTimeout(function(){
              $('#'+div).html("");
          }, 5000);
        }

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

  function usersEmailIds(data){
    var uEmail = '';
    var i =0;
    if(checkObject(data)){
      for(var row in data){
        if(i == 0){
          if(data[row].emailid){
          uEmail += data[row].emailid;
        }
        }else if(i>0){
          if(data[row].emailid){
          uEmail += ', '+data[row].emailid;
        }
        }
        
        i++;
      }
    }

    return uEmail;
  }

    /*
    *  create html table
    */

    function createTable(data){

      if (checkObject(data) && checkObject(data.data)) {
        console.log("Newsletter_data", data);
        var sr_no = offset + 1;
        prev_offset = offset;
        var html = '';
        var data_length = data.data.length;
        offset = offset + data_length;
        if (offset >= data.count) {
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
                html += '<td>'+data.data[i].time+'</td>';
                $('.hiddenDiv').html(usersEmailIds(data.data[i].udata));
                if($('.hiddenDiv').height()>200){
                  html += '<td><div class="uEmail" style="height:200px;">'+usersEmailIds(data.data[i].udata)+'</div><a href="" class="moreMail">Read more..</a></td>';
                }else{
                  html += '<td><div class="uEmail">'+usersEmailIds(data.data[i].udata)+'</div></td>';
                }
                $('.hiddenDiv').html('');                
                html += '<td style="text-align:center;"><ul class="survey_action">';
                var status = '';
                var title = "click to manage content";
                if (data.data[i].status == "N") {
                    status = 'disabled-btn';
                    title = 'news crawling is in progress';
                }
                // html += '<li><label class="switch"><input type="checkbox" '+status+' class="status_btn" data-on="Enabled" data-off="Disabled" data-id='+data.data[i].id+'><span class="slider round"></span></label></li>';
                html += '<li><a class="btn delete" data-id='+data.data[i].id+' data-toggle="confirmation" ><i class="fa fa-trash"></i></a></li>';
                html += '<li><a class="btn edit" data-id="'+data.data[i].id+'" ><i class="fa fa-pencil"></i></a></li>';
                html += '<li><a data-toggle="modal"  data-keyboard="false" data-id="'+data.data[i].id+'" title="'+title+'"  data-name="'+data.data[i].name+'" id="manage_content_'+data.data[i].id+'" data-target="#news_view" class="btn publish '+status+'">Manage</a></li>';
                html += '</ul></td>';
            html += '</tr>';
            sr_no = sr_no +1;
          }
          $('#newsletter_body').html(html);
          $('[data-toggle=confirmation]').confirmation({
            rootSelector: '[data-toggle=confirmation]',
            // other options
          });
      } else {
        $('#newsletter_body').html("");
      }
    }

    /*
    * this function creates news list html
    * params data - newslist
    * return none
    */
    function createNewsList(data){
      var html = "";
      if (checkObject(data)) {
        // console.log(",,,,,,,,,,,,,,,",typeof data.count);
        // hide loader
        manageLoader("news_view", "hide");

        news_prev_offset = news_offset;
        var html = '';
        var data_length = data.data.length;
        news_offset = news_offset + data_length;
        if (news_offset >= data.count) {
          $('.next_btn_news').css('cursor', 'not-allowed');
        } else {
          $('.next_btn_news').css('cursor', 'pointer');
        }
        if (news_prev_offset == 0) {
          $('.prev_btn_news').css('cursor', 'not-allowed');
        } else {
          $('.prev_btn_news').css('cursor', 'pointer');
        }
        for (var i = 0; i < data.data.length; i++) {

          html += '<div class="news">';
            html += '<h3  id="heading_'+ data.data[i].news_id +'">'+data.data[i].headline+'</h3>';
            html += '<div class="publishedDate">Date: '+ data.data[i].date +'</div>';
            var image = data.data[i].company_domain ? data.data[i].company_domain : default_image;
            html += '<div class="news_img_container"><img src="'+image+'" class="news_img" id="news_img_'+data.data[i].news_id+'">';
            html += '</div>';
            var snippet = data.data[i].snippet ? data.data[i].snippet : "";
            html += '<p id="description_'+data.data[i].news_id+'">'+snippet+'</p>';
            html += '<div class="news_link"><a target="_blank" id="news_link_data_'+data.data[i].news_id+'">'+data.data[i].link+'</a></div>';
            html += '<div class="clear"></div>';
            html += '<div class="news_controls">';
              html += '<ul>';
                html += '<li><a  class="btn news_edit" title="edit news" id="edit_news_'+data.data[i].news_id+'" data-id="'+data.data[i].news_id+'" ><i class="fa fa-edit"></i></a></li>';
                html += '<li><a  class="btn select_news" title="select news" data-id="'+data.data[i].news_id+'"><i class="fa fa-check"></i></a></li>';
                html += '</ul>';
            html += '</div>';
          html += '</div>';
        }
        $("#news_list_container_div").html(html);

      }

    }

    /*
    * this function creates news category
    * params data - categorylist
    * return none
    */
    function createCategoryList(data){
      var html = "";
      if (checkObject(data)) {
        // console.log("============", data);
        html += '<ul>';
        var class_name = "";
        for (var i = 0; i < data.length; i++) {
            if (i==0) {
                class_name = "selected";
            } else {
                class_name = "";
            }
            html += '<li><a class="btn '+class_name+' category_btn" data-name="'+data[i]+'" >'+data[i]+'</a></li>';
        }
        html += '</ul>';
        $(".news_category_filter").html(html);
      }
    }

    /*
    * this function creates news preview
    * params data - categorylist
    * return none
    */
    function createPreview(data){
      if (data) {
        $("#news_preview").html(data);
      }
    }
