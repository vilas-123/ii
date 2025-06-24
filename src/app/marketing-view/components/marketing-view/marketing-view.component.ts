import { Component, OnInit } from '@angular/core';
import { MarketingService } from '../../services/marketingService/marketing.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from '../../../shared/services/opportunities-service/opportunities.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { ModalService } from '../../../shared/services/modal-service/modal.service';
import * as moment from 'moment';
import { OnDestroy } from '@angular/core';
import {Chart} from 'chart.js';

@Component({
  selector: 'app-marketing-view',
  templateUrl: './marketing-view.component.html',
  styleUrls: ['./marketing-view.component.css']
})
export class MarketingViewComponent implements OnInit, OnDestroy {
  selectedCityIds: string[];
  getMarketingSubscription : Subscription;
  getExcelSubscription : Subscription;
  headSpace: number;
  headerHt: number;
  winHT: number;
  winWT: number;
  //show loader
  showMarketingLoader = true;
  marketingData = <any>{};
  oldMarketingData = <any>{};// stop reload bar chart && disable loader on it when change filter
  filterList: any = [];
  buttonList = <any>[];
  buttonValueList: any = [];
  filterValueList: any = [];
  fitersObj: any = {};
  buttonsObj: any = {};
  selectedFilters = {};
  matrixOf: any = { y: 3, x: 3 };
  chartData: any;
  oldChartData: any;
  all_product_names = [];
  showChart = false;
  showBarChart = false;
  showAccountsTable = false;
  accountsData: any = [];
  headings: any=[];
  file_link = "";
  buttons = <any>[];
  buttonStyleArr: any = {};
  selectedButtons: any={};
  oldSelectedButtons: any={};
  disableDownload = true;
  showClearFilter = false;
  filtericon:string;
  ratingArr = []; //for export excel
  offset = 1;
  showTableLoader = false;
  totalCount = 0;
  recordLimit = 10;
  exportLoaderText = "";
  totalContactAccounts = 0;
  totalContacts = 0;
  showCount = true;
  isOpen = [];
  filterSection = [];
  checkedButton: any={};
  openIndex = [];

  //classes & data for pagination
  activeClassForPagination = "item active";
  classForPagination = "item";
  paginationArray = [];
  showNumbers = 4;
  pageNumber = 1;
  checkPaginationFlag: String = "";
  disableNextArrow = false;
  disablePrevArrow = false;
  recordCount = 0;
  recordOffset = 0;
  stepCount = 0;
  sendBack = false;

  //variables for steps
  stepArr: any = [];
  stepClassArr: any = [];
  stepClassObj: any = {};
  section = "accounts";
  showTactic = false;
  showTacticLoader = false;
  tacticsData = [];
  progress: Boolean =  true;
  value: Number =  55;
  maximum: Number = 100;
  precision: Number = 0;
  activePercentage = {};
  tableHeader = "";
  showDownload = false; //show download icon for table
  showExpand = false; //show expand icon for table
  starpath: any;
  insights = [];
  trackCampain = [];
  campaignId="";
  trackCampaignId = "";
  campaignName="";
  startDate: Date;
  endDate: Date;
  isCampaignDataPresent = true;
  disableFilters = false;
  disableNext = false;
  sendInitCall = true;
  barChart: Chart ; // This will hold our chart info
  barChartOptions: any = {
    responsive: true,
    scales: {
        xAxes: [{
            stacked: true,
        }],
        yAxes: [{
            stacked: true
        }]
    },
    legend:{
      position: 'bottom',
      labels: {
        boxWidth: 10,
      }
    },
    plugins: {
          // Change options for ALL labels of THIS CHART
          datalabels: {
              display: false
          },
          labels: false
      },
  };

  barColorsArr = ['#4472c4', '#ed7d31', '#a5a5a5'];//colors for stacked bar chart

  hotTipsArr = [];
  topListArr = [];

  showHottip = false;
  graphHeading = "";

  selectedCampaignNames = {};

  flowKeyFrom = "";
  analyzerCriteria = {};

  campaign_name_list = [];

  constructor(private marketingService: MarketingService, public common : CommonServiceService, private opService: OpportunitiesService, private router: Router, private modalService: ModalService, private route: ActivatedRoute) { }

  ngOnInit() {
    this.common.showGenerateReport = false;
    this.common.showIntro = false;
    this.starpath = 'assets/images/star-icon.png';
    this.filtericon = 'assets/images/filter-icon.svg';

    this.route.params.subscribe((params: Params) => {
      this.campaignId = (params['id']) ? params['id'] : '';
      // this.resetAllValues();
      this.selectedFilters = {};
      this.filterValueList = [];

    });

    if(this.campaignId == "" && this.route.snapshot.queryParamMap.get("id")){
      this.campaignId = this.route.snapshot.queryParamMap.get("id");
    }

    this.resetAllValues(false);

    this.trackCampain['yes']= false;
    this.trackCampain['no'] = false;

    this.sendTrackStatus();
    this.resetSteps()

    this.getMarketingData(this.selectedFilters);
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
  }

  ngOnDestroy(){
    if(this.getMarketingSubscription){
      this.getMarketingSubscription.unsubscribe();
    }
  }

  ngDoCheck(){
    if(localStorage.getItem('isHeaderAction')){
      this.campaignId = "";
      this.insights = [];
      this.stepCount = 0;
      this.showMarketingLoader = true;

      //clear all filters
      this.filterSection = [];
      this.selectedButtons={};
      this.selectedFilters={};
      this.filterValueList = [];

      this.section = "accounts";

      this.getMarketingData(this.selectedFilters);

      // this.ngOnInit();
    }

  }

  //create bar chart
  createBarChartData(data, label_info){
    let graph_data =  data;

   let labels = Object.assign([], Object.keys(graph_data));
   let legendLabels = [];

   let datasets = [];
   let subLabels = Object.assign([], Object.keys(graph_data[labels[0]]));
   subLabels.forEach((element) => {
     legendLabels.push(label_info[element])
   });

   //create dataset
   for(let i=0;i<3;i++){
     let obj = {};
     let key = subLabels[i];
     obj['data'] = [];
     obj['backgroundColor'] = this.barColorsArr[i];
     obj['label'] = legendLabels[i];
     obj['dataLabels'] = {};
     obj['dataLabels']['display'] = false;
     labels.forEach((element)=> {
       obj['data'].push(graph_data[element][key]);
     });

     datasets.push(obj);
   }

   this.drawBarChart(datasets, labels);
  }

