import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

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
  disableNext = false;
  filterValueList: any = [];
  selectedFilters = {};
  marketingData = <any>{};
  showMarketingLoader = false;
  recordOffset = 0;

  constructor(public common : CommonServiceService) { }

  ngOnInit() {
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
  }

  //check given value is array or object
  isArray(arr){
    return (['object', 'array'].indexOf(typeof arr) != -1);
  }

  //when filter value changed
  changedMainValue(value, filterValue, i, parentIndex) {
    if(this.section != "campaigns" || (this.section == "campaigns" && !this.common.isEmpty(value))){
      this.disableNext = false;
    } else if(this.section == "campaigns" && this.common.isEmpty(value)){
      this.disableNext = true;
    }

    if(this.section != "campaigns"){

      this.filterValueList[i]= value;

      this.setFilterValues();
      // this.showChart = true;
      if(!this.marketingData.marketing_view_data.hasOwnProperty('insights_graph')){
        // this.showData();
      }

      // this.showHideClearFilters();

      //hide loader for bar chart
      if(this.marketingData.marketing_view_data.hasOwnProperty('insights_graph') && !this.common.isEmpty(this.marketingData.marketing_view_data.insights_graph.graph_data)){
        this.showMarketingLoader = false;
      } else {
        this.showMarketingLoader = true;
      }

      //reset offset value
      this.recordOffset = 0;

      // this.getMarketingData(this.selectedFilters);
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

}
