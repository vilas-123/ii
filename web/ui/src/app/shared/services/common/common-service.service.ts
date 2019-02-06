import { Injectable, SimpleChanges } from '@angular/core';
import { map,} from 'rxjs/operators';
import { Observable ,BehaviorSubject} from 'rxjs';
@Injectable({
  providedIn: 'root'
})
export class CommonServiceService {

  opportunityPageDataStatus : any = []; // added for get data status for emailer
  opportunityId : string = "";
  showloader:boolean = false;
  vendorRecommendations = <any>[];
  contractsInfoRecommendations = <any>[];
  relationshipRecommendations = <any>[];
  competitorsRecommendations = <any>[];
  PrivId:any = ''
  CompanyId: any;

  constructor() {
    this.opportunityPageDataStatus = [];
    this.opportunityId = "";
    this.vendorRecommendations = [];
    this.contractsInfoRecommendations = [];
    this.relationshipRecommendations = [];
    this.competitorsRecommendations = [];
    console.log('company Id :',this.CompanyId);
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

  setLocalData(data, index){
  // true to store
       if(data){
           data = JSON.stringify(data);
           localStorage.setItem("=="+index, data);
       }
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

  setCompanyId(data){
    if(data){
        data = JSON.stringify(data);
        localStorage.setItem('company_id',data);
        console.log('set comp id',data);
    }
    // this.CompanyId = data;
  }

  getCompanyId(){
    let data = localStorage.getItem("company_id");
    if (data) {
      data = JSON.parse(data); 
    }
    
    return data;
  }

  setoppId(data){
    if(data){
      data = JSON.stringify(data);
      localStorage.setItem('opp_id',data);
      console.log('set opp',data);
    }
  }
  
  getOppId() {
    let data = localStorage.getItem("oop_id");
    if (data) {
      data = JSON.parse(data);
    }
    return data;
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


}
