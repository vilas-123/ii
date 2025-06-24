import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { HttpClient } from '@angular/common/http';
import { Component, EventEmitter, OnInit, Output } from '@angular/core';
import { Subscription } from 'rxjs';
import { map, take } from 'rxjs/operators';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { environment } from 'src/environments/environment';
import * as $ from "jquery";
import { CompetitorNameService } from 'src/app/services/competitor-name.service';
import { CompanyDetailsService } from '../../services/company-details.service';
import { elementClassProp } from '@angular/core/src/render3/instructions';
import { CompetitorDashboardService } from 'src/app/competitor-dashboard/services/competitor-dashboard.service';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { V3PropensityService } from '../../../v3-propensity/services/v3-propensity.service';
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
  sectionName: any;
  subSectionName:any;
  widgetName: any;
  localData: any; 
  isgroupListss=false;
  value1;
  ishodssa=true;
  isgroupList= false;
  groupList = [];
  compList = [];
  lobDatastore= [];
  indDatastore= [];
  custDatastore= [];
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
  custDatastore4 : any[] = [];
  TabularData: any[] = [];
  dataCase=[];
  usecaseLink: any[] = [];
  CompetitorName:string;
  industries: any = {};
  ffdata = [];
  lobHeader = [];
  indHeader = [];
  custHeader = [];
 flag: any;
  groupListLOB=false;
  groupListLOB1=false;
  lobssss: any[];
  allRateing:any;
  constructor(
    public breakpointObserver: BreakpointObserver,
    public common : CommonServiceService,
    // private  router: Router,
  private competitorDashboardService: CompetitorDashboardService,
    private companyDetailsService: CompanyDetailsService,
    private competitorNameService:CompetitorNameService,
    private http: HttpClient,
    private v3propensityService : V3PropensityService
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
          this.getInitialRateing();

          // this.baseFilters.forEach((item)=>{​this.​selectedCompnies.push(false)}​​) 
          // this.companyList.forEach((item)=>{selectedCompanies.push(false)})
          // console.log(JSON.stringify(this.baseFilters) + "rfrrfrfrfrfr")
          this.filters['competitor category'] = this.filterSelectedValue('Competitor Category');
          this.filters['Companies'] = this.filterSelectedValue('Competitor Name');
          this.baseFilters = this.companyList; 

          this.adjustMobileView();
        } else {
          console.error('Unable to fetch data!');
        }
       
      });
      this.colors = [];
         for (let i = 0; i < 10; i++) {
      this.colors.push(false);
    }
    this.flag = 0;
    }

  ngOnInit() { 
    //console.log('Competition Market Positioning ==');
    this.competitorNameService.sharedData$
    .subscribe(sharedData => this.sharedData = sharedData);
    this.adjustMobileView();
    
    // Default sort order on page load
    this.baseFilters = this.baseFilters.sort((low, high) => low['Employees'] - high['Employees']);

    this.sectionName = 'Competition Market Positioning';
    this.subSectionName = "Competition Market Positioning";
    this.widgetName = "List Of Companies";
    //var filters = [];
    this.localData = this.common.getLocalData(0); // get localstorage 
    this.v3propensityService.sendUserActivityCMPName(this.common.accountId,'', this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName);
    
   
  }
  
  olladad=[];
  getInitialRateing(){  
    var rateData = {"initial_call": 'True',"write_mode":'False',"company_name": ""} 
    this.competitorDashboardService.sendRatingRequest(rateData); 
     this.getDataSubscription = this.competitorDashboardService.getRatingData().subscribe((msg:any)  => {  
      // console.log(JSON.stringify(msg) + "rating data")
      if(!this.common.isEmpty(msg)
        && !this.common.isEmpty(msg.data)) {
          this.allRateing = msg.data;  
          // const newArr = this.baseFilters.map((item, index) => ({ ...item, avg_rating: this.allRateing[index].avg_rating})); 
          const newData = this.baseFilters.map((item, row) => {
            const found = this.allRateing.find((element) => item['Competitor Name'] == element.company_name);
            return { ...item, ...found };
         });
        //  this.olladad.push(newData)
  // console.log(this.olladad);
  this.baseFilters = newData;
          // this.commentslist =  msg.data[0].comments;
          // this.showNewsBlock = true;
        } else {
          // this.newHasData = true;
          // this.showNewsBlock = true;
        }
  // console.log(this.allRateing);
  // console.log(this.commentslist);
  
    });
   
     
  }

  sort(value: any) { 
    debugger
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
        case "mrLow":
          {
            this.baseFilters = this.baseFilters.sort((low, high) => low['avg_rating'] - high['avg_rating']);
            break;
          }
  
        case "mrHigh":
          {
            this.baseFilters = this.baseFilters.sort((low, high) => high['avg_rating'] - low['avg_rating']);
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
  companyN=[] 
  onSelect(name, index){ 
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
        // this.companyN.push(name)
        this.companyDetails= data.data.data[0]; 
        this.isSelectedV =true; 
      } else {
        console.error('Unable to fetch data!');
      } 
      this.groupList.push(this.companyDetails);  
      // console.log(JSON.stringify(this.companyN))
    });   
    this.getLOB(this.compList);
  }
 
  
  }else{
    this.groupList=[];
    // this.groupList.filter((item) => item['Competitor Name'] !== name);
    // this.groupList.filter(word => word.length  !== index);
    // this.groupList.push([]);   
    // console.log(JSON.stringify(this.groupList))
   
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
     
    this.lobArray =[]
    this.lobheaderarray = []; 
    this.headersdata =[];
    for (let i = 0; i < this.compList.length; i++) { 
      this.getLOB(this.compList[i]);
      // this.groupListLOB=true;
      // this.lobssss = this.lobDatastore2
    }
   
    // this.lobssss = this.indDatastore3
  }
  getIndTab(){  
    this.lobArray =[]
    this.lobheaderarray = []; 
    this.headersdata =[];
    for (let i = 0; i < this.compList.length; i++) { 
      this.getIndustry(this.compList[i]);
      this.groupListLOB1=true;  
    } 
    
  }
  getCustTab(){  
    this.lobArray =[]
    this.lobheaderarray = []; 
    this.headersdata =[];
    for (let i = 0; i < this.compList.length; i++) { 
      this.getCustmerz(this.compList[i]);
      this.groupListLOB=true;  
    }   
  }
  approvedd(){ 
    // console.log(this.compList)
    // if(this.compList[1]){
    //   this.getLobTab(); 
      
    // }
    // if(this.compList[2]){
    //   this.getLobTab(); 
    // } 
    this.groupListmo=false;
    this.isgroupList =true;  
    // this.getLobTab();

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
    this.addValue= [];
    this.​selectedCompnies=[false];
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
    this.baseFilters.sort(function(b, a){
      let y = a["Competitor Name"].toUpperCase();
      let x = b["Competitor Name"].toUpperCase();
      if (x > y) {return -1;}
      if (x < y) {return 1;}
      return 0;
    });
  } 
}
colors: boolean[];
addValue= [];
addValuedataatop = ['Top 10'];
addValuedataa = ['CSP', 'Big Tech','Pure Play','Professional Service Provider/SI'];
items = ['All Segment','Network', 'UCC', 'Cloud & Data Center', 'Mobility & IoT', 'Security'];
selectedItem = 'All Segment'; // Default selection
 
  changedMainValue(value, i) {  
      
    this.resetFilter();
    this.selectedItem = 'All Segment';
    if(value == "Top 10"){
      if(this.addValuedataa.length){
        this.colors[i] = !this.colors[i];       
      } 
      if(this.colors[i]){
        this.serchAdtop10(value);
      } if(!this.colors[i]){
        this.resetFilter();
      }
    }else{
      if(this.addValuedataa.length){
        this.colors[i] = !this.colors[i];       
      } 
      if(this.colors[i]){
        this.serchAd(value);
      } if(!this.colors[i]){
        this.resetFilter();
      }
    }
    
  }

  changedMainValueSegment(value,i) { 
    this.resetFilter(); 
    if(value !== "All Segment")  {
      //this.colors=[];
      this.colors[i] = !this.colors[i];
      this.serchSegment(value);
    }else{
      this.resetFilter();
    }   
  }

  serchSegment(value){    
    this.filterValueList[0] =value;
    let filterVal = [];
    if(this.filterValueList[0]) { 
      filterVal = this.companyList.filter((company) => "Yes" == company[value] ); 
      this.addValue.push(...filterVal);  
    }
    var merged = Object.assign(this.addValue); 
    const newData = merged.map((item, row) => {
      const found = this.allRateing.find((element) => item['Competitor Name'] == element.company_name);
      return { ...item, ...found };
    });
    this.baseFilters = newData;
  }

  serchAdtop10(value){
    
    this.filterValueList[0] =value;
    let filterVal = [];
    if(this.filterValueList[0]) { 
      filterVal = this.companyList.filter((company) => "Yes" == company["Top 10"] ); 
      console.log('filterVal =',filterVal);
      //this.filterSelectedValue('Competitor Category', 'Competitor Name');  
      //filterVal.filter(el => el.finished ==true)['Competitor Category']
      this.addValue.push(...filterVal);  
      //console.log(JSON.stringify(filterVal.filter(el => el.finished ==true)['Competitor Category'])+ "data form filter");   
    }
    var merged = Object.assign(this.addValue); 
    const newData = merged.map((item, row) => {
      const found = this.allRateing.find((element) => item['Competitor Name'] == element.company_name);
      return { ...item, ...found };
    });
    this.baseFilters = newData;
    //console.log(JSON.stringify(this.baseFilters )+ "gghddfdfghgg")
  }

  serchAd(value){
    this.filterValueList[0] =value;
    let filterVal = [];
    if(this.filterValueList[0]) { 
      filterVal = this.companyList.filter((company) => this.filterValueList[0] == company['Competitor Category'] ); 
      this.filterSelectedValue('Competitor Category', 'Competitor Name');  
      filterVal.filter(el => el.finished ==true)['Competitor Category']
      this.addValue.push(...filterVal);  
      // console.log(JSON.stringify(filterVal.filter(el => el.finished ==true)['Competitor Category'])+ "data form filter");   
    }
    var merged = Object.assign(this.addValue); 
    const newData = merged.map((item, row) => {
      const found = this.allRateing.find((element) => item['Competitor Name'] == element.company_name);
      return { ...item, ...found };
   });
    this.baseFilters = newData;
   //console.log(JSON.stringify(this.baseFilters )+ "gghddfdfghgg")
  }

  serchAds(value, i){ 
      const index: number = this.baseFilters.indexOf(value);
      this.filterValueList = []; 
      this.addValue= []; 
      this.colors = [];
      setTimeout(() => {
        this.filterValueList = ['', ''];
      }, 100);
      this.baseFilters = this.companyList;
  } 

  changedMainValue2() { 
     
    let filterVal = [];
    if(this.filterValueList[0]) {
      filterVal = this.companyList.filter((company) => this.filterValueList[0] == company['Competitor Category']); 
      this.filterSelectedValue('Competitor Category', 'Competitor Name');     
    }
    if(this.filterValueList[1]) {
      let companyList = (filterVal.length>0)? filterVal : this.companyList;
      filterVal = companyList.filter((company) => this.filterValueList[1] == company['Competitor Name']);
    }
    const newData = filterVal.map((item, row) => {
      const found = this.allRateing.find((element) => item['Competitor Name'] == element.company_name);
      return { ...item, ...found };
   });
    this.baseFilters = newData;
  }
  
  resetFilter() {
    this.filterValueList = []; 
    this.colors=[];
    this.addValue= [];  
    setTimeout(() => {
      this.filterValueList = ['', ''];      
    }, 100);
    const newData = this.companyList.map((item, row) => {
      const found = this.allRateing.find((element) => item['Competitor Name'] == element.company_name);
      return { ...item, ...found };
    });
    this.baseFilters = newData;
  }


  resetFilterbtn() {
    this.resetFilter();
    this.selectedItem = 'All Segment'; 
  }

  lobArray = []; 
  // lobArray=[];
  indArray = ["Manufacturing","Automotive","Retail","Banking","Financial Services","Energy","Health","Media and entertainment"]
  lobheaderarray: any[] = []; 
  headersdata:any[] =[];
  // getLOB(utser) {
    getLOB(utser) {
       
      this.companyDetailsService.getTabDetails("LOB Messaging", this.CompetitorName).subscribe((data:any) => {
        this.showLoader = false;
        if(data.message == 'success') {
          // this.noData = false;
          this.Details = data.data.data;
          this.lobheaderarray.push(this.Details);
          this.Headers = this.Details.map(lob => lob.LOB);
           this.lobArray.push(this.Headers)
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
          } else {
          // this.noData = true;
          console.error('Unable to fetch data!');
          }
          var finalObj = this.lobArray[0].concat(this.lobArray[1]); 

          if(this.lobArray.length===2){
            var unique = finalObj.filter(function(elem, index, self) {
              return index === self.indexOf(elem);
          })
              this.headersdata =unique;
          }if(this.lobArray.length===3){
          var finalObj2 = finalObj.concat(this.lobArray[2]); 
          var unique = finalObj2.filter(function(elem, index, self) {
            return index === self.indexOf(elem);
        })
          this.headersdata =unique;
          }


      // console.log(this.headersdata)
      });
    }
   
  getIndustry(name) {
     
    
    this.companyDetailsService.getTabDetails("Industry Messaging", name).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        // this.noData = false;
        this.Details = data.data.data;
        this.lobheaderarray.push(this.Details);
        this.Headers = this.Details.map(val => val.Industry);
        this.lobArray.push(this.Headers)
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
      var finalObj = this.lobArray[0].concat(this.lobArray[1]); 

          if(this.lobArray.length===2){
            var unique = finalObj.filter(function(elem, index, self) {
              return index === self.indexOf(elem);
          })
              this.headersdata =unique;
          }if(this.lobArray.length===3){
          var finalObj2 = finalObj.concat(this.lobArray[2]); 
          var unique = finalObj2.filter(function(elem, index, self) {
            return index === self.indexOf(elem);
        })
          this.headersdata =unique;
          }
 
    });
  
    
    
}

