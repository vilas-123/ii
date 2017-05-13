// For readmore

$(document).ready(function() {
    // Configure/customize these variables.
    var showChar = 200;  // How many characters are shown by default
    var ellipsestext = "...";
    var moretext = "show more";
    var lesstext = "show less";
    
    // SWOT
        $('.swot-sec-overlay').removeClass('animated zoomOut');
        $('.read-more').click(function(e){
            e.preventDefault();
        var color = {'weaknesses':'blue-bg','strengths':'grey-bg', 'threats':'green-bg', 'opportunities':'orange-bg'};    
        var id = $(this).parent().attr('id');
        var div_id = id.split('_')[0];
        
        $('.swot-sec-overlay').addClass(color[div_id]);
        $('#overlay_html').html($('#'+div_id).html());
        div_id = div_id.charAt(0).toUpperCase() + div_id.slice(1);
        $('#overlay_title').text(div_id);
        $('.swot-sec-overlay').fadeIn();
        $('.swot-sec-overlay').removeClass('animated zoomOut');
        $('.swot-sec-overlay').addClass('animated zoomIn');
        });
        
        $('.swot-sec-overlay .tab-title i').click(function(){
        $('.swot-sec-overlay').fadeOut();
        $('.swot-sec-overlay').removeClass('animated zoomIn');
        $('.swot-sec-overlay').addClass('animated zoomOut');
        });

    // mScustomScroll
    $(".swot-sec-overlay .swot-sec-inner").mCustomScrollbar();
   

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
    //createICTchart('ict_graph');
    //createICTchart('ict_graph1');
    
    var data = [{"yearly":{"Income After Tax":{"2015":"239817","2014":"192171","2016":"267547"},"Total Revenue":{"2015":"2461044","2014":"2279438","2016":"2570756"},"Income Before Tax":{"2015":"301754","2014":"249590","2016":"329645"},"Cost of Revenue":{"2015":"1493547","2014":"1378088","2016":"1554707"},"Gross Profit":{"2015":"967497","2014":"901350","2016":"1016049"},"Net Income":{"2015":"239817","2014":"192002","2016":"269684"},"Operating Income":{"2015":"334192","2014":"294031","2016":"340777"}},"quarterly":{"Income After Tax":{"Q1'2016":"58276.0","Q3'2016":"68045.0","Q2'2016":"64349.0","Q4'2016":"76877.0"},"Total Revenue":{"Q1'2016":"609703","Q3'2016":"648783","Q2'2016":"630523","Q4'2016":"681747"},"Income Before Tax":{"Q1'2016":"70519","Q3'2016":"85243","Q2'2016":"79744","Q4'2016":"94139"},"Cost of Revenue":{"Q1'2016":"372848","Q3'2016":"392432","Q2'2016":"383755","Q4'2016":"405672"},"Gross Profit":{"Q1'2016":"236855","Q3'2016":"256351","Q2'2016":"246768","Q4'2016":"276075"},"Net Income":{"Q1'2016":"58565","Q3'2016":"68779","Q2'2016":"65231","Q4'2016":"77109"},"Operating Income":{"Q1'2016":"75622","Q3'2016":"87124","Q2'2016":"79940","Q4'2016":"98091"}},"company_name":"Genpact Limited"}];
   
    createHtmlForFinancial('Annual Reports', data[0].yearly, 'anual_financial', 'annual');
    setTimeout(function(){
        createFinancialData(data[0].yearly, 'annual');
    },1000)
    createHtmlForFinancial('Quarterly Reports', data[0].quarterly, 'quarterly_financial', 'quarterly');
    setTimeout(function(){
        createFinancialData(data[0].quarterly, 'quarterly');
    },1000)
    
    var ict_data = {"byFunction":[{"y":"10.72","name":"Communications"},{"y":"20.66","name":"Data centre"},{"y":"12.18","name":"Applications"},{"y":"100.0","name":"Total ICT Expenditure"},{"y":"9.62","name":"Management"},{"y":"16.02","name":"Network"},{"y":"15.24","name":"End-user computing"},{"y":"15.55","name":"Service desk"}],"bySegment":{"Consulting":{"subSegment":[{"name":"Systems planning & design consulting","value":"38.78"},{"name":"Disaster recovery & business continuity planning","value":"30.53"},{"name":"Total ICT Expenditure","value":"100.0"},{"name":"Training, education, and other consulting","value":"30.69"},{"name":"Consulting","value":"100.0"}],"value":"11.43"},"Hardware":{"subSegment":[{"name":"Infrastructure as a service","value":"8.71"},{"name":"Hardware","value":"100.0"},{"name":"Security","value":"15.4"},{"name":"Peripherals","value":"8.24"},{"name":"Network & communications","value":"18.43"},{"name":"Desktops/laptops/thin clients","value":"13.8"},{"name":"Servers","value":"14.5"},{"name":"Mobile devices","value":"11.2"},{"name":"Storage","value":"9.71"},{"name":"Total ICT Expenditure","value":"100.0"}],"value":"16.01"},"IT services":{"subSegment":[{"name":"Desktop services & user support","value":"13.53"},{"name":"Storage services","value":"14.36"},{"name":"IT services","value":"100.0"},{"name":"Systems integration","value":"13.37"},{"name":"Other","value":"2.45"},{"name":"Hosting & data centre services","value":"18.45"},{"name":"Total ICT Expenditure","value":"100.0"},{"name":"Application services","value":"19.8"},{"name":"Security & privacy services","value":"18.04"}],"value":"15.16"},"Other":"8.91","Communications services":{"subSegment":[{"name":"Broadband","value":"15.64"},{"name":"Other","value":"1.97"},{"name":"Network","value":"16.17"},{"name":"Mobile data","value":"10.71"},{"name":"Fixed voice","value":"11.32"},{"name":"Conferencing services","value":"12.3"},{"name":"Communications services","value":"100.0"},{"name":"SD-WAN","value":"10.25"},{"name":"Mobile voice","value":"12.35"},{"name":"Managed & hosted IP PBX","value":"9.29"},{"name":"Total ICT Expenditure","value":"100.0"}],"value":"13.29"},"Software":{"subSegment":[{"name":"Software infrastructure","value":"16.58"},{"name":"Other","value":"5.15"},{"name":"Software","value":"100.0"},{"name":"IT Management software","value":"19.78"},{"name":"Enterprise applications","value":"19.68"},{"name":"Information management","value":"19.13"},{"name":"Security","value":"19.68"},{"name":"Total ICT Expenditure","value":"100.0"}],"value":"14.61"}},"byChannel":[{"y":"12.82","name":"IT services providers/consulting firms"},{"y":"13.37","name":"Local resellers of technology products"},{"y":"13.28","name":"Telcos"},{"y":"20.59","name":"Internal development and maintenance"},{"y":"18.67","name":"Technology(product)vendors(direct)"},{"y":"12.71","name":"Systems integrators"},{"y":"8.57","name":"Specialist outsourcers"},{"y":"100.0","name":"Total ICT Expenditure"}]};
    
    //fakewaffle.responsiveTabs(['xs', 'sm']);

    //createICTchart('byFunction', ict_data.byFunction, '');
    //createICTchart('byChannel', ict_data.byChannel, '');
    //createICTtable(ict_data.bySegment);
    //overview();
    //swot();
    //setTimeout(function(){
    //    orgChart();
    //},5000)
    
    var statergy_data = [
        {
                                "text":"Major Heading Information",
                               "subtext":{
                                                 "sub_heading":"Sub Header information",
                                                  "subtext":[
                                                     {    "heading":"Each point of topic",
                                                          "subtext":["point 1","point2"] 
                                                         },{    "heading":"Each point of topic",
                                                          "subtext":["point 1","point2"] 
                                                         }
                                                  ]
                                                 }
        },
        {
                                "text":"Major Heading Information",
                               "subtext":{
                                                 "sub_heading":"Sub Header information",
                                                  "subtext":[
                                                     {    "heading":"Each point of topic",
                                                          "subtext":["point 1","point2"] 
                                                         },{    "heading":"Each point of topic",
                                                          "subtext":["point 1","point2"] 
                                                         }
                                                  ]
                                                 }
        }
        ];
    
    
});

