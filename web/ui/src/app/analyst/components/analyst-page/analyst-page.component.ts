import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from '../../../shared/services/opportunities-service/opportunities.service';
import { Subscription } from 'rxjs';
import { OnDestroy } from '@angular/core';
import { Router } from '@angular/router';
import 'rxjs/add/operator/toPromise';
import { map } from 'rxjs/internal/operators/map';
// import { NgSelectModule,NgOption } from '@ng-select/ng-select';
@Component({
  selector: 'app-analyst-page',
  templateUrl: './analyst-page.component.html',
  styleUrls: ['./analyst-page.component.css']
})
export class AnalystPageComponent implements OnInit, OnDestroy {

  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  initSub : Subscription;
  getSub : Subscription;
  analystData = {};
  filterList: any = [];
  filterValueList: any = [];
  fitersObj: any = {};
  keysArr: any = [];
  valuesArr: any = [];
  activeIndex = -1;
  activeCategoryClass = "analyst-list-section active";
  categoryClass = "analyst-list-section";
  storeIcon = "./assets/images/stor-icon.png"
  sortBy = "desc";
  recordCount = 0;
  recordOffset = 0;
  recordLimit = 10;
  selectedFilters = {};

  //classes & data for sort
  activeClassForSort = "pull-left item active";
  classForSort = "pull-left item";
  sortByArray = [
    {"name": "Show Newest", "class": this.activeClassForSort, "flag": "desc"},
    {"name": "Show Oldest", "class": this.classForSort, "flag": "asc"}
  ];

  //classes & data for pagination
  activeClassForPagination = "item active";
  classForPagination = "item";
  paginationArray = [];
  showNumbers = 4;
  pageNumber = 1;
  checkPaginationFlag: String = "";
  disableNextArrow = false;
  disablePrevArrow = false;
  store_icon:any = "/assets/images/store-icon.png"

  //show loader
  showAnalystLoader = true;

  showClearFilter = false;
  testData = ["aaaaaaaaa", "ssssssssssss", "ggggggggggggg", "ddddddddddd"];
  constructor(private common : CommonServiceService, private opService: OpportunitiesService, private router: Router) { }
  ngOnDestroy(){
    if(this.getSub){
      this.getSub.unsubscribe();
    }
  }
  ngOnInit() {
    this.getAnalystData();

    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
    this.classAddRemovefun('segment', 'add');
  }

  public libsLookUp = async (query: string, initial: number) =>  {
    console.log("initial", initial);

    let regex:RegExp | string;
      try {
          regex = new RegExp(query, "i");
      } catch (e) {
          regex = query;
      }


   if (query.length > 3 ) {
        this.setFilterValues();

        this.opService.requestFilterList(query, "type", this.selectedFilters);
          return new Promise((resolve, reject) => {
              this.opService.getFilterList().subscribe(
                    (msg: any)  => {
                        setTimeout(() =>  resolve(msg), 500);
                    }
              );
          });

     }

   return new Promise<any[]>(resolve => setTimeout(() => resolve(["All"]), 500));
 }

  //set active category
  setActiveCategory(item, index){
    // this.selectedFilters = {};
    this.showAnalystLoader = true;
    if(this.activeIndex != -1){
      this.keysArr[this.activeIndex]['class'] = this.categoryClass;
    }

    this.keysArr[index]['class'] = this.activeCategoryClass;
    this.activeIndex = index;

    //reset pagination
    this.resetPagination();

    this.selectedFilters['category'] = item['name'];
    this.selectedFilters['sortBy'] = this.sortBy;
    this.getAnalystData(this.selectedFilters);

  }

  resetPagination(){
    this.recordOffset = 0;
    this.pageNumber = 1;
    this.paginationArray = [];

    this.selectedFilters['limit'] = this.recordLimit;
    this.selectedFilters['offset'] = this.recordOffset;
  }

