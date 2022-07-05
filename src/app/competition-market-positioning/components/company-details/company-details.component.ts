import { Component, ElementRef, OnInit, ViewChildren, QueryList, ViewChild } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { HttpClient } from '@angular/common/http';
import { CompetitorNameService } from 'src/app/services/competitor-name.service';
import {trigger, transition, animate, style, state, group} from '@angular/animations';

@Component({
  selector: 'app-company-details',
  templateUrl: './company-details.component.html',
  styleUrls: ['./company-details.component.css']
,
animations: [
  trigger('openClose', [
      state('open', style({
          height: '*',
          opacity: 1,
      })),
      state('closed', style({
          height: '0',
          opacity: 0,
      })),
      transition('open => closed', [
        group([
          animate('600ms ease-in-out', style({
              'height': '0'
          })),
          animate('400ms ease-in-out', style({
              'opacity': '0'
          }))
        ])
      ]),
      transition('closed => open', [
        group([
          animate('600ms ease-in-out', style({
              'height': '*'
          })),
          animate('800ms ease-in-out', style({
              'opacity': '1'
          }))
        ])
      ]),
  ]),
]
})
export class CompanyDetailsComponent implements OnInit {
@ViewChildren("el", { read: ElementRef }) el: QueryList<ElementRef>;
showCardBody = false;
numMapArr:any = ['one','two','three','four','five','six','one','two','three','four','five','six'];
companyaccordianData:any = [];

show_value_chain_tab:boolean = false;
show_thematic_view_tab:boolean = false;
show_ict_spend_tab:boolean = false;
show_acc_insight_tab:boolean = false;
show_social_listing_tab:boolean = false;
show_customer_reference_tab:boolean = false;

showLoader: boolean = true;
showLoaderEvent: boolean = true;
dataNotFound: boolean = false;
selectedTabIndex: string = null;
industrySectionName:string = null;
industryValueChainData:any = [];
industryNewsData:any = [];
industryNewsFilters:any = [];
selectedIndustryNewsFilterIndex = null;
selectedIndustryNewsFilterValue = null;
categoryWiseNews:any = [];
categoryNewsKeys:any = [];
ict_data_not_available_flag:boolean = false;
  show_customer_strategy: boolean = false;
  show_industry_customer_tab: boolean = false;
  companybaseFilters = [];
  companyDetailsList:any;

constructor(
  private competitorNameService:CompetitorNameService,
  private http: HttpClient,
  public common: CommonServiceService, 
  private route: ActivatedRoute,  
  private router: Router,
) { 
 
  
}

ngOnInit() {
  this.setAccordianData();
  this.getcompanyDetails();  

}

getcompanyDetails(){
  this.competitorNameService.postcompitatorName().subscribe((data:any) => {
    if(data.data) {
      var widgetsNameArr = data.data.data;   
      widgetsNameArr.forEach((wele,indx ) => {  
          this.companyDetailsList= data.data.data[0]        
          })   
    } else {
      console.error('Unable to fetch data!');
    }
    
  });
}

setAccordianData(){
  this.companyaccordianData = [
    {
      'company_main_title': 'Market Positioning Highlights',
      'company_main_title_key': 'market_posisting_highlights',
      'company_route_link': 'value-chain',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Lob Messaging',
      'company_main_title_key': 'lob_messaging',
      'company_route_link': 'thematic-view',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Industry Messaging',
      'company_main_title_key': 'industry_messaging',
      'company_route_link': 'ict-spends',
      'company_sub_link': [],//'Tata Comms Addressable'
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Customer Messaging',
      'company_main_title_key':'customer_messaging',
      'company_route_link': 'account-insights-reports',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Analyst Recognition',
      'company_main_title_key':'analyst_recognition',
      'company_route_link': 'social_listening_tool',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'CXO Mapping',
      'company_main_title_key':'cxo_mapping',
      'company_route_link':'customer-reference',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Strategy',
      'company_main_title_key':'strategy',
      'company_route_link':'social_listening_tool',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Customer References',
      'company_main_title_key':'customer_references',
      'company_route_link':'account-insights-reports',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Emotional Marketing Value',
      'company_main_title_key':'emotional_marketing_value',
      'company_route_link':'customer-marketing_tool',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Social Listening',
      'company_main_title_key':'social_listening',
      'company_route_link':'social_listening_tab',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'News',
      'company_main_title_key':'news',
      'company_route_link':'customer-references_tool',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'Job Analytics',
      'company_main_title_key':'job_analytics',
      'company_route_link':'indusrty_reference_value',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },

  ]
}
setTabIndex(val, index, iitem) {
  this.showCardBody = false;
  if(val == this.selectedTabIndex){
    this.selectedTabIndex = null;
    this.industrySectionName = null;
  }else{
    this.selectedTabIndex = val;
   this.industrySectionName = this.selectedTabIndex;
    this.showCardBody = true;
  }
  this.setActiveTabData();
}
setActiveTabData(){
  if(this.selectedTabIndex == 'industry_value_chain'){
    this.show_value_chain_tab = true;
    this.show_thematic_view_tab = false;
    this.show_ict_spend_tab = false;
    this.show_acc_insight_tab = false;
    this.show_social_listing_tab = false;
    this.show_customer_reference_tab = false;
    this.show_customer_strategy= false;
    this.show_industry_customer_tab = false;

  }else if(this.selectedTabIndex == 'industry_thematic_view'){
    this.show_value_chain_tab = false;
    this.show_thematic_view_tab = true;
    this.show_ict_spend_tab = false;
    this.show_acc_insight_tab = false;
    this.show_social_listing_tab = false;
    this.show_customer_reference_tab = false;
    this.show_customer_strategy= false;
    this.show_industry_customer_tab = false;

  }else if(this.selectedTabIndex == 'industry_ict_spends'){
    this.show_value_chain_tab = false;
    this.show_thematic_view_tab = false;
    this.show_ict_spend_tab = true;
    this.show_acc_insight_tab = false;
    this.show_social_listing_tab = false;
    this.show_customer_reference_tab = false;
    this.show_customer_strategy= false;
    this.show_industry_customer_tab = false;

  }else if(this.selectedTabIndex == 'industry_account_insights_reports'){
    this.show_value_chain_tab = false;
    this.show_thematic_view_tab = false;
    this.show_ict_spend_tab = false;
    this.show_acc_insight_tab = true;
    this.show_social_listing_tab = false;
    this.show_customer_reference_tab = false;
    this.show_customer_strategy= false;
    this.show_industry_customer_tab = false;

  }else if(this.selectedTabIndex == 'industry_social_listening_tool'){
    this.show_value_chain_tab = false;
    this.show_thematic_view_tab = false;
    this.show_ict_spend_tab = false;
    this.show_acc_insight_tab = false;
    this.show_social_listing_tab = true;
    this.show_customer_reference_tab = false;
    this.show_customer_strategy= false;
    this.show_industry_customer_tab = false;

  }else if(this.selectedTabIndex == 'industry_customer_reference'){
    this.show_value_chain_tab = false;
    this.show_thematic_view_tab = false;
    this.show_ict_spend_tab = false;
    this.show_acc_insight_tab = false;
    this.show_social_listing_tab = false;
    this.show_customer_reference_tab = true;
    this.show_customer_strategy= false;
    this.show_industry_customer_tab = false;

  }else if(this.selectedTabIndex == 'industry_strategy'){
      this.show_value_chain_tab = false;
      this.show_thematic_view_tab = false;
      this.show_ict_spend_tab = false;
      this.show_acc_insight_tab = false;
      this.show_social_listing_tab = false;
      this.show_customer_reference_tab = false;
      this.show_customer_strategy= true;
      this.show_industry_customer_tab = false;
    }else if(this.selectedTabIndex == 'industry_customer-reference_tool'){
      this.show_value_chain_tab = false;
      this.show_thematic_view_tab = false;
      this.show_ict_spend_tab = false;
      this.show_acc_insight_tab = false;
      this.show_social_listing_tab = false;
      this.show_customer_reference_tab = false;
      this.show_customer_strategy= false;
      this.show_industry_customer_tab = true;
  }else{
    this.show_value_chain_tab = false;
    this.show_thematic_view_tab = false;
    this.show_ict_spend_tab = false;
    this.show_acc_insight_tab = false;
    this.show_social_listing_tab = false;
    this.show_customer_reference_tab = false;
    this.show_customer_strategy= false;
    this.show_industry_customer_tab = false;

  }
}

toggleSildeTabDetails() {
  this.showCardBody = !this.showCardBody;
}
// getBannerImage(){
//   var str = banner_img.industry.replace(' ','-');
//   var newImgUrl = this.industry_summery.logo;
//   return newImgUrl;
// }

public checkIctDataFlag(flag: any):void {
  // console.log('ICT flag : ', flag);
  if(flag){
    this.ict_data_not_available_flag = true;
    this.showCardBody = false;
    this.selectedTabIndex = null;
    this.industrySectionName = null;
  }
  
}
}
