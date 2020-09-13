import { Component, OnInit,Input, OnDestroy } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { NgSelectModule } from '@ng-select/ng-select';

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
accountId:any;
showLoader:boolean = true;
tabLoader:boolean = false;
accountEngagementRes: any;
callType: any = "section_fresh_job";
dataNotFound: boolean = false;

constructor( 
  private common: CommonServiceService, 
  private route: ActivatedRoute,  
  private v3propensityService : V3PropensityService ) { }

  selectedSubTab(subtab){
    // this.selectedTab = subtab.tab.textLabel;    
    console.log("inside funnel analysis");
    this.subSectionName = subtab.tab.textLabel;
    this.callType = "sub_section_fresh_job";       
  }

  onAnimationDone(){
    console.log("subsection name...... ",this.subSectionName);
    if (this.subSectionName){
      switch(this.subSectionName){
        case 'Marketing Campaign':
          if (this.common.isEmpty(this.marketingCampaignData)){
            this.tabLoader = true;
            this.getAccountEngagementData(msg=>{
              this.tabLoader = false;
              this.marketingCampaignData = msg;
            })
          }
          break;
        case 'Funnel Analysis':
          if (this.common.isEmpty(this.funnelAnalysisData)){
            this.tabLoader = true;
            this.getAccountEngagementData(msg=>{
              this.tabLoader = false;
              this.funnelAnalysisData = msg;
              console.log("funel analysis data ",this.funnelAnalysisData);
            })
          }
          break;
      }
    }
    
      
    // this.tabLoader = true;
    // this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);    
    // this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
    //   (msg: any)  => {
    //     this.tabLoader = false;
    //     if(!this.common.isEmpty(msg.section_data.sub_section_data)){
    //       this.subSectionList = msg.section_data.sub_sections_present;
    //     }
    //     if(!this.common.isEmpty(msg.section_data.sub_section_data.sub_section_name)){
    //       this.subSectionName = msg.section_data.sub_section_data.sub_section_name;
    //     }

    //     if(this.subSectionName == 'Marketing Campaign'){
    //       this.marketingCampaignData = msg;          
    //       this.funnelAnalysisData = [];
    //     }

    //     if(this.subSectionName == 'Funnel Analysis'){
    //       this.funnelAnalysisData = msg.section_data.sub_section_data.widgets_data[0].widget_data;               
    //       this.marketingCampaignData = [];
    //     }
        
    //   });
  }

  getAccountEngagementData(cb){
    
    this.datatosend = {
      "account_id": this.common.accountId,
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "asmi_v3_call_type" : this.callType,
      "widget_name": "",
      "filters" : []        
    };

    console.log("account engagement data to send.................. ",this.datatosend);

    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);    
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        return cb(msg);
    });
  }
  
  ngOnInit() {

    //Get account id from url
    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.common.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }
    // this.sectionName = "Account Engagement"; 
    // this.datatosend = {
    //     "account_id": this.common.accountId,
    //     "section_name" : this.sectionName,
    //     "sub_section_name" : this.subSectionName,
    //     "asmi_v3_call_type" : "section_fresh_job",
    //     "widget_name": "",
    //     "filters" : []        
    // };

    // console.log("Account Id =========> ",this.common.accountId);
    // console.log("OnInIt query requery data ========> ",this.datatosend);

    this.showLoader = true;
    console.log("Inside ng on init");
    this.getAccountEngagementData(msg=>{
      this.showLoader = false;
      if (!this.common.isEmpty(msg)){
        if(!this.common.isEmpty(msg.section_data.sub_section_data)){
          this.subSectionList = msg.section_data.sub_sections_present;
        }

        if(!this.common.isEmpty(msg.section_data.sub_section_name)){
          this.subSectionName = msg.section_data.sub_section_name;
        }

        switch(this.subSectionName){
          case 'Marketing Campaign':
            this.marketingCampaignData = msg;
            break;
          case 'Funnel Analysis':
            this.funnelAnalysisData = msg;
            break; 
        }
      }else{
        this.dataNotFound = true;
      }
    })
  } 
  ngOnDestroy(){
    if (this.opSubscription){
      console.log("successfully destroy");
      // this.opSubscription.unsubscibe();
    }
    
  }

}
