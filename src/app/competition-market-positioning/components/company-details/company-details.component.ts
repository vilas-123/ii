import { Component, ElementRef, OnInit, ViewChildren, QueryList, ViewChild } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
//import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { CompetitorNameService} from '../../../services/competitor-name.service'
//import { CompetitorNameService } from 'src/app/services/competitor-name.service';
import {trigger, transition, animate, style, state, group} from '@angular/animations';
import { CompetitorDashboardService } from '../../../competitor-dashboard/services/competitor-dashboard.service'
//import { CompetitorDashboardService } from 'src/app/competitor-dashboard/services/competitor-dashboard.service';
import { Subscription } from 'rxjs';
import {SuiModalService,SuiModal, ComponentModalConfig, ModalSize, TemplateModalConfig, ModalTemplate} from 'ng2-semantic-ui';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { V3PropensityService } from '../../../v3-propensity/services/v3-propensity.service';
// import * as $ from 'jquery';
export interface IContext {
  data:string;
}
interface IConfirmModalContext {
  title:string;
  question:string;
}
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
localData: any; 
sectionName: any;
subSectionName:any;
widgetName: any;
showNewsBlock:boolean = false;
show_market_positioning_highlights_tab: boolean = true;
show_lob_messaging_tab: boolean = false;
show_industry_messaging_tab: boolean = false;
show_customer_messaging_tab: boolean = false;
show_analyst_recognition_tab: boolean = false;
show_cxo_mapping_tab: boolean = false;
show_strategy_tab: boolean = false;
show_customer_references_tab: boolean = false;
show_emotional_marketing_value_tab: boolean = false;
show_social_listening_tab: boolean = false;
show_news_tab: boolean = false;
show_job_analytics_tab: boolean = false;
getDataSubscription : Subscription;
showLoader: boolean = true;
showLoaderEvent: boolean = true;
dataNotFound: boolean = false;
selectedTabIndex: string = null;
companySectionName:string = null;
industryValueChainData:any = [];
industryNewsData:any = [];
industryNewsFilters:any = [];
selectedIndustryNewsFilterIndex = null;
selectedIndustryNewsFilterValue = null;
categoryWiseNews:any = [];
categoryNewsKeys:any = [];
ict_data_not_available_flag:boolean = false;
companybaseFilters = [];
companyDetails:any[] = [];
name: string = '';
allNewsData: any;
allNewsData1: any;
allRateing:any;
newslist: any = [];
isSocialList=false;
  isSocialList1=false;
  isSocialList2=false;
  isSocialList3=false;
  isSocialList4=false;
  isSocialList5=false;
  isSocialList6=false;
  isSocialList7=false;
  isSocialList8=false;
  @ViewChild('modalTemplate')
    public modalTemplate:ModalTemplate<IContext, string, string>
  @ViewChild('modalTemplate2') 
    public modalTemplate2:ModalTemplate<IContext, string, string>

  commentslist: any;
  userdata: any;
 
constructor(public modalService:SuiModalService,
  private  router: Router,
  private opService: OpportunitiesService, 

  private competitorDashboardService: CompetitorDashboardService,
  private competitorNameService:CompetitorNameService,
  public common: CommonServiceService, 
  private route: ActivatedRoute, 
  private v3propensityService : V3PropensityService
) { 
  this.name = this.route.snapshot.params['name'];
}


