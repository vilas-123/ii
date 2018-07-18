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
        url: '/autocompletecompany?query=%QUERY',  //'%QUERY' Will be the user input value instead of
        filter: function(resp){ //The server may not be directly to the JSON array method returns the search results. If not specified, the search results in a path in JSON.
          return resp;
        }
      }
  });

  companyData.initialize();
  // console.log("++++++", companyData);
  var userData = new Bloodhound({
      datumTokenizer: Bloodhound.tokenizers.whitespace,
      queryTokenizer: Bloodhound.tokenizers.whitespace,
      //prefetch: '../companieslist.json',
      remote:{
         wildcard: '%QUERY',
        url: '/autocompleteuser?query=%QUERY',  //'%QUERY' Will be the user input value instead of
        filter: function(resp){ //The server may not be directly to the JSON array method returns the search results. If not specified, the search results in a path in JSON.
          return resp;
        }
      }

  });
 
  
  userData.initialize();
  $('#autoComplete_user').tagsinput({
    confirmKeys: [/*tab:*/9, /*space:*/32, /*left arrow:*/37, /*comma:*/188],
    pattern: "email",
    
    // itemValue: 'emailid',
  // itemText: 'emailid',
  typeaheadjs: {
    name: 'citynames',
    displayKey: 'emailid',
    valueKey: 'emailid',
    highlight: true,
    minlength: 3,
    source: userData.ttAdapter()
  },
    freeInput: true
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
  $("#news_form")[0].reset();
  $("#news_form").formValidation('resetForm', true);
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
    // console.log('list: ', list);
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

        $(".selectNews input[type='checkbox']").each(function(){
            if ($.inArray($(this).attr("data-id"),news_list) !== -1) {
                // $(this).addClass("selected");
                // console.log('+++++++++++++showSelectedCount');
                $(this).prop('checked', true);
                $(".preview_news").removeClass('disabled');
            }
        });
      // }
      $(".selected_no-of_newslettes").html('Selected News (<b>'+news_list.length+'</b>)');
      if (news_list.length > 0) {
        // $(".move_news").show();
        $(".preview_news").removeClass('disabled');
      } else {
        // console.log('added-disabled');
        $(".preview_news").addClass('disabled');
      }
  } else {
    $(".selected_no-of_newslettes").html();
    // $(".move_news").hide();
    // console.log('added-disabled');
   $(".preview_news").addClass('disabled');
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
  resetNewsForm();
  resetForm_newsletter_form();

  $(document).on('click','.page-link', function(e){    
    e.preventDefault();   
    if(!$(this).hasClass('next') && !$(this).hasClass('prev')){
      var dataNumber = $(this).html();
      if(typeof dataNumber !== typeof undefined && dataNumber !== false) {
        dataNumber = parseInt(dataNumber);
        offset = (dataNumber-1)*10;
        callForNewsletterList();
      }
    }    
  });
  
    $(document).on('click','.publish', function(e){
        $(this).find('.news_update_no').html('').hide();
        var dataToSend = {};
        dataToSend['news_id']= $(this).attr('data-id');
        socket.emit('setfreshcount_newsletter', dataToSend);
        
    });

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
   // console.log($invoker);
  if ($($invoker).hasClass("disabled-btn")) {
      e.preventDefault();
      e.stopPropagation();
  } else {
    // console.log("idddd",  id);
    if (id) {
      $('.newsletterHeading').text(name);
      $('.newsletterHeading').attr("data-newsletterId", id);
       callForNewsList();
    }    
  }

});



$(document).on('change','.switchCheck', function (event, state) {
    // alert('asdf');
    var newsletterId = $(this).attr('data-attr');
    var datatosend = {"newsletter_id":parseInt(newsletterId)};
    if($(this).is(':checked')) {
      // console.log('checked');
      $(this).parents('tr').removeClass('disabled-btn');      
      datatosend['status']= 'active';
      socket.emit('activeDeactive_newsletter', datatosend);
    }else {
      // console.log('un_checked');
      $(this).parents('tr').addClass('disabled-btn');      
      datatosend['status']= 'disable';
       //console.log('activeDeactive_newsletter', datatosend);
      socket.emit('activeDeactive_newsletter', datatosend);
    }
});  


