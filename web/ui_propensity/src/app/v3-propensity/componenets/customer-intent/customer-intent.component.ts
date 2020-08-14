import { Component, OnInit,Input } from '@angular/core';
import {FormControl, ReactiveFormsModule } from '@angular/forms';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
//import { ProductPropensityGridService } from '../../services/product-propensity-grid.service';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-customer-intent',
  templateUrl: './customer-intent.component.html',
  styleUrls: ['./customer-intent.component.css']
})
export class CustomerIntentComponent implements OnInit {
subSectionsName:any;
marketingData: any ;
subSectionList = ["Intent Report","Marketing Campaign"];
intentChart:any;
subSectionData: any;  
opSubscription: Subscription;
customerIntentView: any;
filterData:any;
datatosend:any;
selectedTab:any;
tempsubSelectionName:string;
subSectionName:any;
marketingCampaignData:any;
constructor(private route: ActivatedRoute,  private router: Router,
  private v3propensityService : V3PropensityService ) { }
  
  selectedSubTab(subtab){
    this.selectedTab = subtab.tab.textLabel;    
    console.log("selectedTab:",this.selectedTab)
    if(this.selectedTab!=''){
      if(this.selectedTab == 'Marketing Campaign') {
        this.subSectionName = 'marketing_campaign';        
      } 
      else this.subSectionName = "";
    }

    this.datatosend = {
      "account_id": "0012000000BSqMpAAL",
      "section_name" : "customer_intent",
      "sub_section_name" : this.subSectionName,
      "widget_name": "",
      "filters" : []        
    };
      
    
    console.log("THIS DATA TO BE SEND AFTER SELECTION OF TAB",this.datatosend);
    this.v3propensityService.requestForCustomerIntent(this.datatosend);

    this.opSubscription = this.v3propensityService.responseForCustomerIntent().subscribe(
      (msg: any)  => {
          this.customerIntentView = msg;
          if(msg.hasOwnProperty('section_data')){
            this.subSectionsName = msg.section_data.sub_sections_name;            
            if(msg.section_data.hasOwnProperty('sub_section_data'))
            this.subSectionData = msg.section_data.sub_section_data;
            if(this.subSectionName == "" || this.subSectionName == "intent_report" || this.subSectionName == "intent"){
              this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data;
            }
            if(this.subSectionName == "marketing_campaign"){
              this.marketingCampaignData = msg;
              console.log("marketingCampaignData DATA:",this.marketingCampaignData);
            }          
          }
            console.log('customerIntentView:  ',msg);
      });    
  }
  ngOnInit() {    
    this.subSectionName = "";    
    this.datatosend = {
        "account_id": "0012000000BSqMpAAL",
        "section_name" : "customer_intent",
        "sub_section_name" : this.subSectionName,
        "widget_name": "",
        "filters" : []        
    };

      console.log("THIS DATA TO BE SEND",this.datatosend);

      //To send Requsett
      this.v3propensityService.requestForCustomerIntent(this.datatosend);
      //Response of customer intent
      this.opSubscription = this.v3propensityService.responseForCustomerIntent().subscribe(
        (msg: any)  => {
             this.customerIntentView = msg;
            if(msg.hasOwnProperty('section_data')){
                this.subSectionsName = msg.section_data.sub_sections_name;
                console.log("SUBSECTION NAMES LIST",this.subSectionsName);
                if(msg.section_data.hasOwnProperty('sub_section_data'))
                this.subSectionData = msg.section_data.sub_section_data;
                console.log("Subsection Data:",this.subSectionData);
                this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data;               
                console.log("intentChart Data:",this.intentChart);
            }
             console.log('customerIntentView:  ',msg);
       });

    }

}
