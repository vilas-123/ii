/*added for graph functionality*/




function setSource(tab_data){
  if (tab_data && tab_data.source_link){
      console.log("tab_data", tab_data);
      var source_links = "Source Link(s): ";
      for (var link_index in tab_data.source_link){
          var source_number = parseInt(link_index)+1;
          source_links += `<a href="` +(tab_data.source_link)[link_index]+ `" target="_blank" style="color:#fff;"> source`+ source_number +`</a>&nbsp;&nbsp;&nbsp;`;
      }

      $(".source_links").append(source_links);
  }
}

// set finance data for graph in ui
function setFinannce(outer_keys, inner_keys, tab_data, data){
  if(outer_keys.length > 0 ){
      if (outer_keys[0] == "yearly"){
          for (var k in tab_data.yearly){
              if (inner_keys.indexOf(k) == -1) {
                  delete tab_data.yearly[k]
              }
          }
          callYearly(data, tab_data);
      }else if (outer_keys[0] == "quarterly") {
          for (var k in tab_data.quarterly){
              if (!inner_keys.indexOf(k) == -1) {
                  delete tab_data.yearly[k]
              }
          }

          callQuarterly(data, tab_data);
      }else{
          for (var k in tab_data.yearly){
              if (!inner_keys.indexOf(k) == -1) {
                  delete tab_data.yearly[k]
              }
          }

          callYearly(data, tab_data);
      }
  }else{

      for (var k in tab_data.yearly){
          if (!inner_keys.indexOf(k) == -1) {
              delete tab_data.yearly[k]
          }
      }

      callYearly(data, tab_data);
  }
}


function setIct(outer_keys, inner_keys, tab_data){
  if (outer_keys.length > 0) {
      if (outer_keys.indexOf("bySegment") != -1) {
          var chart_created = false;

          for (var k in tab_data.bySegment){

              if (inner_keys.indexOf(k) != -1) {

                  if (checkObject(tab_data.bySegment[k].subSegment)){
                      console.log("===>>", tab_data.bySegment[k].subSegment);
                      var returned_data = converPercentageFormat(tab_data.bySegment[k].subSegment)
                      createICTchart('bySegment', returned_data, '');
                      chart_created = true;
                  }

              }
          }
          if (!chart_created) {
              if (checkObject(tab_data.byFunction)){
                  createICTchart('byFunction', tab_data.byFunction, '');
              }
              if (checkObject(tab_data.byChannel)){
                  createICTchart('byChannel', tab_data.byChannel, '');
              }


          }
      }else{
          if (outer_keys.indexOf("byFunction") != -1 && checkObject(tab_data.byFunction)) {
              createICTchart('byFunction', tab_data.byFunction, '');
          }

          if (outer_keys.indexOf("byChannel") != -1 && checkObject(tab_data.byChannel) ) {
              createICTchart('byChannel', tab_data.byChannel, '');
          }
      }
  }else{
      if (checkObject(tab_data.byFunction)) {
          createICTchart('byFunction', tab_data.byFunction, '');
      }

  }
}

function createRecentDevelopmentTable(data){

    var html_div = '';
    var keys = Object.keys(data)
    keys.sort().reverse()

    console.log("in recet");
    for(var ind in keys){
        var rowspan = 0;
        var year = keys[ind]

		var cnt = 0;

        if(data[year] instanceof Object){

            if (year == "intent_data_graph") {
                continue;
            }
              rowspan = data[year].length;

              html_div += '<tr>';
              html_div += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+heading_processor(year)+'</td>';
              rowspan += 1;
              for ( var i = 0 ; i < data[year].length; i++){
              //for ( var i =  data[year].length -1 ; i >= 0; i--){
                  if(cnt > 0){
                      html_div += '<tr>';
                  }
                  var str = '';
                  if(data[year][i].indexOf("Source") !== -1){

                      var link = data[year][i].split(/Source\s?:\s?/);

                      //if(link[1].indexOf("kable") !== -1){
                           //str = link[0]+'&nbsp;Source:[kable]';
                      //} else {
                           str = link[0]+'<br>Source: <a href="'+link[1]+'" target="_blank">'+link[1]+'</a>';
                      //}

                  } else{
                      str = data[year][i];
                  }
                  // var str1 = '<div class="like-btn"><a href="" class="up-btn" data-value="recent_development" data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-up fa-lg" title="like"></i></a><a href="" class="down-btn" data-value="recent_development"  data-key="'+year+"_"+(i + 1)+'"><i class="fa fa-thumbs-down fa-lg" title="Unlike"></i></a></div>';
                  html_div += '<td class="v-align " >'+str+'</td>';
                  html_div += "</tr>";
                  cnt = cnt +1;
              }


        }
    }
    //console.log(html_div);
    $('#development_table').show();
    $('.development-table').show();
    $('#development_table').html(html_div);

}

function setRecentDevelopment(outer_keys, inner_keys, data){
    if (checkObject(data)) {
      console.log("innnnnnnnnnnnnnnnnn");
            for(var row in data){
              if (inner_keys.indexOf(row) !== -1 && row == "intent_data_graph") {
                  convertDataForIntentChart(data[row]);
                  break;
              } else {
                  createRecentDevelopmentTable(data);
                  break;
              }
            }

    }
}

function dataParser(data){
  switch (data.attributes.json_type) {
    case "finance":
          setFinannce(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json, data)
      break;
      case "ict":
            setIct(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
        break;
        case "recent_development":
              console.log("innnnnnnnnnnnnnnnnn");
              setRecentDevelopment(data.attributes.attributes_data.outer_keys, data.attributes.attributes_data.inner_keys, data.data_json)
          break;
    default:

  }

}

function convertDataForIntentChart(data){
  var categories_data =  [];
  var series_data = [];
  $('#intent_chart').show();
  var cnt = 1;
  for (var row in data) {
    //console.log("_____________",data[row]);
        var sub_series = {};
        sub_series["name"] = heading_processor(row);
        sub_series["data"] = [];
        if (cnt <= 3) {
          sub_series["visible"] = true;
        } else {
          sub_series["visible"] = false;
        }
        cnt++;
      for(var sub_row in data[row]){
        //console.log(data[row][sub_row],"========", row);
        categories_data.push(data[row][sub_row].week);
        sub_series["data"].push(data[row][sub_row].score);


      }
    series_data.push(sub_series);

  }
  console.log("data",series_data);
  Highcharts.chart('intent_chart', {
    chart:{
      height: 400,
    },
    title: {
        text: 'Weekly Intent Chart'
    },

    subtitle: {
        text: ''
    },

    yAxis: {
        title: {
            text: ''
        }
    },
    credits: {
       enabled: false
   },
    legend: {
        layout: 'vertical',
        align: 'right',
        verticalAlign: 'middle'
    },
    xAxis: { categories: categories_data},



    series: series_data

});

  };
