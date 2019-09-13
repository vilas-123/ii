import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { MarketingService } from '../../../marketing-view/services/marketingService/marketing.service';
import { Subscription } from 'rxjs';
import { Router } from '@angular/router';

@Component({
  selector: 'app-campaign-analyzer',
  templateUrl: './campaign-analyzer.component.html',
  styleUrls: ['./campaign-analyzer.component.css']
})
export class CampaignAnalyzerComponent implements OnInit {

  headSpace: number;
  headerHt: number;
  winHT: number;
  winWT: number;

  filterSection = [];
  filterList: any = [];
  fitersObj: any = {};
  section = "";
  disableNext = true;
  filterValueList: any = [];
  selectedFilters = {};
  marketingData = <any>{};
  showMarketingLoader = false;
  recordOffset = 0;

  selectedSectionObj = {};
  insights = [];
  starpath: any;
  showInsightTable = false;
  tableHeader = "Insight Details";
  headings = [];
  insightTableData = [];
  selectedButtons: any={};

  getAnalyzerSubscription : Subscription;
  showClearFilter = false;
  showInsights = false;
  analyzerCriteria = {};
  disableBuildButton = true;

  showTactic = false;
  tacticsData = [];
  activePercentage = {};

  stepCount = 1;

  constructor(public common : CommonServiceService, private marketingService: MarketingService, private router: Router) { }

  ngOnInit() {
    this.starpath = 'assets/images/star-icon.png';
    // this.selectedSectionArr = [{'tactic': false}, {'campaign': false}];
    this.selectedSectionObj['tactic'] = false;
    this.selectedSectionObj['campaign'] = false;
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }

