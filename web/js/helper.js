function countrySelector(data){
      var html = "";
      if(checkObject(data)){
        // console.log(data);
        html += '<option value="all" selected >All</option>';
        for(var row in data){
            html += '<option value="'+data[row].country_name+'">'+data[row].country_name+'</option>';


        }
      }
      return html;
    }

    function createCountrySelector(data){
      var html ="";
      $('#ict_country').show();
      html = countrySelector(data);
      $('#select_country').append(html);

      // $('.selectpicker').selectpicker('refresh');
    }

$(document).ready(function(){

});
