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
subSectionList = ["Marketing Campaign","Funnel Analysis"];
subSectionData: any;  
opSubscription: Subscription;
funnelAnalysisView: any;
filterData:any;
datatosend:any;
selectedTab:any;
tempsubSelectionName:string;
subSectionName:any;
marketingCampaignData:any = [];
accountId:any;

constructor( private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
  private v3propensityService : V3PropensityService ) { }
  
  ngOnInit() {

    //this.common.accountId = "0010O000026hyrOQAQ";
    //this.common.accountId = "0012000000BSom3AAD";

    this.subSectionName = "marketing_campaign";  
    this.datatosend = {
      "section_name" : "account_engagement",
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : "fresh",
      "widget_filter" : [],
      "account_id" : this.common.accountId,
    }

    console.log("Account Id =========> ",this.common.accountId);
    console.log("OnInIt query requery data ========> ",this.datatosend);

    //To send Request
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of account engagement
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        this.marketingCampaignData = msg;
         console.log('<==============In Account Engagement Data===========>  ',msg);        
    });

  }

}
