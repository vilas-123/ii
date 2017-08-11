/* this file contains common functionality for admin panel*/

var socket;
/*
* this function checks if object or array is empty
* params object or array
* return boolean false if empty otherwise false
*/
function checkObject(object){

    if(object){
        if(object instanceof Object){
            return $.isEmptyObject(object) ? false : true;
        }
        else if(object instanceof Array){
            return object.length > 0 ? true : false;
        }
    } else {

        return false;
    }
}
/*
* this function converts string into capitalize also replce '_' with ' '
* params string
* return string
*/
function heading_processor(key){
   split_list = [];
   split_list = key.split("_");
   final_key = "";
   if(split_list){
        for (var i in split_list){
           f= split_list[i].charAt(0).toUpperCase() + split_list[i].slice(1);
           final_key += f + " ";
        }
   }
   return final_key;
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
* this is an common ready event for socket connection
* params --
* return --
*/
$(document).ready(function(){

  var protocol = getProtocol();

  var hdn_element = $("#host_port");

  var host = hdn_element.attr("data-host");

  var port = hdn_element.attr("data-port");

  if (host && port) {
    // TODO: add error msg here
  }
  try {
      socket = io.connect(host + ":" + port);
  } catch (e) {
    // TODO: handle error;
  }


});
