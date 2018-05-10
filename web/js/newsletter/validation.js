$(document).ready(function(){
  // var ht = $("#err").html();
  // if (ht) {
  //   console.log("ht",ht);
  //     if (ht=="#error") {
  //         var html = '<div class="alert alert-danger alert-dismissible" role="alert"><span>Username or password is incorrect.</span></div>';
  //         $('#error').append(html);
  //         if($('.alert').length){
  //           setTimeout(function() {$('.alert').remove();},5000);
  //         }
  //     } else {
  //         if($('.alert').length){
  //           setTimeout(function() {$('.alert').remove();},5000);
  //         }
  //     }
  // }
  $('#newsletter_form').formValidation("destroy").find('[name="company"]')
            .change(function (e) {
              console.log("changed");
                $('#newsletter_form').formValidation('revalidateField', 'company');
            })
            .end().find('[name="users"]')
            .change(function (e) {
                $('#newsletter_form').formValidation('revalidateField', 'users');
            })
            .end().formValidation({
    framework: 'bootstrap',
    excluded: ':disabled',
      icon: {
          valid: 'glyphicon glyphicon-ok',
          invalid: 'glyphicon glyphicon-remove',
          validating: 'glyphicon glyphicon-refresh'
      },
      fields: {
          title: {
              message: 'The title is not valid',
              validators: {
                  notEmpty: {
                      message: 'The title is required and can\'t be empty'
                  },
                  stringLength: {
                      min: 3,
                      max: 30,
                      message: 'The title must be more than 3 and less than 30 characters long'
                  }

              }
          },
          time: {
              message: 'The time is not valid',
              validators: {
                  notEmpty: {
                      message: 'The time is required and can\'t be empty'
                  }

              }
          },
          timeZone: {             
              validators: {
                  notEmpty: {
                      message: 'The timeZone is required and can\'t be empty'
                  }

              }
          },
          frequency: {
              validators: {
                  notEmpty: {
                      message: 'The frequency is required and can\'t be empty'
                  }

              }
          },
          company: {
              message: 'The company is not valid',
              validators: {
                  notEmpty: {
                      message: 'The company is required and can\'t be empty'
                  }
              }
          },
          users: {
              message: 'The users is not valid',
              validators: {
                  notEmpty: {
                      message: 'The user is required and can\'t be empty'
                  }

              }
          }
      }
  }).on('success.form.fv',function(e){
    e.preventDefault();
    console.log("===================ffffff");
   // Get the form instance
   var $form = $(e.target);
   // and the FormValidation instance
   var fv = $form.data('formValidation');
      
  })
  .on('error.form.fv',function(e){
    e.preventDefault();
    console.log("===================errrrrrrrooooooor");
   // Get the form instance
   var $form = $(e.target);

   // and the FormValidation instance
   var fv = $form.data('formValidation');
      
  });

  $('#news_form').formValidation("destroy").formValidation({
    framework: 'bootstrap',
       icon: {
           valid: 'glyphicon glyphicon-ok',
           invalid: 'glyphicon glyphicon-remove',
           validating: 'glyphicon glyphicon-refresh'
       },
      fields: {
          news_heading: {
              message: 'The heading is not valid',
              validators: {
                  notEmpty: {
                      message: 'The heading is required and can\'t be empty'
                  },
                  stringLength: {
                      min: 3,
                      max: 5000,
                      message: 'The heading must be more than 3 and less than 5000 characters long'
                  }

              }
          },
          news_description: {
              message: 'The description is not valid',
              validators: {
                  notEmpty: {
                      message: 'The description is required and can\'t be empty'
                  },
                  stringLength: {
                      min: 3,
                      // max: 5000,
                      message: 'The description must be more than 3 characters long'
                  }

              }
          },
          news_link: {
              message: 'The link is not valid',
              validators: {
                   uri: {
                       message: 'The link address is not valid'
                   }
               }
          },

            news_image: {
               validators: {
                   file: {
                       extension: 'jpeg,png',
                       type: 'image/jpeg,image/png',
                       maxSize: 2048 * 1024,
                       message: 'The selected file is not valid'
                   }
              }
           },



      }
  }).on('success.form.fv',function(e){
    e.preventDefault();
    console.log("===================ffffff");
   // Get the form instance
   var $form = $(e.target);

   // and the FormValidation instance
   var fv = $form.data('formValidation');


  });
});
