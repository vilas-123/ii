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
    
    
});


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

Array.prototype.max = function() {
  return Math.max.apply(null, this);
}; 

// For Responsive Tabs
  (function($) {
      fakewaffle.responsiveTabs(['xs', 'sm']);
  })(jQuery);
  