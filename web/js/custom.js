// For readmore

$(document).ready(function() {
    // Configure/customize these variables.
    var showChar = 200;  // How many characters are shown by default
    var ellipsestext = "...";
    var moretext = "show more";
    var lesstext = "show less";
    
    
    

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
    
    var data = [{"yearly":{"Selling general and administrative":{"31/12/2016":"6,48,089","31/12/2014":"5,78,776","31/12/2015":"6,04,792"},"Total other income/expenses net":{"31/12/2016":"12,750","31/12/2014":"-10,251","31/12/2015":"9,629"},"Cost of revenue":{"31/12/2016":"15,54,707","31/12/2014":"13,78,088","31/12/2015":"14,93,547"},"Net income":{"31/12/2016":"2,69,684","31/12/2014":"1,92,002","31/12/2015":"2,39,817"},"Others":{"31/12/2016":"27,183","31/12/2014":"28,543","31/12/2015":"28,513"},"Net income from continuing ops":{"31/12/2016":"2,61,986","31/12/2014":"1,87,207","31/12/2015":"2,29,017"},"Operating income or loss":{"31/12/2016":"3,40,777","31/12/2014":"2,94,031","31/12/2015":"3,34,192"},"Net income applicable to common shares":{"31/12/2016":"2,69,684","31/12/2014":"1,92,002","31/12/2015":"2,39,817"},"Total revenue":{"31/12/2016":"25,70,756","31/12/2014":"22,79,438","31/12/2015":"24,61,044"},"Gross profit":{"31/12/2016":"10,16,049","31/12/2014":"9,01,350","31/12/2015":"9,67,497"},"Income tax expense":{"31/12/2016":"62,098","31/12/2014":"57,419","31/12/2015":"61,937"},},"quarterly":{"Earnings Before Interest and Taxes":{"31/12/2016":"94,139","31/3/2016":"70,519","30/9/2016":"85,243","30/6/2016":"79,744"},"Income before tax":{"31/12/2016":"94,139","31/3/2016":"70,519","30/9/2016":"85,243","30/6/2016":"79,744"},"Selling general and administrative":{"31/12/2016":"1,70,565","31/3/2016":"1,55,088","30/9/2016":"1,62,101","30/6/2016":"1,60,335"},"Total other income/expenses net":{"31/12/2016":"2,422","31/3/2016":"-120","30/9/2016":"5,137","30/6/2016":"5,311"},"Cost of revenue":{"31/12/2016":"4,05,672","31/3/2016":"3,72,848","30/9/2016":"3,92,432","30/6/2016":"3,83,755"},"Net income":{"31/12/2016":"77,109","31/3/2016":"58,565","30/9/2016":"68,779","30/6/2016":"65,231"},"Others":{"31/12/2016":"7,419","31/3/2016":"6,145","30/9/2016":"7,126","30/6/2016":"6,493"},"Net income from continuing ops":{"31/12/2016":"75,747","31/3/2016":"56,420","30/9/2016":"66,662","30/6/2016":"63,157"},"Operating income or loss":{"31/12/2016":"98,091","31/3/2016":"75,622","30/9/2016":"87,124","30/6/2016":"79,940"},"Net income applicable to common shares":{"31/12/2016":"77,109","31/3/2016":"58,565","30/9/2016":"68,779","30/6/2016":"65,231"},"Total revenue":{"31/12/2016":"6,81,747","31/3/2016":"6,09,703","30/9/2016":"6,48,783","30/6/2016":"6,30,523"},"Gross profit":{"31/12/2016":"2,76,075","31/3/2016":"2,36,855","30/9/2016":"2,56,351","30/6/2016":"2,46,768"},"Income tax expense":{"31/12/2016":"17,262","31/3/2016":"12,243","30/9/2016":"17,198","30/6/2016":"15,395"}},"company_name":"Genpact Limited"}];
   
    createHtmlForFinancial(data[0].yearly);
    var cnt = 0;
    for(var row in data[0].yearly){
         ydata = [];
         xdata = [];
         
        // only for yearly data
        console.log(data[0].yearly[row])
        
        //finacialChart(row,);
        for(var sub_row in data[0].yearly[row]){
            ydata.push([sub_row, data[0].yearly[row][sub_row]]);
            xdata.push(sub_row)
            console.log(data[0].yearly[row][sub_row]);
            //var title = sub_row;
            //if(data[0][row].yearly[sub_row])
            //    for(var sub_row_prop in data[0][row].yearly[sub_row]){
            //        ydata.push(data[0][row].yearly[sub_row][sub_row_prop]);
            //    }    
            //createHtmlForFinancial();        
                    
        }
        finacialChart(row, ydata, cnt);
        cnt = cnt + 1
    }
    
    
    overview();
    swot();
    
});

function createHtmlForFinancial(data)
{
    
    var html = '';
    var id = 0;
    var cnt = 0;
    html = '<h3 class="">Anual Reports</h3>';    
    html += '<div class="row financial-sec-inner">';    
    
    for(row in data){
        
        
        if(cnt>=2){
            html += '</div> <!--/row-->';
            html += '<div class="row financial-sec-inner">';    
        }
        
            html +=	'<div class="col-lg-6 col-md-6 col-sm-6">';
                html += '<div class="annual-graphSec">';
                    html += '<h4 class="title">'+row+'</h4>';
                    html += '<div class="graph-sec" id="yearly_'+id+'">';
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
    $('#anual_financial').html(html);
    								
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


function finacialChart(row, ydata, cnt){
    console.log(ydata);
    
    var chart = new Highcharts.Chart({
    chart: {
        renderTo: 'yearly_'+cnt,
        type: 'column',
        options3d: {
            enabled: true,
            alpha: 15,
            beta: 15,
            depth: 50,
            viewDistance: 25
        }
    },
    title: {
        text: row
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
        data: [['31/12/2016',6,48,089],['31/12/2014',5,78,776]]
    }]
});
}



Array.prototype.max = function() {
  return Math.max.apply(null, this);
}; 

// For Responsive Tabs
  (function($) {
      fakewaffle.responsiveTabs(['xs', 'sm']);
  })(jQuery);
  