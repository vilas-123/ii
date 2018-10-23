import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from '../../../shared/services/opportunities-service/opportunities.service';
import { Subscription } from 'rxjs';
import { OnDestroy } from '@angular/core';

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
  sortBy = "asc";
  recordCount = 0;
  recordOffset = 0;
  recordLimit = 10;
  selectedFilters = {};


  constructor(private common : CommonServiceService, private opService: OpportunitiesService) { }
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

  //set active category
  setActiveCategory(item, index){
    if(this.activeIndex != -1){
      this.keysArr[this.activeIndex]['class'] = this.categoryClass;
    }

    this.keysArr[index]['class'] = this.activeCategoryClass;
    this.activeIndex = index;

    this.createFilters(this.analystData[item['name']].filters);
    this.valuesArr = [];
    this.valuesArr = this.analystData[item['name']]['opportunities_list'];

  }

  //create filters
  createFilters(data){
    let filters = [];


    if(!this.common.isEmpty(data)){
      for(let subrow in data) {
        filters.push(subrow);
        data[subrow].unshift('all');
      }
    }

    this.filterList = Object.assign([], filters);

    this.filterValueList = Object.assign([], filters);

    this.fitersObj = data;

    if(!this.common.isEmpty(this.selectedFilters)){
      for(let subrow in this.selectedFilters) {
        if(subrow != "category" && subrow != "limit" && subrow != "offset" && subrow != "sortBy"){
          let value = (this.selectedFilters[subrow]) ? this.selectedFilters[subrow] : "";

          let index = this.filterList.indexOf(subrow);

          if(index !== -1 && value){

            this.filterValueList[index] = value;

          }

        }
      }

    } else {
      if(!this.common.isEmpty(data)){

        this.filterValueList[0] = data[this.filterList[0]][0];
        this.filterValueList[1] = data[this.filterList[1]][0];
      }
    }

    //set first filter
    // if(!this.common.isEmpty(data)){
    //   this.filterValueList[0] = data[this.filterList[0]][0];
    // }

  }

  //when filter value changed
  changedMainValue(value, filterValue) {
    this.selectedFilters = {};
    let activeCat = this.keysArr[this.activeIndex].name;
    if(!this.common.isEmpty(this.analystData[activeCat].filters)) {
      let allFilters = this.analystData[activeCat].filters;
      let index = 0;
      for(let key in allFilters){
        if(this.filterValueList[index] != key){
          this.selectedFilters[key] = this.filterValueList[index];
          this.filterValueList[index] = this.filterValueList[index];
        } else {
          this.selectedFilters[key] = '';
        }

        index++;
      }
    }
    this.selectedFilters['category'] = activeCat;
    this.selectedFilters['sortBy'] = this.sortBy;
    this.selectedFilters['limit'] = this.recordLimit;
    this.selectedFilters['offset'] = this.recordOffset;
    this.getAnalystData(this.selectedFilters);

    if(!this.common.isEmpty(this.selectedFilters)){
      for(let subrow in this.selectedFilters) {
        if(subrow != "category" && subrow != "limit" && subrow != "offset" && subrow != "sortBy"){
          let value = (this.selectedFilters[subrow]) ? this.selectedFilters[subrow] : "";

          let index = this.filterValueList.indexOf(subrow);

          if(index !== -1 && value){
            this.filterValueList[index] = value;
          }
        }
      }
    }

  }

  getAnalystData(filters= <any>{}){
    this.opService.sendInit({"filters": filters});
    if(this.getSub){
      this.getSub.unsubscribe();
    }
    this.getSub = this.opService.getAnalystData().subscribe(
        (msg: any)  => {
            if(!this.common.isEmpty(msg)){
              this.analystData = msg;//get data
              let i=0;
              this.activeIndex = -1;
              if(!this.common.isEmpty(this.analystData)) {
                for(let key in this.analystData){
                  let addClass = "";

                  //get count
                  let count = (!this.common.isEmpty(this.analystData[key].count)) ? this.analystData[key].count : 0;

                  if(!this.common.isEmpty(this.analystData[key].opportunities_list) && this.activeIndex == -1){
                    this.createFilters(this.analystData[key].filters);
                    this.activeIndex = i;
                    addClass = this.activeCategoryClass;
                    this.recordCount = count;
                  } else {
                    addClass = this.categoryClass;
                  }



                  this.keysArr[i] = { "name" : key, "count": count, "class": addClass};
                  if(!this.common.isEmpty(this.analystData[key]['opportunities_list'])){
                    this.valuesArr = this.analystData[key]['opportunities_list'];
                  }
                  i++;
                }
              }
            }
         }
      );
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

}
