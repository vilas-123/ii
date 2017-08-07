//var MongoClient = require('mongodb').MongoClient;

function validate(ques_1_value, ques_2_value, ques_3_value, reason_value){

    // if (ques_1_value == "select"){
    //     alert("Please select option for 1st question");
    //     return 0;
    // }
    // if (ques_2_value == "select"){
    //     alert("Please select option for 2nd question");
    //     return 0;
    // }
    // if (ques_3_value == "select"){
    //     alert("Please select option for 3rd question");
    //     return 0;
    // }
    // if (reason_value === ""){
    //     alert("Please provide us your reason for ratings.");
    //     return 0;
    // }
    return 1;
}




//function addTOoDB(ques_1_value, ques_2_value, ques_3_value, reason_value){
//    console.log("Add to db");
//     $("#main_div").css("display", "none");
//     gh();
//    //insert();
//
//
//}

$(document).ready(function(){
    //
    //$("#btnSubmit").click(function(){
    //    var ques_1_value = $('#ques_1').find(":selected").text();
    //    var ques_2_value = $('#ques_2').find(":selected").text();
    //    var ques_3_value = $('#ques_3').find(":selected").text();
    //    var reason_value = $('#textarea').val();
    //    add_to_db = validate(ques_1_value, ques_2_value, ques_3_value, reason_value);
    //    if (add_to_db == 1){
    //        addTOoDB(ques_1_value, ques_2_value, ques_3_value, reason_value);
    //    }
    //    
    //});

    //$("#feedbackform").click(function(){
    //    console.log("button clicked");
    //    $("#main_div, #cover").css("display", "block");
    //    $("#ques_1").val('select');
    //    $("#ques_2").val('select');
    //    $("#ques_3").val('select');
    //    $('#textarea').attr("placeholder", "Please could you tell us the reasons for your ratings").val("");
    //    $("#feedbackform").attr("disabled", true);
    //    $("#msgWindow").hide();
    //
    //});
    //
    // $("#closebtn").click(function(){
    //    $("#main_div, #cover").css("display", "none");
    //    $("#feedbackform").attr("disabled", false);
    //    $("#msgWindow").show();
    //});
});
