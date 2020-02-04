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

  selectedSectionObj = {};
  insights = [];
  starpath: any;
  showInsightTable = [];
  tableHeader = "Insight Details";
  headings = [];
  insightTableData = [];
  selectedButtons: any={};

  getAnalyzerSubscription : Subscription;
  getTableDataSubscription : Subscription;
  showClearFilter = false;
  showInsights = false;
  analyzerCriteria = {};
  disableBuildButton = true;

  showTactic = false;
  tacticsData = [];
  tacticsHeadings = [];
  activePercentage = {};

  stepCount = 1;

  /*pagination variables*/
  paginationArray = [];
  pageNumber = 1;
  disableNextArrow = false;
  disablePrevArrow = false;
  recordCount = 0;
  recordOffset = 0;
  recordLimit = 5;
  showNumbers = 4;
  checkPaginationFlag: String = "";
  activeClassForPagination = "item active";
  classForPagination = "item";
  showTableLoader = false;

  /*variable for checkbox*/
  selectedAccounts = {};
  paginationSection = "";

  constructor(public common : CommonServiceService, private marketingService: MarketingService, private router: Router) { }

  ngOnInit() {
    this.common.showGenerateReport = false;
    this.common.showIntro = false;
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
    // this.showInsightTable = false;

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
    this.tacticsHeadings = [];
    this.tacticsData = [];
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

  expandInsight(item, index){
    // console.log("jjjjjjjjjjjjjjjjjjjjjjj", item)
    this.insightTableData = Object.assign([], item.table_view);
    this.headings =  Object.assign([],Object.keys(this.insightTableData[0]));
    this.pageNumber = 1;

    this.paginationSection = item.pagination_data.pagination_section;

    //set array for campaign selected
    this.insightTableData.forEach((element) => {
      this.selectedAccounts[element['Account Id']] = false;
    });

    this.recordCount = item.pagination_data.total;
    this.recordLimit = item.pagination_data.limit;
    this.createPagination();

    this.showInsightTable.forEach((element, i) => {
      if(i == index){
        this.showInsightTable[i] = true;
      } else {
        this.showInsightTable[i] = false;
      }
    })

  }

  //close the expanded insight table
  closeModal(e, i){
    // this.showInsightTable = false;
    this.showInsightTable[i] = false;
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
      this.stepCount += 1;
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

          this.insights.forEach((element, i)=>{
            this.showInsightTable[i] = false;
          });

        }

        //data for insights table
        // if(!this.common.isEmpty(this.marketingData) && !this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.analyzer_view) && !this.common.isEmpty(this.marketingData.marketing_view_data.analyzer_view.analyzer_data)){
        //   this.headings = Object.keys(this.marketingData.marketing_view_data.analyzer_view.analyzer_data[0]);
        //   this.insightTableData = this.marketingData.marketing_view_data.analyzer_view.analyzer_data;
        // } else {
        //   this.insightTableData = [];
        // }

        //set array for campaign selected
        // this.insightTableData.forEach((element) => {
        //   this.selectedAccounts[element['Account Id']] = false;
        // })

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
          this.tacticsHeadings = [];
          this.activePercentage = {};
          this.tacticsData = this.marketingData.marketing_view_data.tactics_view;
          this.tacticsHeadings = Object.assign([], Object.keys(this.tacticsData));
        } else {
          this.showTactic = false;
        }

        //data for pagination
        // if(this.marketingData && this.marketingData.marketing_view_data && this.marketingData.marketing_view_data.analyzer_view && this.marketingData.marketing_view_data.analyzer_view.analyzer_data_pagination){
        //   this.recordCount = this.marketingData.marketing_view_data.analyzer_view.analyzer_data_pagination.total;
        //   this.recordLimit = this.marketingData.marketing_view_data.analyzer_view.analyzer_data_pagination.limit;
        //   this.createPagination();
        // }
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
    sendData['offset'] = this.recordOffset;
    // sendData['accounts_ids'] = this.accountIds;

    // this.marketingService.sendAnalyzerRequest(sendData, false);
    if(this.analyzerCriteria['section'] == 'campaigns'){
      localStorage.setItem('step_count', '1');
    }

    //send selected campaign names
    let selectedCampigns = Object.assign([], this.createSelectedCampaigns());
    this.analyzerCriteria['selected_campaign'] = selectedCampigns;

    localStorage.setItem('flow_key_from', 'campaign_analyzer');
    localStorage.setItem('analyzerCriteria', JSON.stringify(this.analyzerCriteria));
    localStorage.setItem('campaign_names', JSON.stringify(selectedCampigns));
    this.router.navigate(['/campaign-builder']);
  }

  //create selected campaign names array
  createSelectedCampaigns(){
    let arr = [];
    for(let key in this.selectedAccounts){
      if(this.selectedAccounts[key]){
        // selectedCampigns.push(key);

        //find index of account Id with value in insightTableData
        let index = this.insightTableData.map(function(o) { return o['Account Id']; }).indexOf(key);
        let campaign_names = Object.assign([], this.insightTableData[index]['Campaign Name'])
        //push campaign names to send
        if(!this.common.isEmpty(campaign_names)){
          campaign_names.forEach((e)=>{
            arr.push(e);
          });
        }

      }
    }

    return arr;
  }

  //click on back button
  goBack(){
    this.stepCount--;
    this.section = "";
    this.emptyData();
  }

  emptyData(){
    this.showInsights = false;
    // this.showInsightTable = false;
    this.disableNext = true;
    this.filterSection = [];
    this.filterList = [];
    this.insights = [];
    this.headings = [];
    this.filterValueList = [];
    this.selectedFilters = {};
    this.selectedButtons = {};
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
    this.getInsightsData();
  }

  getInsightsData(){
    let newSelectedFilters = Object.assign(this.selectedFilters, this.selectedButtons);

    let sendData = {};

    sendData['filters'] = newSelectedFilters;
    sendData['section'] = this.section;
    sendData['offset'] = this.recordOffset;
    sendData['pagination_section'] = this.paginationSection;

    this.marketingService.sendAnalyzerRequest(sendData);

    if(this.getTableDataSubscription){
      this.getTableDataSubscription.unsubscribe();
    }

    this.getTableDataSubscription = this.marketingService.getTableData().subscribe(
      (msg: any)  => {
        console.log("amanyzerrrrrrrrrrr", msg);

        this.showTableLoader = false;

        //data for insights table
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.marketing_view_data) && !this.common.isEmpty(msg.marketing_view_data.analyzer_view) && !this.common.isEmpty(msg.marketing_view_data.analyzer_view.insights)){
          // this.headings = Object.keys(msg.marketing_view_data.analyzer_view.analyzer_data[0]);
          // this.insightTableData = msg.marketing_view_data.analyzer_view.analyzer_data;
          // console.log("gggggggggggggg", msg.marketing_view_data.analyzer_view.insights[0])
          if(!this.common.isEmpty(msg.marketing_view_data.analyzer_view.insights[0].table_view)){
            this.insightTableData = Object.assign([], msg.marketing_view_data.analyzer_view.insights[0].table_view);
            this.headings = Object.assign([], Object.keys(this.insightTableData[0]));

            //for pagination
            this.createPagination();
          }

          // this.insightTableData = Object.assign([], msg.marketing_view_data.analyzer_view.insights.table_view);
          // this.headings = Object.assign([], Object.keys(this.insightTableData[0]));
        } else {
          this.headings = [];
          this.insightTableData = [];
        }

    });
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
    this.getInsightsData();
  }

}