function createICTtable(data)
{
    var table1_html = '';    
    var table2_html = '';
    var other_html = '';
    console.log(data)
    for(var row in data){
        var rowspan = 0;
        html = '';
		var cnt = 0;
        if(data[row] instanceof Object){
        
            rowspan = data[row].subSegment.length;
            
            
            console.log("row out",row);
            if(data[row].subSegment.length > 0) {
                html += '<tr>';
                html += '<td class="v-align grey-bg" rowspan="'+rowspan+'">'+data[row].value+'</td>';
                html += '<td class="v-align blue-bg" rowspan="'+rowspan+'">'+row+'</td>';
                for(sub_row in data[row].subSegment){
                
                    console.log("len",data[row].subSegment.length);
                    console.log("row",row);
                    
                        
                        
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
                    console.log("sdfgdfgdfg",row);
                    if (row == "Other") {
                        other_html = '<tr>';
                        other_html += '<td class="v-align grey-bg" rowspan="3">'+data[row].value+'</td>';
                        other_html += '<td class="v-align blue-bg" rowspan="3">'+row+'</td>';
                        other_html += '<td>&nbsp;-</td><td>&nbsp;-</td></tr><tr><td>&nbsp;-</td><td>&nbsp;-</td></tr><tr><td>&nbsp;-</td><td>&nbsp;-</td></tr>';
                    }
                }
            
        } else {
                other_html = '<tr>';
                other_html += '<td class="v-align grey-bg" rowspan="3">'+data[row].value+'</td>';
                other_html += '<td class="v-align blue-bg" rowspan="3">'+row+'</td>';
                other_html += '<td>&nbsp;-</td><td>&nbsp;-</td></tr><tr><td>&nbsp;-</td><td>&nbsp;-</td></tr><tr><td>&nbsp;-</td><td>&nbsp;-</td></tr>';
                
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


function createFinancialData(yearly, type)
{
    var cnt = 0;
    for(var row in yearly){
         ydata = [];
         xdata = [];
         
        // only for yearly data
        
        
        //finacialChart(row,);
        for(var sub_row in yearly[row]){
            ydata.push(parseInt(yearly[row][sub_row]));
            xdata.push(sub_row)
            
               
                    
        }
        finacialChart(row, ydata, xdata, cnt, type);
        cnt = cnt + 1
    }
}
function createHtmlForFinancial(title, data, div_id, type)
{
    
    var html = '';
    var id = 0;
    var cnt = 0;
    html = '<h3 class="">'+title+'</h3>';    
    html += '<div class="row financial-sec-inner">';
    var keys = Object.keys(data);
    var last = keys[keys.length-1];
    console.log(last);
    for(row in data){
        
        
        if(cnt>=2){
            html += '</div> <!--/row-->';
            if(last == row){
                html += '<div class="row financial-sec-inner-last">';
            } else {
                html += '<div class="row financial-sec-inner">'; 
            }    
        }
        
            html +=	'<div class="col-lg-6 col-md-6 col-sm-6">';
                html += '<div class="annual-graphSec">';
                    html += '<h4 class="title">'+row+'</h4>';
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
    $('#'+div_id).html(html);
    
    								
}



function createICTchart(type, data, title)
{
    console.log('sdsadasd');
    var colors = Highcharts.getOptions().colors;
    var browserData = [];
    var dataLen = data.length;
    var total = 0.0;
    var main_title = '';
    for (i = 0; i < dataLen; i += 1) {
    if(data[i].name && data[i].name == "Total ICT Expenditure"){
        total =  data[i].y;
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
        color: colors[i]
    });

}

// Create the chart
Highcharts.chart({
    
    
    chart: {
        renderTo:type,
        type: 'pie',
        height:270,
        spacing: [0,0,0,0],
        events: {
            load: addTitle,
            redraw: addTitle,
        },
       
    },
    legend:{
        enabled:false
    },
    
    title: {
        text:'',
        margin: 0,
        y: 0,
        x: 0,
        align: 'center',
        verticalAlign: 'middle',
        
        
    },
    
    yAxis: {
        title: {
            text: ''
        }
    },
    plotOptions: {
        pie: {
            allowPointSelect: true,
            shadow: false,
            center: ['50%', '50%']
        },
         point: {
                    events: {
                        mouseOver: function(event) {
                            this.slice(true);
                        },
                        mouseOut: function(event) {
                            this.slice(false);
                        }
                    }
         }
    },
    tooltip: {
        valueSuffix: '%'
    },
     credits: {
        enabled: false
    },
    series: [{
      
        name: '',
        data: browserData,
        size: '75%',
        innerSize: '75%',
        dataLabels: {
            enabled: true,
            style: {
                width: '80px'
            },
        },
        showInLegend: true
       
        
          
       
        
    }]
});

function addTitle() {

    if (this.title) {
        this.title.destroy();
    }

    var r = this.renderer,
        x = this.series[0].center[0] + this.plotLeft,
        y = this.series[0].center[1] + this.plotTop;
    this.title = r.text('<span>'+main_title+'<br>'+total+'</span>', 0, 0)
        .css({

        color: '#4572A7',
        fontSize: '12px'

    }).hide()
        .add();

    var bbox = this.title.getBBox();
    this.title.attr({
        x: x - (bbox.width / 2) ,
        y: y,
        
    }).show();
}

}

function orgChart(){
   // *** Flat Data Exported from AD -- Replace with Live Data
var flatdata = [{
  "name": "Tim Cook",
  "manager": "null",
  "photo": "http://images.apple.com/uk/pr/bios/images/cook_thumb.jpg",
  "title": "CEO",
  "department": "Apple"
}, {
  "name": "Tim Cook12",
  "manager": "null",
  "photo": "http://images.apple.com/uk/pr/bios/images/cook_thumb.jpg",
  "title": "CEOwqq",
  "department": "Appleqwqwq"
},{
  "name": "Craig Federighi",
  "manager": "Tim Cook12",
  "photo": "http://images.apple.com/uk/pr/bios/images/federighi_thumb20120727.jpg",
  "title": "SVP Software Engineering",
  "department": "Software Engineering"
}, {
  "name": "Angela Ahrendts",
  "manager": "Tim Cook",
  "photo": "http://images.apple.com/uk/pr/bios/images/ahrendts_thumb.jpg",
  "title": "SVP Retail and Online Stores",
  "department": "Retail and Online Stores"
}, {
  "name": "Eddy Cue",
  "manager": "Tim Cook",
  "photo": "http://images.apple.com/uk/pr/bios/images/1501cue_thumb.jpg",
  "title": "SVP Internet Software and Services",
  "department": "Internet Software and Services"
},{
  "name": "Eddy Cue",
  "manager": "Tim Cook",
  "photo": "http://images.apple.com/uk/pr/bios/images/1501cue_thumb.jpg",
  "title": "SVP Internet Software and Services",
  "department": "Internet Software and Services"
},{
  "name": "Sir Jonathan Ive",
  "manager": "Tim Cook",
  "photo": "http://images.apple.com/uk/pr/bios/images/ive_thumb20110204.jpg",
  "title": "Chief Design Officer",
  "department": "Design"
}, {
  "name": "",
  "manager": "Sir Jonathan Ive",
  "photo": "",
  "title": "VP Special Design Project ",
  "department": "Design"
}, {
  "name": "",
  "manager": "Sir Jonathan Ive",
  "photo": "",
  "title": "VP iPhone Product Design",
  "department": "Design"
}, {
  "name": "",
  "manager": "Craig Federighi",
  "photo": "",
  "title": "VP Software Technology",
  "department": "Software Engineering"
}, {
  "name": "",
  "manager": "Craig Federighi",
  "photo": "",
  "title": "VP Engineering, Maps and iCloud",
  "department": "Software Engineering"
}, ];

var treeData1 = [
  {
    "reportsToId": null, 
    "contact": "", 
    "image_url": "", 
    "title": "", 
    "department": "", 
    "fullName": "inmarsat", 
    "address": "", 
    "children": [
      {
        "reportsToId": 1, 
        "title": "Senior Director, Group IT", 
        "children": [
          {
            "reportsToId": 645589, 
            "title": "Manager, IT Service Desk", 
            "children": [
              {
                "reportsToId": 645567, 
                "title": "Team Lead, IT Service Desk", 
                "children": [], 
                "email": "pradip.pun@inmarsat.com", 
                "contact": "", 
                "address": "99 City Road, London, England, United Kingdom", 
                "department": "Information Technology", 
                "image_url": "https://cdn1.aws.discoverydb.com/P/png/b/e/3/5/4/cf80d9.png", 
                "fullName": "Pradip Pun", 
                "id": 645591
              }
            ], 
            "email": "heather.capewell@inmarsat.com", 
            "contact": "", 
            "address": "99 City Road, London, England, United Kingdom", 
            "department": "Information Technology", 
            "image_url": "https://cdn1.aws.discoverydb.com/P/png/3/a/3/2/d/65fe64.png", 
            "fullName": "Heather Capewell", 
            "id": 645567
          }, 
          {
            "reportsToId": 645589, 
            "title": "Manager, Application Management", 
            "children": [
              {
                "reportsToId": 645577, 
                "title": "Application Systems Analyst", 
                "children": [], 
                "email": "chris.wade@inmarsat.com", 
                "contact": "", 
                "address": "99 City Road, London, England, United Kingdom", 
                "department": "Information Technology", 
                "image_url": "https://cdn1.aws.discoverydb.com/P/png/c/c/4/e/6/49aefd.png", 
                "fullName": "Chris Wade", 
                "id": 645571
              }
            ], 
            "email": "nilesh.bhimji@inmarsat.com", 
            "contact": "+44-2077-281860", 
            "address": "99 City Road, London, England, United Kingdom", 
            "department": "Information Technology", 
            "image_url": "https://cdn1.aws.discoverydb.com/P/png/2/a/6/8/a/1e14b6.png", 
            "fullName": "Nilesh Bhimji", 
            "id": 645577
          }, 
          {
            "reportsToId": 645589, 
            "title": "Head of Business Systems Analysis", 
            "children": [], 
            "email": "sue.hunter@inmarsat.com", 
            "contact": "", 
            "address": "99 City Road, London, England, United Kingdom", 
            "department": "Information Technology", 
            "image_url": "https://cdn1.aws.discoverydb.com/P/png/8/b/c/e/2/d305a1.png", 
            "fullName": "Sue Hunter", 
            "id": 645561
          }
        ], 
        "email": "kevin.kavanagh@inmarsat.com", 
        "contact": "+44-2077-281766", 
        "address": "99 City Road, London, England, United Kingdom", 
        "department": "Information Technology", 
        "image_url": "https://cdn1.aws.discoverydb.com/P/png/d/3/b/5/d/834689.png", 
        "fullName": "Kevin Kavanagh", 
        "id": 645589
      }, 
      {
        "reportsToId": 1, 
        "title": "Program Manager, Technical", 
        "children": [], 
        "email": "pavan.bhave@inmarsat.com", 
        "contact": "", 
        "address": "99 City Road, London, England, United Kingdom", 
        "department": "Information Technology", 
        "image_url": "https://cdn1.aws.discoverydb.com/P/png/f/7/e/a/b/2fd62e.png", 
        "fullName": "Pavan Bhave", 
        "id": 645566
      }, 
      {
        "reportsToId": 1, 
        "title": "Business Intelligence Support & Operations Lead", 
        "children": [], 
        "email": "savio.henriques@inmarsat.com", 
        "contact": "", 
        "address": "99 City Road, London, England, United Kingdom", 
        "department": "Information Technology", 
        "image_url": "https://cdn1.aws.discoverydb.com/P/png/9/6/d/3/d/1d7bf4.png", 
        "fullName": "Savio Henriques", 
        "id": 645537
      }
    ], 
    "id": 1, 
    "email": ""
  }
]   ;

 //Convert data into parent child relationships
//var dataMap = treeData1.reduce(function(map, node) {
//  map[node.reportsToId] = node;
//  return map;
//}, {});

//console.log("dattaaa",dataMap);

var treeData = [];

//treeData1.forEach(function(node) {
//  var manager = dataMap[node.reportsToId];
//  
//  if (manager && manager.length > 0) {
//    (manager.children || (manager.children = [])).push(node);
//  } else {
//    treeData.push(node);
//  }
//});

treeData = [
  {
    "reportsToId": null, 
    "contact": "", 
    "image_url": "", 
    "title": "", 
    "department": "", 
    "fullName": "inmarsat", 
    "address": "", 
    "children": [
      {
        "reportsToId": 1, 
        "title": "Senior Director, Group IT", 
        "children": [
          {
            "reportsToId": 645589, 
            "title": "Manager, IT Service Desk", 
            "children": [
              {
                "reportsToId": 645567, 
                "title": "Team Lead, IT Service Desk", 
                "children": [], 
                "email": "pradip.pun@inmarsat.com", 
                "contact": "", 
                "address": "99 City Road, London, England, United Kingdom", 
                "department": "Information Technology", 
                "image_url": "https://cdn1.aws.discoverydb.com/P/png/b/e/3/5/4/cf80d9.png", 
                "fullName": "Pradip Pun", 
                "id": 645591
              }
            ], 
            "email": "heather.capewell@inmarsat.com", 
            "contact": "", 
            "address": "99 City Road, London, England, United Kingdom", 
            "department": "Information Technology", 
            "image_url": "https://cdn1.aws.discoverydb.com/P/png/3/a/3/2/d/65fe64.png", 
            "fullName": "Heather Capewell", 
            "id": 645567
          }, 
          {
            "reportsToId": 645589, 
            "title": "Manager, Application Management", 
            "children": [
              {
                "reportsToId": 645577, 
                "title": "Application Systems Analyst", 
                "children": [], 
                "email": "chris.wade@inmarsat.com", 
                "contact": "", 
                "address": "99 City Road, London, England, United Kingdom", 
                "department": "Information Technology", 
                "image_url": "https://cdn1.aws.discoverydb.com/P/png/c/c/4/e/6/49aefd.png", 
                "fullName": "Chris Wade", 
                "id": 645571
              }
            ], 
            "email": "nilesh.bhimji@inmarsat.com", 
            "contact": "+44-2077-281860", 
            "address": "99 City Road, London, England, United Kingdom", 
            "department": "Information Technology", 
            "image_url": "https://cdn1.aws.discoverydb.com/P/png/2/a/6/8/a/1e14b6.png", 
            "fullName": "Nilesh Bhimji", 
            "id": 645577
          }, 
          {
            "reportsToId": 645589, 
            "title": "Head of Business Systems Analysis", 
            "children": [], 
            "email": "sue.hunter@inmarsat.com", 
            "contact": "", 
            "address": "99 City Road, London, England, United Kingdom", 
            "department": "Information Technology", 
            "image_url": "https://cdn1.aws.discoverydb.com/P/png/8/b/c/e/2/d305a1.png", 
            "fullName": "Sue Hunter", 
            "id": 645561
          }
        ], 
        "email": "kevin.kavanagh@inmarsat.com", 
        "contact": "+44-2077-281766", 
        "address": "99 City Road, London, England, United Kingdom", 
        "department": "Information Technology", 
        "image_url": "https://cdn1.aws.discoverydb.com/P/png/d/3/b/5/d/834689.png", 
        "fullName": "Kevin Kavanagh", 
        "id": 645589
      }, 
      {
        "reportsToId": 1, 
        "title": "Program Manager, Technical", 
        "children": [], 
        "email": "pavan.bhave@inmarsat.com", 
        "contact": "", 
        "address": "99 City Road, London, England, United Kingdom", 
        "department": "Information Technology", 
        "image_url": "https://cdn1.aws.discoverydb.com/P/png/f/7/e/a/b/2fd62e.png", 
        "fullName": "Pavan Bhave", 
        "id": 645566
      }, 
      {
        "reportsToId": 1, 
        "title": "Business Intelligence Support & Operations Lead", 
        "children": [], 
        "email": "savio.henriques@inmarsat.com", 
        "contact": "", 
        "address": "99 City Road, London, England, United Kingdom", 
        "department": "Information Technology", 
        "image_url": "https://cdn1.aws.discoverydb.com/P/png/9/6/d/3/d/1d7bf4.png", 
        "fullName": "Savio Henriques", 
        "id": 645537
      }
    ], 
    "id": 1, 
    "email": ""
  }
];

// *** Set up the SVG

var margin = {
    top: 0,
    right: 120,
    bottom  : 20,
    left: 150
  },
  width = 1200 - margin.right - margin.left,
  height = 750 - margin.top - margin.bottom;

var i = 0,
  duration = 750,
  root;

var tree = d3.layout.tree()
  .size([height, width]);

var diagonal = d3.svg.diagonal()
  .projection(function(d) {
    return [d.y, d.x];
  });

var svg = d3.select("#key_peple").append("svg")
  .attr("width", width + margin.right + margin.left)
  .attr("height", height + margin.top + margin.bottom)
  .attr("vertical-align","top")
  .append("g")
  .attr("transform", "translate(" + margin.left + "," + margin.top + ")");
var nodesLayer = svg.append('g').attr('id', 'nodes-layer');

root = treeData[0];
root.x0 = height / 2;
root.y0 = 0;

//function collapse(d) {
//    console.log("dddddddddddddddd",d);
//  if (d.person.children && d.person.children.length > 0) {
//    d.person._children = d.person.children;
//    d.person._children.forEach(collapse);
//    d.person.children = null;
//  }
//}

function collapse(d) {
    console.log("dddddddddddddddd",d);
  if (d.children && d.children.length > 0) {
    d._children = d.children;
    d._children.forEach(collapse);
    d.children = null;
  }
}
console.log("rooooooooot",root);
root.children.forEach(collapse);
update(root);

function update(source) {

  // Compute the new tree layout.
  var nodes = tree.nodes(root).reverse(),
    links = tree.links(nodes);
    console.log("nodes",nodes);
  // Normalize for fixed-depth.
  nodes.forEach(function(d) {
    d.y = d.depth * 200;
  });

  // Update the nodes…
  var node = svg.selectAll("g.node")
    .data(nodes, function(d) {
      return d.id || (d.id = ++i);
    });

  // Enter any new nodes at the parent's previous position.
  var nodeEnter = node.enter().append("g")
    .attr("class", "node")
    .attr("transform", function(d) {
      return "translate(" + source.y0 + "," + source.x0 + ")";
    })
    .on("click", click);

  nodeEnter.append("circle")
    //.attr("r", 1e-6)
    .attr("r", 40)
    .style("fill", function(d) {
      return (d._children) ? "lightsteelblue" : "#fff";
    })
    .style("stroke", function(d) {
      return (d._children) ? "#7B6490" : "#009498"
    });

  var defs = nodesLayer.append('defs');
  var clipPath = defs.append('clipPath')
    .attr('id', 'clip-circle')
    .append('circle')
    .attr('r', 40);

  nodeEnter.append("image")
    .attr("xlink:href", function(d) {
      return d.image_url;
    })
    .attr("x", "-55px")
    .attr("y", "-50px")
    .attr("width", "110px")
    .attr("height", "100px")
    .attr('clip-path', 'url(#clip-circle)');
  nodeEnter.append("text")
    .attr("x", function(d) {
      return d.children  || d._children ? -55 : 55;
    })
    .attr("dy", "-15")
    .attr("text-anchor", function(d) {
      return d.children  || d._children ? "end" : "start";
    })
    .text(function(d) {
      return d.fullName;
    })
    .style("fill-opacity", 1);
  nodeEnter.append("text")
    .attr("x", function(d) {
      return d.children || d._children ? -55 : 55;
    })
    .attr("dy", "0")
    .attr("text-anchor", function(d) {
      return d.children || d._children ? "end" : "start";
    })
    .text(function(d) {
      return d.title;
    })
    .style("fill-opacity", 1);
  nodeEnter.append("text")
    .attr("x", function(d) {
      return d.children || d._children ? -55 : 55;
    })
    .attr("dy", "15")
    .attr("text-anchor", function(d) {
      return d.children  || d._children ? "end" : "start";
    })
    .text(function(d) {
      return  d.department ? "(" + d.department + ")" : "";
    })
    .style("fill-opacity", 1);

  // Transition nodes to their new position.
  var nodeUpdate = node.transition()
    .duration(duration)
    .attr("transform", function(d) {
      return "translate(" + d.y + "," + d.x + ")";
    });

  nodeUpdate.select("circle")
    //.attr("r", 4.5)
    .attr("r", 40)
    .style("fill", function(d) {
      return d._children ? "lightsteelblue" : "#fff";
    });

  nodeUpdate.select("text")
    .style("fill-opacity", 1);

  // Transition exiting nodes to the parent's new position.
  var nodeExit = node.exit().transition()
    .duration(duration)
    .attr("transform", function(d) {
      return "translate(" + source.y + "," + source.x + ")";
    })
    .remove();

  nodeExit.select("circle")
    //.attr("r", 1e-6);
    .attr("r", "40");

  nodeExit.select("text")
    .style("fill-opacity", 1e-6);

  // Update the links…
  var link = svg.selectAll("path.link")
    .data(links, function(d) {
      return d.target.id;
    });

  // Enter any new links at the parent's previous position.
  link.enter().insert("path", "g")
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

}




function finacialChart(row, ydata, xdata, cnt, type){
    var color = '';
    if(type == 'annual'){
        color = '';
    } else {
        color = '#48C9B0';
    }
    var chart = new Highcharts.Chart({
    chart: {
        renderTo: type+'_'+cnt,
        type: 'column',
        height: 300,
        options3d: {
            enabled: true,
            alpha: 10,
            beta: 15,
            depth: 50,
            viewDistance: 25
        }
    },
    legend:{
        enabled: false
    },
    title: {
        text: ''
    },
    xAxis: {
        categories: xdata,
        
    },
    yAxis: {
        title: 'test'
    },
    credits: {
        enabled: false
    },
    subtitle: {
        text: ''
    },
    plotOptions: {
        column: {
            depth: 25
        }
    },
    series: [{
        data: ydata,
        color: color
    }]
});
}



 


  