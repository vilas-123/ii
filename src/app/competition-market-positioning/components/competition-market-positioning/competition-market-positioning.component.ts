import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { HttpClient } from '@angular/common/http';
import { Component, EventEmitter, OnInit, Output } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { environment } from 'src/environments/environment';
import * as $ from "jquery";
import { CompetitorNameService } from 'src/app/services/competitor-name.service';
import { CompanyDetailsService } from '../../services/company-details.service';
import { elementClassProp } from '@angular/core/src/render3/instructions';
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
  ishodssa=true;
  isgroupList= false;
  groupList = [];
  compList = [];
  lobDatastore= [];
  grouName = [];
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
  topFilterValueChange:string; 
  Details: any[] = [];
  Headers: any[] = [];
  TabularData: any[] = [];
  usecaseLink: any[] = [];
  CompetitorName:string;
  industries: any = {};
  ffdata: string;
  
  constructor(
    public breakpointObserver: BreakpointObserver,
    public common : CommonServiceService,
    private companyDetailsService: CompanyDetailsService,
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
          // console.log(JSON.stringify(this.baseFilters) + "rfrrfrfrfrfr")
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
    // Default sort order on page load
    this.baseFilters = this.baseFilters.sort((low, high) => low['Employees'] - high['Employees']);
  }
  sort(value: any) { 
    switch (value) {
      case "rLow":
        {
          this.baseFilters = this.baseFilters.sort((low, high) => low['Revenue'] - high['Revenue']);
          break;
        }
        case "rHigh":
        {
          this.baseFilters = this.baseFilters.sort((low, high) => high['Revenue'] - low['Revenue']);
          break;
        }
      case "Low":
        {
          this.baseFilters = this.baseFilters.sort((low, high) => low['Employees'] - high['Employees']);
          break;
        }

      case "High":
        {
          this.baseFilters = this.baseFilters.sort((low, high) => high['Employees'] - low['Employees']);
          break;
        }

      case "Name":
        {
          this.baseFilters = this.baseFilters.sort(function (low, high) {
            if (low['Competitor Name'] > high['Competitor Name']) {
              return -1;
            }
            else if (low['Competitor Name'] < high['Competitor Name']) {
              return 1;
            }
            else {
              return 0;
            }
          })
          break;
        }

      default: {
        this.baseFilters = this.baseFilters.sort((low, high) => low['Employees'] - high['Employees']);

        break;
      }

    }
    return this.baseFilters

  }
  onSelect(name, index){ 
    debugger 
    if(this.groupList.length===3){ 
      return ;
    }else{
    this.CompetitorName=name; 
    if(this.CompetitorName){
      this.compList.push(name); 
      
    } 
    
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
    });   
    
  }
  console.log(JSON.stringify(this.groupList))
  // console.log(this.grouName[0] +"nammmmmmmmmme");
  // if(this.grouName.length===1){ 
  //   this.getLOB(this.grouName[0])
  // }else if(this.grouName.length===2){  
  //   this.getLOB(this.grouName[1])
  //  } else if(this.grouName.length===3){ 
  //   debugger
  //   this.getLOB(this.grouName[2])
  //  }  
  }
  changed() {
    this.value1 = this.value;
  }
  gotonext(){
    this.getLOB(name)
  //  this.getLOB(this.grouName);
    // this.isgroupList =true; 
    // this.groupListmo=true;
    // this.isSelectedV =true;
  }
  approvedd(){
    debugger
    console.log(this.compList)
    if(this.compList[1]){
      this.getLOB(this.compList[0]);
    }
    if(this.compList[2]){
      this.getLOB(this.compList[1]);
      this.getLOB(this.compList[2]);
    } 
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
    //  console.log(this.filters['Companies'] + "list dataaaaaaaaa")
      this.createFilters(this.filters)
    } else {
      return this.companyList.map(e => e[name]).filter((v, i, a) => a.indexOf(v) === i);
    }
  }
  cean(i){ 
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
fiterrsort(name){ 
  debugger
  if(name) {
    this.baseFilters.sort(function(a, b){
      let x = a["Competitor Name"].toLowerCase();
      let y = b["Competitor Name"].toLowerCase();
      if (x < y) {return -1;}
      if (x > y) {return 1;}
      return 0;
    });
    // this.baseFilters.sort((a,b)=>a["Competitor Name"]-b["Competitor Name"])
  } else {
    this.baseFilters.sort(function(a, b){
      let y = a["Competitor Name"].toUpperCase();
      let x = b["Competitor Name"].toUpperCase();
      if (x > y) {return -1;}
      if (x < y) {return 1;}
      return 0;
    });
  }
  // let filterVal = []; 
  // let companyList = (filterVal.length>0)? filterVal : this.companyList;
  //   filterVal = companyList.filter((company) => this.filterValueList[1] == company['Competitor Name']);
   
// filterVal = companyList.sort(function(a, b) { 
//   var x = a['r']; var y = b['r'];
//   return ((x < y) ? -1 : ((x > y) ? 1 : 0));
// });
//   this.baseFilters.sort((a,b) =>{
//   return (a.filterVal-b.filterVal)
// })
}
  changedMainValue(value) { 
    this.filterValueList[0] =value;
    let filterVal = [];
    if(this.filterValueList[0]) {
      this.displayMode2=true;
      filterVal = this.companyList.filter((company) => this.filterValueList[0] == company['Competitor Category']); 
      this.filterSelectedValue('Competitor Category', 'Competitor Name');     
    }
     
    this.baseFilters = filterVal;
  }
  changedMainValue2($event) { 
    debugger
    this.filterValueList[0] =($event.target.vlue);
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
  
  getLOB(utser){   
    debugger
    this.CompetitorName= utser;
     this.companyDetailsService.getTabDetails("LOB Messaging",this.CompetitorName).subscribe((data:any) => {
        this.showLoader = false;
        if(data.message == 'success') {
          // this.noData = false;
          this.Details = data.data.data;
         this.lobDatastore.push(data.data.data);

          this.Headers = this.Details.map(lob => lob.LOB);
          for (let i = 0; i < this.Details.length; i++) {
            let dataH = [];
            for(let key of Object.keys(this.Details[i])) {
              if (key.indexOf('Use Case 1') != -1 && this.Details[i][key] != 'nan') {
                this.usecaseLink = Object.keys(this.Details[i]).filter((val) => val.indexOf('Link ') != -1 && this.Details[i][val] != 'nan');
                dataH.push({ 
                  cases: Object.keys(this.Details[i]).filter((val) => val.indexOf('Use Case') != -1 && this.Details[i][val] != 'nan'),
                  links: Object.keys(this.Details[i]).filter((val) => val.indexOf('Link ') != -1 && this.Details[i][val] != 'nan')
                });
              }
            }
            this.TabularData.push({ data: dataH });
          }
          console.log(JSON.stringify(this.lobDatastore) + "data stor")
        } else {
          // this.noData = true;
          console.error('Unable to fetch data!');
        }
      });
    
      this.ffdata = JSON.stringify(this.lobDatastore);
      console.log(this.ffdata + "rrrrrrrrrrkkkksss");
  }
  getIndustry(name) {
    this.companyDetailsService.getTabDetails("Industry Messaging", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        // this.noData = false;
        this.Details = data.data.data;
        this.Headers = this.Details.map(val => val.Industry);
        let columnA = [
          'Tagline',
          'Messaging Theme',
          'Messaging Tone 1',
          'Messaging Tone 2',
          'Regional & Other Highlights',
          'Products/Solutions',
          'Value Proposition',
          'Content Strategy'];
        for (let i = 0; i < this.Details.length; i++) {
          let dataH = [];
          for(let key of Object.keys(this.Details[i])) {
            if(columnA.indexOf(key) != -1 && this.Details[i][key] != 'nan') {
              dataH.push({ name: key, value: this.Details[i][key] });
            } else if (key.indexOf('Use Case 1') != -1 && this.Details[i][key] != 'nan') {
              this.usecaseLink = Object.keys(this.Details[i]).filter((val) => val.indexOf('Link ') != -1 && this.Details[i][val] != 'nan');
              dataH.push({ name: 'Use Cases', value: Object.keys(this.Details[i]).filter((val) => val.indexOf('Use Case') != -1 && this.Details[i][val] != 'nan')});
            }
          }
          this.TabularData.push({ data: dataH });
        }
      } else {
        // this.noData = true;
        console.error('Unable to fetch data!');
      }
    });
  } 
  getCustmerz() {
    this.companyDetailsService.getTabDetails("Customer References", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        // this.noData = false;
        this.TabularData = data.data.data;
        this.Headers = Array.from(new Set(this.TabularData.map(lob => lob.LOB)));
        this.Headers.forEach((header) => {
          this.industries[header] = Array.from(new Set(this.TabularData.filter(lob => lob.LOB == header).map(row => row.Industry)));
        }) 
        // this.IndustryData = Array.from(new Set(this.TabularData.map(reference => reference.Industry)));
        // this.IndustryData.forEach((header) => {
        // //   this.industries[header] = Array.from(new Set(this.TabularData.filter(reference => reference.Industry == header).map(row => row.Geography)));
        // // }) 
      } else {
        // this.noData = true;
        console.error('Unable to fetch data!');
      }
    });
  }
} 