$(document).on('click', '.move_news',function(){
  $(this).siblings('.category_dropdown_move').show();
});

$(document).on('mouseup', function(e){
  if(!$('.category_dropdown_move').is(e.target) && $('.category_dropdown_move').has(e.target).length === 0){
    $('.category_dropdown_move').hide();
  }  
});

$(document).on('click', '.moveToCategory',function(){
  dataToSend = {};
  //var newsId = $(this).parents('.news_content').find('h3').attr('id');
  //newsId = newsId.replace('heading_', ''); 
  dataToSend['newsletter_id'] = parseInt($('h4.newsletterHeading').attr('data-newsletterid'));
  dataToSend['categoryName'] = $(this).attr('data-name');
  dataToSend['newsId'] = $(this).parents('.news_content').find('h3').attr('id').replace('heading_', '');
  dataToSend['socket_id']= socket.id;
  //console.log('moveNews', dataToSend);
  socket.emit('moveNewsToCategory', dataToSend);
  $('.category_dropdown_move').hide();  
  $(this).parents('.news').remove();
});

$(document).on('click', '.noOFdata',function(){
  $('.dataContainer').hide();
  $(this).parent('.DataHolder').find('.dataContainer').show();
});

$(document).on('mouseup', function(e){
  if(!$('.dataContainer').is(e.target) && $('.dataContainer').has(e.target).length === 0){
    $('.dataContainer').hide();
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
          resetForm_newsletter_form();          
          $('#autoComplete_Company').tagsinput('removeAll');
          $('#autoComplete_user').tagsinput('removeAll');

  });
  $('#myModal').on('show.bs.modal', function (e) {
      ///console.log("=============");
      var $invoker = $(e.relatedTarget);
      if ($($invoker).hasClass("addNewsletter")) {
          resetForm_newsletter_form();
      }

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
      localStorage.removeItem("category_list");
  });
  $('#preview_modal').on('hide.bs.modal', function (e) {
      var id = $(this).attr("data-newsletterId");
      var name = $(this).attr("data-category");

    if (id && name) {
      // alert('asdf');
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
     socket = io.connect(host + ":" + port ,{transports:['websocket']});
    //socket = io.connect('http://35.230.19.148:8054' ,{transports:['websocket']});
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

$(document).on('click','.next_btn' ,function(e){
  e.preventDefault();
  if ($(this).css('cursor') == "not-allowed") {
      return;
  }
  callForNewsletterList();
});

$(document).on('click','.next' ,function(e){
  e.preventDefault();
  callForNewsletterList();
});

$(document).on('click','.prev' ,function(e){
  e.preventDefault();
    if ($(this).css('cursor') == "not-allowed") {
        return;
    }
    if (prev_offset >= limit){
        offset = prev_offset - limit;
        callForNewsletterList();
    }
});



$(document).on('click','.pagination_btn' ,function(e){
  e.preventDefault();
  var dataNumber = $(this).attr('datanumber');
  if (typeof dataNumber !== typeof undefined && dataNumber !== false) {
    dataNumber = parseInt(dataNumber);
    offset = (dataNumber-1)*10;
    callForNewsletterList();
  }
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
        //var image_url = default_image;
        var image_url = $('#news_img').prop("src");
        // console.log("===============",{heading : heading, description:description, id:id, link:link, "operation" : "add_edit_news", newsletter_id: newsletter_id, category: category, image_url:image_url});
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
  //console.log("submitted");
  var id =  $('.newsletter-submit').attr("data-id");
  var title = $("#title").val();
  var time = $("#time").val();
  var timeZone = $("#timeZone").val();
  var frequency = $("#frequency").val();
  var frqncy_day = $("#frequency_day").val();
  var frqncy_date = $("#frequency_date").val();
  var company_list = $("#autoComplete_Company").tagsinput('items');
  var user_list = $("#autoComplete_user").tagsinput('items');
  if (title && time && company_list && user_list && timeZone && frequency  && checkObject(company_list) && checkObject(user_list)) {
    // console.log("0000000000000000");

    if(frequency == 'weekly'){
      frequency = frqncy_day;
    }else if(frequency == 'monthly'){
      frequency = frqncy_date;
    }
      var send_data = {title : title, time: time, company_list: company_list, user_list: user_list, timezone: timeZone, frequency: frequency}
      // var send_data = {title : title, time: time, company_list: company_list, user_list: user_list}
      if (id) {
        send_data['flag'] = "update";
        send_data['id'] = parseInt(id);
        //console.log('+++++++++++++++++++++++++', send_data);
        socket.emit("update_newsletter", send_data);
      } else {
        //console.log('_______________________', send_data);
        socket.emit("set_newsletter", send_data);
      }
      // console.log('send_data:', send_data);
      resetForm_newsletter_form();
      $('#myModal').modal("hide");
  }
});

$(document).on('click','.delete', function(e){
    e.preventDefault();
    // console.log($(this).attr('data-id'));
    var id = $(this).attr('data-id');
    if (id) {
      socket.emit("update_newsletter", {"flag":"delete", "id":parseInt(id)});
    }
});

$(document).on("click",".preview_news:not(.disabled)", function(){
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

// $(document).on('click',".selectNews input[type='checkbox']",function(e){
//     var id = $(this).attr("data-id");
//     console.log("==========================", id);
//     if (id) {
//       if($(this).hasClass("selected")){
//           removeSelectedNews(id);
//           $(this).removeClass("selected");
//       } else {
//           // console.log("----------------");
//           $(this).addClass("selected");
//           setSelectedNews(id);
//       }
//       showSelectedCount();
//     }
// });

$(document).on('click',".selectNews input[type='checkbox']",function(e){
    var id = $(this).attr("data-id");
    // console.log("==========================", id);
    if (id) {
      if($(this).prop('checked') == true){
          setSelectedNews(id);
      } else {
          removeSelectedNews(id);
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
          // console.log("keyPressssssss");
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
          // console.log("keyPressssssss");
        }
    });

  $(document).on('click',".edit",function(e){
      e.preventDefault();
      $("#newsletter_form").formValidation('resetForm', true);
      var id = $(this).attr('data-id');
      if (id) {
          socket.emit("get_news_by_id", {id:parseInt(id)});
      }
  });


    $(document).on('click',".fetchNews",function(e){
      // console.log("her rererer");
      e.preventDefault();
      callForNewsList()
  });


    $(document).on('click',".fetchNews",function(e){
      e.preventDefault();
      var title = $('.newsletterHeading').html();
      var send_data ={};
      send_data['newsletter_id'] = parseInt($('h4.newsletterHeading').attr('data-newsletterid'));
      send_data['operation'] = 'create_update_newsletter';
      //console.log('+++++++++++++++++',send_data);
      socket.emit('get_newslist_refresh', send_data);
      $('.loader').show();
  });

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
       //console.log("=============status",data);
      $("#manage_content_"+id).removeClass("disabled-btn");
      $("#manage_content_"+id).attr("title","click to manage content");
      // TODO: add news letter name here in msg
      showAlert("content is avalable to newsletter", "success", "info_news_lists")
      if(data.news_letter_status.fresh_news_count){
        $('#manage_content_'+id).find('.news_update_no').show();
        $('#manage_content_'+id).find('.news_update_no').html(data.news_letter_status.fresh_news_count);
      }else{
        $('#manage_content_'+id).find('.news_update_no').hide();
      }
      
  });
  socket.on("newsletter_list", function(data){
     //console.log("lllllllll",data);
     createTable(data);
  });

  socket.on("news_list", function(data){
    // hide loader on data
    manageLoader("news_view", "hide");
    manageLoader("preview_modal", 'hide');
    if(data.count){
        var totalNews_html = 'Total news ('+data.count+')';
        $('#total_news').html(totalNews_html);
    }else{
      var totalNews_html = 'Total news (0)';
      $('#total_news').html(totalNews_html);
    }       

    if (checkObject(data.company_count)) {     
      createCompanyList(data.company_count);
    }else{
        $('.companies_info').html('');
    }    

    if (checkObject(data.category_count)) {  
      //console.log('WWWWWWWWWWWWWW',data.category_count);      
      createCategoryList(data.category_count);      
      localStorage.setItem('category_list', JSON.stringify(data.category_count));   
    }else{
        if (!checkObject(data.news_data) && !data.search_by){
            $('.category_container').html('');
        }      
    }

    if (checkObject(data.news_data)) {
      var news_data = {"data":data.news_data, "count": data.count, "crawled_timestamp": data.crawled_timestamp, "total_count":data.total_count};
      //console.log('TTTTTTTTTTTTTTTtt',news_data);
      createNewsList(news_data);
        $('#news_msg').html("");
        showSelectedCount();
        $('.loader').hide();
    } else {
        $('#news_list_container_div').html('<span id="news_msg" style="padding:0px; margin: 0px; min-height: 1px"></span>');
        showAlert("No news found.", "info", "news_msg");
        $('.loader').hide();
        $('#last_crawl').html('');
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
        // console.log("data", data);
        $("#title").val(data.newsletter.name);
       $("#time").val(data.newsletter.time);

       //new added
       $("#timeZone").val(data.newsletter.timezone);
       // $('#timeZone option[timeZoneId="' + data.newsletter.timeZoneID + '"]').prop('selected', true);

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
              addtags(data.udata[i].emailid, "#autoComplete_user");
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
        return $(".news_category_filter").find(".selected").find('.category_name').text();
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
         // console.log({ "name":search_txt,'limit':limit, 'offset':news_offset, newsletter_id: parseInt(newsletter_id), 'operation': "news_list", category: category});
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


  function usersEmailIds(data, flag){    
    if(flag == 'user'){
        
        var uEmail = '';
        var i =0;
        if(checkObject(data)){
          for(var row in data){
            if(i == 0){
              if(data[row].emailid){
              uEmail += data[row].emailid+'<br/>';
            }
            }else if(i>0){
              if(data[row].emailid){
              uEmail += data[row].emailid+'<br/>';
            }
            }
    
            i++;
          }
        }
    
        return uEmail;

    }else if(flag == 'company'){
        var uComapany = '';
        var i =0;
        if(checkObject(data)){
          for(var row in data){
            if(i == 0){
              if(data[row].company_name){
              uComapany += data[row].company_name+'<br/>';
            }
            }else if(i>0){
              if(data[row].company_name){
              uComapany += data[row].company_name+'<br/>';
            }
            }
    
            i++;
          }
        }
    
        return uComapany;    
    }
    
    
  }



// function paginationNumber(totalNewsletter){
//  var count = totalNewsletter/10;
//  var new_count = count.toString();
//  var ecllipseLI = '';
//  if(new_count.indexOf('.') !== -1){
//   // console.log('count:', count );
//   count = count+1;

//   if(count >3){
//     ecllipseLI = '<li><a class="btn">...</a></li>';
//     count = 3;
//   }
//  }else{

//  }

// var i = 0;
// $('ul.newsList').html('');
//  for(i=0; i<count; i++){
//   var f = i+1;
//   $('ul.newsList').append('<li><a href="javascript:void(0)" class="pagination_btn" dataNumber="'+f+'">'+f+'</a></li>');
//  }

//  if(ecllipseLI !== ''){
//     $('ul.newsList').append(ecllipseLI);
//   }

//  $('ul.newsList').append('<li><a href="#" class="next_btn"><i class="fa fa-caret-right"></i></a></li>');
//  $('ul.newsList').prepend('<li><a href="#" class="prev_btn"><i class="fa fa-caret-left"></i></a></li>');
  
//   var offsetNumber = offset /10;
//   // console.log('offset:', offset, 'offsetNumber: ', offsetNumber);
//   $('.pagination_btn').removeClass('active');
//   $('.pagination_btn[datanumber="'+offsetNumber+'"]').addClass('active'); 
// }



function paginationNumber(totalNewsletter){
 var count = totalNewsletter/10;
 var new_count = count.toString();
 var ecllipseLI = '';
 if(new_count.indexOf('.') !== -1){
  // console.log('count:', count );
  count = count+1;

  // if(count >3){
  //   ecllipseLI = '<li><a class="btn">...</a></li>';
  //   count = 3;
  // }
 }else{

 }

var i = 0;
$('ul.newsList').html('');
 // for(i=0; i<count; i++){
 //  var f = i+1;
 //  $('ul.newsList').append('<li><a href="javascript:void(0)" class="pagination_btn" dataNumber="'+f+'">'+f+'</a></li>');
 // }

 // if(ecllipseLI !== ''){
 //    $('ul.newsList').append(ecllipseLI);
 //  }

 $('ul.newsList').append('<li><a href="#" class="next_btn"><i class="fa fa-caret-right"></i></a></li>');
 $('ul.newsList').prepend('<li><a href="#" class="prev_btn"><i class="fa fa-caret-left"></i></a></li>');
  
  var offsetNumber = offset /10;
  // console.log('offset:', offset, 'offsetNumber: ', offsetNumber);
  // $('.pagination_btn').removeClass('active');
  // $('.pagination_btn[datanumber="'+offsetNumber+'"]').addClass('active'); 
}



  function checkFrequency(frequency){
    var html = '';
    if(frequency.indexOf('_') !== -1){
      var frequencyInfo = frequency.split('_');
      if(frequencyInfo[0] == 'monthly'){
        var monthDate = frequencyInfo[1];
        // console.log('monthDate: ', monthDate);      
        switch(monthDate) {
          case '1':
              html = frequencyInfo[1]+ 'st of every month';
              break;
          case '2':
              html = frequencyInfo[1]+ 'nd of every month';
              break;
          case '3':
              html = frequencyInfo[1]+ 'rd of every month';
              break;
          case '21':
              html = frequencyInfo[1]+ 'st of every month';
              break;
          case '22':
              html = frequencyInfo[1]+ 'nd of every month';
              break;
          case '23':
              html = frequencyInfo[1]+ 'rd of every month';
              break;
          case '31':
              html = frequencyInfo[1]+ 'st of every month';
              break;
          default:
               html = frequencyInfo[1]+ 'th of every month';
        }
      }else{
        html = frequencyInfo[1]+' of every week';
      }

    }else{
      if(frequency == 'daily'){
      html = 'Daily';    
    }else{
      html = 'One time'; 
    }
  }
    return html;
  }

  /*
  *convert timestamp to date month year format
  */
  function getdateFormat(timestamp, flag){
    var timestamp = parseInt(timestamp);
    var date = new Date(timestamp);        
    var minutes = date.getMinutes();
    var hours = date.getHours();
    var html = '';
   
    if(flag == 'lastCrawl'){
      html += hours+':'+ minutes+' ';
    }
    var dateName = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
    html += date.getDate(); 
    html += ' ';      
    html += dateName[date.getDay()];
    html += ' ';
    html += date.getFullYear();
       
    //console.log('++dateConverted: ',html);
    return html;    
  }



// function paginationNumber(totalNewsletter){
//  var count = totalNewsletter/10;
//  var new_count = count.toString();
//  var ecllipseLI = '';
//  if(new_count.indexOf('.') !== -1){
//   // console.log('count:', count );
//   count = count+1;

//   if(count >3){
//     ecllipseLI = '<li><a class="btn">...</a></li>';
//     count = 3;
//   }
//  }else{

//  }

// var i = 0;
// $('ul.newsList').html('');
//  for(i=0; i<count; i++){
//   var f = i+1;
//   $('ul.newsList').append('<li><a href="javascript:void(0)" class="pagination_btn" dataNumber="'+f+'">'+f+'</a></li>');
//  }

//  if(ecllipseLI !== ''){
//     $('ul.newsList').append(ecllipseLI);
//   }

//  $('ul.newsList').append('<li><a href="#" class="next_btn"><i class="fa fa-caret-right"></i></a></li>');
//  $('ul.newsList').prepend('<li><a href="#" class="prev_btn"><i class="fa fa-caret-left"></i></a></li>');
  
//   var offsetNumber = offset /10;
//   // console.log('offset:', offset, 'offsetNumber: ', offsetNumber);
//   $('.pagination_btn').removeClass('active');
//   $('.pagination_btn[datanumber="'+offsetNumber+'"]').addClass('active'); 
// }



function paginationNumber(totalNewsletter){
 var count = totalNewsletter/10;
 var new_count = count.toString();
 var ecllipseLI = '';
 if(new_count.indexOf('.') !== -1){
  // console.log('count:', count );
  count = count+1;

  // if(count >3){
  //   ecllipseLI = '<li><a class="btn">...</a></li>';
  //   count = 3;
  // }
 }else{

 }

var i = 0;
$('ul.newsList').html('');
 // for(i=0; i<count; i++){
 //  var f = i+1;
 //  $('ul.newsList').append('<li><a href="javascript:void(0)" class="pagination_btn" dataNumber="'+f+'">'+f+'</a></li>');
 // }

 // if(ecllipseLI !== ''){
 //    $('ul.newsList').append(ecllipseLI);
 //  }

 $('ul.newsList').append('<li><a href="#" class="next_btn"><i class="fa fa-caret-right"></i></a></li>');
 $('ul.newsList').prepend('<li><a href="#" class="prev_btn"><i class="fa fa-caret-left"></i></a></li>');
  
  var offsetNumber = offset /10;
  // console.log('offset:', offset, 'offsetNumber: ', offsetNumber);
  // $('.pagination_btn').removeClass('active');
  // $('.pagination_btn[datanumber="'+offsetNumber+'"]').addClass('active'); 
}



  function checkFrequency(frequency){
    var html = '';
    if(frequency.indexOf('_') !== -1){
      var frequencyInfo = frequency.split('_');
      if(frequencyInfo[0] == 'monthly'){
        var monthDate = frequencyInfo[1];
        // console.log('monthDate: ', monthDate);      
        switch(monthDate) {
          case '1':
              html = frequencyInfo[1]+ 'st of every month';
              break;
          case '2':
              html = frequencyInfo[1]+ 'nd of every month';
              break;
          case '3':
              html = frequencyInfo[1]+ 'rd of every month';
              break;
          case '21':
              html = frequencyInfo[1]+ 'st of every month';
              break;
          case '22':
              html = frequencyInfo[1]+ 'nd of every month';
              break;
          case '23':
              html = frequencyInfo[1]+ 'rd of every month';
              break;
          case '31':
              html = frequencyInfo[1]+ 'st of every month';
              break;
          default:
               html = frequencyInfo[1]+ 'th of every month';
        }
      }else{
        html = frequencyInfo[1]+' of every week';
      }

    }else{
      if(frequency == 'daily'){
      html = 'Daily';    
    }else{
      html = 'One time'; 
    }
  }
    return html;
  }

  /*
  *convert timestamp to date month year format
  */
  function getdateFormat(timestamp){
    // var timestamp = 1447804800000;
    var date = new Date(timestamp);  
    var html = '';
    var dateName = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
    html += date.getDate(); 
    html += ' ';  
    // var dateName = date.getDay(); 
    html += dateName[date.getDay()];
    html += ' ';
    html += date.getFullYear();
    return html;
    console.log('++dateConverted: ',html);
  }

    /*
    *  create html table
    */

    function createTable(data){
      if (checkObject(data) && checkObject(data.data)) {
        // console.log("Newsletter_data", data);
        var sr_no = offset + 1;
        prev_offset = offset;
        var currentPage = (offset/10) +1;
        var html = '';
        var data_length = data.data.length;
        var oldOffset = offset;
        var frequency = '';
        offset = offset + data_length;
        
        // console.log('offset: ', offset);
        if(data.count){
          var newsCount = oldOffset+'-'+offset+' of '+data.count;
          $('#newsCount').text(newsCount);
          paginationNumber(data.count);
        }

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
                var status = '';
                var newsletter_status = '';
                var title = "click to manage content";
                var toggle_status = '';
                if(data.data[i].activeStatus == 'N'){
                    toggle_status = 'disabled-btn';
                }else{
                    toggle_status = '';
                }
                if (data.data[i].status == "N") {
                    status = 'disabled-btn';                    
                    title = 'news crawling is in progress';
                }
                if (data.data[i].newsletter_status == "N") {
                  newsletter_status = 'disabled-btn';
                }      


                html += '<tr class="'+newsletter_status+ toggle_status+'">';
                html += '<td>'+sr_no+'</td>';                
                html += '<td>'+data.data[i].name+'</td>';
                
                if(data.data[i].last_notified_time){
                  html += '<td>'+getdateFormat(data.data[i].last_notified_time, 'last_sent')+'<span class="letterPreview" id="letterPreview"><i class="fa fa-eye"></i></span></td>';
                  }else{
                  html += '<td> - </td>';
                }                

                if(data.data[i].frequency){
                  frequency = data.data[i].frequency;
                  html += '<td>'+data.data[i].time+'<br/>'+checkFrequency(frequency)+'</td>';
                }else{
                  html += '<td>'+data.data[i].time+'</td>';
                }
                             
                if(checkObject(data.data[i].udata)){
                  html += '<td style="text-align:center;"><div class="DataHolder"><div class="noOFdata">'+data.data[i].udata.length+'</div><div class="dataIcon"><i class="fa fa-user"></i></div><div class="dataContainer">'+usersEmailIds(data.data[i].udata, 'user')+'</div></div></td>'                
                }

                 if(checkObject(data.data[i].cdata)){
                   html += '<td style="text-align:center;"><div class="DataHolder"><div class="noOFdata">'+data.data[i].cdata.length+'</div><div class="dataIcon"><i class="fa fa-building"></i></div><div class="dataContainer">'+usersEmailIds(data.data[i].cdata, 'company')+'</div></div></td>'                
                 }                                  
                                
                //html += '<td style="text-align:center;"><div class="DataHolder"><div class="noOFdata '+status+'">3</div><div class="dataIcon"><i class="fa fa-building"></i></div><div class="dataContainer"></div></div></td>'                
                $('.hiddenDiv').html('');
                html += '<td style="text-align:center;"><ul class="survey_action">';
                if(data.data[i].activeStatus == 'Y'){
                    html += '<li><label class="switch" ><input type="checkbox"  data-attr="'+data.data[i].id+'" class="switchCheck" checked><span class="slider round"></span></label></li>';
                }else {
                    html += '<li><label class="switch" ><input type="checkbox"  data-attr="'+data.data[i].id+'" class="switchCheck"><span class="slider round"></span></label></li>';
                }                          
                html += '<li><a class="btn delete" data-id='+data.data[i].id+' data-toggle="confirmation" ><i class="fa fa-trash"></i></a></li>';
                html += '<li><a class="btn edit" data-id="'+data.data[i].id+'" ><i class="fa fa-cog"></i></a></li>';
                if(data.data[i].fresh_news_count){
                  html += '<li><a data-toggle="modal"  data-keyboard="false" data-id="'+data.data[i].id+'" title="'+title+'"  data-name="'+data.data[i].name+'" id="manage_content_'+data.data[i].id+'" data-target="#news_view" class="btn publish '+status+'"><span>Content</span><span class="news_update_no">'+data.data[i].fresh_news_count+'</span></a></li>';
                }else{
                  html += '<li><a data-toggle="modal"  data-keyboard="false" data-id="'+data.data[i].id+'" title="'+title+'"  data-name="'+data.data[i].name+'" id="manage_content_'+data.data[i].id+'" data-target="#news_view" class="btn publish '+status+'"><span>Content</span><span class="news_update_no" style="display:none"></span></a></li>';
                }
                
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
        // console.log('currentPage: ', currentPage);
      $('.paginationNew').pagination({
        items: data.count,
        itemsOnPage: 10,
        cssStyle: 'light-theme',
        // selectOnClick: false
        currentPage: currentPage
      });

      // $('.pagination_btn').removeClass('active');
      // $('.pagination_btn[datanumber="'+offset+'"]').addClass('active');     

    }


    /*
    * this function creates company list html
    */
    function createCompanyList(data){
      html = '';
      if(checkObject(data)){
        html +='<ul><li>Companies: </li>';
        for(var row in data){                      
            html += '<li><a href="javascript:void(0)" class="comp_name">'+data[row].comp_name+' <span>('+data[row].news_count+')</span></a></li>';
        }
        html +='</ul>';
      }
      $('.companies_info').html(html);
    }

    /*
    * this function creates news list html
    * params data - newslist
    * return none
    */
    function createNewsList(data){
      var html = "";
      if (checkObject(data)) {
         //console.log(",,,,,,,,,,,,,,,",typeof data);
        // hide loader
        manageLoader("news_view", "hide");
        news_prev_offset = news_offset;
        var html = '';
        var data_length = data.data.length;
        var highlight = '';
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
          
          if(highlight == 'latest'){
            highlight = 'highlighted';
          }else{
            highlight = '';
          }
            html += '<span id="news_msg" style="padding:0px; margin: 0px; min-height: 1px"></span><div class="news '+highlight+'"><div class="checkbox selectNews"><input type="checkbox" data-id="'+data.data[i].news_id+'"></div><div class="news_content">';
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
              // html += '<li style="position:relative;"><a  class="btn move_news" title="move news" id="move_news_'+data.data[i].news_id+'" data-id="'+data.data[i].news_id+'" ><i class="fa fa-folder"></i></a><div class="category_dropdown_move"><ul><li><a class="moveToCategory" href="javascript:void(0)">category 01</a></li><li><a class="moveToCategory" href="javascript:void(0)">category 02</a></li></ul></div></li>';
              html += '<li style="position:relative;"><a  class="btn move_news" title="move news" id="move_news_'+data.data[i].news_id+'" data-id="'+data.data[i].news_id+'" ><i class="fa fa-folder"></i></a><div class="category_dropdown_move"></div></li>';
                // html += '<li><a  class="btn select_news" title="select news" data-id="'+data.data[i].news_id+'"><i class="fa fa-check"></i></a></li>';
              html += '</ul>';
            html += '</div>';
          html += '</div></div>';
        }
        $("#news_list_container_div").html(html);

        if(data.last_notified_time){
          var lst_notified_html = 'Last Crawl: '+data.last_notified_time;
          $('#last_crawl').html(lst_notified_html);
        }
        // if(data.total_news_count){
        //   var totalNews_html = 'Last Crawl: '+data.total_news_count;
        //   $('#total_news').html(totalNews_html);
        // }

        createCategoryListToMoveNews();
      }
    }

    function createCategoryList(data){
      var html = "";
      if (checkObject(data)) {
        // console.log("============", data);
        html += '<ul class="list-group">';
        var class_name = "";
        //for (var i = 0; i < data.length; i++) {
        //    if (i==0) {
        //        class_name = "selected";
        //    } else {
        //        class_name = "";
        //    }
        //    html += '<li class="list-group-item"><a class="'+class_name+' category_btn" data-name="'+data[i].comp_name+'" ><span class="category_name">'+data[i].comp_name+'</span><span class="category_no" style="float:right;">('+data[i].comp_news_count+')</span></a></li>';
        //    //html += '<li class="list-group-item"><a class="'+class_name+' category_btn" data-name="'+data[i]+'" ><span class="category_name">'+data[i]+'</span><span class="category_no" style="float:right;">(3)</span></a></li>';
        //}
        
        var i = 0;
        for (var row in data) {
          class_name = "";
            if (i==0) {
                class_name = "selected";
            } else {
                class_name = "";
            }
            // html += '<li class="list-group-item"><a class="'+class_name+' category_btn" data-name="'+data[i].comp_name+'" ><span class="category_name">'+data[i].comp_name+'</span><span class="category_no" style="float:right;">('+data[i].comp_news_count+')</span></a></li>';
            html += '<li class="list-group-item"><a class="'+class_name+' category_btn" data-name="'+data[i]+'" ><span class="category_name">'+data[i]+'</span><span class="category_no" style="float:right;">(3)</span></a></li>';
        }        
        html += '</ul>';       
        $(".category_container").html(html);

      }
    }

    /*
    * this function creates news category to move news 
    * params data - categorylist
    * return none
    */
    function createCategoryListToMoveNews(){
        console.log("============");
      var dataJson = localStorage.getItem('category_list');
          data = JSON.parse(dataJson);
      console.log('Move list', dataJson);
      var html = "";
      if (checkObject(data)){
        html += '<ul class="list-group">';
        var class_name = "";
        for (var i = 0; i < data.length; i++) {
            if (i==0) {
                class_name = "selected";
            } else {
                class_name = "";
            }
            html += '<li class=""><a class="'+class_name+' moveToCategory" data-name="'+data[i]+'" href="javascript:void(0)">'+data[i]+'</a></li>';

        }        
        html += '</ul>';       
        $(".category_dropdown_move").html(html);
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
