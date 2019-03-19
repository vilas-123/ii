import { Component, OnInit } from '@angular/core';
import { MarketingService } from '../../services/marketingService/marketing.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-marketing-view',
  templateUrl: './marketing-view.component.html',
  styleUrls: ['./marketing-view.component.css']
})
export class MarketingViewComponent implements OnInit {

  cities2 = [
       {id: 1, name: 'Vilnius'},
       {id: 2, name: 'Kaunas'},
       {id: 3, name: 'Pavilnys', disabled: true},
       {id: 4, name: 'Pabradė'},
       {id: 5, name: 'Klaipėda'}
   ];

  selectedCityIds: string[];
  getMarketingSubscription : Subscription;
  headSpace: number;
  headerHt: number;
  winHT: number;
  winWT: number;
  //show loader
  showMarketingLoader = true;
  marketingData = <any>{};
  filterList: any = [];
  filterValueList: any = [];
  fitersObj: any = {};
  selectedFilters = {};
  matrixOf: any = { y: 3, x: 3 };
  chartData: any;
  all_product_names = [];

  constructor(private marketingService: MarketingService, private common : CommonServiceService) { }

  ngOnInit() {
    this.getMarketingData();
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
  }

  //get marketing data
  getMarketingData(filters= <any>{}){

    console.log("filters", filters);

    this.marketingService.sendInit({"filters": filters});

    if(this.getMarketingSubscription){
      this.getMarketingSubscription.unsubscribe();
    }

    this.getMarketingSubscription = this.marketingService.getMarketingViewData().subscribe(
        (msg: any)  => {
          console.log("msg====>", msg);
          this.showMarketingLoader = false;
          if(!this.common.isEmpty(msg)){
            this.marketingData = msg;//get data

            if(!this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.filters)){
              this.createFilters(this.marketingData.marketing_view_data.filters);
            }

            if(!this.common.isEmpty(this.marketingData.marketing_view_data) && !this.common.isEmpty(this.marketingData.marketing_view_data.account_counts)){
              this.chartData = this.marketingData.marketing_view_data.account_counts;
              this.chartData['flag'] = 'marketing_view';
            }

          }
        });

  }

  //create filters
  createFilters(data){
    let filters = [];
    let cnt = 0;

    for(let subrow in data) {
      if(!this.common.isEmpty(data[subrow])) {
        filters.push(subrow);
        data[subrow].unshift('All');

      }

    }

    this.filterList = Object.assign([], filters);
    this.filterValueList = Object.assign([], filters);
    this.fitersObj = data;

    if(!this.common.isEmpty(this.selectedFilters) && (this.filterList[0] in this.selectedFilters)){
      for(let subrow in this.selectedFilters) {
        if(subrow != "category" && subrow != "limit" && subrow != "offset" && subrow != "sortBy"){
          let value = (this.selectedFilters[subrow]) ? this.selectedFilters[subrow] : "";

          let index = this.filterList.indexOf(subrow);

          if(index !== -1 && value){

            this.filterValueList[index] = value;

          } else {
            if(data[this.filterList[index]]) {
              this.filterValueList[index] = data[this.filterList[index]][0];

            }
          }

        }
      }

    } else {
      //set all for filters
      if(!this.common.isEmpty(data)){
        for(let i=0; i< this.filterValueList.length; i++){
          this.filterValueList[i] = data[this.filterList[i]][0];
        }
      }
    }

  }

  //when filter value changed
  changedMainValue(value, filterValue) {
    this.showMarketingLoader = true;
    this.selectedFilters = {};
    this.setFilterValues();
    this.getMarketingData(this.selectedFilters);
  }

  setFilterValues(){
    if(!this.common.isEmpty(this.marketingData.marketing_view_data.filters)) {
      let allFilters = this.marketingData.marketing_view_data.filters;
      let index = 0;
      for(let key in allFilters){
        if(this.filterValueList[index] != key && this.filterValueList[index] != 'All'){
          this.selectedFilters[key] = this.filterValueList[index];
          this.filterValueList[index] = this.filterValueList[index];
        } else {
          this.selectedFilters[key] = '';
        }

        index++;
      }
    }

    let totalFilters = this.filterValueList.length;
    let filetrsNotSet = 0;

    this.filterValueList.forEach(element=>{
      if(element === "All"){
        filetrsNotSet++;
      }
    });

    this.getMarketingData(this.selectedFilters);

  }

}