  drawBarChart(data, labels){

    let divId = "Chart1";
    let chartObject: Chart;

    if(this.barChart) {
         this.barChart.destroy();
    }

    Chart.defaults.global.defaultFontFamily = 'semibold-font';
    Chart.defaults.global.defaultFontSize = 10;
    Chart.defaults.global.pointHitDetectionRadius = 1;

    const el = <HTMLCanvasElement> document.getElementById(divId);

    var chartOptions = {
      type: 'bar',
      data: {
        'labels': labels,
        'datasets': data
      },
      options: this.barChartOptions
    }

    if (  window.innerWidth <= 768 ) {
      el.height = 500;
    }

    var ctx = el.getContext('2d');
    
    // ctx.clip();
    chartObject = new Chart(ctx, chartOptions);

  }

  resetAllValues(resetStep = true){
    this.trackCampain['yes']= false;
    this.trackCampain['no'] = false;

    if(resetStep){
      this.stepCount = 0;
    }

    this.totalContactAccounts = 0;
    this.totalContacts = 0;
    this.showCount = true;

    this.showMarketingLoader = true;
  }

  //send track status
  sendTrackStatus() {
    let data = {};
    data['tabname'] = 'marketing_view';
    data['page'] = 'propensity_page';
    data['opportunityId'] = "";
    data['accountId'] = "";
    data['source'] = "web";
    data['emailerId'] = "";
    this.opService.saveTrcking(data);
  }

  //get accounts data for modal
  getAccountsData(){
    let newArr = Object.assign([],this.ratingArr);
    this.common.accountsTableLoader = true;
    this.marketingService.sendInit({"accounts_view": this.ratingArr, "filters": this.selectedFilters, "section": "accounts", "offset": this.recordOffset, "table_view": true, "asmi_campaign_id": this.campaignId});
    //this.router.navigate(['/export-contacts'])

    if(this.getMarketingSubscription){
      this.getMarketingSubscription.unsubscribe();
    }
    // console.log("rrrrr1", this.checkRatingArr);
    this.getMarketingSubscription = this.marketingService.getMarketingViewData().subscribe(
      (msg: any)  => {
        if(!this.common.isEmpty(msg)){
          msg['is_multiple'] = false;
          msg['show_accounts'] = true;
          msg['checkRatingArr'] = newArr;
          this.common.accountsTableLoader = false;
          this.displayAccountsData(msg, true);
        }
      });
  }

  //get marketing data
  getMarketingData(filters= <any>{}, clearFlag = false, paginationCall= false){
    //get track key from localstorage
    if(localStorage.getItem("campaign_section") && !this.sendBack){
      this.section = localStorage.getItem('campaign_section');
      this.sendInitCall = false;
    }else{
      this.sendInitCall = true;
    }

    //get flow key from
    if(localStorage.getItem("flow_key_from")){
      this.flowKeyFrom = localStorage.getItem('flow_key_from');
      localStorage.removeItem("flow_key_from");
    }

    //get campaign names list
    if(localStorage.getItem("campaign_names")){
      this.campaign_name_list = JSON.parse(localStorage.getItem('campaign_names'));
      localStorage.removeItem("campaign_names");
    }

    //get step count
    if(localStorage.getItem("step_count")){
      this.stepCount = parseInt(localStorage.getItem('step_count'));
      localStorage.removeItem("step_count");
    }

    if(this.section == 'track'){
      this.stepCount = 7;
      this.showMarketingLoader = false;
    }

    this.setSelectedFilters();

    this.selectedFilters['tactic'] = (this.isArray(this.selectedFilters['tactic'])) ? this.selectedFilters['tactic'][0] : this.selectedFilters['tactic'];

    let newSelectedFilets = Object.assign(filters, this.selectedButtons);

    let sendData = {};

    //get step count
    if(localStorage.getItem("analyzerCriteria")){
      sendData['analyzer_search_criteria'] = JSON.parse(localStorage.getItem('analyzerCriteria'));
    } else if(!this.common.isEmpty(this.analyzerCriteria)){
      sendData['analyzer_search_criteria'] = this.analyzerCriteria;
    }

    sendData['accounts_view'] = this.ratingArr;
    sendData['filters'] = newSelectedFilets;
    sendData['offset'] = this.recordOffset;
    sendData['asmi_campaign_id'] = this.campaignId;
    sendData['section'] = this.section;

    //get campaign names list
    if(this.campaign_name_list.length){
      sendData['campaign_name_list'] = this.campaign_name_list;
    }

    if(this.stepCount <= 3){
      sendData['step'] = this.stepCount;
    }

    if(clearFlag){
      sendData['clear'] = true;
    }


    if(this.sendBack){
      sendData['back'] = true;
      this.sendBack = false;
    }

    //send selected campaign names
    let selectedCampigns = [];
    for(let key in this.selectedCampaignNames){
      if(this.selectedCampaignNames[key]){
        selectedCampigns.push(key);
      }
    }

    if(!this.common.isEmpty(selectedCampigns)){
      sendData['selected_campaigns'] = selectedCampigns;
    }

    if(this.flowKeyFrom){
      sendData['flow_key_from'] = this.flowKeyFrom;
    }

    // if(this.section != 'track' || this.sendInitCall){
    if(!localStorage.getItem('isHeaderAction')){
      this.marketingService.sendInit(sendData);
    }

    localStorage.removeItem("analyzerCriteria");
    this.flowKeyFrom = "";

    // } else {
    //   this.showMarketingLoader = false;
    // }


    //clear all filters
    if(!paginationCall){
      // this.filterSection = [];
      this.selectedButtons={};
      // this.selectedFilters={};
      // this.filterValueList = [];

      if(this.common.isEmpty(this.oldMarketingData) || (!this.common.isEmpty(this.oldMarketingData) && !this.oldMarketingData.marketing_view_data.hasOwnProperty('account_insights'))){
        this.hotTipsArr = [];
        this.topListArr = [];
        this.graphHeading = "";

        this.filterSection = [];
        this.selectedFilters={};
        this.filterValueList = [];
      }


      this.marketingData = {};
      this.showCount = true;
    } else {
      this.showCount = false;
    }


    if(this.getMarketingSubscription){
      this.getMarketingSubscription.unsubscribe();
    }

    this.getMarketingSubscription = this.marketingService.getMarketingViewData().subscribe(
        (msg: any)  => {
          //remove header action
          localStorage.removeItem('isHeaderAction');

          //get track key from localstorage
          if(localStorage.getItem("campaign_section")){
            this.section = localStorage.getItem('campaign_section');
            localStorage.removeItem("campaign_section");
            this.sendInitCall = false;
          } else {
            this.sendInitCall = true;
          }

          console.log("msg111====>", msg, this.section);

          if(this.section == "campaigns"){
            this.disableFilters = true;
          }

          if(this.section == 'track'){
            this.showChart = false;
            this.showBarChart = false;
            this.showAccountsTable = false;
            this.stepCount = 7;
          }

          this.showMarketingLoader = false;
          this.common.accountsTableLoader = false;
          this.showTacticLoader = false;
          this.showTableLoader = false;
          // this.showBarChart = false;

          if(!this.common.isEmpty(msg)){
            this.marketingData = msg;//get data
            this.showCount = false;

            // this.isCampaignDataPresent = (this.marketingData.marketing_view_data.hasOwnProperty('campaign_data')) ? this.marketingData.marketing_view_data.campaign_data : true;

            //set flow key from
            this.flowKeyFrom = (!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.flow_key_from)) ? this.marketingData.marketing_view_data.flow_key_from : "";

            //set analyzer search criteria
            this.analyzerCriteria = (!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.analyzer_search_criteria)) ? this.marketingData.marketing_view_data.analyzer_search_criteria : {};


            //set tracking form values
            if(!this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.tracking_status)){
              this.campaignName = (this.marketingData.marketing_view_data.tracking_status.campaign_name) ? this.marketingData.marketing_view_data.tracking_status.campaign_name : "";

              this.trackCampaignId = (this.marketingData.marketing_view_data.tracking_status.campaign_id) ? this.marketingData.marketing_view_data.tracking_status.campaign_id : "";

              if(this.marketingData.marketing_view_data.tracking_status.start_date){
                let startDateArr = this.marketingData.marketing_view_data.tracking_status.start_date.split('/');
                this.startDate = new Date(startDateArr[2], startDateArr[1] - 1, startDateArr[0]);
              }

              if(this.marketingData.marketing_view_data.tracking_status.end_date){
                let endDateArr = this.marketingData.marketing_view_data.tracking_status.end_date.split('/');
                this.endDate = new Date(endDateArr[2], endDateArr[1] - 1, endDateArr[0]);
              }

            }

            if(this.marketingData.marketing_view_data.hasOwnProperty('campaign_data')){
              this.isCampaignDataPresent = this.marketingData.marketing_view_data.campaign_data;
            }

            if(this.marketingData.marketing_view_data.hasOwnProperty('campaign_data') && !this.marketingData.marketing_view_data.campaign_data){
              this.stepCount = 6;
              this.section = 'contacts';
            }

            this.campaignId = ((!this.common.isEmpty(this.marketingData.marketing_view_data)) && (this.marketingData.marketing_view_data.asmi_campaign_id)) ? this.marketingData.marketing_view_data.asmi_campaign_id : '';

            //set url params
            if(this.campaignId){
              this.setParamInUrl();
            }

            if(!this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.filters)){
              this.createFilters(this.marketingData.marketing_view_data.filters, this.marketingData.marketing_view_data.selected_filters);
            }



