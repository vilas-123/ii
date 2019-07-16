import { Component, OnInit } from '@angular/core';
import { Chart } from 'chart.js';
import { Subscription } from 'rxjs';
import { MarketingDependencyService } from '../../services/marketing-dependency.service';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from '../../../shared/services/opportunities-service/opportunities.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-marketing-dependency',
  templateUrl: './marketing-dependency.component.html',
  styleUrls: ['./marketing-dependency.component.css']
})
export class MarketingDependencyComponent implements OnInit {

  headSpace: number;
  headerHt: number;
  winHT: number;
  winWT: number;
  chart: Chart ; // This will hold our chart info
  dynamicColosrArr:any[] = [];
  datasets = [];
  legendsArr = [];

  getChartDataSubscription : Subscription;
  showLoader = true;

  constructor(private marketingDependencyService: MarketingDependencyService, public common : CommonServiceService, private opService: OpportunitiesService, private  router: Router) { }

  ngOnInit() {

    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }

    this.datasets = [];//reset dataset
    this.dynamicColosrArr = [];//reset colors arr
    this.legendsArr = [];//reset legends arr

    this.sendTrackStatus();

    this.marketingDependencyService.sendDataRequest({"request_type":"get_marketing_dependence_data"});

    if(this.getChartDataSubscription){
      this.getChartDataSubscription.unsubscribe();
    }

