import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { HttpClient } from '@angular/common/http';
import { Component, EventEmitter, OnInit, Output } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { environment } from 'src/environments/environment';
import * as $ from "jquery";
declare var $: any;
interface LinksType{
  name: string,
  path: string,
  displayName: string
}

@Component({
  selector: 'app-competition-market-positioning',
  templateUrl: './competition-market-positioning.component.html',
  styleUrls: ['./competition-market-positioning.component.css']
})

export class CompetitionMarketPositioningComponent implements OnInit {
  value = false;
  value1;

  
  showLoader = false;
  filterList = [];
  filters = {};
  baseFilters = [];
  companyList = [];

  mobileView: boolean = false;
  selectedFilters = {};
  multiSelectFilter: any = [];
  filterType = [];
  fitersObj: any = {};
  filterValueList: any = [];
  getDataSubscription: Subscription;
  showCompanies = true;
  displayMode:number=2;

  constructor(
    public breakpointObserver: BreakpointObserver,
    public common : CommonServiceService,
    private http: HttpClient
    ) {
      let payload = {
        "parameter": [],
        "sheet_name": "List of Companies",
        "api_id":19,
        "bid": 2,
        "account_id": 1
      }
      this.showLoader = true;
      this.http.post<any>(environment.cmp_url +'/api/excel-data?token=8PiDP9jCup5By_oGfFEPF-w0ECntZnmaTtTMuH9ZcsAQ01QIChEbyBOb3QgVG91Y2gpLTE5LWV4Y2VsdXJs&bid=2', payload).subscribe((data:any) => {
        this.showLoader = false;
        if(data.data) { 
          this.companyList = data.data.data;
          this.baseFilters = this.companyList; 
          console.log(JSON.stringify(this.baseFilters) + "rfrrfrfrfrfr")
          this.filters['competitor category'] = this.filterSelectedValue('Competitor Category');
          this.filters['Companies'] = this.filterSelectedValue('Competitor Name');
          this.adjustMobileView();
        } else {
          console.error('Unable to fetch data!');
        }
      });
    }

  ngOnInit() {
    this.adjustMobileView();
  }
  changed() {
    this.value1 = this.value;
  }
  onDisplayModeChange(mode: number): void {
    this.displayMode = mode;
  }
  filterSelectedValue (name: string, fName = '') {
    if(fName) {
      this.filters['Companies'] = this.companyList.filter((v) => this.filterValueList[0] == v[name]).map(e => e[fName]).filter((v, i, a) => a.indexOf(v) === i);
      this.createFilters(this.filters)
    } else {
      return this.companyList.map(e => e[name]).filter((v, i, a) => a.indexOf(v) === i);
    }
  }

  adjustMobileView() {
    this.breakpointObserver
    .observe(['(min-width: 769px)'])
    .subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });
    this.createFilters(this.filters);
  } 
  
 
  //create filters
  createFilters(data){
    let filters = [];
    if(!this.common.isEmpty(data)){
      let cnt = 0;
      for(let subrow in data) {
        if((!this.common.isEmpty(data[subrow]) || (!this.common.isEmpty(this.selectedFilters[subrow]))) && subrow != 'theme') {
          filters.push(subrow);
          this.multiSelectFilter.push(this.filterType[subrow]);
        }
      }
    }
    this.filterList = Object.assign([], filters);
    this.fitersObj = Object.assign({}, data);
    for(let i=0; i<this.filterList.length; i++){
      this.filterValueList[i] = (this.selectedFilters.hasOwnProperty(this.filterList[i]) && this.selectedFilters[this.filterList[i]]) ? this.selectedFilters[this.filterList[i]] : "";
    }
  }

  changedMainValue(value) {
    debugger
    this.filterValueList[0] =value;
    let filterVal = [];
    if(this.filterValueList[0]) {
      filterVal = this.companyList.filter((company) => this.filterValueList[0] == company['Competitor Category']); 
      this.filterSelectedValue('Competitor Category', 'Competitor Name');     
    }
    if(this.filterValueList[1]) {
      let companyList = (filterVal.length>0)? filterVal : this.companyList;
      filterVal = companyList.filter((company) => this.filterValueList[1] == company['Competitor Name']);
    }
    this.baseFilters = filterVal;
  }
  sort(property) {
    // this.isDesc = !this.isDesc; //change the direction
    this.filterValueList[1] = property;
    let filterVal = this.filterValueList[1] ? 1 : -1;

    this.companyList.sort(function(a, b) {
      if (a[property] < b[property]) {
        return -1 * filterVal;
      } else if (a[property] > b[property]) {
        return 1 * filterVal;
      } else {
        return 0;
      }
    });
  }
  resetFilter() {
    this.filterValueList = [];
    setTimeout(() => {
      this.filterValueList = ['', ''];
    }, 100);
    this.baseFilters = this.companyList;
  }
} 