  //create filters
  createFilters(data){

    let filters = [];

    if(!this.common.isEmpty(data)){
      let cnt = 0;

      for(let subrow in data) {
        if(!this.common.isEmpty(data[subrow])) {
          filters.push(subrow);
          data[subrow].unshift('All');

        }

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
    this.showAnalystLoader = true;
    this.selectedFilters = {};
    let activeCat = this.keysArr[this.activeIndex].name;
    this.setFilterValues();
    this.resetPagination();
    this.selectedFilters['category'] = activeCat;
    this.selectedFilters['sortBy'] = this.sortBy;
    this.getAnalystData(this.selectedFilters);

  }

  setFilterValues(){
      let activeCat = this.keysArr[this.activeIndex].name;
    if(!this.common.isEmpty(this.analystData[activeCat].filters)) {
      let allFilters = this.analystData[activeCat].filters;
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

    this.showClearFilter = (totalFilters == filetrsNotSet) ? false : true;

    this.resetPagination();
    this.selectedFilters['category'] = activeCat;
    this.selectedFilters['sortBy'] = this.sortBy;
    this.getAnalystData(this.selectedFilters);

  }

  getAnalystData(filters= <any>{}){
    // console.log("filters", filters);
    this.opService.sendInit({"filters": filters, "flag":"analyst_page"});
    if(this.getSub){
      this.getSub.unsubscribe();
    }
    this.getSub = this.opService.getAnalystData().subscribe(
        (msg: any)  => {
            this.showAnalystLoader = false;
            if(!this.common.isEmpty(msg)){
              this.analystData = msg;//get data
              // console.log("main data",JSON.stringify(msg));
              let i=0;
              let activeKey = "";//to get active category
              // this.activeIndex = -1;
              if(!this.common.isEmpty(this.analystData)) {
                for(let key in this.analystData){

                  let addClass = "";

                  //get count
                  let count = (!this.common.isEmpty(this.analystData[key].count)) ? this.analystData[key].count : 0;

                  if(!this.common.isEmpty(this.analystData[key].opportunities_list)){
                    this.createFilters(this.analystData[key].filters);
                    this.activeIndex = i;
                    addClass = this.activeCategoryClass;
                    this.recordCount = count;
                    activeKey = key; // set active category for get values
                    this.selectedFilters['category'] = key;
                  } else {
                    addClass = this.categoryClass;
                  }

                  this.keysArr[i] = { "name" : key, "count": count, "class": addClass};
                  i++;
                }

                //set opportunity values array according to active category
                if(!this.common.isEmpty(activeKey) && !this.common.isEmpty(this.analystData[activeKey]['opportunities_list'])){
                  this.valuesArr = this.analystData[activeKey]['opportunities_list'];
                } else {
                  this.valuesArr = [];
                }

              }


              //add active class
              this.keysArr[this.activeIndex]['class'] = this.activeCategoryClass;

              //add pagination
              this.createPagination();

            }
         }
      );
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


  classAddRemovefun(classname, type) {
    const animCards = document.getElementsByClassName(classname);
    for (let i = 0; i < animCards.length; i++) {
      if (type === 'add') {
        this.addClass(animCards[i], i, classname);
      }
      if (type === 'remove') {
        this.removeClass(animCards[i], i, classname);
      }
    }
  }

  addClass(el, i, classname) {
    setTimeout (() => {
      if (classname === 'segment') {
        el.classList.add('in');
      }
    }, 60 * i);
  }

  removeClass(el, i, classname) {
    setTimeout (() => {
      if (classname === 'segment') {
        el.classList.remove('in');
      }
    }, 60 * i);
  }

  //change sort by
  changeSortBy(item,index){
    this.showAnalystLoader = true;
    if(index > 0){
      this.sortByArray[0]['class'] = this.classForSort;
      this.sortByArray[index]['class'] = this.activeClassForSort;
    } else {
      this.sortByArray[1]['class'] = this.classForSort;
      this.sortByArray[index]['class'] = this.activeClassForSort;
    }

    this.sortBy = item.flag;
    this.resetPagination();
    this.selectedFilters['sortBy'] = this.sortBy;
    this.getAnalystData(this.selectedFilters);

  }

  //change page number
  changePage(item,index ){
    this.showAnalystLoader = true;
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

    this.recordOffset = (this.pageNumber == 1) ? 0 : ((this.pageNumber -1 ) * this.recordLimit);
    this.selectedFilters['offset'] = this.recordOffset;
    this.selectedFilters['limit'] = this.recordLimit;
    this.getAnalystData(this.selectedFilters);
  }

  //set previous next
  setPagination(flag){
    this.showAnalystLoader = true;
    this.checkPaginationFlag = flag;
    this.pageNumber = this.setPaginationSpan();

    if(flag == "prev"){
      this.recordOffset = (this.paginationArray[0].name - 2) * this.recordLimit;
    } else {
      this.recordOffset = (this.pageNumber == 1) ? 0 : ((this.pageNumber -1 ) * this.recordLimit);
    }

    this.selectedFilters['offset'] = this.recordOffset;
    this.selectedFilters['limit'] = this.recordLimit;
    this.getAnalystData(this.selectedFilters);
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

  //clear filters
  clearFilters(){
    // this.showAnalystLoader = true;
    let index = -1;
    let selectedCat = "";
    // console.log("category",this.selectedFilters['category'], this.keysArr);
    this.keysArr.forEach(element => {
      if(element.name == this.selectedFilters['category']){
        index = this.keysArr.indexOf(element);
        selectedCat = element.name;
      }
    });

    //get filter keys
    let keys = Object.keys(this.selectedFilters);

    this.selectedFilters = {};

    if(this.activeIndex != -1){
      this.keysArr[this.activeIndex]['class'] = this.categoryClass;
    }

    this.keysArr[index]['class'] = this.activeCategoryClass;
    this.activeIndex = index;

    //reset pagination
    // this.resetPagination();

    this.selectedFilters['category'] = selectedCat;
    this.selectedFilters['sortBy'] = this.sortBy;
    // this.getAnalystData(this.selectedFilters);

    let checkFilterPresent = false;
    keys.forEach(element=>{
      if(element != "category" && element != "limit" && element != "offset" && element != "sortBy"){
        checkFilterPresent = true;
      }
    });

    //check filters set or not then only call function
    if(checkFilterPresent){
      this.showAnalystLoader = true;
      //reset pagination
      this.resetPagination();
      this.getAnalystData(this.selectedFilters);
    }

    this.showClearFilter = false;

  }

  //redirect opportunity details page
  showOpportunityDetails(item){
    this.router.navigate(['/show-opportunities/'+item.account_id+'/'+item.opportunity_id]);
  }
}
