import { Component, OnInit, OnDestroy } from '@angular/core';
import { Chart } from 'chart.js';
import { Subscription } from 'rxjs';
import { MarketingDependencyService } from '../../services/marketing-dependency.service';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from '../../../shared/services/opportunities-service/opportunities.service';
import { Router } from '@angular/router';
import { ModalService } from '../../../shared/services/modal-service/modal.service';
import { Options, LabelType } from 'ng5-slider';
import * as moment from 'moment';

@Component({
  selector: 'app-marketing-dependency',
  templateUrl: './marketing-dependency.component.html',
  styleUrls: ['./marketing-dependency.component.css']
})
export class MarketingDependencyComponent implements OnInit,OnDestroy {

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
  tooltipData = {};
  showLinkMsg = false;
  showHealthMsg = false;
  heading = "";
  healthHeading = "";
  url = "";
  urlArr = [];
  showPopup = false;
  showHealthPopup = false;
  exportLoaderText = "";

  healthDataHeadings = [];
  healthData = {};

  newMinValue = "";
  newMaxValue = "";
  dateRange: Date[] = this.createDateRange();
  // minValue: number = this.dateRange[0].getTime();
  // maxValue: number = this.dateRange[2].getTime();

  minValue: number;
  maxValue: number;

  options: Options = {
    stepsArray: this.dateRange.map((date: Date) => {
      return { value: date.getTime() };
    }),
    translate: (value: number, label: LabelType): string => {
      return moment(new Date(value)).format('Do MMMM YYYY');
    },
    // showTicks: true,
    // ticksTooltip: (v: number): string => {
    //   return moment(new Date(v)).format('Do MMMM YYYY');
    // }
  };

  // createDateRange(): Date[] {
  //   const dates: Date[] = [];
  //   for (let i: number = 1; i <= 31; i++) {
  //     dates.push(new Date(2018, 5, i));
  //   }
  //   return dates;
  // }

  createDateRange(data = []): Date[] {
    const dates: Date[] = [];
    if(data.length){
        let start = new Date(data[0]);
        let end = new Date(data[1]);
        // const dates: Date[] = [];
        let dt = new Date(start);
      while (dt <= end) {
        dates.push(new Date(dt));
        dt.setDate(dt.getDate() + 1);
      }
    } else {
      for (let i: number = 1; i <= 31; i++) {
        dates.push(new Date(2018, 5, i));
      }
    }


  return dates;


  }

  constructor(private marketingDependencyService: MarketingDependencyService, public common : CommonServiceService, private opService: OpportunitiesService, private  router: Router, private modalService: ModalService) { }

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

  ngOnDestroy(){
    if(this.chart){
      this.chart.destroy();
    }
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
          display: false,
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
            enabled: true,
            callbacks: {
                label: function(tooltipItem, data) {
                    var label = data.datasets[tooltipItem.datasetIndex].label || '';

                    // if (label) {
                    //     label += ': ';
                    // }
                    // label += Math.round(tooltipItem.yLabel * 100) / 100;
                    return label;
                }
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
        },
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
    if(this.chart){
      // this.chart.destroy();
    }
    this.router.navigate(['/']);
  }

