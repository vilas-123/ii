import { Component, OnInit,Input, OnDestroy } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ActivatedRoute, NavigationEnd, Params, Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { NgSelectModule } from '@ng-select/ng-select';
import { filter } from 'rxjs/operators';
import { LocalStorageService } from '../../services/local-storage.service';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';

@Component({
  selector: 'app-account-engagement',
  templateUrl: './account-engagement.component.html',
  styleUrls: ['./account-engagement.component.css']
})
export class AccountEngagementComponent implements OnInit, OnDestroy {

subSectionsName:any;
marketingData: any ;
sectionName:string = "Account Engagement";
subSectionList = [];
subSectionData: string = "";  
opSubscription: Subscription;
funnelAnalysisView: any;
filterData:any;
datatosend:any;
selectedTab:any;
tempsubSelectionName:string;
subSectionName:any = "";
marketingCampaignData:any;
funnelAnalysisData:any;
contactsData:any;
accountId:any;
showLoader:boolean = true;
tabLoader:boolean = false;
accountEngagementRes: any;
callType: any = "section_fresh_job";
dataNotFound: boolean = false;
localData: any; //declare variable Prerana 30-10-2020
currentUrlStr:string = '';
mobileView: boolean = false;
constructor( 
  private common: CommonServiceService, 
  private route: ActivatedRoute, 
  private router: Router,  
  private localStorageService:LocalStorageService,
  private v3propensityService : V3PropensityService,
  public breakpointObserver: BreakpointObserver
  ) { }

  selectedSubTab(subtab){
    this.subSectionName = subtab.tab.textLabel;
    //console.log('line 53 : this.subSectionName ==',this.subSectionName);
    this.callType = "sub_section_fresh_job";       
  }

  onAnimationDone(){
    
    if (this.subSectionName){
      console.log('onAnimationDone this.subSectionName ==', this.subSectionName)
      switch(this.subSectionName){
        case 'Marketing Engagement':
          if (this.common.isEmpty(this.marketingCampaignData)){
            this.tabLoader = true;
            this.getAccountEngagementData();
          }

          //added call for user activity Prerana 30-10-2020
          this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.subSectionName);

          break;
        case 'Funnel Analysis':
          if (this.common.isEmpty(this.funnelAnalysisData)){
            this.tabLoader = true;
            this.getAccountEngagementData();
          }

          //added call for user activity Prerana 30-10-2020
          this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.subSectionName);

          break;
        case 'Contacts':
          if (this.common.isEmpty(this.contactsData)){
            this.tabLoader = true;
            this.getAccountEngagementData();
          }

          //added call for user activity Prerana 30-10-2020
          this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.subSectionName);

