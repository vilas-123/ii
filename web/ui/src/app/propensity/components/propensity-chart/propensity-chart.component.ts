import { Component, OnInit, Input, SimpleChanges, ViewChild, ElementRef } from '@angular/core';
import { transform } from 'topojson';
import { Chart } from 'chart.js';
import * as ChartAnnotation from 'chartjs-plugin-annotation';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { forEach } from '@angular/router/src/utils/collection';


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

  constructor(private elementRef: ElementRef, private common: CommonServiceService) { }

  ngOnInit() {

  }


  ngOnChanges(changes: SimpleChanges) {
    this.setChartData = {};
    this.setChartData = this.chartData;
    if (!this.common.isEmpty(this.setChartData)) {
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
        if (vall <= 0.5) {
          pointBorderColorArr.push('#f4fef7')
        } else if (vall <= 1 && vall > 0.5) {
          pointBorderColorArr.push('#cbfad5')
        } else if (vall <= 1.5 && vall > 1) {
          pointBorderColorArr.push('#9ff5b1')
        } else if (vall <= 2 && vall > 1.5) {
          pointBorderColorArr.push('#7ff199')
        } else if (vall <= 3 && vall > 2.5) {
          pointBorderColorArr.push('#2eea4e')
        }
      }
    }

    Chart.defaults.global.pointHitDetectionRadius = 1;

    if (this.chart1) {
      this.chart1.destroy();
    }

    var xMap = dataSet;
    var yMap = labels;

    var newDataSet = []

    for (let i = 0; i < xMap.length; i++) {
      const element = xMap[i];
      newDataSet.push({ 'x': element, 'y': i })
    }

    //  Tooltip function

    var customTooltips = function (tooltip) {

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
        var arrrnum = bodyLines[0][0]
        var innerHtml = '<thead>';

        titleLines.forEach(function (title) {
          innerHtml += '<tr><th width="100%" colspan="2" class="headrow"><a class="ui mini empty circular label light-red" id="chart-status"></a><span style="color:#333;">' + labels[arrrnum] + '</span></th></tr></thead>';
          tooltip_dom += '<tbody>'
          for (const key in setChartData) {
            if (labels[arrrnum] == key) {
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

    // Tooltip option 
    var optionData = {
      responsive: true,
      maintainAspectRatio: false,
      title: {
        display: false
      },
      legend: {
        display: false
      },
      scales: {
        xAxes: [{
          type: 'linear',
          position: 'bottom',
          scaleLabel: {
            display: true,
            labelString: 'Engagement Rating',
            fontColor: "white",
          },
          display: true,
          gridLines: {
            display: true,
            color: "#625892",
            borderDash: [3, 3],
            borderWidth: 3,
            borderColor: "#625892"
          },
          ticks: {
            min: 0,
            max: 3,
            fontColor: "#291f5c",
            fontSize: 12,
            display: true
          }
        }],
        yAxes: [{
          scaleLabel: {
            display: false,
            labelString: '',
            fontColor: "white"
          },
          ticks: {
            fontColor: "#fff",
            fontSize: 12,
            display: true,
            beginAtZero: true,
            reverse: true,
            min: 0,
            callback: function (value) {
              return yMap[value];
            },
          },
          display: true,
          gridLines: {
            display: true,
            color: "#625892",
            borderDash: [3, 3],
            borderWidth: 3,
            borderColor: "#625892"
          }
        }]
      },
      tooltips: {
        enabled: false,
        mode: 'index',
        position: 'nearest',
        custom: customTooltips
      }
    }


    var mapDataPoint = function (xValue, yValue) {
      return {
        x: xMap.indexOf(xValue),
        y: yMap.indexOf(yValue)
      };
    };

    const el1 = <HTMLCanvasElement>document.getElementById('chart_id');
    var ctx2 = el1.getContext('2d');

    var myLine2 = new Chart(ctx2, {
      type: 'line',
      data: {
        datasets: [{
          label: "",
          data: newDataSet,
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
      options: optionData,
    });

    this.showStatusBar = true;

  }

}
