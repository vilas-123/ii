// For readmore

$(document).ready(function() {
    // Configure/customize these variables.
    var showChar = 200;  // How many characters are shown by default
    var ellipsestext = "...";
    var moretext = "show more";
    var lesstext = "show less";
    
    
    $(".swot-sec-inner").on('click',function(){
        console.log($(this)[0].scrollHeight);
        $(this).css('height',$(this)[0].scrollHeight);
        console.log('sdkfhsdklfhkl');
    });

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
    
    //fakewaffle.responsiveTabs(['xs', 'sm']);
    
    overview();
    swot();
    
});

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



function createICTchart(div_id)
{
    console.log('sdsadasd');
    var colors = Highcharts.getOptions().colors,
    categories = [ 'Mobile', 'Facebook', 'Skype', 'Web', 'Slack','Telegram'],
    data = [ {
        y: 10.38,
        color: colors[1],
        
       
    },
    {
        y: 56.33,
        color: colors[0],
       
        
    },
    {
        y: 24.03,
        color: colors[2],
        
    }, {
        y: 4.77,
        color: colors[3],
        
    }, {
        y: 0.91,
        color: colors[4],
        
        
    }, {
        y: 0.2,
        color: colors[5],
        
        
    }],
    browserData = [],
    versionsData = [],
    i,
    j,
    dataLen = data.length,
    drillDataLen,
    brightness;


// Build the data arrays
for (i = 0; i < dataLen; i += 1) {

    // add browser data
    browserData.push({
        name: categories[i],
        y: data[i].y,
        color: data[i].color
    });

   
}

// Create the chart
Highcharts.chart({
    
    chart: {
        renderTo:div_id,
        type: 'pie',
        height:300,
        spacing: [0,0,0,0]
       
    },
    legend:{
        enabled:false
    },
    
    title: {
        text: ''
    },
    
    yAxis: {
        title: {
            text: ''
        }
    },
    plotOptions: {
        pie: {
            shadow: false,
            center: ['50%', '50%']
        }  
    },
    tooltip: {
        valueSuffix: '%'
    },
     credits: {
        enabled: false
    },
    series: [{
      
        name: 'Conversations',
        data: browserData,
        size: '60%',
        innerSize: '70%',
        dataLabels: {
            enabled: true,   
        },
        showInLegend: true
       
        
          
       
        
    }]
},

 function(chart) { // on complete
        var textX = chart.plotLeft + (chart.plotWidth  * 0.5);
        var textY = chart.plotTop  + (chart.plotHeight * 0.5);
        var index = chart.series[0].yData.indexOf(chart.series[0].yData.max());
        var html = '<div id="addText" style="position:absolute; left:0px; top:0px;"></div>';
        var span = '<span id="pieChartInfoText" style="position:absolute; text-align:center; padding-left: 10px;">';
        span += '<span style="font-size: 18px;text-align:center;">'+chart.series[0].yData.max()+'%</span><br>';
        span += '<span style="font-size: 13px; text-align:centre;">'+chart.series[0].data[index].name+'</span>';
        span += '</span>';
       
        $(div_id).parent().append(span);
        span = $('#pieChartInfoText');
        span.css('left', textX + (span.width() * -0.1));
        span.css('top', textY + (span.height() * 1.3));
        
         
    }

);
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



Array.prototype.max = function() {
  return Math.max.apply(null, this);
}; 


  