          break;
      }
    }
  }

  getAccountEngagementData(){
    
    this.datatosend = {
      "account_id": this.common.accountId,
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "asmi_v3_call_type" : this.callType,
      "widget_name": "",
      "filters" : []        
    };

    console.log('this.datatosend ==',this.datatosend)

    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
  }
  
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
    if(this.localStorageService.get('tab_existing_relationship') && this.localStorageService.get('account_id') == this.common.accountId){
      var msg = this.localStorageService.get('tab_existing_relationship');
      if (!this.common.isEmpty(msg)){
        console.log('msg ==',msg);
        if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
          this.showLoader = false;
          if(!this.common.isEmpty(msg.section_data.sub_section_data)){
            this.subSectionList = msg.section_data.sub_sections_present;
            //Removing the element 2 remove code when show funnel analysis
            this.subSectionList.forEach((element,index)=>{
              if(element=='Funnel Analysis')  this.subSectionList.splice(index,1); //splice(index,1)
            });
          }
  
          if(!this.common.isEmpty(msg.section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_name; 
            this.subSectionName  = 'Marketing Engagement'; // remove this once show funnel analysis
          }
  
          if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
            var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
            this.v3propensityService.v3SendData(v3companyLogo);
          }
  
          switch(this.subSectionName){
            case 'Marketing Engagement':
              console.log('line 151 this.subSectionName  ==,',this.subSectionName)
              //this.marketingCampaignData = msg; // uncooment whe show funnel analysis
              // For hide funnel analysis remove below code when show funnel analysis
              console.log('line 152 this.marketingCampaignData  ==,',this.marketingCampaignData)
              if (this.common.isEmpty(this.marketingCampaignData)){
                this.tabLoader = true;
                this.getAccountEngagementData();
              }
              // For hide funnel analysis 
              break;
            case 'Funnel Analysis':
              this.funnelAnalysisData = msg;
              break; 
            case 'Contacts':
              this.contactsData = msg;
              break; 
            default:
              console.log("No such subTab exists!",this.subSectionName);
              this.dataNotFound = true;
              break;
          }
          if(this.tabLoader){
            this.tabLoader = false;
          }
        }else{
          if(this.currentUrlStr == 'account-engagement'){
            this.sectionName = 'Account Engagement'
            this.subSectionName = '';
            this.callType = 'section_fresh_job'
            this.getAccountEngagementData();
          }else{
            this.showLoader = false;
            this.dataNotFound = true;
            if(this.tabLoader){
              this.tabLoader = false;
            }
          }
        }
      }else{
        this.showLoader = false;
        this.dataNotFound = true;
        if(this.tabLoader){
          this.tabLoader = false;
        }
      }
    }else{
      console.log('test 1');
      console.log('this.subSectionName, ==',this.subSectionName)
      this.subSectionName  = 'Marketing Engagement'; // remove this once show funnel analysis
      this.getAccountEngagementData();
    }
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        if (!this.common.isEmpty(msg)){
          if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
            if(this.localStorageService.get('tab_existing_relationship') == null){
              this.localStorageService.set('tab_existing_relationship',msg);
            }
            this.showLoader = false;
            if(!this.common.isEmpty(msg.section_data.sub_section_data)){
              this.subSectionList = msg.section_data.sub_sections_present;
               //Removing the element 2 remove code when show funnel analysis
              this.subSectionList.forEach((element,index)=>{
                if(element=='Funnel Analysis')  this.subSectionList.splice(index,1); //splice(index,1)
              });
            }
    
            if(!this.common.isEmpty(msg.section_data.sub_section_name)){
              this.subSectionName = msg.section_data.sub_section_name;
             // this.subSectionName  = 'Marketing Engagement'; // remove this wwhen show funnel analysis
              
            }
    
            if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
              var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
              this.v3propensityService.v3SendData(v3companyLogo);
            }
    
            switch(this.subSectionName){
              case 'Marketing Engagement':
                this.marketingCampaignData = msg;
                //console.log('this.marketingCampaignData ==',this.marketingCampaignData);
                // console.log('line 226 this.marketingCampaignData  ==,',this.marketingCampaignData)
                // if (this.common.isEmpty(this.marketingCampaignData)){
                //   this.tabLoader = true;
                //   this.getAccountEngagementData();
                // }
                break;
              case 'Funnel Analysis':
                this.funnelAnalysisData = msg;
                break; 
              case 'Contacts':
                this.contactsData = msg;
                break; 
              default:
                console.log("No such subTab exists!",this.subSectionName);
                this.dataNotFound = true;
                break;
            }
            if(this.tabLoader){
              this.tabLoader = false;
            }
          }else{
            if(this.currentUrlStr == 'account-engagement'){
              this.sectionName = 'Account Engagement'
              this.subSectionName = '';
              this.callType = 'section_fresh_job'
              this.getAccountEngagementData();
            }else{
              this.showLoader = false;
              this.dataNotFound = true;
              if(this.tabLoader){
                this.tabLoader = false;
              }
            }
          }
        }else{
          this.showLoader = false;
          this.dataNotFound = true;
          if(this.tabLoader){
            this.tabLoader = false;
          }
        }  
    });
    //added call for user activity Prerana 30-10-2020
    // this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.subSectionName);

    //set mobileView boolean using breakpoint
    this.breakpointObserver
    .observe(['(min-width: 769px)'])
    .subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });

  } 
  ngOnDestroy(){
    if (this.opSubscription){
      this.opSubscription.unsubscribe();
    }    
  }

}
