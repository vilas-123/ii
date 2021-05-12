import { Component, OnInit } from '@angular/core';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { LocalStorageService } from '../../services/local-storage.service';

@Component({
  selector: 'app-itperspective',
  templateUrl: './itperspective.component.html',
  styleUrls: ['./itperspective.component.css']
})
export class ITPerspectiveComponent implements OnInit {

  ictData: any = {};
  ictVendorData = {};
  tabData: any = {}
  datatosend: any ={}
  mobileView: boolean= false
  opSubscription: Subscription;
  sectionName: any = "IT Perspective";
  subSectionName: any = "";
  selectedTab: any;
  subSectionWidgetData: any;
  itPerspectiveICTVenderLandscpaeData: any;
  itPerspectiveITInitiativesData:any;
  itPerspectiveITChallengesData: any;
  subSectionList:any =[];
  showLoader: boolean = false;
  tabLoader: boolean = false;
  callType = "section_fresh_job";
  dataNotfound: boolean = false;
  widgetName: any; //prerana 2-11-2020
  currentUrlStr:string = '';
  accountId:string;
  //subSectionList:any = ['ICT Vendor Landscape','IT Initiatives','IT challenges'];
  constructor( private common: CommonServiceService,     
    private v3propensityService : V3PropensityService,
    private route: ActivatedRoute,
    private router: Router, private localStorageService:LocalStorageService ) { }

    selectedSubTab(subtab){
      this.subSectionName = subtab.tab.textLabel;
      this.callType = "sub_section_fresh_job";
    }
    //prerana 30-10-2020
   sendTrackData(){

    let localData = this.common.getLocalData(0);

    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], this.sectionName, this.subSectionName, this.widgetName);
  }
  
  onAnimationDone(){ 
    if(this.subSectionName){
      this.widgetName = "";
      switch(this.subSectionName){
        case 'ICT Vendor Landscape':
          if (this.common.isEmpty(this.ictVendorData)){
            this.tabLoader = true;
            this.getItPespectiveData();
          }
          this.sendTrackData();
        break;
        case 'IT Initiatives':
          if (this.common.isEmpty(this.itPerspectiveITInitiativesData)){
            this.tabLoader = true;
            this.getItPespectiveData();
          }
          this.sendTrackData();
        break;
        case 'IT Challenges':
          if (this.common.isEmpty(this.itPerspectiveITChallengesData)){
            this.tabLoader = true;
            this.getItPespectiveData();
          }
          this.sendTrackData();
        break;
      }
      this.widgetName = "LOB Wise Vendors";
    }
  }
  getItPespectiveData(){    
    this.datatosend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : this.callType,
      "widget_filter" : [],
      "account_id" : this.common.accountId,
    }
    //To send Requsett
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
  }
  ngOnInit() {

    if ( window.innerWidth <= 768 ) {
      this.mobileView = true;
    } else {
      this.mobileView = false;
    }

    var currentUrl = this.router.url.split('/');
    this.currentUrlStr = (currentUrl[2])  ? currentUrl[2] : '';
    //Get account id from url
    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }else{
      this.accountId = this.common.accountId
    }
    this.showLoader = true;
    if(this.localStorageService.get('tab_it_perspective') && this.localStorageService.get('account_id') == this.accountId){
      var msg = this.localStorageService.get('tab_it_perspective');
      if (!this.common.isEmpty(msg)){
          
        if(this.currentUrlStr != 'it-perspective'){
          this.showLoader = false;
          this.dataNotfound = true;
          if(this.tabLoader){
            this.tabLoader = false;
          }
          this.opSubscription.unsubscribe();
        }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
          this.showLoader = false;
          if(this.localStorageService.get('tab_it_perspective') == null){
            this.localStorageService.set('tab_it_perspective',msg);
          }
          if(!this.common.isEmpty(msg.section_data.sub_section_data)){
            this.subSectionList = msg.section_data.sub_sections_present;
          }
  
          if(!this.common.isEmpty(msg.section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_name;
          }
          switch (this.subSectionName){
            case 'ICT Vendor Landscape':
              this.ictData = msg;
              this.ictVendorData = this.ictData['section_data']['sub_section_data'];
              //this.ictVendorData = msg;
              break;
            case 'IT Initiatives':
              this.itPerspectiveITInitiativesData = msg;
              break;
            case 'IT Challenges':
              this.itPerspectiveITChallengesData = msg;
              break;
            default:
              console.log("No such subTab exists!",this.subSectionName);
              this.dataNotfound = true;
              break;
          }
          if(this.tabLoader){
            this.tabLoader = false;
          }
          if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
            var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
            this.v3propensityService.v3SendData(v3companyLogo);
          }
        }else{          
          this.sectionName = 'IT Perspective';
          this.subSectionName = '';
          this.callType = 'section_fresh_job';
          this.getItPespectiveData();
        }     
      }else{
        this.showLoader = false;
        this.dataNotfound = true;
        if(this.tabLoader){
          this.tabLoader = false;
        }
      }
    }else{
      this.getItPespectiveData();
    }
    // Response
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        if (!this.common.isEmpty(msg)){
          
          if(this.currentUrlStr != 'it-perspective'){
            this.showLoader = false;
            this.dataNotfound = true;
            if(this.tabLoader){
              this.tabLoader = false;
            }
            this.opSubscription.unsubscribe();
          }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
            this.showLoader = false;
            if(this.localStorageService.get('tab_it_perspective') == null){
              this.localStorageService.set('tab_it_perspective',msg);
            }
            if(!this.common.isEmpty(msg.section_data.sub_section_data)){
              this.subSectionList = msg.section_data.sub_sections_present;
            }
    
            if(!this.common.isEmpty(msg.section_data.sub_section_name)){
              this.subSectionName = msg.section_data.sub_section_name;
            }
            switch (this.subSectionName){
              case 'ICT Vendor Landscape':
                this.ictData = msg;
                this.ictVendorData = this.ictData['section_data']['sub_section_data'];
                //this.ictVendorData = msg;
                break;
              case 'IT Initiatives':
                this.itPerspectiveITInitiativesData = msg;
                break;
              case 'IT Challenges':
                this.itPerspectiveITChallengesData = msg;
                break;
              default:
                console.log("No such subTab exists!",this.subSectionName);
                this.dataNotfound = true;
                break;
            }
            if(this.tabLoader){
              this.tabLoader = false;
            }
            if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
              var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
              this.v3propensityService.v3SendData(v3companyLogo);
            }
          }else{          
            this.sectionName = 'IT Perspective';
            this.subSectionName = '';
            this.callType = 'section_fresh_job';
            this.getItPespectiveData();
          }     
        }else{
          this.showLoader = false;
          this.dataNotfound = true;
          if(this.tabLoader){
            this.tabLoader = false;
          }
        }
    });
  }
  ngOnDestroy(){
    if (this.opSubscription){
      this.opSubscription.unsubscribe();
    }
  }
}