function countrySelector(data){
      var html = "";
      if(checkObject(data)){
        // console.log(data);
        html += '<option vlaue="all" data-name="all" selected >All</option>';
        for(var row in data){
            html += '<option vlaue="'+data[row].duns+'" data-name="'+data[row].countryname+'">'+data[row].countryname+'</option>';


        }
      }
      return html;
    }

    function createCountrySelector(data){
      var html ="";

      html = countrySelector(data);
      $('#select_country').append(html);

      $('.selectpicker').selectpicker('refresh');
    }

$(document).ready(function(){
    $(document).on('change','#select_country',  function(){
        var data = {};
        if ($(this).val()) {
          data['countryname'] = $(this).attr('data-name');
            data['duns'] = $(this).val;

            socket.emit("get_country_data_ict",data);
        }
    });
});
