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
  indDatastore= [];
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
  lobDatastore2 : any[] = [];
  indDatastore3 : any[] = [];
  TabularData: any[] = [];
  usecaseLink: any[] = [];
  CompetitorName:string;
  industries: any = {};
  ffdata = [];
  lobHeader = [];
  indHeader = [];
  groupListLOB=false;
  groupListLOB1=false;
  lobssss: any[];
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
    this.​selectedCompnies[index]= !this.​selectedCompnies[index];  
    if (this.CompetitorName!=name && this.​selectedCompnies[index]){ 
    if(this.groupList.length===3){ 
      return ;
    }else{
    this.CompetitorName=name; 
    if(this.CompetitorName){
      this.compList.push(name);  
    } 
    // if(this.compList===name){}
    // this.​selectedCompnies[index]=true;  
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
 
  
  }else{
    this.groupList=[];
    // this.groupList.filter((item) => item['Competitor Name'] !== name);
    // this.groupList.filter(word => word.length  !== index);
    // this.groupList.push([]);   
    console.log(JSON.stringify(this.groupList))
   
  }
}
  changed() {
    this.value1 = this.value;
  }
  gotonext(){
    // this.getLOB(name)
  //  this.getLOB(this.grouName);
    // this.isgroupList =true; 
    // this.groupListmo=true;
    // this.isSelectedV =true;
  }
  getLobTab(){
    debugger
    this.groupListLOB=true;
    this.lobssss = this.lobDatastore2
    this.lobssss = this.indDatastore3
  }
  getIndTab(){
    debugger
    this.groupListLOB1=true; 
    this.lobssss = this.indDatastore3
  }
  getCustTab(){
    debugger
    this.groupListLOB=true; 
    // this.lobssss = this.indDatastore4
  }
  approvedd(){ 
    // console.log(this.compList)
    if(this.compList[1]){
      this.getLOB(this.compList[0]);
      this.getIndustry(this.compList[0]);
      
    }
    if(this.compList[2]){
      this.getLOB(this.compList[1]);
      this.getLOB(this.compList[2]);
      this.getIndustry(this.compList[1]);
      this.getIndustry(this.compList[2]);
    } 
    this.groupListmo=false;
    this.isgroupList =true;  
    this.getLobTab();

  }
  clearAll(){
    this.groupList=[];
    this.addValue= [];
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
  if(name) {
    this.baseFilters.sort(function(a, b){
      let x = a["Competitor Name"].toLowerCase();
      let y = b["Competitor Name"].toLowerCase();
      if (x < y) {return -1;}
      if (x > y) {return 1;}
      return 0;
    }); 
  } else {
    this.baseFilters.sort(function(a, b){
      let y = a["Competitor Name"].toUpperCase();
      let x = b["Competitor Name"].toUpperCase();
      if (x > y) {return -1;}
      if (x < y) {return 1;}
      return 0;
    });
  } 
}