showCompetitionIntelligenceHubLink(){
  //this.collapseSidebar();
  let link = document.createElement("a");
  link.href = 'https://myapps.microsoft.com/signin/d2282e44-a620-451e-9f3d-607d42b84330?tenantId=20210462-2c5e-4ec8-b3e2-0be950f292ca'; //'https://bit.ly/AsmiCompete';
  // console.log('link.href====>',link.href);
  link.target = '_blank';
  link.click();
}
  getCustmerz(name) {
     
    this.companyDetailsService.getTabDetails("Customer Messaging", name).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        // this.noData = false;
        this.Details = data.data.data;
        this.lobheaderarray.push(this.Details);
        this.Headers = this.Details.map(val => val['Customer Type']); 
        this.lobArray.push(this.Headers)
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
      var finalObj = this.lobArray[0].concat(this.lobArray[1]); 

      if(this.lobArray.length===2){
        var unique = finalObj.filter(function(elem, index, self) {
          return index === self.indexOf(elem);
      })
          this.headersdata =unique;
      }if(this.lobArray.length===3){
      var finalObj2 = finalObj.concat(this.lobArray[2]); 
      var unique = finalObj2.filter(function(elem, index, self) {
        return index === self.indexOf(elem);
    })
      this.headersdata =unique;
      }


  // console.log(this.headersdata)
    });

    
  }
  
} 