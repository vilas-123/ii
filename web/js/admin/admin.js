/*
*Add all adminPage related functionality here
*/



/*
* this function creates html list for given data
* params data {}
* return string (html of list)
*/
function createList(data){

  var html = '';
  if (checkObject(data)) {   

    for(var key in data){ 

        html += "<li class='list-group-item'>"

        if (data[key].name) {
          html += "<a href='#'>" + data[key].name+ "</a>"
        }

        if (data[key].cnt) {
          html += "<span class='badge'>" + data[key].cnt+ "</span>";
        }
              
      "</li>"   
    }
 
}
   return html;
}

function createTopUserList(data, key, divId){
    
    if (checkObject(data[key])) {      

      setTimeout(function(){$("#"+ divId).find(".loader").hide();}, 1000);
      
      var html = createList(data[key]);
        $('#'+ divId).html(html);

    }else{

      // console.log($(divId).find(".loader"));

      setTimeout(function(){$("#"+ divId).find(".loader").hide();}, 1000);
      showAlert (divId);
    }
    
  }


/*
* this function no of downloaded files
* params data {}
* return string ()
*/  
function noOfFiles(data ,key, divId){
  var text = "";

  if (checkObject(data)) {

    if(data[key]){
      var text = data[key] ;
    $('#'+ divId).text(text);
  }
    $('#'+ divId).text("--");

  }

    return text;
}

// function noOfDownloadedFiles(data , key , divId){
//   var text;
  
// }

 




$(document).ready(function(){
  // initiaze dates

 
var admindata = {
          "top_users":[ {"name":"Johnathan Doe","cnt":10},
                        {"name":"Johnathan Doe","cnt":20},
                        {"name":"Johnathan Doe","cnt":30}, 
                        {"name":"Johnathan Doe","cnt":60},
                        {"name":"Johnathan Doe","cnt":70},
                        {"name":"Johnathan Doe","cnt":80}
                      ],
          "top_users_based_session":[ {"name":"Johnathan Doe","cnt":10},
                                      {"name":"Johnathan Doe","cnt":20},
                                      {"name":"Johnathan Doe","cnt":30}, 
                                      {"name":"Johnathan Doe","cnt":60},
                                      {"name":"Johnathan Doe","cnt":70},
                                      {"name":"Johnathan Doe","cnt":80}
                                    ],
            "top_account_searches":[  {"name":"Cognizant Technology Limited Pune, India","cnt":10},
                                      {"name":"Tata Communication Pune, India","cnt":20},
                                      {"name":"IBM Technology Limited Pune, India","cnt":30}, 
                                      {"name":"IBM Technology Limited Pune, India","cnt":60},
                                      {"name":"Cognizant Technology Limited Pune, India","cnt":70},
                                      {"name":"Infosys Technology Limited Pune, India","cnt":80}
                                    ],

          "file_download":500,
          "failed_quries":400
        };


createTopUserList(admindata , "top_users" , "topUsersList"); 
createTopUserList(admindata , "top_users_based_session" , "topUsers_based_on_session"); 
createTopUserList(admindata , "top_account_searches" , "top_account_searches"); 

noOfFiles(admindata ,"file_download", "no_of_files_downloaded");
noOfFiles(admindata ,"failed_quries", "no_of_failed_queris");

});
