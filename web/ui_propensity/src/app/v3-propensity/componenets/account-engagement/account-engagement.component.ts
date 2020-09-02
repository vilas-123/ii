import { Component, OnInit,Input } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { NgSelectModule } from '@ng-select/ng-select';

@Component({
  selector: 'app-account-engagement',
  templateUrl: './account-engagement.component.html',
  styleUrls: ['./account-engagement.component.css']
})
export class AccountEngagementComponent implements OnInit {

subSectionsName:any;
marketingData: any ;
sectionName:any = "Account Engagement";
subSectionList = [];
//subSectionList = ["Marketing Campaign","Funnel Analysis"];
subSectionData: any;  
opSubscription: Subscription;
funnelAnalysisView: any;
filterData:any;
datatosend:any;
selectedTab:any;
tempsubSelectionName:string;
subSectionName:any;
marketingCampaignData:any = [];
funnelAnalysisData:any = [];
accountId:any;
showLoader:boolean = true;
tabLoader:boolean = false;

constructor( private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
  private v3propensityService : V3PropensityService ) { }

  selectedSubTab(subtab){
    
    this.selectedTab = subtab.tab.textLabel;    
    this.subSectionName = this.selectedTab; 

    this.datatosend = {
      "account_id": this.common.accountId,
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "asmi_v3_call_type" : "sub_section_fresh_job",
      "widget_name": "",
      "filters" : []        
    };
      
    this.tabLoader = true;
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);    
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        this.tabLoader = false;
        if(!this.common.isEmpty(msg.section_data.sub_section_data)){
          this.subSectionList = msg.section_data.sub_sections_present;
        }
        if(!this.common.isEmpty(msg.section_data.sub_section_data.sub_section_name)){
          this.subSectionName = msg.section_data.sub_section_data.sub_section_name;
        }

        if(this.subSectionName == 'Marketing Campaign'){
          this.marketingCampaignData = msg;          
          this.funnelAnalysisData = [];
        }

        if(this.subSectionName == 'Funnel Analysis'){
          this.funnelAnalysisData = msg.section_data.sub_section_data.widgets_data[0].widget_data;               
          this.marketingCampaignData = [];
        }
        
      });    
  }
  
  ngOnInit() {

    //Get account id from url
    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.common.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }
    this.subSectionName = ""; 
    this.sectionName = "Account Engagement"; 
    this.datatosend = {
        "account_id": this.common.accountId,
        "section_name" : this.sectionName,
        "sub_section_name" : this.subSectionName,
        "asmi_v3_call_type" : "section_fresh_job",
        "widget_name": "",
        "filters" : []        
    };

    console.log("Account Id =========> ",this.common.accountId);
    console.log("OnInIt query requery data ========> ",this.datatosend);

    this.showLoader = true;
    //To send Request
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of account engagement
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        this.showLoader = false;

        if(!this.common.isEmpty(msg.section_data.sub_section_data)){
          this.subSectionList = msg.section_data.sub_sections_present;
        }

        if(!this.common.isEmpty(msg.section_data.sub_section_name)){
          this.subSectionName = msg.section_data.sub_section_name;
        }

        if(this.subSectionName=="Marketing Campaign" || this.subSectionName=="") {
          this.marketingCampaignData = msg;
        }
        
        console.log('<==============In Account Engagement Data===========>  ',msg);        
    });

  }

}
