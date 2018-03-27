
var selected_tab_list = [];





function viewPdf(url, file_name, type){
  if (url) {

    try {
      $('#sharepoint_doc_preview').modal('show');
      // $(".logo_middle").addClass("logoTop")
      // var data_file = $(this).attr("data_file");
      // var url = '23Aug2016_Tata Steel_Stock Analysis Study.pdf';
      // set pageNum to select button
      $('.sel-ppt-btn').show();
      $('.sel-ppt-btn').attr('data-page',file_name);
      $('.sel-ppt-btn').attr('data-path',url);

      if (type == "normal") {
          $('.sel-ppt-btn').hide();
      }

      // The workerSrc property shall be specified.
      PDFJS.workerSrc = 'js/pdf.worker.js';
      $('#the-canvas').remove();

        $('.canvas_container').append("<canvas id='the-canvas'></canvas>");

      var pdfDoc = null,
        pageNum = 1,
        pageRendering = false,
        pageNumPending = null,
        scale = 0.90,
        canvas = document.getElementById('the-canvas');
        console.log(canvas);
        var ctx = canvas.getContext('2d');
        var renderTask;
        $('.pdf_loader').show();


        $('.pdfControls').hide();
        $('.canvas_container').hide();


      /**
      * Get page info from document, resize canvas accordingly, and render page.
      * @param num Page number.
      */
      function renderPage(num) {



      pageRendering = true;
      // Using promise to fetch the page
      pdfDoc.getPage(num).then(function(page) {
        $('.pdf_loader').hide();
        $('.pdfControls').show();
        $('.canvas_container').show();
        if(renderTask){
            renderTask.cancel();
        }

        var viewport = page.getViewport(scale);
        canvas.height = viewport.height;
        canvas.width = viewport.width;

        // Render PDF page into canvas context
        var renderContext = {
          canvasContext: ctx,
          viewport: viewport
        };
        renderTask = page.render(renderContext);

        // Wait for rendering to finish
        renderTask.promise.then(function() {
          pageRendering = false;
          if (pageNumPending !== null) {
            // New page rendering is pending
            renderPage(pageNumPending);
            pageNumPending = null;
          }
        });
      });

      // Update page counters
      document.getElementById('page_num').textContent = pageNum;
      // set pageNum to select button
      $('.sel-ppt-btn').attr('data-page-no',pageNum);
      }

      /**
      * If another page rendering in progress, waits until the rendering is
      * finised. Otherwise, executes rendering immediately.
      */
      function queueRenderPage(num) {
      if (pageRendering) {
        pageNumPending = num;
      } else {
        renderPage(num);
      }
      }

      /**
      * Displays previous page.
      */
      function onPrevPage() {
      if (pageNum <= 1) {
        return;
      }
      pageNum--;
      queueRenderPage(pageNum);
      }
      document.getElementById('prev').addEventListener('click', onPrevPage);

      /**
      * Displays next page.
      */
      function onNextPage() {
      if (pageNum >= pdfDoc.numPages) {
        return;
      }
      pageNum++;
      queueRenderPage(pageNum);

      }
      document.getElementById('next').addEventListener('click', onNextPage);

      /**
      * Asynchronously downloads PDF.
      */
      var main_url = url.split('#');
      var url2 = main_url[0];
      $('.download_current_Pdf').attr("file-name", url2);
      PDFJS.getDocument(url2).then(function(pdfDoc_) {
      pdfDoc = pdfDoc_;
      document.getElementById('page_count').textContent = pdfDoc.numPages;
      var highlight_pgno ;
      if (main_url && main_url[1]) {
          var pg_no = main_url[1].split("=");
          if (pg_no && pg_no[1]) {
              highlight_pgno = parseInt(pg_no[1]);
          }
      }

      // Initial/first page rendering
      if (highlight_pgno) {
          pageNum = highlight_pgno;
          renderPage(highlight_pgno);
      } else {
          renderPage(pageNum);
      }

      });
    } catch (e) {
        $('.pdf_loader').hide();
        $('.pdf_errorMessage').show();
        console.log("error in page rendring",e);
        // TODO: add error msg here
    }
  }
}




function create_sharepoint_list(data){
  var html = '' ;
  if (data){

    for(var row in data){
      html += '<li>';
        html += '<div class="keyWord">"'+data[row][0]+'"</div>';
        // html += '<div data-toggle="modal" data-target="#sharepoint_doc_preview" class="doc_iframe_open">'+data[row][1]+'</div>';
        html += data[row][1];
        html += '<br/><a href="'+data[row][2]+'" download class="doc_download"><i class="fa fa-download" aria-hidden="true"></i></a>'
       // html += '<div class="like-btn1" style="float:right; padding: 5px;"><a href="" class="up-btn" data-toggle="modal" data-target="#feedback_modal"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-toggle="modal" data-target="#feedback_modal"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div></li>';
	html += '</li>';
  }

    $('#sharepoint_doc_list').html(html);

  }
}



  function renderAddrList(data){
    //alert('asdfasd');
    var html;    
    if(data){
      for(var row in data) {        
        html += '<tr>';
        html += '<td>'+row+'</td>';
        html += '<td>'+data[row]+'</td>';
        html += '</tr>';
    }
    $('#addrs_list').modal('show'); 
    $('#city_adrr_list').html(html);
    }
    return false;    
  }

//HEAT MAP FUNCTIONS