ngOnInit() {
  
  this.setAccordianData();
  this.getcompanyDetails();
  // this.getInitialRateing();
  this.common.companyName.next(this.route.snapshot.params['name']);
  this.getRateingData();
  this.sectionName = 'Competition Market Positioning';
  this.subSectionName = "Competition Market Positioning";
  this.localData = this.common.getLocalData(0); // get localstorage 
  this.widgetName = 'Introduction';
  this.v3propensityService.sendUserActivityCMPName(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}

getDataGet1(){
  this.isSocialList1=true;
  this.widgetName = 'Introduction';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
getDataGet2(){
  this.isSocialList2=true;
  this.widgetName = 'Market Positioning Highlights';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
getDataGet3(){
  this.isSocialList3=true;
  this.widgetName = 'LOB Messaging';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
getDataGet4(){
  this.isSocialList4=true;
  this.widgetName = 'Industry Messaging';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
getDataGet5(){
  this.isSocialList5=true;
  this.widgetName = 'Customer Messaging';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
getDataGet6(){
  this.isSocialList6=true;
  this.widgetName = 'Analyst Recognition';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
getDataGet7(){
  this.isSocialList7=true;
  this.widgetName = 'CXO Mapping';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
getDataGet8(){
  this.isSocialList8=true;
  this.widgetName = 'Customer References';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
getDataGet(){
  this.isSocialList=true;
  this.widgetName = 'Social Listening';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}

getcompanyDetails(){
  
  this.competitorNameService.postcompitatorName(this.name).subscribe((data:any) => {
    this.showLoader = false;
    if(data.data.data) {
      // console.log(this.name)
      this.companyDetails= data.data.data[0];
    } else {
      console.error('Unable to fetch data!');
    }
  });
}

open(dynamicContent:string = "Example") { 
  const config = new TemplateModalConfig<IContext, string, string>(this.modalTemplate); 
  config.closeResult = "closed!";
  config.context = { data: dynamicContent };  
  this.modalService  .open(config)
      .onApprove(result => { /* approve callback */ })
      .onDeny(result => { /* deny callback */}); 
  this.getRateingData();

}

open1(dynamicContent1:string = "Example2") { 
  const config1 = new TemplateModalConfig<IContext, string, string>(this.modalTemplate2);

  config1.closeResult = "closed!";
  config1.context = { data: dynamicContent1 };

  this.modalService
  .open(config1) 
        .onApprove(result => { /* approve callback */ })
        .onDeny(result => { /* deny callback */});
}
// ngAfterViewInit() { 
//   debugger
//   $('.ui.basic.modal')
//   .modal('show')
// ;
// }
setAccordianData(){
  this.companyaccordianData = [
    {
      'company_main_title': 'Market Positioning Highlights',
      'company_main_title_key': 'market_positioning_highlights',
      'company_route_link': 'value-chain',
      'company_sub_link': [],
      'company_view_status':false,
      'company_inner_data': []
    },
    {
      'company_main_title': 'LOB Messaging',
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
      'company_main_title': 'Customer References',
      'company_main_title_key':'customer_references',
      'company_route_link':'account-insights-reports',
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
// setTabIndex(val, index, iitem) {
//   if(val == this.selectedTabIndex){
//     this.showCardBody = false;
//     this.selectedTabIndex = null;
//     this.companySectionName = null;
//   }else{
//     this.selectedTabIndex = val;
//     this.companySectionName = this.selectedTabIndex;
//     this.showCardBody = true;
//   }
//   this.setActiveTabData();
  
// }
// setActiveTabData(){
//   if (this.selectedTabIndex == 'market_positioning_highlights') {
//     this.show_market_positioning_highlights_tab = true;
//     this.show_lob_messaging_tab = false;
//     this.show_industry_messaging_tab = false;
//     this.show_customer_messaging_tab = false;
//     this.show_analyst_recognition_tab = false;
//     this.show_cxo_mapping_tab = false;
//     this.show_strategy_tab = false;
//     this.show_customer_references_tab = false;
//     this.show_emotional_marketing_value_tab = false;
//     this.show_social_listening_tab = false;
//     this.show_news_tab = false;
//     this.show_job_analytics_tab = false;
//   } else if (this.selectedTabIndex == 'lob_messaging') {
//     this.show_market_positioning_highlights_tab = false;
//     this.show_lob_messaging_tab = true;
//     this.show_industry_messaging_tab = false;
//     this.show_customer_messaging_tab = false;
//     this.show_analyst_recognition_tab = false;
//     this.show_cxo_mapping_tab = false;
//     this.show_strategy_tab = false;
//     this.show_customer_references_tab = false;
//     this.show_emotional_marketing_value_tab = false;
//     this.show_social_listening_tab = false;
//     this.show_news_tab = false;
//     this.show_job_analytics_tab = false;
//   } else if (this.selectedTabIndex == 'industry_messaging') {
//     this.show_market_positioning_highlights_tab = false;
//     this.show_lob_messaging_tab = false;
//     this.show_industry_messaging_tab = true;
//     this.show_customer_messaging_tab = false;
//     this.show_analyst_recognition_tab = false;
//     this.show_cxo_mapping_tab = false;
//     this.show_strategy_tab = false;
//     this.show_customer_references_tab = false;
//     this.show_emotional_marketing_value_tab = false;
//     this.show_social_listening_tab = false;
//     this.show_news_tab = false;
//     this.show_job_analytics_tab = false;
//   } else if (this.selectedTabIndex == 'customer_messaging') {
//     this.show_market_positioning_highlights_tab = false;
//     this.show_lob_messaging_tab = false;
//     this.show_industry_messaging_tab = false;
//     this.show_customer_messaging_tab = true;
//     this.show_analyst_recognition_tab = false;
//     this.show_cxo_mapping_tab = false;
//     this.show_strategy_tab = false;
//     this.show_customer_references_tab = false;
//     this.show_emotional_marketing_value_tab = false;
//     this.show_social_listening_tab = false;
//     this.show_news_tab = false;
//     this.show_job_analytics_tab = false;
//   } else if (this.selectedTabIndex == 'analyst_recognition') {
//     this.show_market_positioning_highlights_tab = false;
//     this.show_lob_messaging_tab = false;
//     this.show_industry_messaging_tab = false;
//     this.show_customer_messaging_tab = false;
//     this.show_analyst_recognition_tab = true;
//     this.show_cxo_mapping_tab = false;
//     this.show_strategy_tab = false;
//     this.show_customer_references_tab = false;
//     this.show_emotional_marketing_value_tab = false;
//     this.show_social_listening_tab = false;
//     this.show_news_tab = false;
//     this.show_job_analytics_tab = false;
//   } else if (this.selectedTabIndex == 'cxo_mapping') {
//       this.show_market_positioning_highlights_tab = false;
//       this.show_lob_messaging_tab = false;
//       this.show_industry_messaging_tab = false;
//       this.show_customer_messaging_tab = false;
//       this.show_analyst_recognition_tab = false;
//       this.show_cxo_mapping_tab = true;
//       this.show_strategy_tab = false;
//       this.show_customer_references_tab = false;
//       this.show_emotional_marketing_value_tab = false;
//       this.show_social_listening_tab = false;
//       this.show_news_tab = false;
//       this.show_job_analytics_tab = false;
//     } else if (this.selectedTabIndex == 'customer_references') {
//       this.show_market_positioning_highlights_tab = false;
//       this.show_lob_messaging_tab = false;
//       this.show_industry_messaging_tab = false;
//       this.show_customer_messaging_tab = false;
//       this.show_analyst_recognition_tab = false;
//       this.show_cxo_mapping_tab = false;
//       this.show_strategy_tab = false;
//       this.show_customer_references_tab = true;
//       this.show_emotional_marketing_value_tab = false;
//       this.show_social_listening_tab = false;
//       this.show_news_tab = false;
//       this.show_job_analytics_tab = false;
//     } else if (this.selectedTabIndex == 'strategy') {
//       this.show_market_positioning_highlights_tab = false;
//       this.show_lob_messaging_tab = false;
//       this.show_industry_messaging_tab = false;
//       this.show_customer_messaging_tab = false;
//       this.show_analyst_recognition_tab = false;
//       this.show_cxo_mapping_tab = false;
//       this.show_strategy_tab = true;
//       this.show_customer_references_tab = false;
//       this.show_emotional_marketing_value_tab = false;
//       this.show_social_listening_tab = false;
//       this.show_news_tab = false;
//       this.show_job_analytics_tab = false;
    
//     } else if (this.selectedTabIndex == 'emotional_marketing_value') {
//       this.show_market_positioning_highlights_tab = false;
//       this.show_lob_messaging_tab = false;
//       this.show_industry_messaging_tab = false;
//       this.show_customer_messaging_tab = false;
//       this.show_analyst_recognition_tab = false;
//       this.show_cxo_mapping_tab = false;
//       this.show_strategy_tab = false;
//       this.show_customer_references_tab = false;
//       this.show_emotional_marketing_value_tab = true;
//       this.show_social_listening_tab = false;
//       this.show_news_tab = false;
//       this.show_job_analytics_tab = false;
//     } else if (this.selectedTabIndex == 'social_listening') {
//       this.show_market_positioning_highlights_tab = false;
//       this.show_lob_messaging_tab = false;
//       this.show_industry_messaging_tab = false;
//       this.show_customer_messaging_tab = false;
//       this.show_analyst_recognition_tab = false;
//       this.show_cxo_mapping_tab = false;
//       this.show_strategy_tab = false;
//       this.show_customer_references_tab = false;
//       this.show_emotional_marketing_value_tab = false;
//       this.show_social_listening_tab = true;
//       this.show_news_tab = false;
//       this.show_job_analytics_tab = false;
      

      
//     } else if (this.selectedTabIndex == 'news') {
//       this.show_market_positioning_highlights_tab = false;
//       this.show_lob_messaging_tab = false;
//       this.show_industry_messaging_tab = false;
//       this.show_customer_messaging_tab = false;
//       this.show_analyst_recognition_tab = false;
//       this.show_cxo_mapping_tab = false;
//       this.show_strategy_tab = false;
//       this.show_customer_references_tab = false;
//       this.show_emotional_marketing_value_tab = false;
//       this.show_social_listening_tab = false;
//       this.show_news_tab = true;
//       this.show_job_analytics_tab = false;
//     } else if (this.selectedTabIndex == 'job_analytics') {
//       this.show_market_positioning_highlights_tab = false;
//       this.show_lob_messaging_tab = false;
//       this.show_industry_messaging_tab = false;
//       this.show_customer_messaging_tab = false;
//       this.show_analyst_recognition_tab = false;
//       this.show_cxo_mapping_tab = false;
//       this.show_strategy_tab = false;
//       this.show_customer_references_tab = false;
//       this.show_emotional_marketing_value_tab = false;
//       this.show_social_listening_tab = false;
//       this.show_news_tab = false;
//       this.show_job_analytics_tab = true;
//     } else {
//       this.show_market_positioning_highlights_tab = false;
//       this.show_lob_messaging_tab = false;
//       this.show_industry_messaging_tab = false;
//       this.show_customer_messaging_tab = false;
//       this.show_analyst_recognition_tab = false;
//       this.show_cxo_mapping_tab = false;
//       this.show_strategy_tab = false;
//       this.show_customer_references_tab = false;
//       this.show_emotional_marketing_value_tab = false;
//       this.show_social_listening_tab = false;
//       this.show_news_tab = false;
//       this.show_job_analytics_tab = false;
//     }
// }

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
    this.companySectionName = null;
  }
  
}
// ---------------------------------------------------
getData(){  
  var newsfData = {
    "company_name": this.name ,  
    "timestamp": new Date().getTime(),  
    'flag':true,
  };
  this.competitorDashboardService.sendNewsRequest(newsfData);
   //to get get RecentDevelopment Data
   this.getDataSubscription = this.competitorDashboardService.getNewsData().subscribe((msg:any)  => {  
    if(!this.common.isEmpty(msg)
      && !this.common.isEmpty(msg.recent_development_data)
      && !this.common.isEmpty(msg.recent_development_data.company_data)
      && !this.common.isEmpty(msg.recent_development_data.company_data.widget_data)) {
        this.allNewsData = msg.recent_development_data.company_data; 
        this.allNewsData1 = msg.recent_development_data;
        this.newslist =  msg.recent_development_data.company_data.widget_data;
        this.showNewsBlock = true;
      } else {
        // this.newHasData = true;
        this.showNewsBlock = true;
      }

  })
  this.widgetName = 'News';
  this.sectionName = 'Competition Market Positioning';
  this.v3propensityService.sendCompanyDetailsInnerPageActivity(this.common.accountId, this.route.snapshot.params['name'], this.localData.email, this.localData.username, this.sectionName , this.subSectionName, this.widgetName, []);
}
backCmp(){  
  this.router.navigate(['/competition-market-positioning']);
}
modal(){

}

isClosable:boolean=false;

getRateingData(){   

  var rateData = {"initial_call": 'False',"write_mode":'False',"company_name": this.name} 
  this.competitorDashboardService.sendRatingRequest(rateData); 
   this.getDataSubscription = this.competitorDashboardService.getRatingData().subscribe((msg:any)  => {  
    // console.log(JSON.stringify(msg) + "rating data")
    if(!this.common.isEmpty(msg)
      && !this.common.isEmpty(msg.data)) {
        this.allRateing = msg.data;  
        this.commentslist =  msg.data[0].comments;
        // this.isClosable = true;
      } else {
        // this.newHasData = true;
        // this.isClosable = true;
      }
// console.log(this.commentslist);
// this.selectedValueView = this.commentslist[0].rating
// for  (let i = 0; i < this.commentslist.length; i++) {
//  this.selectedValue =this.commentslist[i].rating;
// }
// console.log(this.selectedValue);

  })
  
  this.opService.checkLoginAndUser();

  return this.opService.getLoginAndUser().subscribe((msg1:any)  => { 
     this.userdata = msg1.username;
          if (msg1['login']) {
                this.common.setLocalData(msg1, 0); 
              return true;
          } else {
                this.common.delLocalData(0); 
          }
          return false;
      }
    )
}

// starsview: number[] = [1, 2, 3, 4, 5];
// selectedValueView: number;
// countStar1(stare) {
//   debugger
//   this.selectedValueView = stare;
//   console.log('Value of star', stare);
// }
stars: number[] = [1, 2, 3, 4, 5];
selectedValue: number;
countStar(star) {
  this.selectedValue = star;
  // console.log('Value of star', star);
  this.isLoad =true;

}
comments:any='';
isLoad=false;
onValueChange(event: Event): void { 
  const value = (event.target as any).value;
  this.comments = value;
  this.isLoad =true;
} 
sendRateingData(){  
   
  let currentDate=new Date(); // 2020-04-17T17:19:19.831Z
// console.log(currentDate.getTime()) //1587143959831
  var rateData = {"initial_call": 'False',"write_mode":"True",'company_name': this.name, 'user_name': this.userdata, 'user_comment': this.comments, 'user_rating': this.selectedValue, 'time_stamp': currentDate.getTime()};
  // {
  //   "company_name": this.name ,  
  //   "timestamp": new Date().getTime(),  
  //   'flag':true,
  // };
  this.competitorDashboardService.sendRatingRequest(rateData);
   //to get get RecentDevelopment Data
   this.getDataSubscription = this.competitorDashboardService.getRatingData().subscribe((msg:any)  => {   
    // console.log(JSON.stringify(msg) + "rating data")
    if(!this.common.isEmpty(msg)
      && !this.common.isEmpty(msg.data)) {
        this.allRateing = msg.data;  
        this.commentslist =  msg.data.comments;
        // this.showNewsBlock = true;
        this.isClosable = true;

      } else {
        // this.newHasData = true;
        this.isClosable = false; 
      }
// console.log(this.allRateing);
// console.log(this.commentslist);

  })
}
}
export class ConfirmModalComponent {
  constructor(public modal:SuiModal<IConfirmModalContext, void, void>) {}
}
export class ConfirmModal extends ComponentModalConfig<IConfirmModalContext, void, void> {
  constructor(title:string, question:string, size = ModalSize.Small) {
      super(ConfirmModalComponent, { title, question });

      this.isClosable = false;
      this.transitionDuration = 200;
      this.size = size;
  }
}
