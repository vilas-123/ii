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
showLoader: boolean = false;
tabLoader: boolean = false;
dataNotfound: boolean = false;

constructor( private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
  private v3propensityService : V3PropensityService ) { }
  
  selectedSubTab(subtab){
    this.selectedTab = subtab.tab.textLabel;    
    this.subSectionName = this.selectedTab;
  }
  onAnimationDone(){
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
      if(this.subSectionName == 'Intent Report' || this.subSectionName == ''){
        this.customerIntentView = msg;
        this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data;               
      }
      if(this.subSectionName == 'Marketing Campaign'){
        this.marketingCampaignData = msg;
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
          if(!this.common.isEmpty(msg.section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_name;
            if(this.subSectionName == 'Intent Report'){
              this.customerIntentView = msg;
              this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data;               
            }
            if(this.subSectionName == 'Marketing Campaign'){
              this.marketingCampaignData = msg;
            } 
          }
          if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
            var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
            this.v3propensityService.v3SendData(v3companyLogo);
          }
        }else{
          this.dataNotfound = true;
        }          
      });
    }
}