addValue= [];
  changedMainValue(value) { 
    debugger
    if(value==='CSP'){
      this.displayMode2= !this.displayMode2;
    } if(value==='Big Tech'){
      this.displayMode2= !this.displayMode2;
    } if(value==='Pure Play'){
      this.displayMode2= !this.displayMode2;
    } if(value==='Professional Service Provider/SI'){
      this.displayMode2= !this.displayMode2;
    }
 
    this.filterValueList[0] =value;
    let filterVal = [];
    if(this.filterValueList[0]) { 
      filterVal = this.companyList.filter((company) => this.filterValueList[0] == company['Competitor Category'] ); 
      this.filterSelectedValue('Competitor Category', 'Competitor Name');  
      this.addValue.push(...filterVal);  
      console.log(JSON.stringify(filterVal.filter(el => el.finished ==true)['Competitor Category'])+ "data form filter");   
    }
    var merged = Object.assign(this.addValue); 
    this.baseFilters = merged;
  }





  changedMainValue2() { 
    debugger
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
  
  resetFilter() {
    this.filterValueList = []; 
    this.addValue= []; 
    setTimeout(() => {
      this.filterValueList = ['', ''];
    }, 100);
    this.baseFilters = this.companyList;
  }
  lobArray = ["Network", "UCC", "Cloud & Data Center", "Security", "Mobility & IOT"]

  indArray = ["Manufacturing","Automotive","Retail","Banking","Financial Services","Energy","Health","Media and entertainment"]

  //  
  getLOB(utser){   
    this.CompetitorName= utser;
     this.companyDetailsService.getTabDetails("LOB Messaging",this.CompetitorName).subscribe((data:any) => {
        this.showLoader = false;
        if(data.message == 'success') {
          // this.noData = false;
          this.Details = data.data.data;
         this.lobDatastore.push(data.data.data);
         for (let i = 0; i < this.lobDatastore.length; i++) {
          this.lobDatastore2 = this.lobDatastore[i];
          this.Headers = this.lobDatastore[i].map(lob => lob.LOB);
          this.lobHeader.push(this.Headers); 
          for (let j = 0; j < this.lobDatastore2.length; j++) {
            let dataH = [];
            for(let key of Object.keys(this.lobDatastore2[j])) {
              if (key.indexOf('Use Case 1') != -1 && this.lobDatastore2[j][key] != 'nan') {
                this.usecaseLink = Object.keys(this.lobDatastore2[j]).filter((val) => val.indexOf('Link ') != -1 && this.lobDatastore2[j][val] != 'nan');
                dataH.push({ 
                  cases: Object.keys(this.lobDatastore2[j]).filter((val) => val.indexOf('Use Case') != -1 && this.lobDatastore2[j][val] != 'nan'),
                  links: Object.keys(this.lobDatastore2[j]).filter((val) => val.indexOf('Link ') != -1 && this.lobDatastore2[j][val] != 'nan')
                });
              }
            }
            this.TabularData.push({ data: dataH });
          }
        //   console.log(JSON.stringify(this.Headers) + "data stor")
        // console.log(JSON.stringify(this.lobHeader[0][0]) + "rrrrrrrrrrkkkksss");
        // console.log(JSON.stringify(this.lobDatastore2) + "teeessssss")
        
        }
        } else {
          // this.noData = true;
          console.error('Unable to fetch data!');
        }
        const changedObjects = this.lobArray.filter(obj1 => {
          const obj2 = this.lobHeader[0].find(x => x);
          return Object.keys(obj1).some(key => String(obj1[key]).toLowerCase() !== String(obj2[key]).toLowerCase());
        });
        
      this.ffdata = changedObjects;
      console.log( this.ffdata);

      });
    
      
  }
  getIndustry(name) {
    debugger
    this.companyDetailsService.getTabDetails("Industry Messaging", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        // this.noData = false;
        this.Details = data.data.data;
        this.indDatastore.push(data.data.data);
        for (let i = 0; i < this.indDatastore.length; i++) {
          this.indDatastore3 = this.indDatastore[i];
        this.Headers = this.indDatastore[i].map(val => val.Industry);
        this.indHeader.push(this.Headers); 
        let columnA = [
          'Tagline',
          'Messaging Theme',
          'Messaging Tone 1',
          'Messaging Tone 2',
          'Regional & Other Highlights',
          'Products/Solutions',
          'Value Proposition',
          'Content Strategy'];
        for (let j = 0; j < this.indDatastore3.length; j++) {
          let dataH = [];
          for(let key of Object.keys(this.indDatastore3[j])) {
            if(columnA.indexOf(key) != -1 && this.indDatastore3[j][key] != 'nan') {
              dataH.push({ name: key, value: this.indDatastore3[j][key] });
            } else if (key.indexOf('Use Case 1') != -1 && this.indDatastore3[j][key] != 'nan') {
              this.usecaseLink = Object.keys(this.indDatastore3[j]).filter((val) => val.indexOf('Link ') != -1 && this.indDatastore3[j][val] != 'nan');
              dataH.push({ name: 'Use Cases', value: Object.keys(this.indDatastore3[j]).filter((val) => val.indexOf('Use Case') != -1 && this.indDatastore3[j][val] != 'nan')});
            }
          }
          this.TabularData.push({ data: dataH });
        }
        console.log(JSON.stringify(this.Headers) + "jostion")
        console.log(JSON.stringify(this.indHeader[0]) + "ppppppp");
        console.log(JSON.stringify(this.indDatastore3) + "sssssssssssssss")
      }
      } else {
        // this.noData = true;
        console.error('Unable to fetch data!');
      }
      const changedObjects = this.indArray.filter(obj1 => {
        const obj2 = this.indHeader.find(x => x);
        return Object.keys(obj1).some(key => String(obj1[key]).toLowerCase() !== String(obj2[key]).toLowerCase());
      });
      
      this.ffdata =  changedObjects;
      console.log( this.ffdata);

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