            //for yes/no buttons
            if(!this.common.isEmpty(this.marketingData.marketing_view_data.selected_filters)){
              this.createButtonList(this.marketingData.marketing_view_data.selected_filters);

              //create yes/no buttons
              this.createButtons(this.marketingData.marketing_view_data.selected_filters);
            }

            //get track performance yes/no value
            if(!this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.track_performance)){
              if(this.marketingData.marketing_view_data.track_performance == "yes"){
                this.trackCampain['yes'] = true;
                this.trackCampain['no'] = false;
              } else if(this.marketingData.marketing_view_data.track_performance == "no"){
                this.trackCampain['no'] = true;
                this.trackCampain['yes'] = false;
              } else {
                this.trackCampain['yes'] = false;
                this.trackCampain['no'] = false;
              }
            }

            if(!this.common.isEmpty(this.marketingData.marketing_view_data) && this.marketingData.marketing_view_data.hasOwnProperty('account_counts')){
              this.showChart = true;
              this.showBarChart = false;
              this.showTactic = false;
              this.showAccountsTable = false;

              this.chartData = this.marketingData.marketing_view_data.account_counts;
              this.oldChartData = this.marketingData.marketing_view_data.account_counts;
              this.chartData['flag'] = 'marketing_view';
              this.tableHeader = "Focus Account List";
            } else {
              this.showChart = false;
            }

            if(!this.common.isEmpty(this.marketingData.marketing_view_data) && this.marketingData.marketing_view_data.hasOwnProperty('propensity_grid_matrix')){
              this.matrixOf = this.marketingData.marketing_view_data.propensity_grid_matrix;
            }

            if(msg && msg.marketing_view_data && msg.marketing_view_data.count_dist){
              this.totalContactAccounts = (msg.marketing_view_data.count_dist.accounts) ? msg.marketing_view_data.count_dist.accounts : 0;
              this.totalContacts = (msg.marketing_view_data.count_dist.contacts) ? msg.marketing_view_data.count_dist.contacts : 0;
            }

            if(msg && msg.marketing_view_data && msg.marketing_view_data.filter_section){
              this.filterSection = Object.assign([], this.marketingData.marketing_view_data.filter_section);
            }

            //get data for bar chart
            if(!this.common.isEmpty(this.marketingData.marketing_view_data)&& !this.common.isEmpty(this.marketingData.marketing_view_data.account_insights)&& !this.common.isEmpty(this.marketingData.marketing_view_data.account_insights.insights_graph)){

              this.graphHeading = this.marketingData.marketing_view_data.account_insights.insights_graph.heading;

              //create graph
              if(!this.common.isEmpty(this.marketingData.marketing_view_data.account_insights.insights_graph.graph_data) && (this.common.isEmpty(this.oldMarketingData) || (!this.common.isEmpty(this.oldMarketingData) && !this.oldMarketingData.marketing_view_data.hasOwnProperty('account_insights')))){
                this.showChart = false;
                this.showBarChart = true;
                this.showTactic = false;
                this.showAccountsTable = false;
                setTimeout(()=>{
                  this.createBarChartData(this.marketingData.marketing_view_data.account_insights.insights_graph.graph_data, this.marketingData.marketing_view_data.account_insights.insights_graph.label_info);
                }, 100);
              }

            }

            //create hottips array
            if(!this.common.isEmpty(this.marketingData.marketing_view_data.account_insights) && !this.common.isEmpty(this.marketingData.marketing_view_data.account_insights.hot_tips)&& (this.common.isEmpty(this.oldMarketingData) || (!this.common.isEmpty(this.oldMarketingData) && !this.oldMarketingData.marketing_view_data.hasOwnProperty('account_insights')))){
              this.hotTipsArr = Object.assign([],this.marketingData.marketing_view_data.account_insights.hot_tips);
            }

            //create toplist array
            if(!this.common.isEmpty(this.marketingData.marketing_view_data.account_insights) && !this.common.isEmpty(this.marketingData.marketing_view_data.account_insights.top_list)&& (this.common.isEmpty(this.oldMarketingData) || (!this.common.isEmpty(this.oldMarketingData) && !this.oldMarketingData.marketing_view_data.hasOwnProperty('account_insights')))){
              this.topListArr = Object.assign([],this.marketingData.marketing_view_data.account_insights.top_list);
            }

            //data for accounts table for modal
            if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.marketing_view_data) && !this.common.isEmpty(msg.marketing_view_data.accounts_view) && !this.common.isEmpty(msg.marketing_view_data.accounts_view.accounts)){
              this.showTableLoader = false;
              this.headings = Object.keys(this.marketingData.marketing_view_data.accounts_view.accounts[0]);
              this.accountsData = this.marketingData.marketing_view_data.accounts_view.accounts;
              this.recordCount = this.marketingData.marketing_view_data.accounts_view.total_count;
              this.recordLimit = this.marketingData.marketing_view_data.accounts_view.limit;
              this.createPagination();
            } else {
              this.showAccountsTable = false;
            }

            //data for top contacts
            if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.contacts_view) && !this.common.isEmpty(this.marketingData.marketing_view_data.contacts_view.contacts)){
              this.tableHeader = "Top Contacts";

              this.showDownload = true;
              this.showExpand = true;

              this.showChart = false;
              this.showTactic = false;
              this.showBarChart = false;
              this.showAccountsTable = true;

              this.showTableLoader = false;

              this.accountsData = [];
              this.accountsData = this.marketingData.marketing_view_data.contacts_view.contacts;
              this.headings = Object.keys(this.accountsData[0]);

              //create pagination
              this.recordCount = this.marketingData.marketing_view_data.contacts_view.total_count;
              this.recordLimit = this.marketingData.marketing_view_data.contacts_view.limit;
              this.createPagination();

            }

            //data for tactics
            if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.tactics_view)){
              this.showChart = false;
              this.showTactic = true;
              this.showAccountsTable = false;
              this.showBarChart = false;

              this.showTacticLoader = false;

              this.tacticsData = [];
              this.activePercentage = {};
              this.tacticsData = this.marketingData.marketing_view_data.tactics_view;
              this.headings = Object.keys(this.tacticsData);

              //get active bar values
              // this.headings.forEach((element) => {
              //   this.activePercentage[element] = this.tacticsData[element]['touched_percent']
              // });

            } else if(this.marketingData.marketing_view_data.hasOwnProperty('tactics_view')){
              this.showChart = false;
              this.showTactic = false;
              this.showAccountsTable = false;
              this.showTacticLoader = false;
              this.showBarChart = false;
            }

            //data for campaign
            if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.campaigns_view) && !this.common.isEmpty(this.marketingData.marketing_view_data.campaigns_view.campaigns)){
              this.tableHeader = "Top Campaigns";

              this.showDownload = false;
              this.showExpand = false;

              this.showChart = false;
              this.showTactic = false;
              this.showBarChart = false;
              this.showAccountsTable = true;

              this.showTableLoader = false;

              this.accountsData = [];
              this.accountsData = this.marketingData.marketing_view_data.campaigns_view.campaigns;
              this.headings = Object.keys(this.accountsData[0]);

              let idIndex = this.headings.indexOf('Id');
              this.headings.splice(idIndex, 1);

              //set array for campaign selected
              this.accountsData.forEach((element) => {
                this.selectedCampaignNames[element.Id] = false;
              })

              //create pagination
              this.recordCount = this.marketingData.marketing_view_data.campaigns_view.total_count;
              this.recordLimit = this.marketingData.marketing_view_data.campaigns_view.limit;
              this.createPagination();

            }

            //set selected campaign list array
            if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.selected_campaigns)){
              let campIdData = this.marketingData.marketing_view_data.selected_campaigns;

              campIdData.forEach((element)=>{
                this.selectedCampaignNames[element] = true;
              });
            }

            //data for tracking
            if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.tracking_view)){
              this.tableHeader = "";

              this.showChart = false;
              this.showTactic = false;
              this.showAccountsTable = false;
              this.showBarChart = false;
            }

            //insights data
            if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.insights)){

              this.insights = Object.assign([], this.marketingData.marketing_view_data.insights);
            }
          }

        });

        this.common.subscriptions.push(this.getMarketingSubscription);
  }

  //set params in url
  setParamInUrl(){
    let orgUrl = this.router.routerState.snapshot.url;
          this.router.navigate([], { queryParams: { id: this.campaignId }, queryParamsHandling: 'merge' });
  }

  //create yes/no buttons
  createButtons(data){
    this.buttons = [];
    this.buttonStyleArr = {};
    this.selectedButtons = {};
    if(!this.common.isEmpty(data)){
      let i=0;
      for(let key in data){
        if(typeof data[key] == "string"){
          this.buttons.push(key);

          if(!this.checkedButton.hasOwnProperty(key)){
            this.checkedButton[key] = {};
          }

          this.checkedButton[key]['yes'] = (data[key] == "yes") ? true : false;
          this.checkedButton[key]['no'] = (data[key] == "no") ? true : false;

          this.checkedButton[key]['include'] = (data[key] == "include") ? true : false;
          this.checkedButton[key]['exclude'] = (data[key] == "exclude") ? true : false;

          this.buttonStyleArr[i] = (data[key] == "yes") ? {'background-color': ''} : {'background-color': 'transparent'};
          this.selectedButtons[key] = data[key];

          if(this.section == "campaigns" && data[key] == ""){
            this.disableFilters = true;
          } else {
            this.disableFilters = false;
          }

          i++;
        }
      }

      this.showHideClearFilters();
    }

    this.oldSelectedButtons = Object.assign({}, this.selectedButtons);

  }

  //change main value of filters
  changedButtonValue(value, filterValue, i) {
    this.buttonValueList[i]= value;

    // this.buttonAction(i, value);
  }

  //button click
  buttonAction(){
    if(this.section != 'campaigns'){
      this.showMarketingLoader = true;
      this.showTableLoader = true;
    }
    // this.showChart = true;
    this.showData();

    //for disable exxport excel link
    this.ratingArr = [];
    this.disableDownload = true;

    //set buttons
    this.oldSelectedButtons = Object.assign({}, this.selectedButtons);

    this.showHideClearFilters();

    if(this.section != 'campaigns'){
      this.getMarketingData(this.selectedFilters);
    }

  }

  //show or hide clear filters button
  showHideClearFilters(){
      let totalFilters = 0;
      for(let key in this.selectedButtons){
        if(this.selectedButtons[key] != ""){
          totalFilters++;
        }
      }

      this.filterValueList.forEach(element=>{
          if(!this.common.isEmpty(element) && element.length){
            totalFilters++;
          }
      });

      this.showClearFilter = (totalFilters) ? true : false;
  }

  //create filters
  createFilters(data, selectedF){
    let filters = [];
    let cnt = 0;

    for(let subrow in data) {
      // if(!this.common.isEmpty(data[subrow])) {
        filters.push(subrow);

      // }

    }

    if(!this.common.isEmpty(this.filterSection)){
      this.filterSection.forEach((element, i)=>{
        this.isOpen[i] = (this.openIndex.indexOf(i) != -1) ? true : false;
      })
    }

    // this.openIndex = [];

    this.filterList = Object.assign([], filters);

    this.fitersObj = data;

    if(!this.common.isEmpty(selectedF)){
      for(let subrow in selectedF) {
          let value = selectedF[subrow];
          let index = this.filterList.indexOf(subrow);
          if(index !== -1 && !this.common.isEmpty(value)){

            if(!this.showClearFilter){
              this.showClearFilter = true;
            }

            this.filterValueList[index] = value;
            // this.disableFilters = false;
          } else {
            //if no one selected filter for dropdown then push by default 'all'
            if(this.section == "campaigns"){
              this.disableFilters = false;
            }

            if(data[this.filterList[index]]) {
              if(this.common.isEmpty(this.filterValueList[index])){
                this.filterValueList[index] = (this.section == "tactics") ? "" : [];
              }
            }
          }
      }
    } else {

      //set all for filters
      if(!this.common.isEmpty(data)){
        for(let i=0; i< this.filterList.length; i++){
          if(this.common.isEmpty(this.filterValueList[i])){
            this.filterValueList[i] = (this.section == "tactics") ? "" : [];
          }
        }
      }
    }
  }

  //create filters
  createButtonList(data){
    let filters = [];
    let cnt = 0;

    for(let subrow in data) {
      if(typeof data[subrow] == "string"){
        filters.push(subrow);
      }

    }

    this.buttonList = Object.assign([], filters);
    this.buttonsObj = Object.assign({},data);

    for(let subrow in data) {
      this.buttonsObj[subrow] = (this.section != 'campaigns') ? ['yes','no'] : ['include', 'exclude'];
    }

    if(!this.common.isEmpty(this.selectedButtons)){
      for(let subrow in this.selectedButtons) {
          let value = this.selectedButtons[subrow];
          let index = this.buttonList.indexOf(subrow);
          if(index !== -1 && !this.common.isEmpty(value)){
            this.buttonValueList[index] = value;
          } else {
            //if no one selected filter for dropdown then push by default 'all'
            if(data[this.buttonList[index]]) {
              if(this.common.isEmpty(this.buttonValueList[index])){
                this.buttonValueList[index] = [];
              }
            }
          }
      }
    } else {
      //set all for filters
      if(!this.common.isEmpty(data)){
        for(let i=0; i< this.buttonList.length; i++){
          this.buttonValueList[i] = 'all';
        }
      }
    }
  }



  setSelectedFilters(){
    let index = 0;
    this.filterList.forEach(element =>{
      if(this.common.isEmpty(this.selectedFilters[element])){
        this.selectedFilters[element] = (this.section == "tactics") ? "" : [];
      }
      this.selectedFilters[element] = this.filterValueList[index];
      index++;
    });

  }

  //when filter value changed
  changedMainValue(value, filterValue, i, parentIndex) {
  this.oldMarketingData = Object.assign({}, this.marketingData);
  if(this.section != "campaigns" || (this.section == "campaigns" && !this.common.isEmpty(value))){
    this.disableNext = false;
  } else if(this.section == "campaigns" && this.common.isEmpty(value)){
    this.disableNext = true;
  }

  if(this.section != "campaigns"){

      if(this.openIndex.indexOf(parentIndex) == -1){
        this.openIndex.push(parentIndex);
      }
      //for disable exxport excel link
      this.ratingArr = [];
      this.disableDownload = true;

      // console.log("changed value", value, filterValue, i, this.filterValueList);
      this.filterValueList[i]= value;

      this.setFilterValues();

      if(!this.marketingData.marketing_view_data.hasOwnProperty('account_insights')){
        this.showData();
      }

      this.showHideClearFilters();

      if(this.section != "tactics"){

        //hide loader for bar chart
        if(this.marketingData.marketing_view_data.hasOwnProperty('account_insights') && !this.common.isEmpty(this.marketingData.marketing_view_data.account_insights.insights_graph) && !this.common.isEmpty(this.marketingData.marketing_view_data.account_insights.insights_graph.graph_data)){
          this.showMarketingLoader = false;
        } else {
          this.showMarketingLoader = true;
        }


        this.showTableLoader = true;
        this.showTacticLoader = true;

        //reset offset value
        this.resetPagination();

        this.getMarketingData(this.selectedFilters);
      } else {
        this.showTacticLoader = false;
      }
    }
  }

  setFilterValues(){
    this.selectedFilters = {};
    if(!this.common.isEmpty(this.marketingData.marketing_view_data.filters)) {
      let allFilters = this.marketingData.marketing_view_data.filters;
      let index = 0;
      for(let key in allFilters){
        if(!this.common.isEmpty(this.filterValueList[index])){

          if((typeof this.filterValueList).toString() == "array"){
            this.filterValueList[index].forEach(variable => {
                if(this.common.isEmpty(this.selectedFilters[key])){
                  this.selectedFilters[key] = [];
                }
                this.selectedFilters[key].push(variable);
            });
          } else {
            if(this.common.isEmpty(this.selectedFilters[key])){
              this.selectedFilters[key] = "";
            }
            this.selectedFilters[key] = this.filterValueList[index];
          }

        } else {
          //pushed all by default for filter value
          if(this.common.isEmpty(this.filterValueList[index])){
            this.filterValueList[index] = (this.section == "tactics") ? "" : [];
          }

        }
        index++;
      }
    }
  }

  //show accounts table in modal div
  displayAccountsData(data, flag=true){

    // console.log("dataaaaaaaaaa", this.ratingArr);
    this.file_link = "";
    if(!this.common.isEmpty(data.marketing_view_data) && !this.common.isEmpty(data.marketing_view_data.accounts_view) && !this.common.isEmpty(data.marketing_view_data.accounts_view.accounts)){
      if(flag){
        this.showTableLoader = false;
        this.offset = 1;
        this.accountsData = [];
        this.accountsData = data.marketing_view_data.accounts_view.accounts;

        //create pagination
        this.recordCount = data.marketing_view_data.accounts_view.total_count;
        this.recordLimit = data.marketing_view_data.accounts_view.limit;
        this.createPagination();

      } else {

        let accounts = data.marketing_view_data.accounts_view.accounts
        if(!this.common.isEmpty(accounts)){
          accounts.forEach(element => {
            this.accountsData.push(element);
          })
        }

      }

      this.file_link = data.marketing_view_data.accounts_view.excel_path;

      this.headings = Object.keys(this.accountsData[0]);

      if(data.show_accounts){
        // this.showChart = false;
        // this.showAccountsTable = true;
        this.openModal('custom-modal-1');
      }

    }

    //set limit & total records
    if(!this.common.isEmpty(data.marketing_view_data) && !this.common.isEmpty(data.marketing_view_data.accounts_view)){
      this.totalCount = data.marketing_view_data.accounts_view.total_count;
      this.recordLimit = data.marketing_view_data.accounts_view.limit;
    }

    if(!this.common.isEmpty(data) && !this.common.isEmpty(data.checkRatingArr)){
      this.disableDownload = false;
      this.ratingArr = data.checkRatingArr;
    } else {
      this.disableDownload = true;
      // this.ratingArr = [];
    }

  }

  //download excel
  downloadExcel(e){
    this.showTableLoader = true;
    // this.common.accountsTableLoader = true;
    this.exportLoaderText = "Generating Excel.....";

    // if(!this.common.isEmpty(this.ratingArr)){
      this.setSelectedFilters();
      let newSelectedFilets = Object.assign(this.selectedFilters, this.selectedButtons);
      this.marketingService.sendInit({"filters": newSelectedFilets, "accounts_view": this.ratingArr, "export": true, "section": this.section, "asmi_campaign_id": this.campaignId});
    // }

    if(this.getExcelSubscription){
      this.getExcelSubscription.unsubscribe();
    }

    this.getExcelSubscription = this.marketingService.getMarketingViewData().subscribe(
        (msg: any)  => {
          if(!this.common.isEmpty(msg)){
            this.common.accountsTableLoader = false;
            this.exportLoaderText = "";
            if(msg && msg.marketing_view_data && msg.marketing_view_data.excel_path){
              this.file_link = msg.marketing_view_data.excel_path;

              window.open(this.file_link, '_blank');
            }

          }
        });
  }

  //disable download
  // disableDownloadLink(data){
  //   // console.log("dddd",data);
  //   this.disableDownload = (data) ? true : false;
  // }

  //clear filters
  clearFilters(){

    //for disable exxport excel link
    this.ratingArr = [];
    this.disableDownload = true;

    // this.showChart = true;
    if(!this.marketingData.marketing_view_data.hasOwnProperty('account_insights')){
      this.showData();
    }

    let i = 0;
    for(let key in this.selectedButtons){
      this.selectedButtons[key] = "";
      i++;
    }

    this.oldSelectedButtons = Object.assign({}, this.selectedButtons);


    //get filter keys
    let keys = Object.keys(this.selectedFilters);

    this.selectedFilters = {};
    this.filterValueList = (this.section == "tactics") ? [""] : [];
    // this.buttonValueList = [];
    //set all for filters
    if(!this.common.isEmpty(this.buttonList)){

      //deselect all radio buttons
      for(let key in this.checkedButton){
        let ele = this.checkedButton[key];

        for(let subKey in ele){
          ele[subKey] = false;
        }
      }

      for(let i=0; i< this.buttonList.length; i++){
        this.buttonValueList[i] = 'all';
      }
    }

    this.showClearFilter = false;

    if(this.section != "tactics"){

      if(this.common.isEmpty(this.oldMarketingData) && (!this.common.isEmpty(this.oldMarketingData) && !this.oldMarketingData.marketing_data.hasOwnProperty('account_insights'))){
        this.showMarketingLoader = true;
      } else {
        this.showMarketingLoader = false;
      }

      this.showTableLoader = true;
      this.showTacticLoader = true;
      this.getMarketingData(this.selectedFilters, true);
    } else {
      this.showTacticLoader = false;
    }

  }

  //on scroll
  onScroll(event){
    event.preventDefault();
    if (event.target.offsetHeight + event.target.scrollTop >= event.target.scrollHeight) {
      if((this.totalCount - (this.offset * this.recordLimit) > 0) && this.accountsData.length < this.totalCount && !this.showTableLoader){
        this.showTableLoader = true;
        this.setSelectedFilters();
        let newSelectedFilets = Object.assign(this.selectedFilters, this.selectedButtons);
        this.marketingService.sendInit({"filters": newSelectedFilets,"accounts_view": this.ratingArr, "offset": this.offset, "section": "accounts", "asmi_campaign_id": this.campaignId});
        this.offset++;

      } else {
        this.showTableLoader = false;
      }

      if(this.getMarketingSubscription){
        this.getMarketingSubscription.unsubscribe();
      }

      this.getMarketingSubscription = this.marketingService.getMarketingViewData().subscribe((msg: any)  => {

        if(!this.common.isEmpty(msg)){
          this.displayAccountsData(msg, false)
          this.showTableLoader = false;
        }
      });

    } else {
      // console.log("not end");
    }
  }

  //click on export contacts
  exportContacts(){
    this.common.selectedMatrixValue = this.ratingArr;
    this.getAccountsData();

  }

  checkOpen(e, parentIndex){
    if(!e && this.openIndex.indexOf(parentIndex) != -1){
      this.openIndex.splice(parentIndex, 1);
    }
    this.isOpen[parentIndex] = e;
  }

  checkedRadio(e, button, val, parentIndex){
    // if(val == this.oldSelectedButtons[button]){
    //   this.selectedButtons[button] = "";
    // } else {
    //   this.selectedButtons[button] = val;
    // }
    // this.oldSelectedButtons = Object.assign({}, this.selectedButtons);
    // console.log("dfdfd", this.selectedButtons)

    if(this.openIndex.indexOf(parentIndex) == -1){
      this.openIndex.push(parentIndex);
    }

    if(val == this.selectedButtons[button]){
      this.selectedButtons[button] = "";
      this.checkedButton[button][val] = false;

    } else {
      for(let key in this.checkedButton[button]){
        this.checkedButton[button][key] = (key == val) ? true : false;
      }

      this.selectedButtons[button] = val;
    }

    //disable next
    if(['exclude', 'include'].indexOf(val) != -1){
      // this.disableFilters = false;
      // this.disableNext = true;
    }

    //disable filters
    if(this.selectedButtons[button] == "" && this.section == "campaigns"){
      let checkedFlag = false;

      //check campaign name selected or not
      for(let key in this.selectedCampaignNames){
        if(this.selectedCampaignNames[key]){

          checkedFlag = true;
        }
      }


      this.filterValueList = [];
      this.disableFilters = true;
      this.disableNext = checkedFlag;
    } else if(this.selectedButtons[button] != "" && this.section == "campaigns"){
      this.disableNext = false;
    }

    this.buttonAction();
  }

  //pagination
  resetPagination(){
    this.recordOffset = 0;
    this.pageNumber = 1;
    this.paginationArray = [];
  }

  createPagination(){
    let last_item = this.setPaginationSpan();
    this.paginationArray = [];
    // this.checkPaginationFlag = "";

    if(this.recordCount){
      let j=last_item;
      for(let i=0; ((i< Math.ceil(this.recordCount/this.recordLimit)) && j <= Math.ceil(this.recordCount/this.recordLimit)); i++){
        if(i == 0 || (i% this.showNumbers != 0) ){
          let obj = {"name": j};
          if(j == this.pageNumber && (this.checkPaginationFlag == "" || this.checkPaginationFlag == "next")){
            obj['class'] = this.activeClassForPagination;
          } else {
            obj['class'] = this.classForPagination;
          }

          this.paginationArray.push(obj);
          j++;
        } else {
          break;
        }

      }

      //add active for last page when click on prev button
      if(this.checkPaginationFlag == "prev"){
        this.paginationArray[this.paginationArray.length - 1].class = this.activeClassForPagination;
      }

      //disable next arrow key
      if(j > Math.ceil(this.recordCount/this.recordLimit)){
        this.disableNextArrow = true;
      } else {
        this.disableNextArrow = false;
      }

      //disable previous arrow key
      if(j <= (this.showNumbers + 1)){
        this.disablePrevArrow = true;
      } else {
        this.disablePrevArrow = false;
      }
    }
    this.checkPaginationFlag = "";
  }

  //change page number
  changePage(item,index){
    this.showTableLoader = true;

    index=parseInt(index);
    if(!this.common.isEmpty(this.paginationArray)){
      for(let i=0; i< this.paginationArray.length; i++){
        if(i == index){
          this.paginationArray[i]['class'] = this.activeClassForPagination;
        } else {
          this.paginationArray[i]['class'] = this.classForPagination;
        }
      }
    }

    this.pageNumber = item.name;

    this.recordOffset = (this.pageNumber == 1) ? 0 : this.pageNumber -1;
    if(this.section == "accounts"){
      this.getAccountsData();
    } else if(["contacts", "campaigns"].indexOf(this.section) != -1){
      this.getMarketingData(this.selectedFilters, false, true);
    }

  }

  //set previous next
  setPagination(flag){
    this.showTableLoader = true;
    this.checkPaginationFlag = flag;
    this.pageNumber = this.setPaginationSpan();

    if(flag == "prev"){
      this.recordOffset = (this.paginationArray[0].name - 2);
    } else {
      this.recordOffset = (this.pageNumber == 1) ? 0 : (this.pageNumber -1 );
    }
    // this.getAccountsData();
    if(this.section == "accounts"){
      this.getAccountsData();
    } else if(["contacts", "campaigns"].indexOf(this.section) != -1){
      this.getMarketingData(this.selectedFilters, false, true);
    }
  }

  setPaginationSpan(){

    let last_item = 1;
    if(this.checkPaginationFlag != "prev" && this.checkPaginationFlag != "next"){
      return this.paginationArray[0] ? this.paginationArray[0].name : 1;
    }

    if(!this.common.isEmpty(this.paginationArray)){
      if(this.checkPaginationFlag == "next"){
        last_item = this.paginationArray[this.paginationArray.length - 1].name + 1;

      } else{
        last_item = this.paginationArray[0].name;

        if(last_item > this.showNumbers){
           last_item = last_item - this.showNumbers;
        } else {

        }
      }
    }
    return last_item;
  }

  //click on next button
  goNext(){

    this.common.currentCampaignId = this.campaignId;

    this.showMarketingLoader = true;
    this.showTacticLoader = true;
    this.showTableLoader = true;
    this.sendBack = false;
    this.sendInitCall = true;

    if(!this.isCampaignDataPresent && !this.flowKeyFrom){
      this.stepCount += 2;
    } else {
      this.stepCount += 1;
    }

    this.updateSection('next');

    this.showData();
    if(this.flowKeyFrom && (this.analyzerCriteria['section'] == 'campaigns') && (this.section == "campaigns" || (this.section == "accounts" && this.stepCount == 2))){
      this.goNext();
    } else if(this.flowKeyFrom && (this.analyzerCriteria['section'] == 'tactics') && (this.section == 'tactics' || this.section == 'campaigns')){
      this.goNext();
    } else {
      this.getMarketingData(this.selectedFilters);
    }


    this.showClearFilter = false;
    this.oldMarketingData = Object.assign({}, this.marketingData);
  }

  //click on next button
  goBack(){
    this.ratingArr = [];
    this.selectedCampaignNames = {};
    if(this.section == "track"){
      this.stepCount = 7;
    }

    this.disableFilters = false;
    if(this.section != "tactics"){
      this.disableNext = false;
    }

    this.showMarketingLoader = true;
    this.showTacticLoader = true;
    this.showTableLoader = true;

    if(!this.isCampaignDataPresent && !this.flowKeyFrom){
      this.stepCount -= 2;
      this.isCampaignDataPresent = true;
    } else {
      this.stepCount -= 1;
    }

    this.updateSection('back');
    this.showData();
    this.sendBack = true;

    if(this.flowKeyFrom && ((this.section == "campaigns") || (this.section == "accounts" && this.stepCount == 2))){
      this.goBack();
    } else if(this.flowKeyFrom && (this.analyzerCriteria['section'] == 'tactics') && (this.section == 'tactics' || this.section == 'campaigns')){
      this.goBack();
    } else if(this.flowKeyFrom && this.section == "accounts" && ((this.analyzerCriteria['section'] == 'campaigns' && this.stepCount == 0) || (this.analyzerCriteria['section'] == 'tactics' && this.stepCount < 0))){
      localStorage.setItem('analyzerCriteria', JSON.stringify(this.analyzerCriteria));
      this.router.navigate(['/campaign-analyzer']);
    } else {
      this.getMarketingData(this.selectedFilters);
    }


    this.oldMarketingData = Object.assign({}, this.marketingData);

  }

  //create steps
  resetSteps(){
    this.stepArr = ['1', '2', '3', '4'];
    this.stepClassArr = ['steps', 'steps-1', 'relative', 'Unidentied-step'];
    this.stepClassObj = {};
    this.setDefaultClasses();
  }

  setDefaultClasses() {
    let cnt = 0;
    for (const step of this.stepArr) {
      this.stepClassObj[cnt] = ['steps', 'relative', 'Unidentied-step'];
      cnt++;
    }
  }

  //open modal
  openModal(id: string) {
    this.modalService.open(id);
  }

  //close modal
  closeModal(){
    this.showData();
    // this.ratingArr = [];
    this.recordOffset = 0;
    this.pageNumber = 1;

    // change checked to uncheck checkbox
    // if(this.section == "accounts"){
    //
    //   this.showMarketingLoader = true;
    //   this.chartData = {};
    //   this.chartData['flag'] = 'marketing_view';
    //   setTimeout (() => {
    //     this.chartData = Object.assign({}, this.oldChartData);
    //     this.chartData['flag'] = 'marketing_view';
    //     this.showMarketingLoader = false;
    //   }, 60);
    //
    // }

    this.modalService.close('custom-modal-1');
  }

  //close recommendation modal
  closeRecommendationModal(){
    this.modalService.close('recommendation-modal');
  }

  //click on expand
  expandView(){
    this.openModal('custom-modal-1');
  }

  showData(){
    if(this.section == "contacts"){
      this.showChart = false;
      this.showTactic = false;
      this.showAccountsTable = true;
      this.showBarChart = false;
    } else if(this.section == "accounts"){
      if(!this.common.isEmpty(this.marketingData.marketing_view_data) && this.marketingData.marketing_view_data.hasOwnProperty('insights_graph') && !this.common.isEmpty(this.marketingData.marketing_view_data.insights_graph.graph_data)){
        this.showChart = false;
        this.showBarChart = true;
      } else {
        this.showChart = true;
        this.showBarChart = false;
      }

      this.showTactic = false;
      this.showAccountsTable = false;
    } else if(this.section == "tactics" && !this.common.isEmpty(this.tacticsData)){
      this.showChart = false;
      this.showTactic = true;
      this.showAccountsTable = false;
      this.showBarChart = false;
    }

    //hide chart for first page
    if(!this.stepCount){
      this.showChart = false;
    }
  }

  updateSection(type){
    this.insights = [];
    this.hotTipsArr = [];
    this.topListArr = [];
    this.tableHeader = "";
    this.showHottip = false;
    //clear all filters
    if(["tactics", "campaigns"].indexOf(this.section) == -1 || type == 'back'){
      this.filterSection = [];
      this.selectedButtons={};
      this.selectedFilters={};
      this.filterValueList = [];
    }

    if(this.stepCount <= 3){
      this.section = "accounts";
    } else if(this.stepCount == 4){
      this.section = "tactics";
      this.resetPagination();
      this.accountsData = [];
      this.headings = [];
    } else if(this.stepCount == 5){
      this.section = "campaigns";
      this.resetPagination();
      this.accountsData = [];
      this.headings = [];
    } else if(this.stepCount == 6){
      this.section = "contacts";
      this.resetPagination();
      this.accountsData = [];
      this.headings = [];
    } else if(this.stepCount > 6){
      this.section = "track";
      this.resetPagination();
      this.accountsData = [];
      this.headings = [];
    }

    // if(type == "next"){
    //   if(this.flowKeyFrom && ((this.stepCount == 2 && this.section == "accounts") || (this.stepCount == 5 && this.section == "campaigns"))){
    //     this.stepCount += 1;
    //     this.updateSection("next");
    //   }
    // }

  }

  //open recommendation popup
  openRecommendations(){
    this.openModal('recommendation-modal');
  }

  //send track status in yes/no format
  sendTrackingStatus(e, key){
    if(e.target.checked && key == 'yes'){
      this.trackCampain['no'] = false;
    } else {
      this.trackCampain['yes'] = false;
    }

    this.trackCampain[key] = e.target.checked;


    let trackingStatus = "";
    if(this.trackCampain['yes']){
      trackingStatus = "yes";
    } else if(this.trackCampain['no']){
      trackingStatus = "no";
    }

    this.sendTrackingCallRequest(trackingStatus);
  }

  sendTrackingCallRequest(status=""){
    let sendData = {};
    sendData['accounts_view'] = this.ratingArr;
    sendData['filters'] = Object.assign(this.selectedFilters, this.selectedButtons);
    sendData['offset'] = this.recordOffset;
    sendData['section'] = this.section;
    sendData['asmi_campaign_id'] = this.campaignId;
    sendData['tracking_status'] = {'tracking': status, 'campaign_id': this.trackCampaignId, 'campaign_name': this.campaignName, 'start_date': moment(this.startDate).format("DD/MM/YYYY"), 'end_date': moment(this.endDate).format("DD/MM/YYYY")}

    this.marketingService.sendInit(sendData);
  }

  //redirect to home page
  goHome(){
    this.router.navigate(['/']);
  }

  isArray(arr){
    return (['object', 'array'].indexOf(typeof arr) != -1);
  }

  //to hide hottip div
  hideHottipDiv(){
    this.showHottip = false;
  }

  //show hottip div
  showHottipDiv(){
    this.showHottip = true;
  }

  //enable or disable next for campaign
  checkedVal(item1){
    if(this.selectedCampaignNames[item1['Id']]){
      if(this.common.isEmpty(this.selectedButtons)){
        this.disableNext = true;
      } else {

        let checkedFlag = true;
        for(let key in this.selectedButtons){
          if(this.selectedButtons[key]){
            checkedFlag = false;
          }
        }

        this.disableNext = checkedFlag;
      }
    } else if(!this.selectedCampaignNames[item1['Id']]){
      let checkedFlag = false;
      for(let key in this.selectedCampaignNames){
        if(this.selectedCampaignNames[key]){
          checkedFlag = true;
        }
      }
      this.disableNext = checkedFlag;
    }
  }
}
