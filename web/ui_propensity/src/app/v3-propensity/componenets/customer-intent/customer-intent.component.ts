import { Component, OnInit,Input } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';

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
selectedTab:any;
tempsubSelectionName:string;
subSectionName:any;
marketingCampaignData:any;
accountId:any;
showLoader: boolean = true;
tabLoader: boolean = false;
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
      
    this.showLoader = true;
    this.tabLoader = true;
    console.log("THIS DATA TO BE SEND AFTER SELECTION OF TAB",this.datatosend);

    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);    
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        this.tabLoader = false;
        console.log(" After changing tab data ====>", msg);

        if(!this.common.isEmpty(msg.section_data.sub_section_data)){
          this.subSectionList = msg.section_data.sub_sections_present;
        }

        if(!this.common.isEmpty(msg.section_data.sub_section_data.sub_section_name)){
          this.subSectionName = msg.section_data.sub_section_data.sub_section_name;
        }

        if(this.subSectionName == 'Intent Report' || this.subSectionName == ''){
          this.customerIntentView = msg;
          this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data;               
          this.marketingCampaignData = [];
          console.log("intentChart Data:2222222222===>",this.intentChart);
        }
        
        if(this.subSectionName == 'Marketing Campaign'){
          this.marketingCampaignData = msg;
          this.customerIntentView = [];
          console.log("marketing CampaignData DATA:=======>",this.marketingCampaignData);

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
    this.sectionName = "Customer Intent"; 
    this.datatosend = {
        "account_id": this.common.accountId,
        "section_name" : this.sectionName,
        "sub_section_name" : this.subSectionName,
        "asmi_v3_call_type" : "section_fresh_job",
        "widget_name": "",
        "filters" : []        
    };

    //console.log("Account Id =========> ",this.common.accountId);
    console.log("OnInIt query requery data ========> ",this.datatosend);

    this.showLoader = true;
    //To send Requsett
    this.v3propensityService.requestForCustomerIntent(this.datatosend);
    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForCustomerIntent().subscribe(
      (msg: any)  => {
        this.showLoader = false;
        if(!this.common.isEmpty(msg)) {           
          if(!this.common.isEmpty(msg.section_data.sub_section_data)){
            this.subSectionList = msg.section_data.sub_sections_present;
          }

          if(!this.common.isEmpty(msg.section_data.sub_section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_data.sub_section_name;
          }

          if(this.subSectionName == 'Intent Report'){
            this.customerIntentView = msg;
            this.marketingCampaignData = [];
            this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data;               
            console.log("intentChart Data:=====>",this.intentChart);
          }
          
          if(this.subSectionName == 'Marketing Campaign'){
            this.marketingCampaignData = msg;
            this.customerIntentView = [];
            console.log("marketing CampaignData DATA:",this.marketingCampaignData);
          } 
          console.log('customerIntentView:  ',msg);
        }          
      });

    }

}
