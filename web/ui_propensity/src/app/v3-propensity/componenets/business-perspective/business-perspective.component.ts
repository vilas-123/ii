import { Component, OnInit,Input } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ActivatedRoute, Params, Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-business-perspective',
  templateUrl: './business-perspective.component.html',
  styleUrls: ['./business-perspective.component.css']
})
export class BusinessPerspectiveComponent implements OnInit {
  opSubscription: Subscription;
  subSectionName: any = "";
  widgetName: any = "";
  datatosend: any;
  selectedTab: any;
  businessPerspectiveOverviewData: any;
  businessPerspectiveStrategyData:any;
  businessPerspectiveImpactData: any;
  businessPerspectiveSwatData: any;
  businessPerspectiveTrendsData: any;
  showLoader: boolean = false;
  tabLoader: boolean = false;
  subSectionList:any = [];
  accountId: any;
  callType = "section_fresh_job";
  dataNotfount: boolean = false;
  localData: any; //Prerana 30-10-2020
  interval: any; //Prerana 30-10-2020
  currentUrlStr:string = '';
  constructor( 
    private common: CommonServiceService, 
    private route: ActivatedRoute,  
    private router: Router,  
    private v3propensityService : V3PropensityService ) { }
  
  
  ngOnInit() {
    var currentUrl = this.router.url.split('/');
    this.currentUrlStr = (currentUrl[2])  ? currentUrl[2] : '';
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
    //Get account id from url
    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.common.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }
    this.showLoader = true;
    this.getBusinessPespectiveData((msg)=>{     
      
      if (!this.common.isEmpty(msg)) {
        if(this.currentUrlStr != 'business-perspective'){
          this.showLoader = false;
          this.dataNotfount = true;
          this.opSubscription.unsubscribe();
        }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == 'Business Perspective'){
          this.showLoader = false;
          if(!this.common.isEmpty(msg.section_data.sub_sections_present)){
            this.subSectionList = msg.section_data.sub_sections_present;
          }
  
          this.widgetName = "";
  
          if(!this.common.isEmpty(msg.section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_name;
            
            switch(this.subSectionName){
              case 'Business Overview':
                this.businessPerspectiveOverviewData = msg;
                this.subSectionName = "Business Overview";
                this.sendTrackData();
                break;
              case 'Business Strategy':
                this.businessPerspectiveStrategyData = msg;
                this.subSectionName = "Business Strategy";
                this.sendTrackData();
                break;
              case 'Business Impacts':
                this.businessPerspectiveImpactData = msg;
                this.subSectionName = "Business Impacts";
                this.sendTrackData();
                break;
              case 'SWOT':
                this.businessPerspectiveSwatData = msg;
                this.subSectionName = "SWOT";
                this.sendTrackData();
                break;
              case 'Industry Trends':
                this.businessPerspectiveTrendsData = msg;
                this.subSectionName = "Industry Trends";
                this.sendTrackData();
                break;
              default:
                console.log("No such subTab exists!",this.subSectionName);
                this.dataNotfount = true;
                break;
            }
          }
  
          //Prerana 30-10-2020
          if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name))
          this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
  
          if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
            var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
            this.v3propensityService.v3SendData(v3companyLogo);
          }
        }else{
          this.datatosend = {
            "section_name" : "Business Perspective",
            "sub_section_name" : '',
            "widget_name" : "",
            "asmi_v3_call_type" : 'section_fresh_job',
            "widget_filter" : [],
            "account_id" : this.common.accountId,
          }
          
          //Request for data
          this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
        }
      }else{
        this.showLoader = false;
        this.dataNotfount = true;
      }
  });

    //To send track info Prerana 30-10-2020
    // this.interval = setInterval(()=>{
    //   if(this.subSectionName && this.widgetName){
    //     this.sendTrackData();
    //     clearInterval(this.interval);
    //   }
    // }, 1500);

  }

  //Prerana 30-10-2020
  sendTrackData(){
    console.log("ddddddddd", this.subSectionName)
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "Business Perspective", this.subSectionName, this.widgetName);
  }

  selectedSubTab(subtab){
    this.selectedTab = subtab.tab.textLabel;
    this.callType = "sub_section_fresh_job";    
  }
  onAnimationDone(){
    if(this.selectedTab!=''){
      this.subSectionName = this.selectedTab; //commented Prerana 30-10-2020
      switch(this.subSectionName){
        case 'Business Overview':
          if (this.common.isEmpty(this.businessPerspectiveOverviewData)){
            this.tabLoader = true;
            this.getBusinessPespectiveData(msg=>{
              this.tabLoader = false;
              this.businessPerspectiveOverviewData = msg;
            });
          }
          break;
        case 'Business Strategy':
          if (this.common.isEmpty(this.businessPerspectiveStrategyData)){
            this.tabLoader = true;
            this.getBusinessPespectiveData(msg=>{
              this.tabLoader = false;
              this.businessPerspectiveStrategyData = msg;
            });
          }
          break;
        case 'Business Impacts':
          if (this.common.isEmpty(this.businessPerspectiveImpactData)){
            this.tabLoader = true;
            this.getBusinessPespectiveData(msg=>{
              this.tabLoader = false;
              this.businessPerspectiveImpactData = msg;
            });
          }
          break;
        case 'SWOT':
          if (this.common.isEmpty(this.businessPerspectiveSwatData)){
            this.tabLoader = true;
            this.getBusinessPespectiveData(msg=>{
              this.tabLoader = false;
              this.businessPerspectiveSwatData = msg;
            });
          }
          break;
        case 'Industry Trends':
          if (this.common.isEmpty(this.businessPerspectiveTrendsData)){
            this.tabLoader = true;
            this.getBusinessPespectiveData(msg=>{
              console.log("inside business perspective");
              this.tabLoader = false;
              this.businessPerspectiveTrendsData = msg;
            });
          }
          break;
      }
    }
  }
  
  getBusinessPespectiveData(cb){

    this.datatosend = {
      "section_name" : "Business Perspective",
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : this.callType,
      "widget_filter" : [],
      "account_id" : this.common.accountId,
    }
    
    //Request for data
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    
    //Response with Data
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        return cb(msg);
    });
  }
  ngOnDestroy(){
    if (this.opSubscription){
      this.opSubscription.unsubscribe();
    }
  }
}
