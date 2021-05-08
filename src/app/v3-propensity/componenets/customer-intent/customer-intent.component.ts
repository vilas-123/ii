import { Component, OnInit,Input } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { LocalStorageService } from '../../services/local-storage.service';

@Component({
  selector: 'app-customer-intent',
  templateUrl: './customer-intent.component.html',
  styleUrls: ['./customer-intent.component.css']
})
export class CustomerIntentComponent implements OnInit {
subSectionsName:any;
marketingData: any ;
sectionName:any = "Customer Intent"
subSectionList = [];
//subSectionList = ["Intent Report","Marketing Campaign"];
intentChart:any = {};
subSectionData: any;  
opSubscription: Subscription;
customerIntentView: any;
filterData:any;
datatosend:any;
selectedTab:any = '';
tempsubSelectionName:string;
subSectionName:any = '';
widgetName: any; //Prerana 30-10-2020
interval: any; //Prerana 30-10-2020
localData: any; //Prerana 30-10-2020
marketingCampaignData:any;
accountId:any;
showLoader: boolean = false;
tabLoader: boolean = false;
dataNotfound: boolean = false;
callType: any = "section_fresh_job";
mobileView: boolean = false;
currentUrlStr:string = '';
constructor( private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
  private v3propensityService : V3PropensityService , private localStorageService:LocalStorageService) { }
  
  selectedSubTab(subtab){
    this.selectedTab = subtab.tab.textLabel;    
    this.subSectionName = this.selectedTab;
    this.callType = "sub_section_fresh_job";  
    this.widgetName = ""; //prerana 2-11-2020
    this.sendTrackData() //prerana 30-10-2020
  }
  onAnimationDone(){
    if(this.subSectionName !== ''){
      switch(this.subSectionName){
        case 'Intent Report':
          if (this.common.isEmpty(this.customerIntentView)){
            this.tabLoader = true;
            this.getCustomerIntentData();
          }
        break;
        case 'Marketing Engagement':
          if (this.common.isEmpty(this.marketingCampaignData)){
            this.tabLoader = true;
            this.getCustomerIntentData();
          }
        break;
      }
    }
  }

  //Prerana 30-10-2020
  sendTrackData(){
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName);
  }

  ngOnInit() { 
    var currentUrl = this.router.url.split('/');
    this.currentUrlStr = (currentUrl[2])  ? currentUrl[2] : '';
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
    
    //To send track info Prerana 30-10-2020
    this.interval = setInterval(()=>{
      if(this.subSectionName){
        this.sendTrackData();
        clearInterval(this.interval);
      }
    }, 500);

    if ( window.innerWidth <= 768 ) {
      this.mobileView = true;
    } else {
      this.mobileView = false;
    }

    //Get account id from url
    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.common.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }
    this.showLoader = true;
    if(this.localStorageService.get('tab_customer_intent') && this.localStorageService.get('account_id') == this.common.accountId){
      var msg = this.localStorageService.get('tab_customer_intent');
      if(!this.common.isEmpty(msg)) {   
        if(this.currentUrlStr != 'customer-intent'){
          this.showLoader = false;
          this.dataNotfound = true;
          if(this.tabLoader){
            this.tabLoader = false;
          }
          this.opSubscription.unsubscribe();
        }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
          this.showLoader = false;
          if(this.localStorageService.get('tab_customer_intent') == null){
            this.localStorageService.set('tab_customer_intent',msg);
          }
          if(!this.common.isEmpty(msg.section_data.sub_section_data)){
            this.subSectionList = msg.section_data.sub_sections_present;
          }
          if(!this.common.isEmpty(msg.section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_name;
            switch(this.subSectionName){
              case 'Intent Report':
                this.customerIntentView = msg;
                this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data; 
                //prerana 30-10-2020
                if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name)){
                  this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
                }
                //Prerana 30-10-2020
                this.intentChart['section'] = this.sectionName;
                this.intentChart['subsection'] = this.subSectionName;
                this.intentChart['widget'] = this.widgetName;
                break;
              case 'Marketing Engagement':
                this.marketingCampaignData = msg;
                //prerana 30-10-2020
                if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name)){
                  this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
                }
                break;
              default:
                console.log("No such subTab exists!",this.subSectionName);
                this.dataNotfound = true;
                break;
            }
          }
          if(this.tabLoader){
            this.tabLoader = false;
          }
          if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
            var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
            this.v3propensityService.v3SendData(v3companyLogo);
          }
        } else {
          this.subSectionName = '';
          this.callType = "section_fresh_job";
          this.getCustomerIntentData();
        }       
      }else{
        this.showLoader = false;
        this.dataNotfound = true;
        if(this.tabLoader){
          this.tabLoader = false;
        }
      }
    }else{
      this.getCustomerIntentData();
    }
    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForCustomerIntent().subscribe(
      (msg: any)  => {
        if(!this.common.isEmpty(msg)) {   
          if(this.currentUrlStr != 'customer-intent'){
            this.showLoader = false;
            this.dataNotfound = true;
            if(this.tabLoader){
              this.tabLoader = false;
            }
            this.opSubscription.unsubscribe();
          }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
            this.showLoader = false;
            if(this.localStorageService.get('tab_customer_intent') == null){
              this.localStorageService.set('tab_customer_intent',msg);
            }
            if(!this.common.isEmpty(msg.section_data.sub_section_data)){
              this.subSectionList = msg.section_data.sub_sections_present;
            }
            if(!this.common.isEmpty(msg.section_data.sub_section_name)){
              this.subSectionName = msg.section_data.sub_section_name;
              switch(this.subSectionName){
                case 'Intent Report':
                  this.customerIntentView = msg;
                  this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data; 
                  //prerana 30-10-2020
                  if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name)){
                    this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
                  }
                  //Prerana 30-10-2020
                  this.intentChart['section'] = this.sectionName;
                  this.intentChart['subsection'] = this.subSectionName;
                  this.intentChart['widget'] = this.widgetName;
                  break;
                case 'Marketing Engagement':
                  this.marketingCampaignData = msg;
                  //prerana 30-10-2020
                  if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name)){
                    this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
                  }
                  break;
                default:
                  console.log("No such subTab exists!",this.subSectionName);
                  this.dataNotfound = true;
                  break;
              }
            }
            if(this.tabLoader){
              this.tabLoader = false;
            }
            if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
              var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
              this.v3propensityService.v3SendData(v3companyLogo);
            }
          } else {
            this.subSectionName = '';
            this.callType = "section_fresh_job";
            this.getCustomerIntentData();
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

  getCustomerIntentData(){
    this.datatosend = {
      "account_id": this.common.accountId,
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "asmi_v3_call_type" : this.callType,
      "widget_name": "",
      "filters" : []        
    };

    this.v3propensityService.requestForCustomerIntent(this.datatosend);     
  }
  
  ngOnDestroy(){
    this.opSubscription.unsubscribe();
  }
}
