import { EventEmitter, Injectable, Output } from '@angular/core';
import { map,} from 'rxjs/operators';
import { Observable ,BehaviorSubject, Subject} from 'rxjs';
import { Subscription } from 'rxjs';
import * as introJs from 'intro.js/intro.js';
import { element } from 'protractor';
import { MAT_BOTTOM_SHEET_DATA } from '@angular/material';

@Injectable({
  providedIn: 'root'
})
export class CommonServiceService {

  widgetsLoaded = true;
  horrizontalQueriesLoading = false;
  isHorrizontalQuery = false;
  @Output() showHorrizontalQuery: EventEmitter<any> = new EventEmitter<any>();
  opportunityPageDataStatus : any = []; // added for get data status for emailer
  opportunityId : string = "";
  showloader:boolean = false;
  vendorRecommendations = <any>[];
  contractsInfoRecommendations = <any>[];
  relationshipRecommendations = <any>[];
  AccReqData: any[];
  accountsTableLoader = false;
  selectedMatrixValue = [];
  subscriptions: Subscription[]=[];
  currentCampaignId = "";
  showHelpTourCount=1;
  intro=introJs();
  headerStyle = false;
  showHelpTour = false;
  enableTour = false;
  questions = <any>[];
  hidden :boolean = true;
  hideHelpButtonFlag = true;
  setNextIntro = true;
  dataStepCount = <any>4;

  //variables for report generation
  continent_data: any;
  propLoader = false;
  propGridMsg = "Fetching latest data for this account. This may take a minute...";
  weeklyMainIntentList = <any>[];
  relationshipProds = <any>[];
  showGenerateReport = false;
  showIntro = false;
  compOverviewData = {};
  compKeyInsights = <any>[];
  portfolioPenetration = <any>[];
  totalIct: any;
  pdfSwotData: any;
  reportForWidgets = <any>[];
  marketingEmailIds:any = [];
  accountId: any;
  public subject = new Subject<any>();
  geoMapData: any[];
  DownloadReportAndUploadDataEmailIds:any = [];
  companyName: BehaviorSubject<any> = new BehaviorSubject<any>('');
  // sharedDataadd: Subject<any> = new Subject<any>();
  // sharedDataadd$: Observable<any> = this.sharedDataadd.asObservable();
  // public IndustryWallDefaultValueListener = new BehaviorSubject('');
  public IndustryWallDefaultValue:any = null;
  // sharedData$: any;
  constructor() {
    this.opportunityPageDataStatus = [];
    this.opportunityId = "";
    this.vendorRecommendations = [];
    this.contractsInfoRecommendations = [];
    this.relationshipRecommendations = [];
    this.intro.setOptions({
              showBullets:false,
              doneLabel:'Done',
              showStepNumbers:false,
              keyboardNavigation:false,
              exitOnOverlayClick: false,hidePrev:true,
              tooltipPosition: 'right'
            });

    this.intro.oncomplete(function() {
      // this.headerStyle = false;
      let body = document.getElementsByTagName('body')[0];
      body.classList.add("landing-page");

      let headerClass = document.getElementsByClassName('header-section')[0];
      headerClass.classList.add("header-class");

      localStorage.setItem('showHelpTour', 'false');
      localStorage.setItem('enableTour', 'false');

    })

    this.intro.onskip(function(){
      localStorage.setItem('enableTour','false');
      localStorage.setItem('showHelpTour', 'false');

      let body = document.getElementsByTagName('body')[0];
      body.classList.remove("landing-page");

      let headerClass = document.getElementsByClassName('header-section')[0];
      headerClass.classList.remove("header-class");
    })

    this.intro.onexit(function () {

      let body = document.getElementsByTagName('body')[0];
      body.classList.remove("landing-page");

      let headerClass = document.getElementsByClassName('header-section')[0];
      headerClass.classList.remove("header-class");


    });





  }
  // setDataadd(updatedData) { 
  //   this.sharedDataadd.next(updatedData); 
  // }
  sendClickEvent(data: any) {
    this.subject.next(data);
  }
  getClickEvent(): Observable<any> {
    return this.subject.asObservable();
  }
  // changing value for loader
  type = new BehaviorSubject(false);
  currentType = this.type.asObservable();
  changeType(type: boolean) {
    this.type.next(type)
  }

  // changing value for search msg
  searchmsg = new BehaviorSubject(false);
  currentmsgType = this.searchmsg.asObservable();
  changeMsgType(searchmsg: boolean) {
    this.searchmsg.next(searchmsg)
  }

