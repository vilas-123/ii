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
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';

@Component({
  selector: 'app-marketing-dependency',
  templateUrl: './marketing-dependency.component.html',
  styleUrls: ['./marketing-dependency.component.css']
})
export class MarketingDependencyComponent implements OnInit,OnDestroy {
  starpath: any;
  headSpace: number;
  headerHt: number;
  winHT: number;
  winWT: number;
  chart: Chart ; // This will hold our chart info
  dynamicColosrArr:any[] = [];
  datasets = [];
  legendsArr = [];
  quarterRange = [];

  getChartDataSubscription : Subscription;
  getPlayDataSubscription : Subscription;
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
  insightsArr = [];
  campaignArr = [];
  playingBubblesData = [];
  coOrdinateValues =  <any>{};

  newMinValue = "";
  newMaxValue = "";

  minValue: number;
  maxValue: number;

  options: Options = {
    floor: 1,
    ceil: 10,
  };

  disablePlay = false;
  showSubmit = false;
  showPlay = false;
  mobileView: boolean = false;

  constructor(private marketingDependencyService: MarketingDependencyService, public common : CommonServiceService, private opService: OpportunitiesService, private  router: Router, private modalService: ModalService, public breakpointObserver: BreakpointObserver) { }

  ngOnInit() {
    this.starpath = 'assets/images/star-icon.png';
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
    this.breakpointObserver
    .observe(['(min-width: 769px)'])
    .subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });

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
              labelString: 'Count of “Not Attempted” Products'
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

  sendRequest(playRequest = false){
    let requestType = (playRequest) ? "marketing_dependency_data_to_play" : "get_marketing_dependence_data";

    if(this.newMinValue && this.newMaxValue){

      let dateArr = [];
      dateArr[0] = this.newMinValue;
      dateArr[1] = this.newMaxValue;

      this.marketingDependencyService.sendDataRequest({"request_type":requestType, "filters": this.selectedFilters, 'Date': dateArr, 'Play': playRequest});

      this.newMinValue = "";
      this.newMaxValue = "";

    } else {
      this.marketingDependencyService.sendDataRequest({"request_type":requestType, "filters": this.selectedFilters, 'Play': playRequest});
    }
  }

  //get chartData
  getChartData(playRequest = false){
    this.disablePlay = false;
    this.tooltipData = {};
    this.healthDataHeadings = [];
    this.healthData = {};
    this.insightsArr = [];
    this.campaignArr = [];
    this.showLinkMsg = false;
    this.showHealthMsg = false;
    this.heading = "";
    this.healthHeading = "";
    this.url = "";
    this.urlArr = [];
    this.showPopup = false;
    this.showHealthPopup = false;
    this.exportLoaderText = "";

    this.sendRequest(playRequest);


    if(this.getChartDataSubscription){
      this.getChartDataSubscription.unsubscribe();
    }


    this.getChartDataSubscription = this.marketingDependencyService.getOptions().subscribe(
      (msg: any)  => {
        this.showSubmit = false;
        this.showPlay = true;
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

        //get insights data
        this.insightsArr = (!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.insights)) ? msg.dependency_data.insights : [];

        console.log("hjjjjjjjjjjjjjjjjjjjjjk", this.insightsArr)

        //create date range filter
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.Date) && this.newMinValue == "" && this.newMaxValue == ""){

          this.quarterRange = (!this.common.isEmpty(msg.dependency_data.QuarterRange)) ? msg.dependency_data.QuarterRange : [];

          if(!this.common.isEmpty(msg.dependency_data.Quarter)){
            this.minValue = (msg.dependency_data.Quarter[0]) ? this.quarterRange.indexOf(msg.dependency_data.Quarter[0]) : 0;
            this.maxValue = (msg.dependency_data.Quarter[1]) ? this.quarterRange.indexOf(msg.dependency_data.Quarter[1]) : this.quarterRange.length;
          }

          this.options = {
              floor: 0,
              ceil: this.quarterRange.length-1,
              step: 1,
              showSelectionBar: true,
              translate:(value: number, label: LabelType): any => {
                switch (label) {
                   case LabelType.Low:
                     return this.quarterRange[value];
                   case LabelType.High:
                     return this.quarterRange[value];
                   default:
                     return ''+this.quarterRange[value];
                 }
              }
            };

        }

        this.playingBubblesData = (!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.top_accounts_play)) ? msg.dependency_data.top_accounts_play : [];

        this.coOrdinateValues = (!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.coordinate_values)) ? msg.dependency_data.coordinate_values : {};

        //create chart
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.top_accounts)){
          this.legendsArr = [];
          this.datasets = [];

          this.createDataSet(msg.dependency_data.top_accounts, true);

          //create line Chart
          if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.coordinate_values)){
            this.createLineChart(msg.dependency_data.coordinate_values)
          }

          let chartData = {
            datasets: this.datasets
          };
          setTimeout(()=>{
            this.chartinIt(chartData);
          }, 1000)
        }
      });

  }

  //to create line chart
  createLineChart(data){

    let lineColors = [];

    let y_axis = (!this.common.isEmpty(data.y_axis)) ? data.y_axis : [];

    let x_axis = (!this.common.isEmpty(data.x_axis)) ? data.x_axis : [];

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

  //to generate dataset for chart
  createDataSet(data, colorsFlag){
    // to generate color & legends array
    for(let i=0;i < data.length; i++){
      if(i < 10){
        this.legendsArr.push(data[i]['label']);
      }
      if(colorsFlag){
        this.generateColorsArr();
      }

    }

    //set tooltip data
    this.tooltipData = Object.assign({}, data[0]['tooltip']);

    // account data
    if(this.tooltipData.hasOwnProperty('account_details')){
      this.showLinkMsg = true;
      this.createAccountDetails(this.tooltipData['account_details']);
    }

    //health data
    if(this.tooltipData.hasOwnProperty('Health of the Account')){
      this.showHealthMsg = true;

      if(!this.common.isEmpty(this.tooltipData['Health of the Account']['health_data']) && !this.common.isEmpty(this.tooltipData['Health of the Account']['health_data']['health_data'])){
        this.createHealthData(this.tooltipData['Health of the Account'])
      }
    }

    //sorting data
    data = data.sort(function(a, b) {
      var x = a['r']; var y = b['r'];
      return ((x < y) ? -1 : ((x > y) ? 1 : 0));
    });

    //create dataset
    for(let i=0; i<data.length; i++){

      let obj = {};
      obj['label'] = data[i]['label'];
      obj['type'] = 'bubble';
      obj['data'] = [];

      let dataObj = {};
      dataObj['x'] = data[i]['x'];
      dataObj['y'] = data[i]['y'];
      dataObj['r'] = data[i]['r'];
      obj['data'].push(dataObj);

      obj['backgroundColor'] = this.dynamicColosrArr[i];
      obj['hoverBackgroundColor'] = this.dynamicColosrArr[i];
      obj['tooltipData'] = data[i]['tooltip'];

      obj['legendsArr'] = [];
      obj['legendsArr'] = Object.assign([],this.legendsArr);

      this.datasets.push(obj);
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

        if(!this.common.isEmpty(this.tooltipData['Health of the Account']['health_data']) && !this.common.isEmpty(this.tooltipData['Health of the Account']['health_data']['health_data'])){
          this.createHealthData(this.tooltipData['Health of the Account'])
        }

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
    this.openModal('custom-modal-3');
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

  //when user change slider value
  onUserChange(){
    this.showSubmit = true;
    this.showPlay = false;
  }

  //when user click on submit button
  onUserChangeStart(){
    if(this.chart){
      this.chart.destroy();
    }

    // console.log("minValue", new Date(this.minValue), new Date(this.maxValue))
    this.showLoader = true;
    // this.newMinValue = moment(new Date(this.minValue)).format('YYYY-MM-DD');
    // this.newMaxValue = moment(new Date(this.maxValue)).format('YYYY-MM-DD');

    this.newMinValue = this.quarterRange[this.minValue];
    this.newMaxValue = this.quarterRange[this.maxValue];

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
    this.campaignArr = [];
    this.healthDataHeadings = [];
    this.healthHeading = data.heading;

    this.showHealthPopup = true;
    this.healthDataHeadings = Object.keys(data['health_data']['health_data'][0]);
    // this.insightsArr = (!this.common.isEmpty(data['health_data']['insight'])) ? data['health_data']['insight'] : [];
    this.campaignArr = (!this.common.isEmpty(data['health_data']['campaign_data'])) ? data['health_data']['campaign_data'] : [];

    let healthData = data['health_data']['health_data'];

    healthData.forEach(element => {
      healthData.forEach(element=>{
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

  //send play request
  playBubbleRequest(){
    // this.getChartData(true);
    this.showLoader = true;
    this.disablePlay = true;
    this.marketingDependencyService.sendDataRequest({"request_type":"marketing_dependency_data_to_play", "filters": this.selectedFilters, 'Play': true});



    if(this.getPlayDataSubscription){
      this.getPlayDataSubscription.unsubscribe();
    }

    this.getPlayDataSubscription = this.marketingDependencyService.getPlayData().subscribe(
      (msg: any)  => {
        this.showLoader = false;
        this.playingBubblesData = (!this.common.isEmpty(msg) && !this.common.isEmpty(msg.dependency_data) && !this.common.isEmpty(msg.dependency_data.top_accounts_play)) ? msg.dependency_data.top_accounts_play : [];

        this.playBubbles();
      }
    );
  }

  //play bubbles in bubble chart
  playBubbles(){

    if(!this.common.isEmpty(this.playingBubblesData)){
      for (let x = 0; x < this.playingBubblesData.length; x++) {
        setTimeout(() => {
          this.legendsArr = [];
          this.datasets = [];

          this.coOrdinateValues = (!this.common.isEmpty(this.playingBubblesData[x].coordinate_values)) ? this.playingBubblesData[x].coordinate_values : {};

          this.createDataSet(this.playingBubblesData[x].marketing_dependence, false);
          this.chart.data.datasets = this.datasets;

          //set min/max for x/y axis
          if(!this.common.isEmpty(this.playingBubblesData[x]) && !this.common.isEmpty(this.playingBubblesData[x].axis_values))
          {
            this.xAxisMin = (this.playingBubblesData[x].axis_values.x_axis.min) ? this.playingBubblesData[x].axis_values.x_axis.min : 0;
            this.xAxisMax = (this.playingBubblesData[x].axis_values.x_axis.max) ? this.playingBubblesData[x].axis_values.x_axis.max : 0;
            this.yAxisMin = (this.playingBubblesData[x].axis_values.y_axis.min) ? this.playingBubblesData[x].axis_values.y_axis.min : 0;
            this.yAxisMax = (this.playingBubblesData[x].axis_values.y_axis.max) ? this.playingBubblesData[x].axis_values.y_axis.max : 0;

            this.chart.options.scales.xAxes[0].ticks.min = this.xAxisMin;
            this.chart.options.scales.xAxes[0].ticks.max = this.xAxisMax;
            this.chart.options.scales.yAxes[0].ticks.min = this.yAxisMin;
            this.chart.options.scales.yAxes[0].ticks.max = this.yAxisMax;

          }

          this.createLineChart(this.coOrdinateValues);

          this.chart.update();

          //set min for qtr slider
          this.minValue = (this.playingBubblesData[x].play_qtr_series[0]) ? this.quarterRange.indexOf(this.playingBubblesData[x].play_qtr_series[0]) : 0;

          //set max for qtr slider
          // if(this.playingBubblesData[x].play_qtr_series[1]){
          //   this.maxValue = this.quarterRange.indexOf(this.playingBubblesData[x].play_qtr_series[1])
          // } else if(this.playingBubblesData[x].play_qtr_series[0]){
          //   this.maxValue = this.quarterRange.indexOf(this.playingBubblesData[x].play_qtr_series[0])
          // } else {
          //   this.maxValue = this.quarterRange.length;
          // }

          let seriesId = this.playingBubblesData[x].play_qtr_series.length - 1;
          this.maxValue = this.quarterRange.indexOf(this.playingBubblesData[x].play_qtr_series[seriesId]);

          if(x == (this.playingBubblesData.length-1)){
            this.disablePlay = false;
          }

        }, x * 2500);
      }
    }
  }

  goToCampaignBuilder(){
    this.sendRequest();
    this.router.navigate(['/campaign-builder']);
  }

}
