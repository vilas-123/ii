import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { HttpClient } from '@angular/common/http';
import { Component, EventEmitter, OnInit, Output } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { environment } from 'src/environments/environment';
import * as $ from "jquery";
import { CompetitorNameService } from 'src/app/services/competitor-name.service';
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
  isgroupListss=false;
  value1;
  isgroupList= false;
  groupList = [];
  groupListmo=false;
  isSelectedV= false;
  ​selectedCompnies: boolean[] =[false];
  showLoader = false;
  filterList = [];
  filters = {};
  selectedWidgetTabIndex: number = 0;
  baseFilters = [];
  companyList = [];
  companyDetails:any[] = [];
  mobileView: boolean = false;
  selectedFilters = {};
  multiSelectFilter: any = [];
  filterType = [];
  fitersObj: any = {};
  filterValueList: any = [];
  getDataSubscription: Subscription;
  showCompanies = true;
  displayMode:number=2;
  displayMode2: boolean = false;
  data = "ddcdcd";
  sharedData: string;
  constructor(
    public breakpointObserver: BreakpointObserver,
    public common : CommonServiceService,
    private competitorNameService:CompetitorNameService,
    private http: HttpClient
    ) {
      let payload = {
        "parameter": [],
        "sheet_name": "Master Sheet",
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
          // this.baseFilters.forEach((item)=>{​this.​selectedCompnies.push(false)}​​) 
          // this.companyList.forEach((item)=>{selectedCompanies.push(false)})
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
    this.competitorNameService.sharedData$
    .subscribe(sharedData => this.sharedData = sharedData);
    this.adjustMobileView();
  }

  onSelect(name, index){  
    this.​selectedCompnies[index]=true;  
    this.competitorNameService.postcompitatorName(name).subscribe((data:any) => {
      this.showLoader = false;
      if(data.data.data) {
        console.log(name)
        this.companyDetails= data.data.data[0]; 
        this.isSelectedV =true;
      } else {
        console.error('Unable to fetch data!');
      } 
      this.groupList.push(this.companyDetails); 
      if(this.groupList[2]){
        alert("Here Compare only three Companys!")
      } 
    }); 
  }
  changed() {
    this.value1 = this.value;
  }
  gotonext(){
    // this.isgroupList =true; 
    this.groupListmo=true;
    // this.isSelectedV =true;
  }
  approvedd(){
    this.groupListmo=false;
    this.isgroupList =true;  
  }
  clearAll(){
    this.groupList=[];
    this.​selectedCompnies=[false];
  }
  dena(){
    this.groupList=[];
    this.value=false; 
    this.isgroupList =false;
    this.groupListmo=false;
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
  cean(i){
    debugger
    this.groupList[i]=true;  
    this.​selectedCompnies[i]=false; 
    this.groupList=[];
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
    this.filterValueList[0] =value;
    let filterVal = [];
    if(this.filterValueList[0]) {
      this.displayMode2=true;
      filterVal = this.companyList.filter((company) => this.filterValueList[0] == company['Competitor Category']); 
      this.filterSelectedValue('Competitor Category', 'Competitor Name');     
    }
    if(this.filterValueList[1]) {
      let companyList = (filterVal.length>0)? filterVal : this.companyList;
      filterVal = companyList.filter((company) => this.filterValueList[1] == company['Competitor Name']);
    }
    this.baseFilters = filterVal;
  }
  
  resetFilter() {
    this.filterValueList = [];
    setTimeout(() => {
      this.filterValueList = ['', ''];
    }, 100);
    this.baseFilters = this.companyList;
  }
} 