    this.getChartDataSubscription = this.marketingDependencyService.getOptions().subscribe(
      (msg: any)  => {

        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data)){
          this.legendsArr = [];
          this.datasets = [];
          // to generate color & legends array
          for(let i=0;i < msg.dependency_data.length; i++){
            if(i < 10){
              this.legendsArr.push(msg.dependency_data[i]['label']);
            }
            this.generateColorsArr();
          }


          // this.datasets = msg.dependency_data;
          for(let i=0; i<msg.dependency_data.length; i++){
            let obj = {};
            obj['label'] = msg.dependency_data[i]['label'];
            obj['data'] = [];

            let dataObj = {};
            dataObj['x'] = msg.dependency_data[i]['x'];
            dataObj['y'] = msg.dependency_data[i]['y'];
            dataObj['r'] = msg.dependency_data[i]['r'];
            obj['data'].push(dataObj);

            obj['backgroundColor'] = this.dynamicColosrArr[i];
            obj['hoverBackgroundColor'] = this.dynamicColosrArr[i];
            obj['tooltipData'] = msg.dependency_data[i]['tooltip'];

            obj['legendsArr'] = [];
            obj['legendsArr'] = Object.assign([],this.legendsArr);

            this.datasets.push(obj);
          }

          let chartData = {
            datasets: this.datasets
          };

          this.chartinIt(chartData);

        }
      });


    let chartData = {
        // datasets: [
        //   {
        //     label: 'John',
        //     data: [
        //       {
        //         x: 3,
        //         y: 8,
        //         r: 10
        //       }
        //     ],
        //     backgroundColor:this.dynamicColosrArr[0],
        //     hoverBackgroundColor: this.dynamicColosrArr[0]
        //   },
        //   {
        //     label: 'Paul',
        //       data: [
        //         {
        //           x: 6,
        //           y: 2,
        //           r: 10
        //         }
        //       ],
        //       backgroundColor:this.dynamicColosrArr[1],
        //       hoverBackgroundColor: this.dynamicColosrArr[1]
        //   },
        //   {
        //     label: 'George',
        //       data: [
        //         {
        //           x: 2,
        //           y: 6,
        //           r: 10
        //         }
        //       ],
        //       backgroundColor:this.dynamicColosrArr[2],
        //       hoverBackgroundColor: this.dynamicColosrArr[2]
        //   },
        //   {
        //     label: 'Ringo',
        //       data: [
        //         {
        //           x: 5,
        //           y: 3,
        //           r: 10
        //         }
        //       ],
        //       backgroundColor:this.dynamicColosrArr[3],
        //       hoverBackgroundColor: this.dynamicColosrArr[3]
        //   },
        //   {
        //     label: 'John',
        //       data: [
        //         {
        //           x: 2,
        //           y: 1,
        //           r: 10
        //         }
        //       ],
        //       backgroundColor:this.dynamicColosrArr[4],
        //       hoverBackgroundColor: this.dynamicColosrArr[4]
        //   },
        //   {
        //     label: 'George',
        //       data: [
        //         {
        //           x: 1,
        //           y: 3,
        //           r: 10
        //         }
        //       ],
        //       backgroundColor:this.dynamicColosrArr[5],
        //       hoverBackgroundColor: this.dynamicColosrArr[5]
        //   },
        //   {
        //     label: 'Ringo',
        //       data: [
        //         {
        //           x: 1,
        //           y: 1,
        //           r: 10
        //         }
        //       ],
        //       backgroundColor:this.dynamicColosrArr[6],
        //       hoverBackgroundColor: this.dynamicColosrArr[6]
        //   },
        //   {
        //     label: 'George',
        //       data: [
        //         {
        //           x: 1,
        //           y: 2,
        //           r: 10
        //         }
        //       ],
        //       backgroundColor:this.dynamicColosrArr[7],
        //       hoverBackgroundColor: this.dynamicColosrArr[7]
        //   }
        // ]

        datasets: this.datasets
    }

    // this.chartinIt(chartData)

  }

  //send track status
  sendTrackStatus() {
    let data = {};
    data['tabname'] = 'top_account_view';
    data['page'] = 'propensity_page';
    data['opportunityId'] = "";
    data['accountId'] = "";
    data['source'] = "web";
    data['emailerId'] = "";
    this.opService.saveTrcking(data);
  }

  public chartinIt(data){
    let divId = "chartJSContainer";
    let chartObject: Chart;

    if(this.chart) {
         this.chart.destroy();
    }

    Chart.defaults.global.defaultFontFamily = 'semibold-font';
    Chart.defaults.global.defaultFontSize = 10;
    Chart.defaults.global.pointHitDetectionRadius = 1;

    const el = <HTMLCanvasElement> document.getElementById(divId);

    var chartOptions = {
      type: 'bubble',
      options: {
        maintainAspectRatio: false,
        responsive: true,
        responsiveAnimationDuration: 0,
        layout: {
            padding: {
                left: 20,
                right: 10,
                top: 20,
                bottom: 10
            }
        },
        legend: {
          position: 'right',
          display: true,
          onClick: function(event, legendItem) {},//disable click on legend
          labels: {
                boxWidth: 10,
                filter: function(item, chart) {
                // Logic to remove a particular legend item goes here
                return (item.text != "");
              }
            }
        },
        tooltips: {
          // Disable the on-canvas tooltip
            enabled: false,

            yAlign: 'bottom',

            custom: function(tooltipModel) {

                var canvas = this._chart.canvas;
                let orgData = Object.assign([], this._data['datasets']);

                // Tooltip Element
                let tooltipEl = document.getElementById('chartjs-tooltip');

                // Create element on first render
                if (!tooltipEl) {
                    tooltipEl = document.createElement('div');
                    tooltipEl.id = 'chartjs-tooltip';
                    tooltipEl.innerHTML = '<table class="tooltip-table"></table>';
                    // document.body.appendChild(tooltipEl);
                    this._chart.canvas.parentNode.appendChild(tooltipEl);
                }

                // Hide if no tooltip
                if (tooltipModel.opacity === 0) {
                    tooltipEl.style.opacity = <any>0;
                    return;
                }

                // Set caret Position
                tooltipEl.classList.remove('above', 'below', 'no-transform');
                if (tooltipModel.yAlign) {
                    tooltipEl.classList.add(tooltipModel.yAlign);
                } else {
                    tooltipEl.classList.add('no-transform');
                }

                tooltipEl.classList.add(tooltipModel.xAlign);

                function getBody(bodyItem) {
                    return bodyItem.lines;
                }

                // Set Text
                if (tooltipModel.body) {
                    var titleLines = tooltipModel.title || [];
                    var bodyLines = tooltipModel.body.map(getBody);



                    var innerHtml = '<thead>';

                    titleLines.forEach(function(title) {
                        innerHtml += '<tr><th>' + title + '</th></tr>';
                    });
                    innerHtml += '</thead><tbody>';

                    bodyLines.forEach(function(body, i) {
                        // var label = body[0].split(":")[0];

                        var arr = body[0].split(":")[1].replace('(','').replace(')', '').split(","); //get x, y & z value

                        // var tooltipData = this.findData(label, orgData);
                        var tooltipData = {};
                        var dataPresent = false;

                        //find tooltip Data
                        orgData.forEach((element)=>{
                          if(element.data[0].x == arr[0].trim() && element.data[0].y == arr[1].trim() && element.data[0].r == arr[2].trim() && !dataPresent){
                            tooltipData = element.tooltipData;
                            dataPresent = true;
                          }
                        })

                        var colors = tooltipModel.labelColors[i];
                        var style = 'background:' + colors.backgroundColor;
                        style += '; border-color:' + colors.borderColor;
                        style += '; border-width: 2px';
                        style += '; border-radius: 50%';
                        style += '; height: 15px';
                        style += '; width: 15px';
                        style += '; margin-top: 4px';
                        style += '; margin-right: 7px';
                        style += '; float: left';
                        var div = '<div style="' + style + '"></div>';
                        // innerHtml += '<tr style="word-break: normal;"><td>' + div + '<div class="tooltip-label">'+body[0].split(":")[0] + '</div></td></tr>';

                        for(let key in tooltipData){
                          innerHtml += '<tr><td class="tooltip-key-label">'+key+'</td><td class="tooltip-key-value">'+tooltipData[key]+'</td></tr>';
                        }
                    });

                    innerHtml += '</tbody>';

                    var tableRoot = tooltipEl.querySelector('table');
                    tableRoot.innerHTML = innerHtml;
                }

                // `this` will be the overall tooltip
                var position = this._chart.canvas.getBoundingClientRect();

                // Find Y Location on page
                var top;
                if (tooltipModel.yAlign == 'above') {
                  top = tooltipModel.y - tooltipModel.caretHeight - tooltipModel.caretPadding;
                } else {
                  top = tooltipModel.y + tooltipModel.caretHeight + tooltipModel.caretPadding;
                }

                // Display, position, and set styles for font
                tooltipEl.style.opacity = <any>1;
                tooltipEl.style.position = 'absolute';
                // tooltipEl.style.left = position.left + window.pageXOffset + tooltipModel.caretX + 'px';
                // tooltipEl.style.top = position.top + window.pageYOffset + tooltipModel.caretY + 'px';
                tooltipEl.style.left = this._chart.canvas.offsetLeft + tooltipModel.caretX + 'px';
			          tooltipEl.style.top = this._chart.canvas.offsetTop + tooltipModel.caretY + 'px';
                tooltipEl.style.fontFamily = tooltipModel._bodyFontFamily;
                tooltipEl.style.fontSize = tooltipModel.bodyFontSize + 'px';
                tooltipEl.style.fontStyle = tooltipModel._bodyFontStyle;
                tooltipEl.style.padding = tooltipModel.yPadding + 'px ' + tooltipModel.xPadding + 'px';
                tooltipEl.style.pointerEvents = 'none';
                tooltipEl.style.width = '20%';
                tooltipEl.style.boxShadow = "3px 5px 8px #888888";
                tooltipEl.style.backgroundColor = "#fff";

                //set style for table
                var tableRoot = tooltipEl.querySelector('table');
                tableRoot.style.width = '100%';
                tableRoot.style.borderCollapse = 'collapse';
                tableRoot.style.wordBreak = 'break-word';

                //set border bottom for table
                var tableRow = Array.from(tooltipEl.querySelectorAll('tr'));
                tableRow.forEach((element, i)=>{
                  tableRow[i].style.borderBottom = "1px solid #d0c9c9";
                })

                //set style for tooltip label
                // var tableHeader = tooltipEl.querySelectorAll('.tooltip-label') as HTMLCollectionOf<HTMLElement>;
                // tableHeader[0].style.fontSize = "16px";

                //set style for tooltip value
                var tooltipValue = Array.from(tooltipEl.querySelectorAll('.tooltip-key-value') as HTMLCollectionOf<HTMLElement>);
                tooltipValue.forEach((element, i)=>{
                  tooltipValue[i].style.color = "#b3acac";
                })

                //set style for tooltip key label
                var tooltipKey = Array.from(tooltipEl.querySelectorAll('.tooltip-key-label') as HTMLCollectionOf<HTMLElement>);
                tooltipKey.forEach((element, i)=>{
                  tooltipKey[i].style.paddingRight = "10px";
                })
            }

        },
        scales: {
          yAxes: [{
            scaleLabel: {
              display: true,
              labelString: 'Marketing Dependence Index'
            },
            ticks: {
              max: 4,
            },
          }],
          xAxes: [{
            scaleLabel: {
              display: true,
              labelString: 'Count of “Not Attempted” Opportunities'
            }
          }]
        }
      },
      data: data
    };
console.log(chartOptions)
    var ctx = el.getContext('2d');
    ctx.clip();
    chartObject = new Chart(ctx, chartOptions);
    this.showLoader = false;
    this.chart = chartObject;
    this.chart.destroy();
    this.chart = new Chart(ctx, chartOptions);
  }

  generateColorsArr(){
    let color = this.dynamicColors();
    if(this.dynamicColosrArr.indexOf(color) === -1){
      this.dynamicColosrArr.push(color);
      return;
    }else{
      this.generateColorsArr();
    }
  }

  dynamicColors () {
    var r = Math.floor(Math.random() * 256);
    var g = Math.floor(Math.random() * 256);
    var b = Math.floor(Math.random() * 256);
    return "rgb(" + r + "," + g + "," + b + ",0.8)";
  };

  //redirect to home
  closeChart(){
    this.router.navigate(['/']);
  }
}
