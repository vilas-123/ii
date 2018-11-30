import { Component, OnInit, Input, SimpleChanges, ViewChild, ElementRef } from '@angular/core';
import { transform } from 'topojson';
import { Chart } from 'chart.js';
import * as ChartAnnotation from 'chartjs-plugin-annotation';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';


@Component({
  selector: 'app-propensity-chart',
  templateUrl: './propensity-chart.component.html',
  styleUrls: ['./propensity-chart.component.css']
})
export class PropensityChartComponent implements OnInit {

  @Input() chartData;
  setChartData: any = {};
  @ViewChild('myCanvas') canvasRef: ElementRef;
  divId = 'chart_id';
  chart1: Chart;
  showStatusBar = false;

  constructor(private elementRef: ElementRef, private common : CommonServiceService) { }

  ngOnInit() { 

  }


  ngOnChanges(changes: SimpleChanges) {
    this.setChartData = {};
    this.setChartData = this.chartData;
    if(!this.common.isEmpty(this.setChartData)){
      this.chartinIt(this.setChartData);
    }
  }

  //chart init

  chartinIt(setChartData) {
    this.showStatusBar = false;
    let dataSet = [];
    let labels = [];
    let pointBorderColorArr = [];

    for (const key in setChartData) {
      if (setChartData.hasOwnProperty(key)) {
        const element = key;
        const vall = setChartData[key].engagment_rating;
        labels.push(element);
        dataSet.push(vall);
        if(vall <= 0.5){
          pointBorderColorArr.push('#f4fef7')
        } else if(vall <= 1 && vall > 0.5){
          pointBorderColorArr.push('#cbfad5')
        } else if(vall <= 1.5 && vall > 1){
          pointBorderColorArr.push('#9ff5b1')
        } else if(vall <= 2 && vall > 1.5){
          pointBorderColorArr.push('#7ff199')
        } else if(vall <= 3 && vall > 2.5){
          pointBorderColorArr.push('#2eea4e')
        }
      }
    }

    console.log('labels', labels)
    console.log('dataSet', dataSet);
    console.log('pointBorderColorArr', pointBorderColorArr);

    let divId = "";
    Chart.defaults.global.pointHitDetectionRadius = 1;
    divId = 'chart_id';
     if (this.chart1) {
       this.chart1.destroy();
     }
     const el = <HTMLCanvasElement>document.getElementById(divId);
     var ctx = el.getContext('2d');

        //customTooltips

     var customTooltips = function (tooltip) {
        // console.log('tooltip===>',tooltip)

        //Tooltip Element
      
       var tooltipEl = document.getElementById('chartjs-tooltip');
       if (!tooltipEl) {
         tooltipEl = document.createElement('div');
         tooltipEl.id = 'chartjs-tooltip';
         tooltipEl.innerHTML = '<table class="ui very basic collapsing celled table"></table>';
         this._chart.canvas.parentNode.appendChild(tooltipEl);
       }

       // Hide if no tooltip
       if (tooltip.opacity == '0') {
         tooltipEl.style.opacity = '0';
         return;
       }

        //Set caret Position
       tooltipEl.classList.remove('above', 'below', 'no-transform');
       if (tooltip.yAlign) {
         tooltipEl.classList.add(tooltip.yAlign);
       } else {
         tooltipEl.classList.add('no-transform');
       }

       function getBody(bodyItem) {
         return bodyItem.lines;
       }



       // Set Text
       let tooltip_dom = ''

       if (tooltip.body) {
         var titleLines = tooltip.title || [];
         var bodyLines = tooltip.body.map(getBody);
  
         var innerHtml = '<thead>';

         titleLines.forEach(function (title) {

           innerHtml += '<tr><th width="100%" colspan="2" class="headrow"><a class="ui mini empty circular label light-red" id="chart-status"></a><span style="color:#333;">' + title + '</span></th></tr></thead>';

           tooltip_dom += '<tbody>'
           for (const key in setChartData) {
             if (title == key) {
               const data = setChartData[key].tooltip_data;
               for (let i = 0; i < data.length; i++) {

                 tooltip_dom += '<tr><td width="75%"><h4 class="ui image header"><div class="content">' + data[i].key + '</div></h4></td><td width="35%"><div class="sub header">' + data[i].value + '</div></td></tr>';
               }
             }
           };
           tooltip_dom += '</tbody>';

           innerHtml += tooltip_dom

         });


         var tableRoot = tooltipEl.querySelector('table');
         tableRoot.innerHTML = innerHtml;
       }

       var positionY = this._chart.canvas.offsetTop;
       var positionX = this._chart.canvas.offsetLeft;

       // Display, position, and set styles for font
       tooltipEl.style.opacity = '1';
       tooltipEl.style.left = positionX + tooltip.caretX + 'px';
       tooltipEl.style.top = positionY + tooltip.caretY + 'px';

     };


     // ==================== options  ==================

     var chartoptions = {
      responsive:true,
      maintainAspectRatio: false,
       scales: {
         xAxes: [{
           display: true,
           gridLines: {
             display: true,
             color: "#625892",
             borderDash: [2, 2],
             borderWidth: 2,
             borderColor: "#625892"
           },
           scaleLabel: {
             display: false
           },
           ticks: {
             fontColor: "white",
             fontSize: 14,
             display: true,
           }
         }],
         yAxes: [{
           display: true,
           gridLines: {
             display: true,
             color: "#625892",
             borderDash: [2, 2],
             borderWidth: 2,
             borderColor: "#625892"
           },
           scaleLabel: {
             display: true,
             labelString: 'Engagement Rating',
             fontColor: "white",
           },
           ticks: {
              fontColor: "#291f5c",
              fontSize: 14,
              display: true,
              beginAtZero: true,
              max: 3,
              min: 0,
              // callback: function(value, index, values) {
              //   if (Math.floor(value) === value) {
              //       return value;
              //   }
              // }
           }
         }]
       },
       legend: {
         display: false
       },
       tooltips: {
         enabled: false,
         mode: 'index',
         position: 'nearest',
         custom: customTooltips
       }
     }



     // ==================== chart init start  ==================

     this.chart1 = new Chart(ctx, {
       type: 'line',
       data: {
         labels: labels,
         datasets: [{
           data: dataSet,
           fill: false,
           showLine: false,
           backgroundColor: '#291f5c',
           borderColor: '#fff',
           pointBorderColor: pointBorderColorArr,
           pointRadius: 5,
           borderWidth: 5,
           pointHoverRadius: 6,
         }]
       },
       options: chartoptions
     });

     this.showStatusBar = true;



//////////////////////////////////////////////////////////////////////////////////////////////



    // var customTooltips = function (tooltip, data) {
    //   console.log('tooltip===>',tooltip)

    //   // Tooltip Element
      
    //   var tooltipEl = document.getElementById('chartjs-tooltip');
    //   if (!tooltipEl) {
    //     tooltipEl = document.createElement('div');
    //     tooltipEl.id = 'chartjs-tooltip';
    //     tooltipEl.innerHTML = '<table class="ui very basic collapsing celled table"></table>';
    //     this._chart.canvas.parentNode.appendChild(tooltipEl);
    //   }

    //   // Hide if no tooltip
    //   if (tooltip.opacity == '0') {
    //     tooltipEl.style.opacity = '0';
    //     return;
    //   }

    //   // Set caret Position
    //   tooltipEl.classList.remove('above', 'below', 'no-transform');
    //   if (tooltip.yAlign) {
    //     tooltipEl.classList.add(tooltip.yAlign);
    //   } else {
    //     tooltipEl.classList.add('no-transform');
    //   }

    //   function getBody(bodyItem) {
    //     return bodyItem.lines;
    //   }



    //   // Set Text
    //   let tooltip_dom = ''
    //   console.log('setChartData===>',setChartData)

    //   if (tooltip.body) {
    //     var titleLines = tooltip.title || [];
    //   console.log('titleLines===>',titleLines);

    //     var bodyLines = tooltip.body.map(getBody);
    //     console.log('bodyLines===>',bodyLines);

    //     var ld = bodyLines[0][0].split(","); 
    //     var innerHtml = '<thead>';
    //     console.log("lddddd", ld[1]);
        
    //     let labelarr = labels[ld[1]]
    //     console.log("fgdfgdfgdfg", labelarr);
        
    //       innerHtml += '<tr><th width="100%" colspan="2" class="headrow"><a class="ui mini empty circular label light-red" id="chart-status"></a><span style="color:#333;">' + setChartData[labelarr] + '</span></th></tr></thead>';

    //       tooltip_dom += '<tbody>'
        
    //           const data = setChartData[labelarr].tooltip_data;
    //           // return tooltip_dom;
    //           for (let i = 0; i < data.length; i++) {
    //             tooltip_dom += '<tr><td width="75%"><h4 class="ui image header"><div class="content">' + data[i].key + '</div></h4></td><td width="35%"><div class="sub header">' + data[i].value + '</div></td></tr>';
    //           }
           
    //       tooltip_dom += '</tbody>';

    //       innerHtml += tooltip_dom

     


    //     var tableRoot = tooltipEl.querySelector('table');
    //     tableRoot.innerHTML = innerHtml;
    //   }

    //   var positionY = this._chart.canvas.offsetTop;
    //   var positionX = this._chart.canvas.offsetLeft;

    //   // Display, position, and set styles for font
    //   tooltipEl.style.opacity = '1';
    //   tooltipEl.style.left = positionX + tooltip.caretX + 'px';
    //   tooltipEl.style.top = positionY + tooltip.caretY + 'px';

    // };
    //     var chartoptions = {
    //   scales: {
    //     xAxes: [{
    //       display: true,
    //       gridLines: {
    //         display: true,
    //         color: "#625892",
    //         borderDash: [2, 2],
    //         borderWidth: 2,
    //         borderColor: "#625892"
    //       },
    //       scaleLabel: {
    //         display: false
    //       },
    //       ticks: {
    //         fontColor: "white",
    //         fontSize: 14,
    //         display: true,
    //       }
    //     }],
    //     yAxes: [{
    //       display: true,
    //       type: 'category',
    //       position: 'left',
    //       gridLines: {
    //         display: true,
    //         color: "#625892",
    //         borderDash: [2, 2],
    //         borderWidth: 2,
    //         borderColor: "#625892",
            
    //       },
    //       scaleLabel: {
    //         display: true,
    //         labelString: 'Engagement Rating',
    //         fontColor: "white",
    //       },
    //       ticks: {
    //         fontColor: "#fff",
    //         fontSize: 14,
    //         display: true,
    //         beginAtZero: true
    //       }
    //     }]
    //   },
    //   legend: {
    //     display: false
    //   },
    //   tooltips: {
    //     enabled: true,
    //     mode: 'index',
    //     position: 'nearest',
    //     custom: customTooltips
    //   }
    // }

    // Chart.defaults.global.defaultFontColor = '#fff'
    // var bubbleBackgroundColor = function() {
    //           return 'rgba(255, 206, 86, 0.2)'
    // };
    // var bubbleBorderColor = function() {
    //           return 'rgba(255, 206, 86, 1)'
    // };

    // var bubbleChartData = {
    //   animation: {
    //     duration: 10000
    //   },
    //   // Documentation says the tick values tick.min & tick.max must be in the Labels array. So thats what I have below
    //   yLabels: labels,
    //   datasets: [{
    //       labels: labels,
    //       fill: false,
    //       showLine: false,
    //       backgroundColor: '#291f5c',
    //       borderColor: '#fff',
    //       pointRadius: 5,
    //       borderWidth: 5,
    //       pointHoverRadius: 6,
    //     // how would the data change ...how can the numbers for y be replaced with strings
    //     data:[
    //       {x: 2,y: 0},
    //       {x: 3,y: 1}, 
    //       {x: 5,y: 2}, 
    //       {x: 4, y: 3}
    //     ]
    //   }]
      
    // };


    // var ctx = document.getElementById('chart_id');
    // var bubble = new Chart(ctx, {
    //   type: 'bubble',
    //   data: bubbleChartData,
    //   options: chartoptions
    // });



  }


}