function current_intent(data, div){
  var html = '';
  var i;
  if(data){
    if(checkObject(data.data.current_intent)){
      var data2 = data.data.current_intent;
      $(div+'.container_loader').hide();
      html += '<ol class="orderedList">';
      for(i = 0; i < data2.length; i++){
        
        html += '<li>'+data2[i]+'</li>';

        }
         html += '</ol>'

      }else{
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}

function createHeatMapList(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data.icp_products)){
      var data2 = data.data.icp_products;
      $(div+'.container_loader').hide();
      html += '<ol class="orderedList">';
      for(var row in data2){
        
        if(data2[row].highlight == 'True'){
          html += '<li class="highlighted">'+row+'<img src="images/goldStar.png" style="margin-right:3px;" /><br/><a href="'+data2[row].link+'" target="_blank" class="heatLinksStyle">'+data2[row].link_type+'</a></li>';
        }else{
          html += '<li>'+row+'<br/><a href="'+data2[row].link+'" target="_blank" class="heatLinksStyle">'+data2[row].link_type+'</a></li>';
        }

        }
         html += '</ol>'

      }else{
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}

  function heatMap_companyInfo(data){
  //alert('asdfa');
  if(data){
    if(data.company_name){
      $('#heat_company').text(data.company_name);
    }else{
      $('#heat_company').text('No data');
    }

    if(data.data.industry){
      $('#comp_type').text(data.data.industry);
    }else{
      $('#comp_type').text('No data');
    }

    if(data.data.hq_region){
      $('#region').text(data.data.hq_region);
    }else{
      $('#region').text('No data');
    }

    if(data.data.account_rtm){
      $('#rtm').text(data.data.account_rtm);
    }else{
      $('#rtm').text('No data');
    }

    if(data.data.global_footprint){
      $('#globalFootprint').text(data.data.global_footprint);
    }else{
      $('#globalFootprint').text('No data');
    }

    if(data.data.client_sites){
      $('#clientSiteStats').text(data.data.client_sites);
    }else{
      $('#clientSiteStats').text('No data');
    }

  }
}

// $(document).on('click', '.plusAccordian', function(){
//   var row = $(this).attr('data-attr');

//   if(data){
//     if(checkObject(data.data.shared_assets)){
//       var data2 = data.data.shared_assets[row];
//       html += '<ol>';
//       for(var row2 in data2){
//        html += '<li><a href="'+data2[row2]+'" target="_blank">'+row2+'</a></li>';
//       }
//       html += '</ol>';
//     }
//   }
//   $('#sharedAssets_products').html(html);
// })

function createSharedAssets(data, div){
  var html = '';
  if(data){
    if(checkObject(data.data.shared_assets)){
      var data2 = data.data.shared_assets;
      $(div+'.container_loader').hide();
      html += '<ol class="orderedList">';
      for(var row in data2){                         
          console.log("data2[row]", data2[row]);
          if(checkObject(data2[row])){
            var plusBtn = '<a href="javascript:void(0)" class="plusAccordian" data-attr="'+row+'" data-toggle="modal" data-target="#sharedAssetsModal">+</a>';
          }          
          html += '<li>'+row+plusBtn+'</li>';
        }
         html += '</ol>'

      }else{
     html = '<div class="dataNotFound">No data Found</div>';
    }
  }
  $(div).html(html);  
}




$(document).ready(function() {



    //   $(document).on('click','.doc_iframe_open', function(){
    //   var iframeLink = $(this).attr('data-link');
    //   console.log("+++", iframeLink);
    //   $('.iframe_wrapper').attr('src', iframeLink);
    // })

// var data = {
//                "edinburgh" : [ 
//                    "9-10 St Andrew Square, Edinburgh, EH2 2AF, Scotland, United Kingdom"
//                ],
//                "belfast" : [ 
//                    "Cromac St, Belfast, Northern Ireland, United Kingdom"
//                ],
//                "manchester airport" : [ 
//                    "Kingsley Hall 20 Bailey Ln, Manchester Airport, M90 4AN, England, United Kingdom"
//                ],
//                "greater london" : [ 
//                    "30 Fenchurch St, Greater London, EC3M 3AD, England, United Kingdom"
//                ],
//                "tyne and wear" : [ 
//                    "15A Cobalt Business Park 1 Quick Silver Way, Tyne and Wear, NE27 0QQ, England, United Kingdom"
//                ]
//            }
//     renderAddrList(data);

// var heat_data = {
//   "tab_name": "heatmap",
//   "company_name": "3m india limited",
//   "query": "oracle",
//   "query_details": {},
//   "timestamp": "1522050817250",
//   "socket_id": "ptkZe3MgBvRY7Ll7AAAB",
//   "company_id": "M20gaW5kaWEgbGltaXRlZF9iYW5nYWxvcmUgX2luZGlh",
//   "channel": "ui",
//   "data":
//   // [
//     {
//       "icp_products": {
//         "ETHERNET":{"link": "", "link_type":"Marekting Insight", "highlight": "True"},
//         "INTERNET":{"link": "", "link_type":"Marekting Insight", "highlight": "True"},
//         "GSIP": {"link": "", "link_type":"Marekting Insight", "highlight": "True"}
//       },
//       "current_intent": ["product1", "product2", "product3", "product4"],
//       "shared_assets": {
//         "category1":{"product1": "hyperlink1", "product2": "hyperlink2", "product2": "hyperlink2"},
//         "category2":{"product1": "hyperlink1", "product2": "hyperlink2", "product2": "hyperlink2"},
//         "category3":{}
//       },
//       "client_sites": 243,
//       "revenue_dist": {
//         "Total Revenue": 25.286981348906306,
//         "Media": 0,
//         "Network Services": 19.976698055343984,
//         "MSS": 0,
//         "Data Center Services": 0.7259293935623212,
//         "UCC": 4.5843539,
//         "Mobility & IoT": 0
//       },
//       "quest_sfdc_names": "Microsoft Corporation",
//       "global_footprint": 211,
//       "industry": "Information Technology",
//       "customer_names": "Microsoft Corporation",
//       "account_rtm": "Top X",
//       "sales_group_name": "Microsoft Corporation",
//       "hq_region": "Americas",
//       "tier": "Tier 1",
//       "sfdc_name": "Microsoft Corporation",
//       "ict_spent": 939.4786,
//       "account_name": "Microsoft Corporation",
//       "key_people":[{"name":"EdPeters", "designation":"Vice President, Technology", "department":"(United global business unit) ", "profileImg": "https://codebeautify.org/img/codebeautify_logo.png"}],
//       "news":[{"headline":"Lorem Ipsum is simply dummy text", "snippet":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, ", "date":"20 September, 2018", "link": "https://codebeautify.org/jsonviewer"}, {"headline":"Lorem Ipsum is simply dummy text", "description":"Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, ", "date":"20 September, 2018", "link": "https://codebeautify.org/jsonviewer"}]
//     }
//   // ]
// }


// function createHeatKeyPeople(data, div){
//   var html = '';
//   if(data){
//     if(checkObject(data.data.key_people)){
//       var data2 = data.data.key_people;
//       $(div+'.container_loader').hide();
//       // html += '<ol class="orderedList">';
//       // for(var row in data2){                
//       //     console.log("data2[row]", data2[row]);
//       //     if(checkObject(data2[row])){
//       //       var plusBtn = '<a href="javascript:void(0)" class="plusAccordian" data-attr="'+row+'" data-toggle="modal" data-target="#sharedAssetsModal">+</a>';
//       //     }          
//       //     html += '<li>'+row+plusBtn+'</li>';
//       //   }
//       //    html += '</ol>'

//       for(var row in data2){   

//       html += '<div class="news">';
//       if(data2[row].profileImg){
//         html += '<div class="newsImg"><img src="images/news_dummy.jpg"/></div>';
//       }
//       if(data2[row].name){}
//       if(data2[row].designation){}
//       if(data2[row].department){}

                      
//       //                 <div class="news_short_description">
//       //                   <h5>Lorem Ipsum is simply dummy text</h5>
//       //                   <div class="news_date">20 September, 2018</div>
//       //                   <div class="news_details">
//       //                     Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, <br/>
//       //                     <a href="javascript:void(0)" style="font-weight:500;">View More</a>
//       //                   </div>
//       //                 </div>';
//       // html += '<div class="clear"></div></div>';
//     }

//       }else{
//      html = '<div class="dataNotFound">No data Found</div>';
//     }
//   }
//   $(div).html(html);  
// }



// createHeatKeyPeople(heat_data, '.news_list');
// createSharedAssets(heat_data, '#sharedAssets');
// createHeatMapList(heat_data, '#ICP');
// current_intent(heat_data, '#currentaIntent')
// heatMap_companyInfo(heat_data);


  $(document).on("click", ".countryTd", function(){
    var comp_id = getCurrentCompany();
    var countryCode = $(this).attr('data-attr');
    var socket_id = socket.id;
    var dataToSend = {'country_code':countryCode, 'company_id': comp_id, 'sId': socket_id};
    
    console.log('99999999', dataToSend);
    socket.emit('send_addrs_list', dataToSend);
  });

    $(document).on('click', '.notification', function(){
      $('.right_sec').show();
      $('.popOverlay').show();
      $('#newsContainer').show();

    });  
  

$(document).on("click", ".iframe_open", function(){
    var data_file = $(this).attr("data_file");
    var data_type = $(this).attr("data_type");
    var file_name = $(this).text();
    viewPdf(data_file, file_name, data_type);
    // $("#pdf_show").html("");
    // $("#pdf_show").show();
    // setTimeout(function(){
        // $("#pdf_show").attr("src", data_file);
    // }, 1000);
  });

      $(document).on('mouseover','li.disabled', function(){
      var comp_name = $('#search_bar').attr('data-com_name');

      if(comp_name && comp_name !== ''){
        console.log("arati" , comp_name);
        $(this).find('.dataLoading').show();
        $('.dataLoading #company_name').text('"'+comp_name+ '"');
      }

      });
      $(document).on('mouseout','li', function(){
        $(this).find('.dataLoading').hide();
      });


      $('[data-toggle="popover"]').popover({
        placement : 'right',
        trigger : 'hover'
      });

//       var data234 = [
//                  [
//                    '9 Aug 2016 : Oracle and',
//                    '<a href="javascript:void(0)" class="iframe_open" data_type="normal"data_file="test_pdf_files/CMO Club Summit_Oracle_Sylvia Jensen.pdf#page=2">CMO Club Summit_Oracle_Sylvia Jensen.docx</a>',
//                    'https://tatacommunications.sharepoint.com/teams/InsightsMarketing/Shared%20Documents/Executive%20Profiles%20FY%2016%20and%20FY%2015/FY17%20Deliverables/CMO%20Club%20Summit_Oracle_Sylvia%20Jensen.docx'
//                  ],
//                   [
//                    '10 Aug 2016 : Oracle and',
//                    '<a href="javascript:void(0)" class="iframe_open" data_type="normal"data_file="test_pdf_files/CMO Club Summit_Oracle_Sylvia Jensen.pdf#page=2">CMO Club Summit_Oracle_Sylvia Jensen.docx</a>',
//                    'https://tatacommunications.sharepoint.com/teams/InsightsMarketing/Shared%20Documents/Executive%20Profiles%20FY%2016%20and%20FY%2015/FY17%20Deliverables/CMO%20Club%20Summit_Oracle_Sylvia%20Jensen.docx'
//                  ],
//                   [
//                    '11 Aug 2016 : Oracle and',
//                    '<a href="javascript:void(0)" class="iframe_open" data_type="normal"data_file="test_pdf_files/CMO Club Summit_Oracle_Sylvia Jensen.pdf#page=2">CMO Club Summit_Oracle_Sylvia Jensen.docx</a>',
//                    'https://tatacommunications.sharepoint.com/teams/InsightsMarketing/Shared%20Documents/Executive%20Profiles%20FY%2016%20and%20FY%2015/FY17%20Deliverables/CMO%20Club%20Summit_Oracle_Sylvia%20Jensen.docx'
//                  ],
//                  [
//                    '9 Aug 2016 : Oracle and',
//                    '<a href="javascript:void(0)" class="iframe_open" data_type="normal"data_file="test_pdf_files/CMO Club Summit_Oracle_Sylvia Jensen.pdf#page=2">CMO Club Summit_Oracle_Sylvia Jensen.docx</a>',
//                    'https://tatacommunications.sharepoint.com/teams/InsightsMarketing/Shared%20Documents/Executive%20Profiles%20FY%2016%20and%20FY%2015/FY17%20Deliverables/CMO%20Club%20Summit_Oracle_Sylvia%20Jensen.docx'
//                  ],
//                   [
//                    '10 Aug 2016 : Oracle and',
//                    '<a href="javascript:void(0)" class="iframe_open" data_type="normal"data_file="test_pdf_files/CMO Club Summit_Oracle_Sylvia Jensen.pdf#page=2">CMO Club Summit_Oracle_Sylvia Jensen.docx</a>',
//                    'https://tatacommunications.sharepoint.com/teams/InsightsMarketing/Shared%20Documents/Executive%20Profiles%20FY%2016%20and%20FY%2015/FY17%20Deliverables/CMO%20Club%20Summit_Oracle_Sylvia%20Jensen.docx'
//                  ],
//                   [
//                    '11 Aug 2016 : Oracle and',
//                    '<a href="javascript:void(0)" class="iframe_open" data_type="normal"data_file="test_pdf_files/CMO Club Summit_Oracle_Sylvia Jensen.pdf#page=2">CMO Club Summit_Oracle_Sylvia Jensen.docx</a>',
//                    'https://tatacommunications.sharepoint.com/teams/InsightsMarketing/Shared%20Documents/Executive%20Profiles%20FY%2016%20and%20FY%2015/FY17%20Deliverables/CMO%20Club%20Summit_Oracle_Sylvia%20Jensen.docx'
//                  ]
// ];


//create_sharepoint_list(data234);






      $(document).on('click', '#deselect_Company', function(e){
      e.preventDefault();

      console.log('deselect');

      var comp_id = $('#search_bar').attr('data-com_id');
      var resolved_company_name = $('.company').attr('data-attr');
      console.log("resolved+++++",comp_id);
      var date = new Date();
      var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
      date = new Date(timestamp);
      var time_stamp = date.getTime();
      time_stamp = time_stamp /1000;

      var dataToSend = {'query': '', 'timestamp': time_stamp, "remote_ip":'localhost', 'comp_id': comp_id, 'company_suggestions': true , 'resolved_company_name': resolved_company_name};
      socket.emit('message', dataToSend);

      //clearData();
      $('#search_bar').val('');
      // $('#search_bar').attr('data-com_id' , '');
      // $('#search_bar').attr('data-com_name' , '');
  });

      //overall feedback
      $('#Overall_feedback_submit').on('click',function(){
        console.log("hdssgfsdgf shdfgsdhfg ");
        $('#overallfeedback_form').find(':submit').click();
      });

      $('#overallfeedback_form').on('submit',function(e){
        console.log("overallfeedback_formSubmited");
        e.preventDefault();
        var overallFeedback_val="";
        overallFeedback_val = $('#overall_feedback_text').val();
        $('#overall_feedback_text').val("");
        var data = {"feedback" : overallFeedback_val, "channel" : "bot"}

        if (overallFeedback_val) {
                    socket.emit('set_ovarall_feedback',data);
                    $('.alert-success2').fadeIn("slow");
                    setTimeout(function(){
                      $('.alert-success2').hide();
                      $('#overall_feedbackModal').modal('toggle');
                    }, 1500);
                    console.log("++++____",data);
                }
      });

      $(document).on('click', '.close', function(){
        $('.alert-success2').hide();
      });



    //tabs checkbox values collected in array

    $(document).on('change','#select_country',  function(){
        var data = {};
        if ($(this).val()) {
          getSelectedIct($(this).val());


        }
    });

    $(document).on('change','input[name=tabList]',function(){
      if($(this).prop('checked')==true){
        selected_tab_list.push($(this).val());
      }else if($(this).prop('checked')!==true){
        var indx = selected_tab_list.indexOf($(this).val());
        selected_tab_list.splice(indx, 1);
      }
      //console.log(selected_tab_list);
    });




    $(document).on('click','.dwnld-btn',function(e){
      e.preventDefault();
      var href = $(this).attr('href');
      var link = encodeURIComponent(href);
      var ar = [];
      $('input[name=tabList]').each(function(){
          if($(this).prop('checked')){
            ar.push($(this).val());
          }
        });
      var tabLength = ar.length;

      if(tabLength == 0 || tabLength == 10){

          var source = window.location.href;
          var link = $(this).attr('href');
          socket.emit('log_download',{"page":source, "link": decodeURIComponent(link)});

        window.open(decodeURIComponent(link),'_blank');
      }else{
        //console.log("some tabs are selected");

        var data = {
        "selected_tab_flag": true,
        "file_path" : decodeURIComponent(link),
        "selected_tab_list":ar
        }
        //console.log(data);
         socket.emit("get_selected_ppt_platform", data);
      }

    });
    // Configure/customize these variables.
    var showChar = 200;  // How many characters are shown by default
    var ellipsestext = "...";
    var moretext = "show more";
    var lesstext = "show less";
    var flag = false;
    // auto complete fuctionality start
    // TODO: add alphabatical json rendring
    var bestMatches = new Bloodhound({
        datumTokenizer: Bloodhound.tokenizers.whitespace,
        queryTokenizer: Bloodhound.tokenizers.whitespace,
        //prefetch: '../companieslist.json',
        remote:{
           wildcard: '%QUERY',
          url: '/autocomplete?query=%QUERY',  //'%QUERY' Will be the user input value instead of
          filter: function(resp){ //The server may not be directly to the JSON array method returns the search results. If not specified, the search results in a path in JSON.
            return resp;
          }
        }

    });
    $('.typeahead').typeahead({
        hint: false,
        highlight: true,
        minLength: 3
      },
      {
        name: 'compList',
        source: bestMatches

    });

    //tabs checkbox values collected in array

    // var selectedTabList = [];


    // $("input[name=tabList]").change(function(){{

    //   if($(this).prop('checked')==true){
    //     selectedTabList.push($(this).val());

    //   }else if($(this).prop('checked')!==true){

    //     var indx = selectedTabList.indexOf($(this).val());
    //     selectedTabList.splice(indx, 1)

    //   }

    //   console.log(selectedTabList);

    // }});

    // console.log("+++", selectedTabList);

    function selectTabList(){
      var selectedTabList = [];


    $("input[name=tabList]").change(function(){{

      if($(this).prop('checked')==true){
        selectedTabList.push($(this).val());

      }else if($(this).prop('checked')!==true){

        var indx = selectedTabList.indexOf($(this).val());
        selectedTabList.splice(indx, 1)

      }

      //console.log("selectTabList:", selectedTabList);

    }});

    }

    selectTabList();





      // auto complete fuctionality stop

    //avoid disabled tabs
    $('.disabled a').on('click',function(e){
        e.preventDefault();
    });





    $('[data-toggle="popover"]').popover({
        placement : 'top',
        trigger : 'hover'
    });
    $(document).on('slid.bs.carousel', function(){

       setTimeout( function(){$(".slideSec-inner").niceScroll().resize()}, 1500);

    });



//tab feedback

$(document).on('click','.tabfeedback_btn',function(e){
        e.preventDefault();

        $('#feedback_text').removeAttr("data-val","");
        $('#feedback_modal').modal({backdrop: 'static',
            keyboard: false},'show');
        $('.modal-title').attr("modal-type", "tab_feedback");

        var tab_name = $(this).attr('data-val');
        $('.modal-title').text(heading_processor(tab_name)).css('text-transform','capitalize');

        $('.modal-title').attr("modal-tab-name", tab_name);


});
//end of tab feedback

 /************* for feedback like dislike*/
    $(document).on('click','.like-btn a',function(e){
        e.preventDefault();
        resetAttributes();
        $('#feedback_text').val('');
        var like_class = $(this).prop('class');
        if(like_class == 'up-btn'){
            $('#feedback_text').attr('data-choice',1);
        } else {
            $('#feedback_text').attr('data-choice',0);
        }
        if($(this).attr('data-line')){
            $('#feedback_text').attr('data-line',$(this).attr('data-line'));
        }
        if($(this).attr('data-key')){
            $('#feedback_text').attr('data-key',$(this).attr('data-key'));
        }
        if($(this).attr('data-type')){
              $('#feedback_text').attr('data-type',$(this).attr('data-type'));
        }
        var sec = $(this).attr('data-value');
        $('#feedback_text').attr('data-sec',sec);

        $('.modal-title').text(heading_processor(sec)).css('text-transform','capitalize');


        $('#feedback_modal').modal({backdrop: 'static',
    keyboard: false},'show');
    });


/************* for feedback like dislike of sharepoint*/
$(document).on('click','.like-btn1 a',function(e){
  console.log("like clicked")
        e.preventDefault();
        resetAttributes();
        $('#feedback_text').val('');
        var like_class = $(this).prop('class');

        $('.modal-title').attr('modal-type', "sharepoint_feedback");

        if(like_class == 'up-btn'){
            $('#feedback_text').attr('data-choice',1);
        } else {
            $('#feedback_text').attr('data-choice',-1);
        }
        if($(this).attr('data-key')){
            $('#feedback_text').attr('data-key',$(this).attr('data-key'));
        }
        if($(this).attr('data-value')){
            $('#feedback_text').attr('data-value',$(this).attr('data-value'));
        }
        if($(this).attr('data-type')){
              $('#feedback_text').attr('data-type',$(this).attr('data-type'));
        }
        // if($(this).attr('data-qid')){
        //       $('#feedback_text').attr('data-qid',$(this).attr('data-qid'));
        // }
        // if($(this).attr('data-query')){
        //       $('#feedback_text').attr('data-query',$(this).attr('data-query'));
        // }
        if($(this).attr('data-companyid')){
              $('#feedback_text').attr('data-companyid',$(this).attr('data-companyid'));
        }
        if($(this).attr('data-company')){
              $('#feedback_text').attr('data-company',$(this).attr('data-company'));
        }
        var hyper_link = $(this).parent().prev('a').attr('href');
        var pptx = $(this).parent().prevAll('b').first().find('a').attr('data_file');
        var sec = $(this).attr('data-value');
        $('#feedback_text').attr('data-link',hyper_link);
        $('#feedback_text').attr('data_file',pptx);
        $('.modal-title').text('Sharepoint Feedback').css('text-transform','capitalize');
    });



    $('#feedback_submit').on('click',function(){

        $('#feedback_form').find(':submit').click();
    });


    $('#feedback_form').on('submit',function(e){
        e.preventDefault();
        var feedback_val="";
        feedback_val = $('#feedback_text').val();

        var key_points = $('#key_points').val();
        var source = $('#source_url').val();
        var fdbk_type = $('.modal-title').attr('modal-type');
        $('#feedback_text').val("");

        console.log("fdbk_type", fdbk_type);

        if (fdbk_type == "sharepoint_feedback") {
            console.log('123');
            sharePointFeedback(feedback_val);

        }
        else if (fdbk_type && fdbk_type == "tab_feedback") {
            //console.log("submitted for feddback", feedback_val)
            var sid = $('#search_bar').attr('data-com_id');
            //var tab_name = $('.modal-title').val()
            var tab_name = $('.modal-title').attr('modal-tab-name')
            $('.modal-title').attr("modal-type", "");
            $('.modal-title').attr('modal-tab-name', '')

            var company =  $('#search_bar').attr('data-com_name');
            var company_id =  $('#search_bar').attr('data-com_id');
            $('#helpBlock2').hide();
            $('.modal-title').attr("modal-type", "");
            $('.form-group').removeClass('has-error');

            if (tab_name == "geographical_presence") {
                tab_name = "geographic";
            }
            //console.log("tab_name", tab_name)


            if (company_id) {
              var data = {"company_name" : company,
                          "company_id" : company_id,
                          "tab_name" : tab_name+"_tab",
                          "feedback_text": feedback_val,
                          "source": source,
                          "key_points": key_points,
                          "flag" : "tab_feedback",
                          "sentimant": -1,
                          "socket_id" : sid}
            }
            if (checkObject(data)) {
                if (feedback_val) {
                    socket.emit('get_tab_feedback',data);
                    console.log("++++fedbackData1", data);
                    $('.alert-success').fadeIn("slow");
                }

                $(this).prop("disabled",true);
                setTimeout(function(){
                    $('.alert-success').fadeOut();
                    $('#feedback_submit').prop("disabled",false);
                    $('#feedback_modal').modal('hide');
                    resetAttributes();
                },200);
            }

        }else{

        // if(feedback_val && feedback_val.length > 0){
            $('#helpBlock2').hide();
            $('.form-group').removeClass('has-error');
            var company =  $('#search_bar').attr('data-com_name');
            var companyId =  $('#search_bar').attr('data-com_id');
            var sec =  $('#feedback_text').attr('data-sec');
            var line = $('#feedback_text').attr('data-line');
            var key = $('#feedback_text').attr('data-key');
            var type = $('#feedback_text').attr('data-type');
            var data = {};
            if(sec){
                var choice = $('#feedback_text').attr('data-choice');              
                var sec_con = sec.trim().replace(' ','_');
                var  list = ["company_overview","swot", "ict", "financial_overview", "strategy", "key_people", "recent_development", "geographical_presence", "vendor", "research"];
                if (list.indexOf(sec_con) !== -1) {


                      if(sec_con == 'recent_development'){
                        console.log("inside recent development");
                        var newData = {};
                        newData["downvote"]= 0;
                        newData["id"]=key;
                        newData["net_result"]='';
                        if(choice !="0"){
                            newData["sentiment"] = choice;
                          }else{
                            newData["sentiment"] = -1;
                          }
                        newData["source_link"]='';
                        newData["source_name"]='';
                        newData["tab_name"]='recent_development'; 
                        newData["upvote"]= 0;                     

                        var dataToSend = {};
                          dataToSend["company_name"] = company;
                          dataToSend["company_id"] = companyId;
                          dataToSend["feedback_text"] = feedback_val; 
                          dataToSend["recent_development"] = {"data":newData};                                                     
                          dataToSend["source"] = source;
                          dataToSend["key_points"] = key_points;
                          //dataToSend["news_id"] = key;

                          // if(choice !="0"){
                          //   dataToSend["sentiment"] = choice;
                          // }else{
                          //   dataToSend["sentiment"] = -1;
                          // }
                          
                          data["data"] = dataToSend;
                          // console.log("dataToSend", dataToSend);
                      }else{
                         if (type) {
                          key = type + "_" + key
                      }
                      var get_data = getData(sec_con, key);

                        if (checkObject(get_data)) {
                          if (choice !="0") {
                               get_data[sec_con][key].upvote = get_data[sec_con][key].upvote;
                              get_data[sec_con][key]["sentiment"] = 1;
                          } else {
                            get_data[sec_con][key]["sentiment"] = -1;
                             get_data[sec_con][key].downvote = get_data[sec_con][key].downvote;
                          }
                          get_data["feedback_text"] = feedback_val;
                          get_data["source"] = source;
                          get_data["key_points"] = key_points;
                          data["data"] = get_data;
                      } else {

                      }
                      
                      }


                      

                      

                      if (checkObject(data)) {
                        var tm_stamp =  localStorage.getItem("init_time");
                        var id = $('#search_bar').attr('data-com_id');
                        if(tm_stamp && id){
                            data["_id"] = id;
                            data["remote_ip"] = remote_ip;
                            data["timestamp"] = tm_stamp;
                            socket.emit('get_feedback_new',data);
                            console.log("++++feedbackData", data);
                            $('.alert-success').fadeIn("slow");
                            $(this).prop("disabled",true);
                            setTimeout(function(){
                                $('.alert-success').fadeOut();
                                $('#feedback_submit').prop("disabled",false);
                                $('#feedback_modal').modal('hide');
                                resetAttributes();
                            },200);
                        }

                      }


                } else {
                  var saved_data = getStorageData(sec);
                  if(saved_data){
                      saved_data = JSON.parse(saved_data);
                      var ui_link = window.location.href;
                      data[sec_con] = {"collection_name":sec_con,"like":choice,"value_bot":saved_data,
                                      "value_analyst":feedback_val,"source_link":source,
                                      "ui_link": ui_link };

                      if(line){
                          data[sec]["value_bot"] = line;
                      }
                    }

                    if (checkObject(data)) {
                      //socket.emit('get_feedback',data);
                      $('.alert-success').fadeIn("slow");
                      $(this).prop("disabled",true);
                      setTimeout(function(){
                          $('.alert-success').fadeOut();
                          $('#feedback_submit').prop("disabled",false);
                          $('#feedback_modal').modal('hide');
                          resetAttributes();
                      },200);
                    }
                  }

            }
            $(this)[0].reset();

        }
    });


    /********** End code for feedback*/



    // overview();
    //orgChart();
     //swot();
    //client_relation();
    //geograph();
    // finance();

    // testIct();
    // testpeople();
    //testrecent();
    // enableTabs('sw','sec3');
    // testgeo();
    // teststartegy();
    //createDownloadLink();
    // createSubsidery(data_sub, '<div class="like-btn"><a href="" class="up-btn" data-value="company_overview" data-key="subsidiary"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="company_overview" data-key="subsidiary" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>');
    // enableTabs('finance','sec2');
    // createNormalPie(country_pie_dict, "test", "country_pie")
    // call_accordian(category_list.company_data , "#vendor_data");

    // SWOT
        $('.swot-sec-overlay').removeClass('animated zoomOut');
        $('.read-more').click(function(e){
            e.preventDefault();
             var id = $(this).parent().attr('id');
            var div_id = id.split('_')[0];
        var swot_data = localStorage.getItem('swot');
        if(swot_data){
            swot_data = JSON.parse(swot_data);
            if(swot_data[div_id]) {
                var color = {'weaknesses':'blue-bg','strengths':'grey-bg', 'threats':'green-bg-full', 'opportunities':'orange-bg-full'};

                $('.swot-sec-overlay').addClass(color[div_id]);
                for(var cl in color){
                    if(cl != div_id){
                       $('.swot-sec-overlay').removeClass(color[cl]);
                    }
                }

                $('.swot-sec-overlay').fadeIn();
                $('.swot-sec-overlay').removeClass('animated zoomOut');
                $('.swot-sec-overlay').addClass('animated zoomIn');
                $('.readmore-limit').each(function(){
                         $(this).trigger("destroy.dot");
                    });

                if(!flag){
                    $("#overlay_html").niceScroll();
                flag = true;
                } else {
                    $("#overlay_html").niceScroll().resize();

                }
                //$('.readmore-limit').each(function(){
                //     $(this).trigger("destroy.dot");
                //});

                var html = swotHtml(swot_data[div_id]);
                $('#overlay_html').html(html);

                div_id = div_id.charAt(0).toUpperCase() + div_id.slice(1);
                $('#overlay_title').text(div_id);
            }

        }
    });

        $('.swot-sec-overlay .tab-title i').click(function(){
            // $('.readmore-limit').each(function(){
            //     $(this).trigger("destroy.dot");
            //});
        //    $('.readmore-limit').dotdotdot({
        //});
        $('.swot-sec-overlay').fadeOut();
        $('.swot-sec-overlay').removeClass('animated zoomIn');
        $('.swot-sec-overlay').addClass('animated zoomOut');
        });

    // mScustomScroll


    $('.more').each(function() {
        var content = $(this).html();

        if(content.length > showChar) {

            var c = content.substr(0, showChar);
            var h = content.substr(showChar, content.length - showChar);

            var html = c + '<span class="moreellipses">' + ellipsestext+ '&nbsp;</span><span class="morecontent"><span>' + h + '</span>&nbsp;&nbsp;<a href="" class="morelink">' + moretext + '</a></span>';

            $(this).html(html);
        }

    });

    $(".morelink").click(function(){
        if($(this).hasClass("less")) {
            $(this).removeClass("less");
            $(this).html(moretext);
        } else {
            $(this).addClass("less");
            $(this).html(lesstext);
        }
        $(this).parent().prev().toggle();
        $(this).prev().toggle();
        return false;
    });



     //createStratergy(statergy_data);
     //enableTabs('strategy','sec4');
});
function resetAttributes(){
  var text_box = $('#feedback_text');
  text_box.removeAttr("data-sec","");
  text_box.removeAttr("data-line","");
  text_box.removeAttr("data-key","");
  text_box.removeAttr("data-type","");
  text_box.removeAttr("data-choice","");
  $('.modal-title').attr("modal-type", "");
}



 var createSubsideryHtml  = function(data , parent, btn_html){
  var html = "";
  for (var key in data){
    if(data[key]){
      html += "<div class='panel panel-default' id='"+parent+"_parent'>";
      var togle = "";
      var arrow = "";
      if (checkObject(data[key].children)) {
          togle = "data-toggle='collapse'";
          arrow = "<span class='glyphicon  glyphicon-chevron-down'></span>";
      }

      html += "<div class='panel-heading accordion-toggle'><h4 class='panel-title'><a "+togle+" data-parent='#"+parent+"_parent' href='#"+data[key].duns+"'>"+data[key].name+" "+arrow+"</a>"+btn_html+"</h4>  </div>"
      html += "<div id='"+data[key].duns+"' class='panel-collapse collapse'><div class='panel-body'id='"+data[key].duns+"_body"+"'>"
      if (checkObject(data[key].children)) {


          html += createSubsideryHtml(data[key].children, data[key].duns, '');

      }

      html += "</div></div></div>";

    }

}
return html;
}



function create_inner_accordian3(data3 , k , vendername , category, c_key, v_key){
					var html ="";
					var i= 0;
					if(checkObject(data3)){
						html += "<div class='panel-group' id='product_list_"+vendername+category+k+"'>"
						for (var key in data3){
							//console.log("----" , key);
              var bn_key = c_key+'vendorList__'+v_key+'product_list__'+key;
              var btn = '<div class="like-btn"><a href="" class="up-btn" data-value="vendor" data-key="'+bn_key+'"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="vendor" data-key="'+bn_key+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
							html += "<div class='panel panel-default'>"
							html += "<div class='panel-heading'><h4 class='panel-title'><a data-toggle='collapse' data-parent='#product_list_"+vendername+category+k+"' href='#"+cleanId(data3[key])+"'>"+data3[key]+" "+btn+"</a></h4></div>"
							html += "<div id='"+cleanId(data3[key])+"' class='panel-collapse collapse'>";

							html += "</div></div>";
							i++;
						}
						html += "</div>"
					}
					return html;

					}

function create_inner_accordian(data2 , j , category, c_key){
			var html ="";
			if(checkObject(data2)){
          var k = 0;
          html += "<div class='panel-group' id='vendor_list_"+category+j+"'>";
            var arrow = "<span class='glyphicon  glyphicon-chevron-down'></span>";
          for (var key in data2){
            html += "<div class='panel panel-default'>"
            html += "<div class='panel-heading'><h4 class='panel-title'><a data-toggle='collapse' data-parent='#vendor_list_"+category+j+"' href='#"+cleanId(data2[key]["vendor_name"])+"'>"+data2[key]["vendor_name"]+" "+arrow+"</a></h4></div>"
            html += "<div id='"+cleanId(data2[key]["vendor_name"])+"' class='panel-collapse collapse'><div class='panel-body'id='"+cleanId(data2[key]["vendor_name"])+"_body"+"'>"



            html += create_inner_accordian3(data2[key]["product_list"] , k , cleanId(data2[key]["vendor_name"]) , category , c_key, key);
            html += "</div></div></div>";
            k++;
          }
          html += "</div>"


			}
			return html;

			}

function cleanId(a){
    return a.replace(new RegExp("[ >/\(\)\-\.\,]", 'g'), "_");
}
function create_accordian (data){
var html = "";

if(checkObject(data)){
	//console.log("cccc");

	html += "<h5>Category List</h5>";
	html += "<div class='panel-group' id='category_list'>"
  var arrow = "<span class='glyphicon  glyphicon-chevron-down'></span>";
	var j = 0;
	for (var key in data){
		if(data[key]["category"]){
			html += "<div class='panel panel-default'>"
			html += "<div class='panel-heading'><h4 class='panel-title'><a data-toggle='collapse' data-parent='#category_list' href='#"+cleanId(data[key]["category"])+"'>"+data[key]["category"]+" "+arrow+"</a></h4></div>"
			html += "<div id='"+cleanId(data[key]["category"])+"' class='panel-collapse collapse'><div class='panel-body' id='"+cleanId(data[key]["category"])+"_body"+"'>"

			html += create_inner_accordian(data[key]["vendorList"] , j , cleanId(data[key]["category"]), key);
			html += "</div></div></div>";
			j++;
		}
	}

	html += "</div>"
}
return html;

}

function call_accordian(data , divId){
	var html ="";

	html = create_accordian(data);
	$(divId).html(html);
}






function createNormalPie(data, title, divId){
  var make_data = [];
  for (var i = 0; i < data.length; i++) {
    make_data.push({"name": data[i].country_name, "y": data[i].revenue});
  }
  var act_width = $( '#'+divId).actual( 'outerWidth' );
  $('#'+divId).html("");
  $('#'+divId).append('<h4>'+title+'</h4>');
  createSvg(divId, '300px', act_width);
  //console.log("graaaaa", make_data);
  nv.addGraph(function() {
        var chart = nv.models.pieChart()
            .x(function(d) { return d.name })
            .y(function(d) { return d.y })
            .showTooltipPercent(true);
            chart.showLegend(false);
        d3.select("#"+divId+"_svg")
            .datum(make_data)
            .transition().duration(1200)
            //.attr('width', width)
            //.attr('height', height)
            .call(chart);
        // update chart data values randomly

        return chart;
    });
//   Highcharts.chart(divId, {
//     chart: {
//         plotBackgroundColor: null,
//         plotBorderWidth: null,
//         plotShadow: false,
//         type: 'pie',
//         height: 350
//     },
//     title: {
//         text: title
//     },
//     tooltip: {
//         pointFormat: '<b>{point.percentage:.1f}%</b>'
//     },
//     plotOptions: {
//         pie: {
//             allowPointSelect: true,
//             cursor: 'pointer',
//             dataLabels: {
//                 enabled: true,
//                 format: '<b>{point.name}</b>: {point.percentage:.1f} %',
//                 style: {
//                     color: (Highcharts.theme && Highcharts.theme.contrastTextColor) || 'black'
//                 }
//             }
//         }
//     },
//     credits: {
//         enabled: false
//     },
//     series: [{
//
//         colorByPoint: true,
//         data:make_data
//     }]
// });
}


function createSubsidery(data, btn_html){
var html = "";
//console.log("sssssssssssssssssssssss",data);
if(checkObject(data)){
	//console.log("cccc");

	html += "<h5>Subsidiary</h5>";
	html += "<div class='panel-group' id='subsidiary_list'>";
  html += createSubsideryHtml(data, 'subsidiary_list', btn_html);
	html += "</div>"
}
$('#subsidiary').html(html);

}
function getData(sec, key){
    switch (sec) {
      case "company_overview":
            return getAll.getDataForOverview(sec, key);
        break;
      case "swot":
          return getAll.getDataForSwot(sec, key);
        break;
      case "ict":
            return getAll.getDataForIct(sec, key);
        break;
      case "financial_overview":
          return getAll.getDataForFinance(sec, key);
      break;
      case "strategy":
          return getAll.getDataForStrategy(sec, key);
      break;
      case "key_people":
          return getAll.getDataForKeyPeople(sec, key);
      break;
      case "recent_development":
          return getAll.getDataForRecentdevelopment(sec, key);
      break;
      case "geographical_presence":
          return getAll.getDataForpresence(sec, key);
      break;
      case "vendor":
          return getAll.getDataForVendor(sec, key);
      break;
      case "research":
          return getAll.getDataForResearch(sec, key);
      break;
      default:

    }
}

var getAll = {
    getDataForOverview: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
       var data_to_send = {};
       var tmp_data_to_send = {};
       if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data.overview)) {
            if (checkObject(data.replica.company_data.overview[key])) {
                 tmp_data_to_send[key] = data.replica.company_data.overview[key];
                 data_to_send["company_name"] = data.company_name;
                 data_to_send["company_id"] = data.company_id;
                 data_to_send[sec] = tmp_data_to_send;
            }
       }
       return data_to_send;
    },
    getDataForSwot: function(sec, key){
      var data = {}
      data = localStorage.getItem("swot_data");
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }

      var data_to_send = {};
      var tmp_data_to_send = {};
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data.swot)) {

           if (checkObject(data.replica.company_data.swot[key])) {
                tmp_data_to_send[key] = data.replica.company_data.swot[key];
                data_to_send["company_name"] = data.replica.company_name;
                data_to_send["company_id"] = data.replica.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForIct: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }

      var data_to_send = {};
      var tmp_data_to_send = {};
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {

           if (checkObject(data.replica.company_data)) {
                tmp_data_to_send[key] = data.replica.company_data.ict;
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;

           }
      }
      return data_to_send;
    },
    getDataForFinance: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }


      var data_to_send = {};
      var tmp_data_to_send = {};
      var key_added = key.split("_");
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {

           if (checkObject(data.replica.company_data[key_added[0]])) {
                tmp_data_to_send[key] = data.replica.company_data[key_added[0]][key_added[1]];
                data_to_send["company_name"] = data.company_data.company_name;
                data_to_send["company_id"] = data.company_data.company_id;
                data_to_send[sec] = tmp_data_to_send;

           }
      }
      return data_to_send;
    },
    getDataForStrategy: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};
      if (checkObject(data) && checkObject(data.replica) ) {
           if (checkObject(data.replica[key])) {
                tmp_data_to_send[key] = data.replica[key];
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForKeyPeople: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};
      if (checkObject(data) && checkObject(data.replica) ) {
           if (checkObject(data.replica[key])) {
                tmp_data_to_send[key] = data.replica[key];
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForRecentdevelopment: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};
      //var key_added = key.split("_");
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {
           if (checkObject(data.replica.company_data[key])) {
                tmp_data_to_send[key] = data.replica.company_data[key];
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForpresence: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};

      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {
        loop1:
          for (row in data.replica.company_data) {
              if(data.replica.company_data[row]){
              loop2:
                for (var sub_row in data.replica.company_data[row]) {
                    if (sub_row.indexOf(key) !== -1) {
                        tmp_data_to_send[key] = data.replica.company_data[row][sub_row];
                        break loop1;
                    }
                }
              }
          }
           if (checkObject(tmp_data_to_send)) {

                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForVendor: function(sec, key){
      var data = {}
      data = localStorage.getItem(sec);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};
      //var key_added = key.split("_");
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {
           if (checkObject(data.replica.company_data[key])) {
                tmp_data_to_send[key] = data.replica.company_data[key];
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
    getDataForResearch: function(sec, key){
      var data = {}
      data = localStorage.getItem(key);
      if(data) {
          data = JSON.parse(data);
      } else {
        return data;
      }
      var data_to_send = {};
      var tmp_data_to_send = {};
      //var key_added = key.split("_");
      if (checkObject(data) && checkObject(data.replica) && checkObject(data.replica.company_data)) {
           if (checkObject(data.replica.company_data)) {
                tmp_data_to_send[key] = data.replica.company_data;
                data_to_send["company_name"] = data.company_name;
                data_to_send["company_id"] = data.company_id;
                data_to_send[sec] = tmp_data_to_send;
           }
      }
      return data_to_send;
    },
}

function getStorageData(key){
    var data;
    if(key.indexOf("swot") !== -1){
        //key = 'swot';
        var sub_key = key.split('_');
        var sub_data = localStorage.getItem(sub_key[0]);

        if(sub_data){
            sub_data = JSON.parse(sub_data);
            if(sub_data) {
                data = JSON.stringify(sub_data[sub_key[1]]);
            }
        }

    }
    if(key.indexOf("strategy") !== -1){

        var sub_key = key.split('_')[1];
        key = 'strategy';
        var sub_data = localStorage.getItem(key);
        if(sub_data){
            sub_data = JSON.parse(sub_data);

            if(sub_data){
                for(var row in sub_data){
                    if(sub_data[row].text == sub_key){
                        data = JSON.stringify(sub_data[row]);
                        break;
                    }
                }
            }
        }

    }

    if(key.indexOf("development") !== -1){
        key = 'recent_development';
    }
    if(!data){
        data = localStorage.getItem(key);
    }

   return data;
}


function createStratergy(data){
    html = '';
    for(var row in data){
        if(row == 0){
            html += '<div class="item active">';
        } else{
            html += '<div class="item">';
        }

                html += '<div class="slideSec">';
                        html += '<div class="slideSec-title">'+data[row].text;
                        html += '<div class="like-btn" style="margin-right:10%;" ><a href="" class="up-btn"  style="color: azure;" data-value="strategy" data-key="'+data[row].text+'"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" style="color: azure;" class="down-btn" data-value="strategy" data-key="'+data[row].text+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                        html += '</div> <!--/slideSec-title-->';
                        html +=	'<div class="slideSec-inner">';
                        var hd = data[row].subtext.sub_heading ? data[row].subtext.sub_heading : '';
                        html += '<p>'+hd+'</p>';
                        html += '<ul class="swot-parent slideSec-parent">';
                    for(var sub_row in data[row].subtext.subtext){
                        var sub_hd = data[row].subtext.subtext[sub_row].heading ? data[row].subtext.subtext[sub_row].heading : '';
                            html += '<li>'+sub_hd;
                                    var list = data[row].subtext.subtext[sub_row].subtext;
                                    html += '<ul class="swot-child">';
                                    for(var line in list){
                                        html += '<li>'+list[line]+'</li>';
                                    }
                                    html +=	'</ul>';
                                html += '</li>';
                    }
                        html += '</ul>';


                html += '</div> <!--/slideSec-inner-->';
            html += '</div> <!--/slideSec-->';
        html += '</div> <!--/item-->';
    }

    $('#stratergy_div').html(html);

}



function createICTtable(data)
{
    var table1_html = '';
    var table2_html = '';
    var other_html = '';
    for(var row in data){
        var rowspan = 0;
        html = '';
		var cnt = 0;
        if(data[row] instanceof Object){

            rowspan = data[row].subSegment.length;

            if(data[row].subSegment.length > 0) {
                html += '<tr>';
                html += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+data[row].value+'</td>';
                html += '<td class="v-align blue-bg" rowspan="'+rowspan+'">'+row+'</td>';

                for(sub_row in data[row].subSegment){

                        if(cnt > 0){
                            html += '<tr>';
                        }

                        html += '<td class="v-align " >'+data[row].subSegment[sub_row].value+'</td>';
                        html += '<td class="v-align " >'+data[row].subSegment[sub_row].name+'</td>';


                        html += '</tr>';

                    cnt = cnt +1;

                }
            }
            else {
                    if (row == "Other") {
                        other_html = '<tr>';
                        other_html += '<td class="v-align grey-bg" rowspan="">'+data[row].value+'</td>';
                        other_html += '<td class="v-align blue-bg" rowspan="">'+row+'</td>';
                        other_html += '<td>&nbsp;-</td><td>&nbsp;-</td></tr>';
                    }
                }

        } else {
                other_html = '<tr>';
                other_html += '<td class="v-align grey-bg" rowspan="">'+data[row].value+'</td>';
                other_html += '<td class="v-align blue-bg" rowspan="">'+row+'</td>';
                other_html += '<td>&nbsp;-</td><td>&nbsp;-</td></tr>';
        }
        if(row == 'Consulting' || row == 'Hardware' || row == 'Software'){
                table1_html += html;
        } else {
                table2_html += html;
        }

    }
    table2_html += other_html;
    $('#first_table').html(table1_html);
    $('#second_table').html(table2_html);
}



// function createRecentDevelopmentTable(data){

//     var html_div = '';
//     var keys = Object.keys(data)
//     keys.sort().reverse()

//     //console.log("in recent",data);

//     for(var ind in keys){
//         var rowspan = 0;
//         var year = keys[ind]

//    var cnt = 0;

//         if(data[year] instanceof Object){

//             //if(data[row].subSegment.length > 0) {
//             if (year == "intent_data_graph") {
//               if (checkObject(data[year])) {
//                     convertDataForIntentChart(data[year]);
//               }

//             } else {
//               rowspan = data[year].length;

//               html_div += '<tr>';
//               html_div += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+heading_processor(year)+'</td>';
//               rowspan += 1;
//               for ( var i = 0 ; i < data[year].length; i++){
//               //for ( var i =  data[year].length -1 ; i >= 0; i--){
//                   if(cnt > 0){
//                       html_div += '<tr>';
//                   }
//                   var str = '';
//                   if(data[year][i].indexOf("Source") !== -1){

//                       var link = data[year][i].split(/Source\s?:\s?/);

//                       //if(link[1].indexOf("kable") !== -1){
//                            //str = link[0]+'&nbsp;Source:[kable]';
//                       //} else {
//                            str = link[0]+'<br>Source: <a href="'+link[1]+'" target="_blank">'+link[1]+'</a>';
//                       //}

//                   } else{
//                       str = data[year][i];
//                   }
//                   var str1 = '<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="recent_development"  data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
//                   html_div += '<td class="v-align " >'+str+str1+'</td>';
//                   html_div += "</tr>";
//                   cnt = cnt +1;
//               }
//             }

//         }
//     }
//     //console.log(html_div);
//     $('#development_table').html(html_div);

// }


function createRecentDevelopmentTable(data){
var html = '';
  if (checkObject(data.intent_data.intent_data)) {
    html += '<tr><td class="v-align grey-bg" rowspan="1">Intent Data</td><td class="v-align ">'+data.intent_data.intent_data+'</td></tr>'               
  }
  console.log('intent_html', html);

  if (checkObject(data.intent_data.intent_data_graph)) {
    convertDataForIntentChart(data.intent_data.intent_data_graph);
  }

   console.log("recent data+++", data.data)

    var html_div = '';
    var keys = Object.keys(data.data)
    keys.sort().reverse()

    //console.log("in recent",data);

    for(var ind in keys){
        var rowspan = 0;
        var year = keys[ind]
        console.log('year', year, 'data[year]', data['data'][year]);

		var cnt = 0;

        if(data['data'][year] instanceof Object){
          console.log('inside year');

              rowspan = data['data'][year].length;

              html_div += '<tr>';
              html_div += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+year+'</td>';
              // html_div += '</tr>';
              rowspan += 1;
              for ( var i = 0 ; i < data['data'][year].length; i++){

                  if(cnt > 0){
                      html_div += '<tr>';
                  }
                  var str = '';

                  if(data['data'][year][i].headline){
                    str = data['data'][year][i].headline;
                  }
                  if(data['data'][year][i].link){
                    // str1 = data['data'][year][i].link;
                    var link = data['data'][year][i].link.split(/Source\s?:\s?/);
                    str0 = '<br>Source: <a href="'+link+'" target="_blank">'+link+'</a>';
                  }

                  var newsId = data['data'][year][i].news_id;
                  // var str1 = '<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="recent_development"  data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                  var str1 = '<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-key="'+newsId+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="recent_development"  data-key="'+newsId+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                  html_div += '<td class="v-align " >'+str+str0+str1+'</td>';
                  html_div += "</tr>";
                  cnt = cnt +1;
              }
           

        }
    }
    console.log(html_div);
    // $('#development_table').html(html_div);

    html += html_div;
    $('#development_table').html(html);

}


// function createRecentDevelopmentTable(data){
//   console.log('recent_data', data);
//   var html = '';
//   if(checkObject(data)){
//     for(var row in data){
//       if(row == 'intent_data'){
//         if(data[row].intent_data_graph){
//           convertDataForIntentChart(data[row].intent_data_graph);
//         }
//       }else if(row == 'data'){
//         var rowspan = 0;
//         console.log('data[row]', data[row]);

//         for(var key in data[row]){
//           rowspan = data[row][key].length;
//           console.log('rowspan', rowspan);
//           if(rowspan == 1){
//             html += '<tr><td rowspan="'+rowspan+'">'+key+'</td><td>'++'</td></tr>';
//           }else{}
          
//         }
        

//       }
//     }

//   }

  
//     $('#development_table').html(html);

// }




function createFinancialData(yearly, type, currency, format)
{
    var cnt = 0;
    for(var row in yearly){
         var ydata = [];
         var xdata = [];
         var alldata = [];
         var text = '';
        for (var sub_row in yearly[row]){
           for (var key in yearly[row][sub_row]){
               if (key !== "text"){
                   ydata.push(parseInt(yearly[row][sub_row][key]));
                   xdata.push(key);
                   alldata.push({label:key, value:parseInt(yearly[row][sub_row][key])});
               }else{
                   text = yearly[row][sub_row][key];
               }

           }
        }
        finacialChart(row, ydata, xdata, cnt, type, text, alldata, currency, format);

        cnt = cnt + 1;
    }
}
function createHtmlForFinancial(title, data, div_id, type, div_class)
{

    var html = '';
    var id = 0;
    var cnt = 0;
     html = '<h3 class="">'+title+'</h3>';
    html += '<div class="row financial-sec-inner">';
    var keys = Object.keys(data);
    var last = keys[keys.length-1];
    for(row in data){
        if(cnt>=2){
            html += '</div> <!--/row-->';
            if(last == row){
                html += '<div class="row financial-sec-inner-last">';
            } else {
                html += '<div class="row financial-sec-inner">';
            }
        }
        var row_key = row.replace("/\s/g","_");
        var sub_type;
        if(type=="annual") {
          sub_type = "yearly";
        } else {
          sub_type = type;
        }
        html +=	'<div class="col-lg-6 col-md-6 col-sm-6">';
            html += '<div class="annual-graphSec">';
                html += '<h4 class="title">'+row+'</h4>';
                html += '<div class="like-btn"><a href="" class="up-btn" data-key="'+row+'" data-type="'+sub_type+'" data-value="financial_overview"><i class="fa fa-thumbs-up fa-lg" title="Like"></i></a><a href="" class="down-btn" data-value="financial_overview" data-key="'+row_key+'" data-type="'+sub_type+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                html += '<div class="graph-sec" id="'+type+'_'+id+'">';
                html += '</div> <!--/graph-sec-->';
            html += '</div> <!--/annual-graphSec-->';
        html += '</div> <!--/col-md-6-->';
        if(cnt>=2){
            //html += '</div> <!--/row-->';
            cnt = 0;
        }
        cnt = cnt + 1;
        id = id +1;
    }
    html += '</div> <!--/row-->';
    $('#'+div_id).removeClass("col-lg-6 col-md-6 col-sm-12");
    $('#'+div_id).addClass(div_class);
    $('#'+div_id).html(html);


}



function createICTchart(type, data, title)
{

    var browserData = [];
    var dataLen = data.length;
    var total = "0.0 US$M";
    var main_title = '';
    var act_width = $( '#'+type).actual( 'outerWidth' );
    var gtitle = ''
    if(type == 'byFunction'){
        gtitle = "Expenditure By Function";
    } else {
        gtitle = "Expenditure By Channel";
    }
    $('#'+type).html("");
    $('#'+type).append('<h4>'+gtitle+'</h4>');
    createSvg(type, '300px', act_width);
    for (i = 0; i < dataLen; i += 1) {
    if(data[i].name && data[i].name == "Total ICT Expenditure"){
        total =  data[i].y + " US$M";
        main_title = data[i].name;
        continue;
    }
    if(data[i].name == "Technology(product)vendors(direct)")
    {
        data[i].name = "Technology(product) vendors(direct)";
    }

    // add browser data
    browserData.push({
        name: data[i].name,
        y: parseFloat(data[i].y),
        // color: colors[i]
    });

  }

// Create the chart

nv.addGraph(function() {
  var chart = nv.models.pieChart()
      .x(function(d) { return d.name })
      .y(function(d) { return d.y })
      .showLabels(true)     //Display pie labels
      .labelThreshold(.05)  //Configure the minimum slice size for labels to show up
      .labelType("percent") //Configure what type of data to show in the label. Can be "key", "value" or "percent"
      .donut(true)          //Turn on Donut mode. Makes pie chart look tasty!
      .donutRatio(0.55)     //Configure how big you want the donut hole size to be.
      ;

      chart.showLegend(false);
      chart.title("--");
      chart.titleOffset(-20);


    d3.select("#"+type+"_svg")
        .datum(browserData)
        .transition().duration(350)
        .call(chart);

    chart.pie.dispatch.on('renderEnd', function() {
      d3.select("#"+type+"_svg"+' .nv-pie-title').text("").append('tspan').text(main_title).attr("dy",15).attr("x",0).attr("font-size","12px").attr("fill","#333");
      d3.select("#"+type+"_svg"+' .nv-pie-title').append('tspan').text(total).attr("dy",15).attr("x",0).attr("font-size","12px").attr("fill","#333")  ;
    });



     nv.utils.windowResize(function(){chart.update; d3.select("#"+type+"_svg"+' .nv-pie-title').text("").append('tspan').text(main_title).attr("dy",15).attr("x",0).attr("font-size","12px").attr("fill","#333");
     d3.select("#"+type+"_svg"+' .nv-pie-title').append('tspan').text(total).attr("dy",15).attr("x",0).attr("font-size","12px").attr("fill","#333")  ;});
  return chart;
});


// Highcharts.chart({
//
//
//     chart: {
//         renderTo:type,
//         type: 'pie',
//         height:300,
//         spacing: [0,0,0,0],
//
//
//     },
//
//     legend:{
//         enabled:false
//     },
//
//     title: {
//         text:gtitle,
//
//
//     },
//
//     yAxis: {
//         title: {
//             text: ''
//         }
//     },
//     plotOptions: {
//         pie: {
//             allowPointSelect: true,
//             shadow: false,
//             center: ['50%', '50%']
//         },
//          point: {
//                     events: {
//                         mouseOver: function(event) {
//                             this.slice(true);
//                         },
//                         mouseOut: function(event) {
//                             this.slice(false);
//                         }
//                     }
//          }
//     },
//     tooltip: {
//     formatter: function() {
//         return '</b><b>' + this.y + '%</b>';
//
//     }
// },
//      credits: {
//         enabled: false
//     },
//     series: [{
//
//         name: '',
//         data: browserData,
//         size: '75%',
//         innerSize: '75%',
//         dataLabels: {
//             enabled: true,
//             style: {
//                 width: '80px'
//             },
//         },
//         showInLegend: true
//
//
//
//
//
//     }]
// },function(chart) { // on complete
//         var textX = chart.plotLeft + (chart.plotWidth  * 0.5);
//         var textY = chart.plotTop  + (chart.plotHeight * 0.5);
//
//
//
//         var span = '<span id="pieChartInfoText_'+type+'" style="position:absolute; text-align:center; padding-left: 10px;">';
//         span += '<span style="font-size: 18px;text-align:center;">'+total+'</span><br>';
//         span += '<span style="font-size: 13px; text-align:centre;">'+main_title+'</span>';
//         span += '</span>';
//         $('.highcharts-legend').remove();
//         $("#addText_"+type).html(span);
//         span = $('#pieChartInfoText_'+type);
//         if(type == "byFunction"){
//             span.css('left', textX + (span.width() * -0.15));
//             span.css('top', textY + (span.height() * 1.6));
//         } else{
//             span.css('left', (textX + (span.width() ))*2.44);
//             span.css('top', textY + (span.height() * 1.6));
//         }
//
//
//
//     });

}


function addTsapn (data){

		var d = $('text').text();

		var arr = data.split(' ');

		if(arr.length > 2){
			$("text").html("<tspan>"+arr[0] +" "+arr[1] + "</tspan></br>" +  "<tspan>"+ arr[2] + "</tspan>");
		}
	}


function wrap(text, width) {
  text.each(function() {

    var text = d3.select(this);
    var tsss = text.text();
    var    words = text.text().trim().split(" "),
        word,
        line = [],
        lineNumber = 0,
        lineHeight = 1.1, // ems
        y = text.attr("y"),
        dy = parseFloat(text.attr("dy")),
        tspan = text.text(null);

       var count =0;
       for(var row in words){
        //if(words.length > 1) {
            if(words[row]){
                tspan = text.append("tspan").attr("x", 0).attr("y", y).attr("dy", ++count * lineHeight + dy + "em").text(words[row]);
            }
       //} else {
       //     tspan = text.append("tspan").attr("x", 0).attr("y", y).attr("dy","0em").text(words[row]);
       // }
       }

  });
}


function orgChart(treeData, div_id){

  //console.log(treeData);

    var company_name = $('#search_bar').attr('data-com_name');
    var company_id = $('#search_bar').attr('data-com_id');
    //var url = "/tata_bot/people?company="+encodeURIComponent(company_name)+"&id="+encodeURIComponent(company_id);
    var url = "/people?company="+encodeURIComponent(company_name)+"&id="+encodeURIComponent(company_id);

    // *** Set up the SVG

    var margin = {
        top: 50,
        right: 10,
        bottom  : 20,
        left: 10
      },
      width = 1400 - margin.right - margin.left,
      height = 1200 - margin.top - margin.bottom;

    var i = 0,
      duration = 750,
      root;

    var tree = d3.layout.tree()
    .separation(function(a, b) { return ((a.parent == root) && (b.parent == root)) ? 10 : 10; })
      .size([width, height]);

    var diagonal = d3.svg.diagonal()
      .projection(function(d) {
        return [d.x, d.y];
      });
    $("#"+div_id).html("");
    var svg = d3.select("#"+div_id).append("svg")
      .attr("width", width + margin.right + margin.left)
      .attr("height", height + margin.top + margin.bottom)
      .attr("vertical-align","top")
      .append("g")
      .attr("transform", "translate(" + margin.left + "," + margin.top + ")");
    var nodesLayer = svg.append('g').attr('id', 'nodes-layer');


    root = treeData[0];

    root.x0 =  height / 2;
    root.y0 = 0;
    // Define the div for the tooltip
    var div = d3.select("body").append("div")
    .attr("class", "tooltip")
    .style("opacity", 0);


    function collapse(d) {
        //console.log("dddddddddddddddd",d);
      if (d.children && d.children.length > 0) {
        d._children = d.children;
        d._children.forEach(collapse);
        d.children = null;
      }
    }
    //console.log("rooooooooot",root);
    root.children.forEach(collapse);
    update(root);

    function update(source) {
      var newWidth = Math.max(tree.nodes(root).reverse().length * 50, width);

      d3.select("#"+div_id +" svg")
        .attr("width", newWidth + margin.right + margin.left)
        .attr("height", height);

tree = d3.layout.tree().size([height, newWidth]);
      // Compute the new tree layout.
      var nodes = tree.nodes(root).reverse(),
        links = tree.links(nodes);
      // Normalize for fixed-depth.
      nodes.forEach(function(d) {
        d.y = d.depth * 180;
      });

      // Update the nodes…
      var node = svg.selectAll("g.node")
        .data(nodes, function(d) {
          return d.id || (d.id = ++i);
        });

      // Enter any new nodes at the parent's previous position.
      var nodeEnter = node.enter().append("g")
        .attr("cursor", "pointer")
        .attr("class", "node")

        .attr("transform", function(d) {
          return "translate(" + source.x0 + "," + source.y0 + ")";
        });

      nodeEnter.append("circle")
        //.attr("r", 1e-6)
        .attr("r", 30)
        .style("fill", function(d) {
          return (d._children) ? "lightsteelblue" : "#fff";
        })
        .style("stroke", function(d) {
          return (d._children) ? "#7B6490" : "#009498"
        }).on("mouseover",hover_div).on("mouseout",mouse_out).on("click", click);

      var defs = nodesLayer.append('defs');
      var clipPath = defs.append('clipPath')
        .attr('id', 'clip-circle'+div_id)
        .append('circle')
        .attr('r', 27);

      nodeEnter.append("image")
        .attr("xlink:href", function(d) {
          return getBase64FromImageUrl(d.image_url);
        })
        .attr("x", "-35px")
        .attr("y", "-30px")
        .attr("width", "70px")
        .attr("height", "60px")
        //.style("border-radius""50%")
        .attr('clip-path', 'url(#clip-circle'+div_id+')').on("mouseover",hover_div).on("mouseout",mouse_out).on("click", click);
      nodeEnter.append("text")

        .attr("y", function(d) {
          return d.children  || d._children ? 55 : 55;
        console.log(d.children)
        })
        .attr("dy", function(d){
            return d.children  || d._children ? 0 : 0;
        })
        .attr("text-anchor", function(d) {
          return d.children  || d._children ? "middle" : "middle";
        })

        .html(function(d) {
          return d.fullName;

        })
        .style("fill-opacity", 1)
        .style("cursor", "pointer")
        .style("fill", "blue")
        .call(wrap, 50)
        .on("click", function(d) {
                if(d.depth){
                    window.open(url+"&name="+d.fullName);
                }
            });
            nodeEnter.append("image")
              .attr("xlink:href", function(d) {
                return getBase64FromImageUrl("images/upvote.png");
              })
              .attr("x", "-30px")
              .attr("y", "95px")
              .attr("width", "40px")
              .attr("data-value","key-people")
              .attr("data-status","1")
              .attr("display",function(d){ return d.depth ? "" : 'none'})
              .attr("data-key",function(d){return d.id;})
              .attr("height", "30px").on("click", function(d) {
                  resetAttributes();
                    $('#feedback_text').attr('data-choice',1);
                    $('#feedback_text').attr('data-key',d.id);

                    people_tab = div_id;

                $('#feedback_text').attr('data-sec',"key_people");
                $('.modal-title').text(heading_processor("key_people")).css('text-transform','capitalize');
                $('#feedback_modal').modal({backdrop: 'static',
            keyboard: false},'show');

                    });
              nodeEnter.append("image")
                .attr("xlink:href", function(d) {
                  return getBase64FromImageUrl("images/downvote.png");
                })
                .attr("x", "-8px")
                .attr("y", "95px")
                .attr("width", "40px")
                .attr("data-value","key-people")
                .attr("data-status","0")
                .attr("display",function(d){ return d.depth ? "" : 'none'})
                .attr("data-key",function(d){return d.id;})
                .attr("height", "30px").on('click',function(d){
                  resetAttributes();
                  $('#feedback_text').attr('data-choice',0);
                  $('#feedback_text').attr('data-key',d.id);
                    people_tab = div_id;


                    $('#feedback_text').attr('data-sec',"key_people");
                    $('.modal-title').text(heading_processor("key_people")).css('text-transform','capitalize');
                    $('#feedback_modal').modal({backdrop: 'static',
                keyboard: false},'show');
                });


      // var bnt_div = nodeEnter.append("div").attr("class","like-btn").attr("text","sample")
      // .attr("y", function(d) {
      //   return d.children  || d._children ? 20 : 20;
      // })
      // .attr("dy", function(d){
      //     return d.children  || d._children ? -5 : 0;
      // });
      // bnt_div.append("a").attr("class","up-btn")
      // .attr("data-type","key_poeple").attr("data-key",function(d){
      //   return d.fullName;
      // })
      // .append("i").attr("class","fa fa-thumbs-up fa-lg")
      // .attr("title","Like");
      //nodeEnter.append("text")
      //  .attr("x", function(d) {
      //    return d.children || d._children ? -35 : 55;
      //  })
      //  .attr("dy", "0")
      //  .attr("text-anchor", function(d) {
      //    return d.children || d._children ? "end" : "start";
      //  })
      //  .text(function(d) {
      //    return d.title;
      //  })
      //  .style("fill-opacity", 1);
      //nodeEnter.append("text")
      //  .attr("x", function(d) {
      //    return d.children || d._children ? -35 : 55;
      //  })
      //  .attr("dy", "15")
      //  .attr("text-anchor", function(d) {
      //    return d.children  || d._children ? "end" : "start";
      //  })
      //  .text(function(d) {
      //    return  d.department ? "(" + d.department + ")" : "";
      //  })
      //
      //  .style("fill-opacity", 1);


      // Transition nodes to their new position.
      var nodeUpdate = node.transition()
        .duration(duration)
        .attr("transform", function(d) {
          return "translate(" + d.x + "," + d.y + ")";
        });

      nodeUpdate.select("circle")
        //.attr("r", 4.5)
        .attr("r", 30)
        .style("fill", function(d) {
          return d._children ? "lightsteelblue" : "#fff";
        });

      //nodeUpdate.select("text")
      //  .style("fill-opacity", 1);

      // Transition exiting nodes to the parent's new position.
      var nodeExit = node.exit().transition()
        .duration(duration)
        .attr("transform", function(d) {
          return "translate(" + source.x + "," + source.y + ")";
        })
        .remove();

      nodeExit.select("circle")
        //.attr("r", 1e-6);
        .attr("r", "30");

      nodeExit.select("text")
        .style("fill-opacity", 1e-6);

      // Update the links…
      var link = svg.selectAll("path.link")
        .data(links, function(d) {
          return d.target.id;
        });

      // Enter any new links at the parent's previous position.
      link.enter().insert("path", "g")
        .attr("fill", "none")
        .attr("stroke", "#ccc")
        .attr("stroke-width", "2px")
         .attr("class", "link")
        .attr("d", function(d) {
          var o = {
            x: source.x0,
            y: source.y0
          };
          return diagonal({
            source: o,
            target: o
          });
        });

      // Transition links to their new position.
      link.transition()
        .duration(duration)
        .attr("d", diagonal);

      // Transition exiting nodes to the parent's new position.
      link.exit().transition()
        .duration(duration)
        .attr("d", function(d) {
          var o = {
            x: source.x,
            y: source.y
          };
          return diagonal({
            source: o,
            target: o
          });
        })
        .remove();

      // Stash the old positions for transition.
      nodes.forEach(function(d) {
        d.x0 = d.x;
        d.y0 = d.y;
      });
    }

    // Toggle children on click.
    function click(d) {
      //root.children.forEach(collapse);
      if (d.children) {
        d._children = d.children;
        d.children = null;
      } else {
        d.children = d._children;
        d._children = null;
      }
      update(d);
    }
    function hover_div(d) {
        if(d.depth){
        var html = ''+d.title;
        if(d.department){
            html+= '</br>('+d.department+')';
        }

        div.transition()
            .duration(100)
            .style("opacity", 0.9);
        div	.html( html)
            .style("left", (d3.event.pageX) + "px")
            .style("top", (d3.event.pageY - 28) + "px")
            .style("padding", 10+ "px");
          }
  }
  function mouse_out(d){
        div.transition()
            .duration(500)
            .style("opacity", 0);
    }


}

function createSvg(divId, height, width){
  var svg_html = '<svg id="'+divId+'_svg" style="height:'+height+'; width:'+width+'px" ></svg>';
  $("#"+divId).append(svg_html);
}


function finacialChart(row, ydata, xdata, cnt, type, text, alldata, currency, format){
    var color = '';
    var rotate_angle = 0;
    if(type == 'annual'){
        color = '#7cb5ec';
    } else {
        color = '#48C9B0';
        rotate_angle = -35;
    }
    var data = [{
        values: alldata,
        key: "test",
        color: color
    }];
    var chart;
    var act_width = $( '#'+type+'_'+cnt).actual( 'outerWidth' );
    var margin = {left: 30, bottom: 50, top:50};
    var width = act_width - margin.left;
    createSvg(type+'_'+cnt, '350px', width);
    nv.addGraph(function() {
         var chart = nv.models.discreteBarChart()
             .x(function(d) { return d.label })
             .y(function(d) { return d.value })
             .staggerLabels(false)
             //.staggerLabels(historicalBarChart[0].values.length > 8)
             .showValues(false)
             .duration(250)

             ;
          chart.yAxis     //Chart x-axis settings
         .axisLabel('')
         .ticks(5)
         .tickFormat(d3.format('.2s'));
         chart.margin(margin);
          chart.tooltip.valueFormatter(function(d){var str = currency ? " "+currency : ''; var str1 = format ? " "+format : '';  return d+str1+str});
         chart.rotateLabels(rotate_angle);
         chart.color( function(d){ return color; } )

         d3.select('#'+type+'_'+cnt+'_svg')
             .datum(data)
             .call(chart);
         nv.utils.windowResize(chart.update);
         return chart;
     });
     var insertLinebreaks = function (t, d, width) {
         var el = d3.select(t);
         var p = d3.select(t.parentNode);
         p.append("foreignObject")
             .attr('x', 0)
             .attr("width", width)
           .append("xhtml:p")
             .attr('style','word-wrap: break-word; text-align:center; font-size:10px; font-weight:500; margin-bottom:20px;')
             .text(d);

         el.remove();

     };
     d3.select('#'+type+'_'+cnt+'_svg').append('text').attr('x', width / 2)
.attr('y', 10)
.attr('text-anchor', 'middle')
.attr('font-size', '10px')
.attr('class', 'chart-title')
.text(text).each(function(d){
  insertLinebreaks(this, text, width);
});



//     var chart = new Highcharts.Chart({
//     chart: {
//         renderTo: type+'_'+cnt,
//         type: 'column',
//         height: 300,
//         options3d: {
//             enabled: true,
//             alpha: 10,
//             beta: 15,
//             depth: 50,
//             viewDistance: 25
//         }
//     },
//     tooltip: {
//     formatter: function() {
//         return '<b>' + this.x + '</b><br><b>' + this.y + ' million US$</b>';
//
//     }
// },
//     legend:{
//         enabled: false
//     },
//     title: {
//         text: text,
//          style: {
//
//             fontWeight: 'bold',
//             fontSize:"10px"
//         }
//     },
//     xAxis: {
//         categories: xdata,
//
//     },
//     yAxis: {
//         title: 'test'
//     },
//     credits: {
//         enabled: false
//     },
//     subtitle: {
//         text: ''
//     },
//     plotOptions: {
//         column: {
//             depth: 25
//         }
//     },
//     series: [{
//         data: ydata,
//         color: color
//     }]
// });
}

function createGeographData(data){

console.log('geo_data++++++++++++++++', data);

   //data = {'Europe': ['FR', 'IE', 'PL', 'ES'], 'Other': ['SE ASIA'], 'Asia': ['CN']};
   var graph = []
   for(key in data){
      var graph_data = {};

       if(key != "Other" & key.trim() != "source_link"){
           if (data[key] && data[key] !== "") {
             for(sub_key in data[key]){

                 graph.push({'name':data[key][sub_key].name, 'code':data[key][sub_key].code, 'latitude':data[key][sub_key].latitude, 'longitude':data[key][sub_key].longitude});
             }
           }


       } else {
           if(key == "source_link") {
                if(data[key]){
                   //console.log(data[key]);
                   setSource('sec8',data[key]);
               }
           }
       }
   }
  geograph(graph);

}

function geograph(data){
   console.log("++++++",data);


   var width = 1100,
    height = 400;

var projection = d3.geo.mercator()
    .center([0, 5 ])
    .scale(100)
    //.rotate([-180,0]);
$("#geographical_presence_graph").html('');
var svg = d3.select("#geographical_presence_graph").append("svg")
    .attr("width", width)
    .attr("height", height);

// Define the div for the tooltip
var div = d3.select("body").append("div")
    .attr("class", "tooltip2")
    .style("opacity", 0);

var path = d3.geo.path()
    .projection(projection);

var g = svg.append("g");

// load and display the World
d3.json("js/world-110m2.json", function(error, topology) {
console.log("-----",topology);
// load and display the cities

    g.selectAll("path")
      .data(topojson.object(topology, topology.objects.countries)
          .geometries)
    .enter()
      .append("path")
      .attr("d", path);

    g.selectAll("circle")
       .data(data)

       .enter()
        //.append("a")
        //   .attr("xlink:href", function(d) {
        //     return "https://www.google.com/search?q="+d.city;}
        //   )
       .append("circle")
       .attr("cx", function(d) {
               return projection([d.longitude, d.latitude])[0];
       })
       .attr("cy", function(d) {
               return projection([d.longitude, d.latitude])[1];
       })
       .on("mouseover", function(d) {
            div.transition()
                .duration(200)
                .style("opacity", .9);
            div	.html("Presence:" + "<br/>"  + d.name)
                .style("left", (d3.event.pageX) + "px")
                .style("top", (d3.event.pageY - 28) + "px");
            })
        .on("mouseout", function(d) {
            div.transition()
                .duration(500)
                .style("opacity", 0);
        })
       .attr("r", 7)
       .style("fill", "rgba(124,181,236,0.5)")
       .style("stroke" , "#7cb5ec");
       console.log("+++",data)




});


// zoom and pan
var zoom = d3.behavior.zoom()
    .on("zoom",function() {
        g.attr("transform","translate("+
            d3.event.translate.join(",")+")scale("+d3.event.scale+")");
        g.selectAll("circle")
            .attr("d", path.projection(projection));
        g.selectAll("path")
            .attr("d", path.projection(projection));
  });


svg.call(zoom)

  $('.geo_table').html('');
if (checkObject(data)) {
  console.log("tableDataaaaaaaaaaaaaaaa", data);
   var table_html = '';
   var i = 1;
   // table_html += '<tr class="geo-row"><td class="geo-td"><strong>Presence</strong></td><td class="text-center geo-td">Feedback</td></tr>';
   for(var key in data){
       if(i==1){

          table_html += '<tr class="geo-row">';
       }
       if (data[key]){

          // table_html += '<td class="geo-hd" >'+ data[key].name +'<span class="no_of_presence" data-toggle="modal" data-target="#addrs_list">(20)</span></td><td class="text-center geo-td"><div class="like-btn"><a href="" class="up-btn" data-value="geographical_presence" data-key="'+data[key].code+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="geographical_presence" data-key="'+data[key].code+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div></td>';
          table_html += '<td class="geo-hd countryTd" data-attr="'+data[key].code+'">'+ data[key].name +'</td><td class="text-center geo-td"><div class="like-btn"><a href="" class="up-btn" data-value="geographical_presence" data-key="'+data[key].code+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="geographical_presence" data-key="'+data[key].code+'" ><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div></td>';
       }
       i++;
       if (i==4) {
           table_html+='</tr>';
           i=1;
       }

   }
   var final_html = '<table><tbody>' + table_html + '</tbody></table>';
   $("#geo_table").html(final_html);
 }
}

/*
* this function gets clients timezone
* params --
* return timezone
*/
function getTimeZone(){
  return jstz.determine().name();
}

function createDownloadLink(link){
    //link  = "images/bar-graph.png";
    selected_tab_list = [];
    //console.log("data given",link);
    var btn = $('.dwnld-btn');
    var checkboxContainer = $(".tabs_checkbox");
    selected_tab_list = [];
    btn.show();
    //checkboxContainer.show();
    //setTimeout(function(){
    //      checkboxContainer.css('visibility' , 'visible');
    //
    //for(var row in map_dct_tab){
    //
    //    var sec_name = map_dct_tab_sec[row];
    //    var class_sec = ".class_" + sec_name;
    //    console.log(class_sec,"---------",$(class_sec).siblings().css('visibility'));
    //    if ($(class_sec).siblings().css('visibility') === 'hidden') {
    //
    //    }
    //}
    // },2000);

    if (link.flag && link.flag == 'selected') {
      var source = window.location.href;

      socket.emit('log_download',{"page":source, "link": link.link_str});
        window.open(link.link_str, '_blank');
    } else {
      if (link.link_str) {
         //console.log("lllllllllinkrrrrrr",typeof link);
        btn.prop('href',link.link_str);
      } else {
        //console.log("lllllllllink",link);
        btn.prop('href',link);
      }

    }
}
