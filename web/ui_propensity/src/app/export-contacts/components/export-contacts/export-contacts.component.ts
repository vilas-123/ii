import { Component, OnInit } from '@angular/core';
import { Subscription } from 'rxjs';
import { MarketingService } from '../../../marketing-view/services/marketingService/marketing.service';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-export-contacts',
  templateUrl: './export-contacts.component.html',
  styleUrls: ['./export-contacts.component.css']
})
export class ExportContactsComponent implements OnInit {

  showExportLoader = true;
  filterList: any = [];
  getMarketingSubscription : Subscription;
  headings = [];
  accountsData = [];
  winHT: number;
  winWT: number;
  headSpace: number;
  headerHt: number;
  fitersObj: any = {};
  selectedFilters = {};
  filterValueList: any = [];
  filtersData = {};
  showClearFilter = false;
  filtericon:string;
  buttonList = <any>[];
  buttonValueList: any = [];
  buttonsObj: any = {};
  selectedButtons: any={};
  showCount = true;
  totalContactAccounts = 0;
  totalContacts = 0;
  showDownload = false;
  loaderText = "";
  filterSection = [];
  isOpen = [];
  oldSelectedButtons: any={};
  checkedButton: any={};
  marketingViewData: any={};
  openIndex = -1;
  showMarketingLoader = false;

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
  recordLimit = 10;

  constructor(private marketingService: MarketingService, public common : CommonServiceService, private router: Router) { }

  ngOnInit() {
    this.showCount = true;
    this.totalContactAccounts = 0;
    this.totalContacts = 0;
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
    this.filtericon = 'assets/images/filter-icon.svg';
    this.getTableData(true);

  }

  //create filters
  createFilters(data){
    let filters = [];
    let cnt = 0;

    for(let subrow in data) {
      filters.push(subrow);
    }

    if(!this.common.isEmpty(this.filterSection)){
      this.filterSection.forEach((element, i)=>{
        this.isOpen[i] = (i == this.openIndex) ? true : false;
      })
    }

    this.openIndex = -1;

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

  //when filter value changed
  changedMainValue(value, filterValue, i, parentIndex) {
    this.openIndex = parentIndex;
    //for disable exxport excel link

    // console.log("changed value", value, filterValue, i, this.filterValueList);
    this.filterValueList[i]= value;
    this.showExportLoader = true;
    this.setFilterValues();
    this.resetPagination();


    // console.log("selected filters", this.selectedFilters);

    this.showHideClearFilters();

    this.getTableData(true);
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
          // this.filterValueList[index].push('All');
        }
        index++;
      }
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