  // changing value for search msg
  showReportBtn = new BehaviorSubject(false);
  currentReportBtnType = this.showReportBtn.asObservable();
  checkBoxType(showReportBtn: boolean) {
    this.showReportBtn.next(showReportBtn)
  }

  isRelationsummaryRender = new BehaviorSubject(false);
  currentRelationSummary = this.isRelationsummaryRender.asObservable();
  updateRelationSummary(value){
    this.isRelationsummaryRender.next(true);
  }

  setLocalData(data, index){
  // true to store
       if(data){
           data = JSON.stringify(data);
           localStorage.setItem("=="+index, data);
       }
  }

  setGeoMapData(data) {
    this.geoMapData = data;
  }

  getGeoMapData() {
    return this.geoMapData;
  }




  getLocalData(index){
     // true to store

     let data = localStorage.getItem("=="+index);

     if (data) {
       data = JSON.parse(data);

     }
     return data;
  }

  delLocalData(index){
      // true to store
      localStorage.removeItem("=="+index);
  }

  setAccountId(data){
    if(data){
        data = JSON.stringify(data);
        localStorage.setItem('account_id',data);
    }
    // this.CompanyId = data;
  }

  //check other data present with or without data request or not
  checkOnlyContainsRequest(object){
    if((Object.keys(object).length == 1) && Object.keys(object)[0] == 'data_requests'){
      return false;
    } else if(Object.keys(object).length > 1){
      return true;
    } else {
      return true;
    }
  }

  isEmpty(object) {
    // check empty variable
    if(!object)
    {
      return true;
    }
    // check empty array
    if(object instanceof Array){
      return object.length > 0 ? false : true;
    } else if(object instanceof Object){ //check empty object
      if(Object.keys(object).length){
        return false;
      } else {
        return true;
      }
    }
    return false;
  }

  setAccesReqData(Data){
    this.AccReqData = [];
    this.AccReqData = Data;
  }
  getAccesReqData(){
    return this.AccReqData;
  }

 setQuestionsArr(Data){

   this.questions = Data;

 }

 getQuestionsArr(){

  return this.questions;

}

setHiddenValue(data){
  this.hidden = data;
}

getHiddenValue(){ this.hideHelpButtonFlag
  return this.hidden;
}

setHideHelpIconValue(data){this.hideHelpButtonFlag = true;
  this.hideHelpButtonFlag = data;console.log("hooooo",this.hideHelpButtonFlag)
}

getHideHelpIconValue(){ 
  return this.hideHelpButtonFlag;
}

setNextIntroValue(data){this.setNextIntro = true;
  this.setNextIntro = data;console.log("next1",this.setNextIntro)
}

getNextIntroValue(){ console.log("next2",this.setNextIntro)
  return this.setNextIntro;
}
  getRoundValue(val){
    return Math.round(val)+"%";
  }
  // dispose(){
  //   this.subscriptions.forEach(subscription =>subscription.unsubscribe());
  // }

  getMarketingEmailIds(){
    var marketingEmailIdsTmp = this.getLocalData(1);
    var marketingEmailIdsTmp1;
    if(marketingEmailIdsTmp){
      marketingEmailIdsTmp1 = Object.values(marketingEmailIdsTmp);
    }else{
      marketingEmailIdsTmp1 = [];
    }
    return marketingEmailIdsTmp1;
    //return this.marketingEmailIds;
  }
  setMarketingEmailIds(data){
    this.marketingEmailIds = JSON.parse(JSON.stringify(data));
    this.setLocalData(this.marketingEmailIds, 1);
  }
  getDownloadReportAndUploadDataEmailIds(){
    var DownloadReportAndUploadDataTmp = this.getLocalData(2);
    var DownloadReportAndUploadDataTmp1;
    if(DownloadReportAndUploadDataTmp){
      // DownloadReportAndUploadDataTmp1 = Object.values(DownloadReportAndUploadDataTmp);
      DownloadReportAndUploadDataTmp1 = DownloadReportAndUploadDataTmp;
    }else{
      DownloadReportAndUploadDataTmp1 = {};
    }
    return DownloadReportAndUploadDataTmp1;
  }
  setDownloadReportAndUploadDataEmailIds(data){
    this.DownloadReportAndUploadDataEmailIds = JSON.parse(JSON.stringify(data));
    this.setLocalData(this.DownloadReportAndUploadDataEmailIds, 2);
  }
  // changeIndustryWallDefaultValue(industryValue: string){
  //   this.IndustryWallDefaultValueListener.next(industryValue);
  // }
  // setData(updatedData) {
  //   this.updateRelationSummary.next(updatedData);
  // }
}
