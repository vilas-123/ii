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

  filterList: any = [];
  filtersData = {};
  fitersObj: any = {};
  selectedFilters = {};
  filterValueList: any = [];
  showClearFilter = false;
  filtericon:string;
  xAxisMin = 0;
  xAxisMax = 0;
  yAxisMin = 0;
  yAxisMax = 0;

  constructor(private marketingDependencyService: MarketingDependencyService, public common : CommonServiceService, private opService: OpportunitiesService, private  router: Router) { }

  ngOnInit() {
    this.filtericon = 'assets/images/filter-icon.svg';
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

    this.getChartData();

  }

  //create filters
  createFilters(data){
    let filters = [];
    let cnt = 0;

    for(let subrow in data) {
      filters.push(subrow);
    }

    this.filterList = Object.assign([], filters);

    this.fitersObj = data;
    if(!this.common.isEmpty(this.selectedFilters)){
      for(let subrow in this.selectedFilters) {
          let value = this.selectedFilters[subrow];
          let index = this.filterList.indexOf(subrow);
          if(index !== -1 && !this.common.isEmpty(value)){
            this.filterValueList[index] = value;
          } else {
            //if no one selected filter for dropdown then push by default 'all'
            if(data[this.filterList[index]]) {
              if(this.common.isEmpty(this.filterValueList[index])){
                this.filterValueList[index] = [];
              }

            }
          }
      }
    } else {

      //set all for filters
      if(!this.common.isEmpty(data)){
        for(let i=0; i< this.filterList.length; i++){
          if(this.common.isEmpty(this.filterValueList[i])){
            this.filterValueList[i] = [];
          }
        }
      }
    }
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
          // labels: {
          //       boxWidth: 10,
          //       filter: function(item, chart) {
          //       // Logic to remove a particular legend item goes here
          //       return (item.text != "");
          //     }
          //   }

          labels : {
              boxWidth: 10,
              filter: function(item, chart) {
                    // Logic to remove a particular legend item goes here
                    return (item.text != "");
              },
            	generateLabels: function(chart){
                var data = chart.data;
                var legends = [];
                if(Array.isArray(data.datasets)){
                  for(var i=0; i < data.datasets.length; i++){
                    if(data.datasets[i].label){
                      var obj = {'text': data.datasets[i].label, 'fillStyle': (!Array.isArray(data.datasets[i].backgroundColor) ? data.datasets[i].backgroundColor : data.datasets[i].backgroundColor[0]), 'hidden': !chart.isDatasetVisible(i), 'lineCap': data.datasets[i].borderCapStyle, 'lineJoin': data.datasets[i].borderJoinStyle, 'lineWidth': data.datasets[i].borderWidth, 'strokeStyle': data.datasets[i].borderColor, 'pointStyle': data.datasets[i].pointStyle};
                      legends.push(obj);
                    }
                  }
                }

                // var legends = Array.isArray(data.datasets) ? data.datasets.map(function(dataset, i) {
                //   if(dataset.label){
                //     return {
                //       text: dataset.label,
                //       fillStyle: (!Array.isArray(dataset.backgroundColor) ? dataset.backgroundColor : dataset.backgroundColor[0]),
                //       hidden: !chart.isDatasetVisible(i),
                //       lineCap: dataset.borderCapStyle,
                //       lineDash: dataset.borderDash,
                //       lineDashOffset: dataset.borderDashOffset,
                //       lineJoin: dataset.borderJoinStyle,
                //       lineWidth: dataset.borderWidth,
                //       strokeStyle: dataset.borderColor,
                //       pointStyle: dataset.pointStyle,
                //
                //       // Below is extra data used for toggling the datasets
                //       datasetIndex: i
                //     };
                //   } else {
                //     return {};
                //   }
                // }, this) : [];
                var title = {
                    text: 'Account Names',
                    strokeStyle: 'transparent',
                    fillStyle: 'transparent',
                    lineWidth: 0,
                    fontSize: 12,
                  };
                legends.unshift(title);
                return legends;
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
              max: this.yAxisMax,
              min: this.yAxisMin,
            },
          }],
          xAxes: [{
            scaleLabel: {
              display: true,
              labelString: 'Count of “Not Attempted” Opportunities'
            },
            ticks: {
              max: this.xAxisMax,
              min: this.xAxisMin,
            },
          }]
        }
      },
      data: data
    };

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

  //when filter value changed
  changedMainValue(value, filterValue, i) {

    this.filterValueList[i]= value;
    this.showLoader = true;
    this.setFilterValues();

    this.showHideClearFilters();

    this.getChartData();
  }

  //set filters
  setFilterValues(){
    this.selectedFilters = {};
    if(!this.common.isEmpty(this.filtersData)) {
      let allFilters = this.filtersData;
      let index = 0;
      for(let key in allFilters){
        if(!this.common.isEmpty(this.filterValueList[index])){
          this.filterValueList[index].forEach(variable => {
              if(this.common.isEmpty(this.selectedFilters[key])){
                this.selectedFilters[key] = [];
              }


              this.selectedFilters[key].push(variable);

          });
        } else {
          //pushed all by default for filter value
          if(this.common.isEmpty(this.filterValueList[index])){
            this.filterValueList[index] = [];
          }
        }
        index++;
      }
    }
  }

  //get chartData
  getChartData(){
    this.marketingDependencyService.sendDataRequest({"request_type":"get_marketing_dependence_data", "filters": this.selectedFilters});

    if(this.getChartDataSubscription){
      this.getChartDataSubscription.unsubscribe();
    }

    this.getChartDataSubscription = this.marketingDependencyService.getOptions().subscribe(
      (msg: any)  => {

        //set min/max for x/y axis
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.axis_values)){
          let data = msg.dependency_data.axis_values;
          this.xAxisMin = (data.x_axis.min) ? data.x_axis.min : 0;
          this.xAxisMax = (data.x_axis.max) ? data.x_axis.max : 0;
          this.yAxisMin = (data.y_axis.min) ? data.y_axis.min : 0;
          this.yAxisMax = (data.y_axis.max) ? data.y_axis.max : 0;
        }

        //create filters
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.filters)){
          this.filtersData = Object.assign({}, msg.dependency_data.filters);
          this.createFilters(msg.dependency_data.filters);
        }

        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.top_accounts)){
          this.legendsArr = [];
          this.datasets = [];
          // to generate color & legends array
          for(let i=0;i < msg.dependency_data.top_accounts.length; i++){
            if(i < 10){
              this.legendsArr.push(msg.dependency_data.top_accounts[i]['label']);
            }
            this.generateColorsArr();
          }

          for(let i=0; i<msg.dependency_data.top_accounts.length; i++){
            let obj = {};
            obj['label'] = msg.dependency_data.top_accounts[i]['label'];
            obj['type'] = 'bubble';
            obj['data'] = [];

            let dataObj = {};
            dataObj['x'] = msg.dependency_data.top_accounts[i]['x'];
            dataObj['y'] = msg.dependency_data.top_accounts[i]['y'];
            dataObj['r'] = msg.dependency_data.top_accounts[i]['r'];
            obj['data'].push(dataObj);

            obj['backgroundColor'] = this.dynamicColosrArr[i];
            obj['hoverBackgroundColor'] = this.dynamicColosrArr[i];
            obj['tooltipData'] = msg.dependency_data.top_accounts[i]['tooltip'];

            obj['legendsArr'] = [];
            obj['legendsArr'] = Object.assign([],this.legendsArr);

            this.datasets.push(obj);
          }

          //create line Chart
          if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.coordinate_values)){
            let lineColors = [];

            let y_axis = (!this.common.isEmpty(msg.dependency_data.coordinate_values.y_axis)) ? msg.dependency_data.coordinate_values.y_axis : [];

            let x_axis = (!this.common.isEmpty(msg.dependency_data.coordinate_values.x_axis)) ? msg.dependency_data.coordinate_values.x_axis : [];


            y_axis.forEach((element, i)=>{
              let obj1 = {};
              obj1['type'] = 'line';
              obj1['fill'] = false;
              obj1['backgroundColor'] = "#82848a";
              obj1['borderColor'] = "#82848a";
              obj1['borderDash'] = [20,5];//show dashed line
              obj1['pointRadius'] = 0.2;//hide end points of line
              obj1['borderWidth'] = 1;
              obj1['data'] = [];
              obj1['data'].push({x: this.xAxisMin, y: element});
              obj1['data'].push({x: this.xAxisMax, y: element});
              this.datasets.push(obj1);
            })


            x_axis.forEach((element, i)=>{
              let obj2 = {};
              obj2['type'] = 'line';
              obj2['fill'] = false;
              obj2['backgroundColor'] = "#82848a";
              obj2['borderColor'] = "#82848a";
              obj2['borderDash'] = [20,5]; //show dashed line
              obj2['pointRadius'] = 0.2;//hide end points of line
              obj2['borderWidth'] = 1;
              obj2['data'] = [];
              obj2['data'].push({x: element, y: this.yAxisMin});
              obj2['data'].push({x: element, y: this.yAxisMax});
              this.datasets.push(obj2);
            })

          }

          let chartData = {
            datasets: this.datasets
          };

          this.chartinIt(chartData);

        }
      });


    let chartData = {
        datasets: this.datasets
    }
  }

  //show or hide clear filters button
  showHideClearFilters(){
      let totalFilters = 0;

      this.filterValueList.forEach(element=>{
          if(!this.common.isEmpty(element) && element.length){
            totalFilters++;
          }
      });

      this.showClearFilter = (totalFilters) ? true : false;
  }

  //clear filters
  clearFilters(){
    //get filter keys
    let keys = Object.keys(this.selectedFilters);

    this.selectedFilters = {};
    this.filterValueList = [];

    this.showLoader = true;
    this.getChartData();
    this.showClearFilter = false;
  }
}
