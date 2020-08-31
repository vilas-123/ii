import { Component, OnInit,Input } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-business-perspective',
  templateUrl: './business-perspective.component.html',
  styleUrls: ['./business-perspective.component.css']
})
export class BusinessPerspectiveComponent implements OnInit {
  opSubscription: Subscription;
  subSectionName: any;
  datatosend: any;
  selectedTab: any;
  businessPerspectiveOverviewData: any;
  businessPerspectiveStrategyData:any;
  businessPerspectiveImpactData: any;
  businessPerspectiveSwatData: any;
  businessPerspectiveTrendsData: any;
  showLoader: boolean = true;
  tabLoader: boolean = true;
  subSectionList:any = [];
  //subSectionList:any = ['Business Overview','Business Strategy','Business Impacts', 'SWOT', 'Industry Trends' ];
  accountId: any;
  constructor( private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
    private v3propensityService : V3PropensityService ) { }
  
  selectedSubTab(subtab){
    this.selectedTab = subtab.tab.textLabel;    
    console.log("Business Perspective Selected Tab==========>",this.selectedTab)
    if(this.selectedTab!=''){
      this.subSectionName = this.selectedTab;
      // if(this.selectedTab == 'Business Overview') {
      //   this.subSectionName = 'business_overview';        
      // }
      // else if(this.selectedTab == 'Business Strategy') {
      //   this.subSectionName = 'business_strategy';        
      // }
      // else if(this.selectedTab == 'Business Impacts') {
      //   this.subSectionName = 'business_impacts';        
      // }
      // else if(this.selectedTab == 'SWOT') {
      //   this.subSectionName = 'swot';        
      // }
      // else if(this.selectedTab == 'Industry Trends') {
      //   this.subSectionName = 'industry_trends';        
      // } 
    }

    this.datatosend = {
      "section_name" : "Business Perspective",
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : "sub_section_fresh_job",
      "widget_filter" : [],
      "account_id" : this.common.accountId,
    }
    console.log("OnInIt query data ========> ",this.datatosend);

    //Request for data
    // this.showLoader = true;
    this.tabLoader = true;
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response with Data
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        // this.showLoader = false;
        this.tabLoader = false;
        //console.log('<==============In business perspective Data===========>  ',msg);        
        if (!this.common.isEmpty(msg)) {
          if(!this.common.isEmpty(msg.section_data.sub_sections_present)) {
            this.subSectionList = msg.section_data.sub_sections_present;
          }
          if(!this.common.isEmpty(msg.section_data.sub_section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_data.sub_section_name;
          }
          if(this.subSectionName == 'Business Overview' || this.subSectionName == "") this.businessPerspectiveOverviewData = msg;
          if(this.subSectionName == 'Business Strategy') this.businessPerspectiveStrategyData = msg;
          if(this.subSectionName == 'Business Impacts' ) this.businessPerspectiveImpactData = msg;
          if(this.subSectionName == 'SWOT') this.businessPerspectiveSwatData = msg;
          if(this.subSectionName == 'Industry Trends') this.businessPerspectiveTrendsData = msg;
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
    this.datatosend = {
      "section_name" : "Business Perspective",
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : "section_fresh_job",
      "widget_filter" : [],
      "account_id" : this.common.accountId,
    }

    // console.log("Account Id =========> ",this.common.accountId);
    // console.log("OnInIt query requery data ========> ",this.datatosend);

    //To send Requsett
    this.showLoader = true;
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        this.showLoader = false;
        this.tabLoader = false;
        //console.log('<==============In business perspective Data===========>  ',msg);        
        if (!this.common.isEmpty(msg)) {
          
          if(!this.common.isEmpty(msg.section_data.sub_sections_present)){
            this.subSectionList = msg.section_data.sub_sections_present;
          }

          if(!this.common.isEmpty(msg.section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_name;
            console.log("SUBSECTION NAME =========>",this.subSectionName);
            if(this.subSectionName == 'Business Overview') this.businessPerspectiveOverviewData = msg;
            if(this.subSectionName == 'Business Strategy') this.businessPerspectiveStrategyData = msg;
            if(this.subSectionName == 'Business Impacts' ) this.businessPerspectiveImpactData = msg;
            if(this.subSectionName == 'SWOT') this.businessPerspectiveSwatData = msg;
            if(this.subSectionName == 'Industry Trends') this.businessPerspectiveTrendsData = msg;
          }
            
         
         
        }  
        // console.log('<==============In business perspective Business Overview Data===========>  ',msg);
        // if (!this.common.isEmpty(this.businessPerspectiveOverviewData)) {
        //   this.subSectionWidgetData = this.businessPerspectiveOverviewData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
        //   console.log('opSubscription Business Overview Data ===================>', this.subSectionWidgetData); 
        // }
    });

  }

}
