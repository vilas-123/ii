$(document).ready(function(){
  var ht = $("#err").html();
  if (ht) {
    console.log("ht",ht);
      if (ht=="#error") {
          var html = '<div class="alert alert-danger alert-dismissible" role="alert"><span>Username or password is incorrect.</span></div>';
          $('#error').append(html);
          if($('.alert').length){
            setTimeout(function() {$('.alert').remove();},5000);
          }
      } else {
          if($('.alert').length){
            setTimeout(function() {$('.alert').remove();},5000);
          }
      }
  }
  $('#login-form').bootstrapValidator({
      message: 'This value is not valid',
      feedbackIcons: {
          valid: 'glyphicon glyphicon-ok',
          invalid: 'glyphicon glyphicon-remove',
          validating: 'glyphicon glyphicon-refresh'
      },
      fields: {
          username: {
              message: 'The username is not valid',
              validators: {
                  notEmpty: {
                      message: 'The username is required and can\'t be empty'
                  },
                  stringLength: {
                      min: 3,
                      max: 30,
                      message: 'The username must be more than 6 and less than 30 characters long'
                  }

              }
          },
          password: {
              validators: {
                  notEmpty: {
                      message: 'The password is required and can\'t be empty'
                  },
                  identical: {
                      field: 'confirmPassword',
                      message: 'The password and its confirm are not the same'
                  }
              }
          },


      }
  });
});