  //when filter value changed
  changedMainValue(value, filterValue, i) {
    if(this.chart){
      this.chart.destroy();
    }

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
  getChartData(flag = true){

    this.tooltipData = {};
    this.healthDataHeadings = [];
    this.healthData = {};
    this.showLinkMsg = false;
    this.showHealthMsg = false;
    this.heading = "";
    this.healthHeading = "";
    this.url = "";
    this.urlArr = [];
    this.showPopup = false;
    this.showHealthPopup = false;
    this.exportLoaderText = "";
    if(this.newMinValue && this.newMaxValue){

      let dateArr = [];
      dateArr[0] = this.newMinValue;
      dateArr[1] = this.newMaxValue;

      this.marketingDependencyService.sendDataRequest({"request_type":"get_marketing_dependence_data", "filters": this.selectedFilters, 'Date': dateArr});

      this.newMinValue = "";
      this.newMaxValue = "";

    } else {
      this.marketingDependencyService.sendDataRequest({"request_type":"get_marketing_dependence_data", "filters": this.selectedFilters});
    }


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

        //create date range filter
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.Date) && this.newMinValue == "" && this.newMaxValue == ""){
          this.dateRange = this.createDateRange(msg.dependency_data.DateRange);
          this.minValue = new Date(msg.dependency_data.Date[0]).getTime();
          this.maxValue = new Date(msg.dependency_data.Date[1]).getTime();

          this.options = {
            stepsArray: this.dateRange.map((date: Date) => {
              return { value: date.getTime() };
            }),
            translate: (value: number, label: LabelType): string => {
              return moment(new Date(value)).format('Do MMMM YYYY');
            },
            // showTicks: true,
            // ticksTooltip: (v: number): string => {
            //   return moment(new Date(v)).format('Do MMMM YYYY');
            // }
          };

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

          this.tooltipData = Object.assign({}, msg.dependency_data.top_accounts[0]['tooltip']);

          //sorting data
          msg.dependency_data.top_accounts = msg.dependency_data.top_accounts.sort(function(a, b) {
          var x = a['r']; var y = b['r'];
          return ((x < y) ? -1 : ((x > y) ? 1 : 0));
      });

          for(let i=0; i<msg.dependency_data.top_accounts.length; i++){
            // account data
            if(this.tooltipData.hasOwnProperty('account_details')){
              this.showLinkMsg = true;
              this.createAccountDetails(this.tooltipData['account_details']);
            }

            //health data
            if(this.tooltipData.hasOwnProperty('Health of the Account')){
              this.showHealthMsg = true;
              this.createHealthData(this.tooltipData['Health of the Account'])

            }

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
          setTimeout(()=>{
            this.chartinIt(chartData);
          }, 1000)


        }
      });


    // let chartData = {
    //     datasets: this.datasets
    // }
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

  //click on bubble
  bubbleClick(e){
    let activePoints = this.chart.getElementAtEvent(e);
    if (activePoints[0]) {
      let chartData = activePoints[0]['_chart'].config.data;
      let idx = activePoints[0]['_datasetIndex'];

      let label = chartData.datasets[idx].label;
      let value = chartData.datasets[idx].data[0];

      this.tooltipData = Object.assign({}, chartData.datasets[idx]['tooltipData']);

      //show account details
      if(this.tooltipData.hasOwnProperty('account_details')){
        this.showLinkMsg = true;
        this.createAccountDetails(this.tooltipData['account_details'])
      }

      //show health details
      // if(this.tooltipData.hasOwnProperty('Health of the Account')){
      //   this.showHealthMsg = true;
      //   this.healthHeading = this.tooltipData['Health of the Account'].heading;
      //   this.showHealthPopup = true;
      // }

      //health data
      if(this.tooltipData.hasOwnProperty('Health of the Account')){
        this.showHealthMsg = true;
        this.createHealthData(this.tooltipData['Health of the Account'])
      }

    }
  }

  openLink(link = ""){
    if(this.showPopup && !link){
      this.openModal('custom-modal-1');
    } else if(link){
      window.open(link, '_blank');
    } else {
      window.open(this.url, '_blank');
    }

  }

  openHealthPopup(){
    this.openModal('custom-modal-2');
  }

  openModal(id: string) {
      this.modalService.open(id);
  }

  closeModal(id){
    this.modalService.close(id);
  }

  //download excel
  downloadExcel(e){
    this.showLoader = true;
    this.exportLoaderText = "Generating Excel.....";

    this.marketingDependencyService.sendDataRequest({"request_type":"get_marketing_dependence_data", "filters": this.selectedFilters, "generate_sheet": true});

    if(this.getChartDataSubscription){
      this.getChartDataSubscription.unsubscribe();
    }

    this.getChartDataSubscription = this.marketingDependencyService.getOptions().subscribe(
        (msg: any)  => {
          if(!this.common.isEmpty(msg)){
            this.showLoader = false;
            this.exportLoaderText = "";
            if(msg && msg.dependency_data && msg.dependency_data.sheet_path){

              window.open( msg.dependency_data.sheet_path, '_blank');
            }

          }
        });
  }

  returnZero(){
    return 0;
  }

  onUserChangeStart(){
    if(this.chart){
      this.chart.destroy();
    }

    // console.log("minValue", new Date(this.minValue), new Date(this.maxValue))
    this.showLoader = true;
    this.newMinValue = moment(new Date(this.minValue)).format('YYYY-MM-DD');
    this.newMaxValue = moment(new Date(this.maxValue)).format('YYYY-MM-DD');

    this.getChartData();
  }

  //create account details
  createAccountDetails(data){
    this.heading = data.heading;

    if(data.accounts.length == 1){
      this.showPopup = false;
      this.url = data.accounts[0]['link'];
    } else if(data.accounts.length > 1){
        this.showPopup = true;
        this.urlArr = data.accounts;
    }
  }

  createHealthData(data){
    this.healthData = {};
    this.healthDataHeadings = [];
    this.healthHeading = data.heading;

    this.showHealthPopup = true;
    this.healthDataHeadings = Object.keys(data['health_data'][0]);

    data['health_data'].forEach(element => {
      data['health_data'].forEach(element=>{
        let key = element['Opportunity Stage'];
        let value = element['Projection Name'];
        if(this.common.isEmpty(this.healthData[key])){
          this.healthData[key] = [];
        }

        if(this.healthData[key].indexOf(value) == -1){
          this.healthData[key].push(value);
        }

      });

    });
  }
}
