import { Component, OnInit, SimpleChanges, OnChanges, Input } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { ProductPropensityGridService } from '../../services/product-propensity-grid.service';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-product-content',
  templateUrl: './product-content.component.html',
  styleUrls: ['./product-content.component.css']
})
export class ProductContentComponent implements OnInit, OnChanges {
  @Input() productData;
  totalProductData: any = {};
  tableLoader = false;

  filterList: any = [];
  filtersData = {};
  fitersObj: any = {};
  selectedFilters = {};
  filterValueList: any = [];
  filterIcon = false;
  filterSub: Subscription;
  tableData: any = [];
  tableHeaders: any = [];
  tableStyle: any = {};
  noData = false;

  constructor(private common: CommonServiceService, private propservice: ProductPropensityGridService) { }

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges) {
    // console.log("dddddddddddddddddd", this.productData)
    this.tableLoader = true;
    this.totalProductData = this.productData;
    if (!this.common.isEmpty(this.totalProductData)) {

      //create filters
      if (!this.common.isEmpty(this.totalProductData.filter)) {
        this.filtersData = Object.assign({}, this.totalProductData.filter);
        this.createfilters(this.totalProductData.filter);
      }

      if (!this.common.isEmpty(this.totalProductData.data)) {
        this.tableData = this.totalProductData.data;
        this.tableHeaders = Object.keys(this.tableData[0]);
        // let styleVal = (100/this.tableHeaders.length) + "%";
        let styleVal = "10%";
        this.tableStyle = {'width': styleVal};
        this.tableLoader = false;
      } else {
        this.tableLoader = true;
      }

    }
  }

  createfilters(data) {
    let filters = [];
    let cnt = 0;
    for(let subrow in data) {
      filters.push(subrow);
    }

    this.filterList = Object.assign([], filters);

    this.fitersObj = data;
    if(!this.common.isEmpty(this.selectedFilters)){
      console.log("fffffffffffdddddddddddddddd", this.selectedFilters)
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

  resetAllFilter(){

    this.selectedFilters = {};
    this.filterValueList = [];

    this.createTable();
  }

  //when filter value changed
  changedMainValue(value, filterValue, i) {
    console.log("gggggggggggggggggggggggggggggg", this.filterValueList)
    this.filterValueList[i]= value;
    this.tableLoader = true;
    this.setFilterValues();

    this.createTable();
  }

  //set filters
  setFilterValues(){
    // this.selectedFilters = {};
    console.log("jjjjjjjjjjjjjjjjjjj1", this.filterValueList)
    if(!this.common.isEmpty(this.filtersData)) {
      let allFilters = this.filtersData;
      let index = 0;
      for(let key in allFilters){
        console.log("jjjjjjjjjjjjjjjjjjj3", this.selectedFilters)
        if(!this.common.isEmpty(this.filterValueList[index])){
          this.filterValueList[index].forEach(variable => {
              console.log("jjjjjjjjjjjjjjjjjjj2", this.selectedFilters)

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
    console.log("jjjjjjjjjjjjjjjjjjj4", this.selectedFilters)
  }

  //show or hide clear filters button
  showHideClearFilters(){
      let totalFilters = 0;

      this.filterValueList.forEach(element=>{
          if(!this.common.isEmpty(element) && element.length){
            totalFilters++;
          }
      });

      this.filterIcon = (totalFilters) ? true : false;
  }

  resetValues(){
    this.filterList = [];
    this.filtersData = {};
    this.fitersObj = {};
    this.filterValueList = [];
  }

  createTable() {
    this.tableLoader = true;

    // this.resetValues();

    this.tableHeaders = [];
    this.tableData = [];
    this.showHideClearFilters();
    let accountData = this.propservice.getAccountData();
    // let filterData = { 'Status': this.statusSelected, 'Tactic Type': this.tacticSelected, 'quarter': this.quarterSelected };
    let sendfilterData = { accountId: accountData.account_id, filters: this.selectedFilters, type: 'product content' };

    this.propservice.productContentFilterData(sendfilterData);

    if (this.filterSub) {
      this.filterSub.unsubscribe();
    }


    this.filterSub = this.propservice.getProductContentFilterData().subscribe((msg: any) => {
      // console.log('msg===>',msg);
      if (!this.common.isEmpty(msg.product_content)) {
          // if (!this.common.isEmpty(msg.product_content.filter)) {
          //   this.createfilters(msg.product_content.filter);
          // }
      //
      //     if (!this.common.isEmpty(msg.propensity_data.selected_filters)) {
      //       this.selectedFilters = msg.propensity_data.selected_filters;
      //     }
          if (!this.common.isEmpty(msg.product_content.data)) {
            this.tableData = msg.product_content.data;
            this.tableHeaders = Object.keys(this.tableData[0]);
          }
          this.tableLoader = false;
      }

      if (this.tableData.length) {
        this.noData = true
      } else {
        this.noData = false;
      }



    });

  }

}