    if(localStorage.getItem('analyzerCriteria')){
      this.getData()
    }
  }

  //check given value is array or object
  isArray(arr){
    return (['object', 'array'].indexOf(typeof arr) != -1);
  }

  //when filter value changed
  changedMainValue(value, filterValue, i, parentIndex) {
    this.disableNext = false;
    this.showInsightTable = false;

    if(this.section != "campaigns"){

      this.filterValueList[i]= value;

      this.setFilterValues();

    } else {
      this.filterValueList[i] = [value];
    }

    if(value.length){
      this.disableBuildButton = false;
    } else {
      this.disableBuildButton = true;
    }

    this.getData();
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

  changedSection(item){
    let keys = Object.keys(this.selectedSectionObj);
    keys.forEach((element)=>{
      if(element != item.key){
        this.selectedSectionObj[element] = false;
      } else {
        this.section = (element == "campaign") ? "campaigns" : "tactics";
        // this.selectedSectionObj[element] = true;
      }
    })

    //enable next button
    let isDisable = true;
    for(let key in this.selectedSectionObj){
      if(this.selectedSectionObj[key]){
        isDisable = false;
      }
    }
    this.disableNext = isDisable;
  }

  // showData(){
  //   if(this.section == "contacts"){
  //     this.showChart = false;
  //     this.showTactic = false;
  //     this.showAccountsTable = true;
  //     this.showBarChart = false;
  //   } else if(this.section == "accounts"){
  //     if(this.marketingData.marketing_view_data.hasOwnProperty('insights_graph') && !this.common.isEmpty(this.marketingData.marketing_view_data.insights_graph.graph_data)){
  //       this.showChart = false;
  //       this.showBarChart = true;
  //     } else {
  //       this.showChart = true;
  //       this.showBarChart = false;
  //     }
  //
  //     this.showTactic = false;
  //     this.showAccountsTable = false;
  //   } else if(this.section == "tactics" && !this.common.isEmpty(this.tacticsData)){
  //     this.showChart = false;
  //     this.showTactic = true;
  //     this.showAccountsTable = false;
  //     this.showBarChart = false;
  //   }
  //
  //   //hide chart for first page
  //   if(!this.stepCount){
  //     this.showChart = false;
  //   }
  // }

  //show or hide clear filters button
  // showHideClearFilters(){
  //     let totalFilters = 0;
  //     for(let key in this.selectedButtons){
  //       if(this.selectedButtons[key] != ""){
  //         totalFilters++;
  //       }
  //     }
  //
  //     this.filterValueList.forEach(element=>{
  //         if(!this.common.isEmpty(element) && element.length){
  //           totalFilters++;
  //         }
  //     });
  //
  //     this.showClearFilter = (totalFilters) ? true : false;
  // }
  goNext(){
    this.stepCount++;
    this.disableBuildButton = true;
    this.emptyData();
    this.getData();
  }

  expandInsight(){
    this.showInsightTable = true;
  }

  //close the expanded insight table
  closeModal(){
    this.showInsightTable = false;
  }

  setSelectedFilters(){
    let index = 0;
    this.filterList.forEach(element =>{
      if(this.common.isEmpty(this.selectedFilters[element])){
        this.selectedFilters[element] = [];
      }
      this.selectedFilters[element] = this.filterValueList[index];
      index++;
    });

  }

//get data for campaign analyzer
  getData(){
    this.showInsights = false;
    this.headings = [];
    this.insightTableData = [];
    this.showMarketingLoader = true;
    this.showTactic = false;
    this.setSelectedFilters();

    let newSelectedFilters = Object.assign(this.selectedFilters, this.selectedButtons);

    let sendData = {};

    if(localStorage.getItem('analyzerCriteria')){
      sendData['analyzer_search_criteria'] = JSON.parse(localStorage.getItem('analyzerCriteria'));
      this.section = sendData['analyzer_search_criteria']['section'];
      this.disableBuildButton = false;
      this.disableNext = false;
    }

    sendData['filters'] = newSelectedFilters;
    sendData['section'] = this.section;

    this.marketingService.sendAnalyzerRequest(sendData);

    localStorage.removeItem('analyzerCriteria');

    if(this.getAnalyzerSubscription){
      this.getAnalyzerSubscription.unsubscribe();
    }

    this.getAnalyzerSubscription = this.marketingService.getAnalyzerData().subscribe(
      (msg: any)  => {
        console.log("amanyzer", msg);
        this.showMarketingLoader = false;

        if(!this.common.isEmpty(msg)){
          this.marketingData = msg;//get data
        }

        //set filters
        if(!this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.filters)){
          this.createFilters(this.marketingData.marketing_view_data.filters, this.marketingData.marketing_view_data.selected_filters);
        }

        //set filter sections
        if(this.marketingData && this.marketingData.marketing_view_data && this.marketingData.marketing_view_data.filter_section){
          this.filterSection = Object.assign([], this.marketingData.marketing_view_data.filter_section);
        }

        //set insights
        if(this.marketingData && this.marketingData.marketing_view_data && this.marketingData.marketing_view_data.analyzer_view && this.marketingData.marketing_view_data.analyzer_view.insights){
          this.showInsights = true;
          this.insights = Object.assign([], this.marketingData.marketing_view_data.analyzer_view.insights);
        }

        //data for insights table
        if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.analyzer_view) && !this.common.isEmpty(this.marketingData.marketing_view_data.analyzer_view.analyzer_data)){
          this.headings = Object.keys(this.marketingData.marketing_view_data.analyzer_view.analyzer_data[0]);
          this.insightTableData = this.marketingData.marketing_view_data.analyzer_view.analyzer_data;
        } else {
          this.insightTableData = [];
        }

        //get account ids
        if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.analyzer_view) && !this.common.isEmpty(this.marketingData.marketing_view_data.analyzer_view.analyzer_search_criteria)){
          this.analyzerCriteria = this.marketingData.marketing_view_data.analyzer_view.analyzer_search_criteria;
        } else {
          this.analyzerCriteria = {};
        }

        //data for tactics
        if(this.marketingData && this.marketingData.marketing_view_data && this.marketingData.marketing_view_data.tactics_view){
          this.showTactic = true;

          this.tacticsData = [];
          this.activePercentage = {};
          this.tacticsData = this.marketingData.marketing_view_data.tactics_view;
          this.headings = Object.keys(this.tacticsData);

        } else {
          this.showTactic = false;
        }
    });
  }

  //create filters
  createFilters(data, selectedF){
    let filters = [];
    let cnt = 0;

    for(let subrow in data) {
        filters.push(subrow);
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

  //go to flow 1
  goFlowOne(){
    this.router.navigate(['/campaign-builder']);
  }

  //build campaign
  goToBuildCampaign(){
    let newSelectedFilters = Object.assign(this.selectedFilters, this.selectedButtons);
    let sendData = {};
    sendData['filters'] = newSelectedFilters;
    sendData['section'] = "accounts";
    sendData['step'] = 1;
    sendData['flow_key'] = "campaign_builder";
    sendData['flow_key_from'] = "campaign_analyzer";
    // sendData['accounts_ids'] = this.accountIds;

    // this.marketingService.sendAnalyzerRequest(sendData, false);
    if(this.analyzerCriteria['section'] == 'campaigns'){
      localStorage.setItem('step_count', '1');
    }

    localStorage.setItem('flow_key_from', 'campaign_analyzer');
    localStorage.setItem('analyzerCriteria', JSON.stringify(this.analyzerCriteria));
    this.router.navigate(['/campaign-builder']);
  }

  //click on back button
  goBack(){
    this.stepCount--;
    this.emptyData();
  }

  emptyData(){
    this.showInsights = false;
    this.showInsightTable = false;
    this.disableNext = true;
    this.filterSection = [];
    this.filterList = [];
    this.insights = [];
    this.headings = [];
    this.filterValueList = [];
    this.selectedFilters = {};
    this.selectedButtons = {};
  }
}