  //get table data
  getTableData(flag){
    if(flag){
      this.setSelectedFilters();
      let newSelectedFilets = Object.assign(this.selectedFilters, this.selectedButtons);
      let selectedMatrixValue = Object.assign([], this.common.selectedMatrixValue);
      this.marketingService.sendInit({"accounts_view": selectedMatrixValue, "filters": newSelectedFilets, "section": "contacts", "offset": this.recordOffset});
      this.showCount = true;
      this.loaderText = "Extracting Contacts....";
    } else {
      this.loaderText = "Generating Excel....";
    }

    this.common.selectedMatrixValue = [];

    if(this.getMarketingSubscription){
      this.getMarketingSubscription.unsubscribe();
    }

    this.getMarketingSubscription = this.marketingService.getMarketingViewData().subscribe(
      (msg: any)  => {
        this.showExportLoader = false;
        this.showCount = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.marketing_view_data)){
          this.marketingViewData = msg.marketing_view_data;
          if(!this.common.isEmpty(this.marketingViewData.contacts_view) && !this.common.isEmpty(this.marketingViewData.contacts_view.contacts)){
            this.showDownload = true;
            //get total count
            this.recordCount = (this.marketingViewData.contacts_view.total_count) ? this.marketingViewData.contacts_view.total_count : 0;

            //generate headers for table
            this.headings = Object.assign([], Object.keys(this.marketingViewData.contacts_view.contacts[0]));

            //assign data
            this.accountsData = Object.assign([], this.marketingViewData.contacts_view.contacts);
          } else {
              this.showDownload = false;
              this.recordCount = 0;
              this.headings = [];
              this.accountsData = [];
          }

          //create filter section
          if(!this.common.isEmpty(this.marketingViewData.filter_section)){
            this.filterSection = Object.assign([], this.marketingViewData.filter_section);
          }

          //create filters
          if(!this.common.isEmpty(this.marketingViewData.filters)){
            this.filtersData = Object.assign({}, this.marketingViewData.filters);
            this.createFilters(this.marketingViewData.filters);
          }

          if(!this.common.isEmpty(this.marketingViewData.selected_filters)){
            this.createButtonList(this.marketingViewData.selected_filters);
            //create yes/no buttons
            this.createButtons(this.marketingViewData.selected_filters, flag);
          }

          //download excel
          if(!this.common.isEmpty(this.marketingViewData.excel_path) && !flag){
            let file_link = this.marketingViewData.excel_path;

            window.open(file_link, '_blank');
          }

          //get count
          if(!this.common.isEmpty(this.marketingViewData.count_dist)){
            this.totalContactAccounts = (this.marketingViewData.count_dist.accounts) ? this.marketingViewData.count_dist.accounts : 0;
            this.totalContacts = (this.marketingViewData.count_dist.contacts) ? this.marketingViewData.count_dist.contacts : 0;
          }

          //add pagination
          this.createPagination();

        }
      }
    )
  }

  //clear filters
  clearFilters(){

    //get filter keys
    let keys = Object.keys(this.selectedFilters);

    let i = 0;
    for(let key in this.selectedButtons){
      this.selectedButtons[key] = "";
      i++;
    }

    this.oldSelectedButtons = Object.assign({}, this.selectedButtons);

    //set all for filters
    if(!this.common.isEmpty(this.buttonList)){
      for(let i=0; i< this.buttonList.length; i++){
        this.buttonValueList[i] = 'all';
      }
    }

    this.selectedFilters = {};
    this.filterValueList = [];

    this.showExportLoader = true;
    this.getTableData(true);
    this.resetPagination();
    this.showClearFilter = false;
  }

  //download excel
  downloadExcel(e){
    this.showExportLoader = true;
    let newSelectedFilets = Object.assign(this.selectedFilters, this.selectedButtons);
    this.marketingService.sendInit({"filters": newSelectedFilets, "export": true, "section": "contacts"});

    this.getTableData(false)
  }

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
  changePage(item,index ){
    this.showExportLoader = true;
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

    this.recordOffset = (this.pageNumber == 1) ? 0 : (this.pageNumber -1 );
    this.getTableData(true);
  }

  //set previous next
  setPagination(flag){
    this.showExportLoader = true;
    this.checkPaginationFlag = flag;
    this.pageNumber = this.setPaginationSpan();

    if(flag == "prev"){
      this.recordOffset = (this.paginationArray[0].name - 2);
    } else {
      this.recordOffset = (this.pageNumber == 1) ? 0 : (this.pageNumber -1 );
    }

    this.getTableData(true);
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
      this.buttonsObj[subrow] = ['yes','no'];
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
              // this.filterValueList[index].push(data[this.filterList[index]][0]);
            }
          }
      }
    } else {
      //set all for filters
      if(!this.common.isEmpty(data)){
        for(let i=0; i< this.buttonList.length; i++){
          this.buttonValueList[i] = 'all';
          // this.filterValueList[i].push(data[this.filterList[i]][0]);
        }
      }
    }
  }

  //change main value of filters
  changedButtonValue(value, filterValue, i) {
    this.buttonValueList[i]= value;

    // this.buttonAction(i, value);
  }

  //button click
  buttonAction(){


    // let selectedButton = Object.keys(this.selectedButtons)[i];
    //
    // if(value && value != 'all'){
    //   this.selectedButtons[selectedButton] = value;
    // } else {
    //   this.selectedButtons[selectedButton] = "";
    // }


    //set buttons
    this.oldSelectedButtons = Object.assign({}, this.selectedButtons);

    this.showHideClearFilters();

    this.getTableData(true);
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

  //create yes/no buttons
  createButtons(data, flag){
    this.selectedButtons = {};
    if(!this.common.isEmpty(data)){
      let i=0;
      for(let key in data){
        if(typeof data[key] == "string"){
          this.selectedButtons[key] = data[key];
          if(!this.checkedButton.hasOwnProperty(key)){
            this.checkedButton[key] = {};
          }

          this.checkedButton[key]['yes'] = (data[key] == "yes") ? true : false;
          this.checkedButton[key]['no'] = (data[key] == "no") ? true : false;

          i++;
        }
      }
    }
    this.oldSelectedButtons = Object.assign({}, this.selectedButtons);

  }

  //check accordion is open or close
  checkOpen(e, parentIndex){
    this.isOpen[parentIndex] = e;
  }

  checkedRadio(e, button, val, parentIndex){
    this.openIndex = parentIndex;
    this.showExportLoader = true;
    if(val == this.selectedButtons[button]){
      this.selectedButtons[button] = "";
      this.checkedButton[button][val] = false;

    } else {
      for(let key in this.checkedButton[button]){
        this.checkedButton[button][key] = (key == val) ? true : false;
      }

      this.selectedButtons[button] = val;
    }
    this.buttonAction();
  }

  //click on next
  trackPerformance(){
    this.router.navigate(['/track-performance']);
  }

}
