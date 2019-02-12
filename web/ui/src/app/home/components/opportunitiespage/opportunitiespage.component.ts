import { Component, OnInit, SimpleChanges } from '@angular/core';
import { ActivatedRoute, Params } from '@angular/router';
import { Location } from '@angular/common';
import { CompanyDetailsService } from '../../../company-details/services/company-details.service';
import { Subscription } from 'rxjs';
import { FormControl, NgForm } from '@angular/forms';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { Router } from '@angular/router';
import { RecommendationService } from '../../../shared/services/recommendation/recommendation.service';
import { ViewChild } from '@angular/core';
import { ElementRef } from '@angular/core';
import { ScrollToService } from 'ng2-scroll-to-el';
import { OpportunitiesService } from '../../../shared/services/opportunities-service/opportunities.service';

@Component({
  selector: 'app-opportunitiespage',
  templateUrl: './opportunitiespage.component.html',
  styleUrls: ['./opportunitiespage.component.css']
})



export class OpportunitiespageComponent implements OnInit {

  weeklyHasData: boolean = false;
  accId = 0;
  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;

  opSubscription: Subscription;

  allNewsData = <any>{};
  newslist: any = [];
  bid_category: any;
  product_lob: any;
  region: any;
  owner_name: any;
  total_mrc: any;
  stage_name: any;
  insights_total_count: any;
  insights_total_mrc: any;
  insights_user_opportunities_count: any;
  insights_user_opportunities_mrc: any;
  company_id: any;
  opportunity_id: any;
  contractStatement: any;
  contactStatement: any;
  logo_path: any;
  total_revenue: any;
  excel_link: any;
  commonLength: number = 4;

  newHasData: boolean = false;
  commonHasData: boolean = false;

  selectOppHasData: boolean = false;
  productHasData: boolean = false;
  totaloppHasData: boolean = false;
  chaseoppHasData: boolean = false;
  contactsHasData: boolean = false;
  contractHasData: boolean = false;
  ICPHasData: boolean = false;
  analystHasData: boolean = false;
  convPointHasData: boolean = false;
  competitorsHasData: boolean = false;
  RevenueHasData: boolean = false;
  revenueHasData: boolean = false;
  stepHasData: boolean = false;
  productsHasData: boolean = false;
  casestudiesHasData: boolean = false;
  ICTHasData: boolean = false;
  contractsinfoHasData: boolean = false;
  relationshipTagHasData: boolean = false;
  competitorsDataHasData: boolean = false;

  ict_data: any
  products: any[];
  opportunitiesArr: any = [];
  stepArr: any = [];
  showstep = false;
  stepClassArr: any = [];
  stepClassObj: any = {};
  chaseArr: any = []
  contacts_list: any = [];
  revenue_analysis: any = [];
  RevenueKeyArr: any = [];
  RevenueVallArr: any = [];
  intentChart: any = {};
  toolTipstyleOBJ: object;
  totalContacts: any;
  btnLoader: boolean = false;
  LOBArr: any = [];

  case_studies: any = [];
  icp_data: any;
  contracts_info_data: any;
  contractHeadings: any = {};
  contractRows: any = {};
  contractsKeySelected: any;

  contractsKey: any = [];
  hotTipArr: any = [];
  hotTipClickArr: any = [];
  relationshipData: any;
  relationshipHasData: boolean;
  relationshipDataTable: any;
  relationshipHeadArr: any[];
  pannelClass: any = [];
  relationshipInsightsArr: any[];
  mapData: any = {};
  shoeRelationpop: boolean = false;
  activeIndex = 0;

  SoftwareInstall: boolean = false;
  ICTContracts: boolean = false;
  vendorData: any;
  activeProductCategory = "Product-button-list active ui button";
  deactiveProductCategory = "Product-button-list unactive ui button";

  deactivateCategoryArr = [];
  hidevender: boolean = true;
  hidecontractict: boolean = true;

  recommendationData = {};
  opportunityId = 0;
  toRequestSentDataArr = [];

  userType = "";
  email = "";
  username = "";
  starpath: any;
  filter: any;


  competitorsProductsArr = [];
  productObj = <any>{};
  classForCompany = "Product-button-list ui button";
  classForActiveCompany = "Product-button-list active ui button";
  compatitorsData = [];
  compatitorCompaniesArr = [];
  compatitorKeyArr = [];
  firstCompatitor = <any>{};
  secondCompatitor = <any>{};
  activeCompatitorCompany = <any>{};
  competitorsDataObj = <any>{};
  selectedOption = "";
  gertnerReports = [];
  competitorsList = <any>{};
  showClearVendor = false;
  store_icon: any = "assets/images/store-icon.png"
  new_req_data: void;
  newDataReqArr: any = [];
  detailed_view: boolean = false;
  market_movements_questions: boolean = false;
  region_question: boolean = false;
  detailed_view_statement: any;
  market_movements_questions_statement: any;
  region_question_statement: any;
  market_movements_questions_data: any;
  region_question_data: any;
  haspdf: boolean = false;
  tabName: string = "";
  sourceFlag: string = "";
  emailerId: string = "";
  detailed_view_panel: boolean = false;
  market_movements_questions_panel: boolean = false;
  pdfdata: any = {};
  pdflayout: boolean = false;
  region_question_panel: boolean = false;

  hideFrom = false;
  showFromMsg = false;
  popuntime: any;
  SaveType: boolean = true;

  page: number;
  totalPages: number;
  isLoaded: boolean = false;
  path: string;
  pdfloader: boolean = true;
  interval: any;

  // added for open div by url
  @ViewChild('contactsTag') contactsTag: ElementRef;
  @ViewChild('contracts_info_dataTag') contracts_info_dataTag: ElementRef;
  @ViewChild('newstag') newstag: ElementRef;
  @ViewChild('casestudiesTag') casestudiesTag: ElementRef;
  @ViewChild('weeklyTag') weeklyTag: ElementRef;
  @ViewChild('relationshipTagTag') relationshipTagTag: ElementRef;
  @ViewChild('icptag') icptag: ElementRef;
  @ViewChild('competitorTag') competitorTag: ElementRef;
  showLOBmsg: boolean = false

  selectedName = "";
  opportunitiesNamesArr = <any>[];
  opportunitiesIdsArr = <any>{};

  loaderMsg = "";
  loadOppMsg = "Analyzing and Setting best opportunity as default...";
  loadLobMsg = "Loading opportunity data as per the selected LOB...";
  oppchangeMsg = "Fetching data for this opportunity...";

  isClicked = [];
  selectedOption_venders: any = 'All';
  feedbackPopup = false;

  feedbackData: any = [
    { name: 'News', key: 'recent_news', rating: '', comment: '' },
    { name: 'Chase Content', key: 'chase_content', rating: '', comment: '' },
    { name: 'Contacts', key: 'contacts', rating: '', comment: '' },
    { name: 'Weekly Intent Chart', key: 'blended_intent', rating: '', comment: '' },
    { name: 'Case Studies', key: 'case_studies', rating: '', comment: '' },
    { name: 'Products With Potential to Sell', key: 'predictive_data', rating: '', comment: '' },
    { name: 'ICT Expense', key: 'ict_data', rating: '', comment: '' },
    { name: 'Relationship analysis', key: 'relationship_analysis', rating: '', comment: '' },
    { name: 'Vendor Landscape', key: 'vendor_data', rating: '', comment: '' },
    { name: 'Competitor Analysis', key: 'competitors_data', rating: '', comment: '' },
  ]

  sendFeedBackArr = [];
  ask_feedback: boolean = true;
  clearTime: any;
  PData: any;
  currentId: string;
  currentOopId: any;
  urloppId: string;



  constructor(private route: ActivatedRoute,
    private companyDetailsService: CompanyDetailsService,
    private common: CommonServiceService,
    private router: Router,
    private recommendationService: RecommendationService,
    private scrollService: ScrollToService,
    private opService: OpportunitiesService,
    private location: Location

  ) {

  }

  LOBchanged(value) {
    this.loaderMsg = this.loadLobMsg;
    this.commonHasData = true;
    this.product_lob = value;
    this.getAllData(value);
  }

  ngOnInit() {
    this.starpath = 'assets/images/star-icon.png';
    this.filter = 'assets/images/filter.svg';
    let localData = <any>{};
    localData = this.common.getLocalData(0);

    this.userType = localData.usertype;
    this.email = localData.email;
    this.username = localData.username;

    this.loaderMsg = this.loadOppMsg;
    this.commonHasData = true;
    this.setDefaultClasses();
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if (this.winWT <= 768) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }


    this.classAddRemovefun('segment', 'add');
    //get routing parameters
    this.route.params.subscribe((params: Params) => {
      if (params['accId'] && params['oppId']) {
        this.tabName = this.route.snapshot.queryParamMap.get("tabname");
        this.sourceFlag = this.route.snapshot.queryParamMap.get("source") ? this.route.snapshot.queryParamMap.get("source") : "web";
        this.emailerId = this.route.snapshot.queryParamMap.get("emailerId") ? this.route.snapshot.queryParamMap.get("emailerId") : "";
        this.accId = params['accId'];
        this.opportunityId = params['oppId'];

        console.log("=========================", this.route.snapshot);
        this.getAllData();

        if (this.common.isEmpty(this.tabName)) {
          this.sendTrackStatus("");
        }

      }
    });
  }

  // add turl in main url for link identifications
  setTurlInParam() {
    if (!this.route.snapshot.queryParamMap.get("tUrl")) {
      let orgUrl = this.router.routerState.snapshot.url;
      this.router.navigate([], { queryParams: { tUrl: window.location.href }, queryParamsHandling: 'merge' });
    }
  }
  getAllData(selectedLob = "") {
    this.allNewsData = {};

    this.recommendationData['predictive_data'] = {};
    this.recommendationData['predictive_data']['recommendations'] = [];
    this.recommendationData['predictive_data']['recommendations_length'] = 0;

    this.recommendationData['contacts'] = {};
    this.recommendationData['contacts']['recommendations'] = [];
    this.recommendationData['contacts']['recommendations_length'] = 0;

    this.recommendationData['relationship_analysis'] = {};
    this.recommendationData['relationship_analysis']['recommendations'] = [];
    this.recommendationData['relationship_analysis']['recommendations_length'] = 0;

    this.recommendationData['vendor_data'] = {};
    this.recommendationData['vendor_data']['recommendations'] = [];
    this.recommendationData['vendor_data']['recommendations_length'] = 0;

    this.recommendationData['contracts_info'] = {};
    this.recommendationData['contracts_info']['recommendations'] = [];
    this.recommendationData['contracts_info']['recommendations_length'] = 0;

    this.recommendationData['competitors_data'] = {};
    this.recommendationData['competitors_data']['recommendations'] = [];
    this.recommendationData['competitors_data']['recommendations_length'] = 0;

    this.recommendationData['case_studies'] = {};
    this.recommendationData['case_studies']['recommendations'] = [];
    this.recommendationData['case_studies']['recommendations_length'] = 0;


    this.allNewsData['analyst_recommendations'] = [];
    this.allNewsData['recommendations_length'] = 0;
    
    this.intentChart['analyst_recommendations'] = [];
    this.intentChart['recommendations_length'] = 0;


    this.allNewsData['opportunity_id'] = this.opportunityId;
    this.intentChart['opportunity_id'] = this.opportunityId;

    if (this.opSubscription) {
      this.opSubscription.unsubscribe();
    }

    //send init
    this.companyDetailsService.sendInit({ "query": "", "account_id": this.accId, "opportunity_flag": true, "opportunity_id": this.opportunityId, "selected_lob": selectedLob });

    this.opSubscription = this.companyDetailsService.getOpportunities().subscribe((data: any) => {

      let msg = Object.assign({}, data);
      console.log("msgggggg", msg);

      // to get opportunity data
      if (!this.common.isEmpty(msg) && !this.common.isEmpty(msg.opportunity_data)) {

        // set opp id
        let dataId = '"' + msg.opportunity_data.opportunity_id + '"';

        this.route.params.subscribe(
          (params: Params) => {
          if(params['oppId']){
            this.currentOopId = '"' + params['oppId'] + '"';
          }else{
            this.currentOopId = localStorage.opp_id;
          }
        });

        let status = this.currentOopId == dataId;
        // check the opp status

        if (status) {
          console.log('yes in')

          this.common.opportunityPageDataStatus = [];
          this.common.opportunityId = "";
          this.commonHasData = false;
          this.resetAllValue();

          this.ask_feedback = msg.opportunity_data.ask_feedback;

          this.clearTime = setTimeout(() => {
            this.feedbackPopup = true;
            this.hideFrom = false;
            this.showFromMsg = false;
            console.log('this.feedbackPopup', this.feedbackPopup, 'this.ask_feedback', this.ask_feedback);
          }, 60000);

          // to get logo and company id
          if (!this.common.isEmpty(msg.opportunity_data.logo_path)) {
            this.logo_path = msg.opportunity_data.logo_path;
            this.company_id = msg.opportunity_data.account_id;
          }

          // to get opportunities data list
          if (!this.common.isEmpty(msg.opportunity_data.opportunities_list)) {
            this.opportunitiesArr = msg.opportunity_data.opportunities_list;

            if (this.opportunitiesArr) {
              this.opportunitiesArr.forEach(element => {
                this.opportunitiesNamesArr.push(element.opportunity_name);

                if (this.opportunityId == element.opportunity_id) {
                  this.selectedName = element.opportunity_name;
                }

                this.opportunitiesIdsArr[element.opportunity_id] = element.opportunity_name;
              });
            }

            this.selectOppHasData = true;
          }

          // to get bid_category data
          if (!this.common.isEmpty(msg.opportunity_data.bid_category)) {
            this.bid_category = msg.opportunity_data.bid_category;
          }
          // to get LOB Data
          if (!this.common.isEmpty(msg.opportunity_data.updated_lob)) {
            this.product_lob = msg.opportunity_data.updated_lob;
            this.LOBArr = msg.opportunity_data.lob_names;
            if (this.LOBArr.length > 1) {
              setTimeout(() => {
                this.showLOBmsg = true;
              }, 3000)
              setTimeout(() => {
                this.showLOBmsg = false;
              }, 10000)
            }
          }
          // to get Region data
          if (!this.common.isEmpty(msg.opportunity_data.region)) {
            this.region = msg.opportunity_data.region;
          }
          // to get Owner Name data
          if (!this.common.isEmpty(msg.opportunity_data.owner_name)) {
            this.owner_name = msg.opportunity_data.owner_name;
          }
          // to get Total MRC data
          if (!this.common.isEmpty(msg.opportunity_data.total_mrc)) {
            this.total_mrc = msg.opportunity_data.total_mrc;
          } else {
            this.total_mrc = 0;
          }
          // to get Stage Name data
          if (!this.common.isEmpty(msg.opportunity_data.stage_name)) {
            this.stage_name = msg.opportunity_data.stage_name;
            setTimeout(() => {
              this.setStepFinder(this.stage_name);
            }, 1000);
          } else {
            this.stepHasData = true;
          }
          // to get opportunity Id data
          if (!this.common.isEmpty(msg.opportunity_data.opportunity_id)) {
            this.opportunity_id = msg.opportunity_data.opportunity_id;
            this.common.opportunityId = msg.opportunity_data.opportunity_id;
          }
          // to get Insights data
          if (!this.common.isEmpty(msg.opportunity_data.insights)) {
            this.insights_total_count = msg.opportunity_data.insights.total_count;
            this.insights_total_mrc = msg.opportunity_data.insights.total_mrc;
            this.insights_user_opportunities_count = msg.opportunity_data.insights.user_opportunities_count;
            this.insights_user_opportunities_mrc = msg.opportunity_data.insights.user_opportunities_mrc;
          } else {
            this.totaloppHasData = true;
          }
          // to get Recent News data
          if (!this.common.isEmpty(msg.opportunity_data.recent_news)
            && !this.common.isEmpty(msg.opportunity_data.recent_news.recent_development_data)
            && !this.common.isEmpty(msg.opportunity_data.recent_news.recent_development_data.company_data)) {
            this.allNewsData = msg.opportunity_data.recent_news.recent_development_data.company_data.data;
            // console.log('allNewsData',this.allNewsData)
            this.newslist = msg.opportunity_data.recent_news.recent_development_data.company_data.widget_data;
            this.setDataStatus("Recent news");

            //set recommendations
            this.allNewsData['analyst_recommendations'] = [];

            if (!this.common.isEmpty(msg.opportunity_data.recent_news['analyst_recommendations'])) {
              //set hottip for news
              this.addToHottip(msg.opportunity_data.recent_news['analyst_recommendations']);
              this.allNewsData['analyst_recommendations'] = msg.opportunity_data.recent_news['analyst_recommendations'];
              this.allNewsData['recommendations_length'] = msg.opportunity_data.recent_news['analyst_recommendations'].length;
            }

            this.allNewsData['opportunity_id'] = this.opportunityId;

          } else {
            this.newHasData = true;
            this.toRequestSentDataArrFun({ name: 'News', key: 'recent_news' });
          }
          // to get Chase data
          if (!this.common.isEmpty(msg.opportunity_data.chase_content)) {
            this.chaseArr = msg.opportunity_data.chase_content
            this.setDataStatus("Chase content");
            this.chaseoppHasData = false;
          } else {
            this.chaseoppHasData = true;
            this.toRequestSentDataArrFun({ name: 'Chase Content', key: 'chase_content' });
          }

          // to get Contracts data
          // if(!this.common.isEmpty(msg.opportunity_data.contracts_renewal)){
          //   this.contractStatement = msg.opportunity_data.contracts_renewal.statement
          //   this.hotTipArr.push(this.contractStatement);
          //   this.hotTipClickArr.push({});
          //   this.contractHasData = false;
          // } else {
          //   this.contractHasData = true;
          //   // this.toRequestSentDataArrFun('Contracts');
          // }

          // to get contacts data

          if (!this.common.isEmpty(msg.opportunity_data.contacts)) {
            // let excel_path = "samplepath.pdf"
            this.contactStatement = msg.opportunity_data.contacts.statement
            this.contacts_list = msg.opportunity_data.contacts.contacts_list;
            this.totalContacts = msg.opportunity_data.contacts.count;
            this.excel_link = msg.opportunity_data.contacts.excel_path;

            //show recommendation

            this.recommendationData['contacts'] = this.createRecommendations("contacts", msg.opportunity_data.contacts);

            // console.log('dcswdcscfsdfsd',this.totalContacts)
            this.setDataStatus("Contact");

          } else {
            this.contactsHasData = true;
            this.toRequestSentDataArrFun({ name: 'Contacts', key: 'contacts' });
          }
          // // to get Revenue Analysis data
          // if(!this.common.isEmpty(msg.opportunity_data.revenue_analysis)){
          //   this.total_revenue = msg.opportunity_data.revenue_analysis['Total Revenue'];
          //   this.createRevenueList(msg.opportunity_data.revenue_analysis);
          //   console.log('revenue_analysis==============',msg.opportunity_data.revenue_analysis)
          // } else {
          //   this.revenueHasData = true;
          //   this.toRequestSentDataArrFun({name:'Contacts',key:'contacts'});
          // }
          // to get Intent chart data
          if (!this.common.isEmpty(msg.opportunity_data.blended_intent)
            && (!this.common.isEmpty(msg.opportunity_data.blended_intent.analyst_recommendations)
              || !this.common.isEmpty(msg.opportunity_data.blended_intent.intent_data))) {

            this.intentChart = Object.assign({}, msg.opportunity_data.blended_intent);
            this.weeklyHasData = false;
            this.setDataStatus("Intent");

            //get analyst recommendations
            this.intentChart['analyst_recommendations'] = [];

            console.log("blended_intent_recomm", msg.opportunity_data.blended_intent);
            if (!this.common.isEmpty(msg.opportunity_data.blended_intent['analyst_recommendations'])) {
              //set hottip for news
              this.addToHottip(msg.opportunity_data.blended_intent['analyst_recommendations']);

              this.intentChart['analyst_recommendations'] = msg.opportunity_data.blended_intent['analyst_recommendations'];
              this.intentChart['recommendations_length'] = msg.opportunity_data.blended_intent['analyst_recommendations'].length;
            }

            this.intentChart['opportunity_id'] = this.opportunityId;

          } else {
            this.weeklyHasData = true;
            this.toRequestSentDataArrFun({ name: 'Weekly Intent Chart', key: 'blended_intent' });
          }
          // to get products list data
          if (!this.common.isEmpty(msg.opportunity_data.product_names)) {
            this.products = msg.opportunity_data.product_names;
            this.productsHasData = false;
            this.setDataStatus("Products");
          } else {
            this.productsHasData = true;
          }
          // to get case_studies data
          if (!this.common.isEmpty(msg.opportunity_data.case_studies) && !this.common.isEmpty(msg.opportunity_data.case_studies.case_links)) {
            console.log("case sudies==>", msg.opportunity_data.case_studies.case_links);

            this.case_studies = msg.opportunity_data.case_studies.case_links;
            this.casestudiesHasData = false;

            //show recommendation
            this.recommendationData['case_studies'] = this.createRecommendations("case_studies", msg.opportunity_data.case_studies);

            this.setDataStatus("Case Studies");

          } else {
            this.casestudiesHasData = true;
            this.toRequestSentDataArrFun({ name: 'Case Studies', key: 'case_studies' });
          }
          // to get ICP data
          if (!this.common.isEmpty(msg.opportunity_data.predictive_data) && !this.common.isEmpty(msg.opportunity_data.predictive_data['product_list'])) {
            this.icp_data = msg.opportunity_data.predictive_data['product_list'];
            this.ICPHasData = false;
 
            //show recommendation
            this.recommendationData['predictive_data'] = this.createRecommendations("predictive_data", msg.opportunity_data.predictive_data);

            this.setDataStatus("Products With Potential to Sell");

          } else {
            this.ICPHasData = true;
            this.toRequestSentDataArrFun({ name: 'Products With Potential to Sell', key: 'predictive_data' });
          }
          // to get ict_data data
          if (!this.common.isEmpty(msg.opportunity_data.ict_data) && !this.common.isEmpty(msg.opportunity_data.ict_data.statement)) {
            this.ict_data = msg.opportunity_data.ict_data;
            if (!this.common.isEmpty(msg.opportunity_data.ict_data.statement)) {
              // this.hotTipArr.push({'statement': msg.opportunity_data.ict_data.statement,'tagName': ''});
              this.hotTipArr.push(msg.opportunity_data.ict_data.statement);
              this.hotTipClickArr.push({});
            }
            if (!this.common.isEmpty(msg.opportunity_data.ict_data.statement_predictive)) {
              this.hotTipArr.push(msg.opportunity_data.ict_data.statement_predictive);
              this.hotTipClickArr.push({});
            }
            this.setDataStatus("ICT");
            this.ICTHasData = false;
          } else {
            this.ICTHasData = true;
            this.toRequestSentDataArrFun({ name: 'ICT Expense', key: 'ict_data' });
          }

          // to get contracts data
          if (!this.common.isEmpty(msg.opportunity_data.contracts_info)
            && (!this.common.isEmpty(msg.opportunity_data.contracts_info.iot_deployment) || !this.common.isEmpty(msg.opportunity_data.contracts_info.contracts))) {
            this.contracts_info_data = msg.opportunity_data.contracts_info;
            this.createContractTable(this.contracts_info_data);
            console.log('contracts_info_data ===========', this.contracts_info_data);
            this.setDataStatus("Contracts");
            this.hidecontractict = false;
            this.contractsinfoHasData = false;

            //show recommendation
            this.recommendationData['contracts_info'] = this.createRecommendations("contracts_info", msg.opportunity_data.contracts_info);

            this.common.contractsInfoRecommendations = this.recommendationData['contracts_info']['recommendaions'];

          } else {
            this.contractsinfoHasData = true;
            this.hidecontractict = true;
            this.toRequestSentDataArrFun({ name: 'ICT Contracts', key: 'contracts_info' });
          }

          // to get geo map data
          if (!this.common.isEmpty(msg.opportunity_data.relationship_analysis)
            && (!this.common.isEmpty(msg.opportunity_data.relationship_analysis.feasible_product_locations)
              || !this.common.isEmpty(msg.opportunity_data.relationship_analysis.inventory_data)
              || !this.common.isEmpty(msg.opportunity_data.relationship_analysis.pop_info)
              || !this.common.isEmpty(msg.opportunity_data.relationship_analysis.similar_companies))) {

            // console.log('relationshipData',msg.opportunity_data.relationship_analysis);
            this.relationshipData = msg.opportunity_data.relationship_analysis;
            this.relationshipDataTable = this.relationshipData.products_sold_data;
            this.initRelationshipData(this.relationshipData);

            this.setDataStatus("Relationship analysis");

            this.relationshipHasData = false;
          } else {
            this.relationshipHasData = true;
            this.toRequestSentDataArrFun({ name: 'Relationship analysis', key: 'relationship_analysis' });
          }

          //show recommendaions
          if (!this.common.isEmpty(msg.opportunity_data.relationship_analysis)) {
            //show recommendation
            this.recommendationData['relationship_analysis'] = this.createRecommendations("relationship_analysis", msg.opportunity_data.relationship_analysis);

          }

          // to get vendor_data data
          this.recommendationData['vendor_data'] = {};
          if (!this.common.isEmpty(msg.opportunity_data.vendor_data)) {
            this.vendorData = msg.opportunity_data.vendor_data;
            this.setVendorData(this.vendorData, false);

            //show recommendation
            this.recommendationData['vendor_data'] = this.createRecommendations("vendor_data", msg.opportunity_data.vendor_data);

            this.common.vendorRecommendations = this.recommendationData['vendor_data']['recommendaions'];

            this.setDataStatus("Vendor landscape");
            this.contractsinfoHasData = false;
            this.hidevender = false;
          } else {
            this.contractsinfoHasData = true;
            this.hidevender = true
            this.toRequestSentDataArrFun({ name: 'Vendor Landscape', key: 'vendor_data' });
          }

          //to get competitors data
          if (!this.common.isEmpty(msg.opportunity_data.competitors_data)) {

            this.competitorsDataObj = msg.opportunity_data.competitors_data;

            if (!this.common.isEmpty(msg.opportunity_data.competitors_data.detailed_view)) {
              this.detailed_view_statement = msg.opportunity_data.competitors_data.detailed_view.heading;
              // create productObj
              for (let key in this.competitorsDataObj.detailed_view.data) {
                this.productObj[key] = this.competitorsDataObj.detailed_view.data[key];
              }


              //create product array
              if (!this.common.isEmpty(this.productObj)) {
                this.createCompetitorProducts(); // to create competitors products data
              }

              this.detailed_view = true;
            } else {
              this.detailed_view = false;
            }

            if (!this.common.isEmpty(msg.opportunity_data.competitors_data.market_movements_questions)) {
              this.market_movements_questions_statement = msg.opportunity_data.competitors_data.market_movements_questions.heading;
              this.market_movements_questions_data = msg.opportunity_data.competitors_data.market_movements_questions.data;
              this.market_movements_questions = true;
            }
            else {
              this.market_movements_questions = false;
            }

            if (!this.common.isEmpty(msg.opportunity_data.competitors_data.region_question)) {
              this.region_question_statement = msg.opportunity_data.competitors_data.region_question.heading;
              this.region_question_data = msg.opportunity_data.competitors_data.region_question;
              this.region_question = true;
            } else {
              this.region_question = false;
            }

            this.setDataStatus("Competitor Analysis");
            this.competitorsDataHasData = false;


            this.competitorsList = {};
            //competitors list
            if (!this.common.isEmpty(this.competitorsDataObj.competitors_list)) {
              this.competitorsList['data'] = this.competitorsDataObj.competitors_list;
            }

            this.competitorsList['opportunity_id'] = this.opportunityId;
            // this.competitorsList['product'] = this.selectedOption;
            //create recommendations
            //show recommendation
            this.recommendationData['competitors_data'] = this.createRecommendations("competitors_data", msg.opportunity_data.competitors_data);

          } else {
            this.competitorsDataHasData = true;
            this.toRequestSentDataArrFun({ name: 'Competitor Analysis', key: 'competitors_data' });
          }


          //show data_requests
          if (!this.common.isEmpty(msg)
            && !this.common.isEmpty(msg.opportunity_data)
            && !this.common.isEmpty(msg.opportunity_data.data_requests)) {
            //show data_requests
            // console.log('show data_requests',msg.opportunity_data.data_requests);
            this.data_requests(msg.opportunity_data.data_requests);
          } else {
            this.data_requests(null);
          }

          this.setDefaultTab();
        }else{
          console.log('not in');
        }
      }
    });

  }


  closePopUp() {
    let SendData = { 'feedback_close': true, "account_id": this.accId, "opportunity_id": this.opportunityId };
    this.companyDetailsService.sendFeedBackFromData(SendData);
    this.feedbackPopup = false;
  }

  callInput(f) {
    this.checkInputVall(f);
  }

  checkInputVall(f: NgForm) {
    console.log('f', f.value)
    for (let index = 0; index < this.feedbackData.length; index++) {
      const element = f.value["value_" + this.feedbackData[index].key];
      const element1 = f.value["rating_" + this.feedbackData[index].key];
      if ((element != "") || (element1 > 0)) {
        this.SaveType = false;
        console.log(' if f', f.value)
        return;
      } else {
        this.SaveType = true;
        console.log('esle f', f.value)
      }
    }
  }


  onSubmit(f: NgForm) {
    console.log('==========>', f);
    this.sendFeedBackArr = [];
    for (let index = 0; index < this.feedbackData.length; index++) {
      const element = f.value["value_" + this.feedbackData[index].key];
      const element1 = f.value["rating_" + this.feedbackData[index].key];
      if (element1 == '') {
        this.sendFeedBackArr.push({ key: this.feedbackData[index].key, rating: 0, comment: element })
      } else {
        this.sendFeedBackArr.push({ key: this.feedbackData[index].key, rating: element1, comment: element })
      }
    }
    let SendData = { 'feedback_data': this.sendFeedBackArr, "account_id": this.accId, "opportunity_id": this.opportunityId }
    this.companyDetailsService.sendFeedBackFromData(SendData);
    f.reset();
    this.hideFrom = true;
    this.showFromMsg = true;
    setTimeout(() => {
      this.feedbackPopup = false;
    }, 3000);
  }


  openpdf(tag) {
    this.haspdf = true;
    this.sendTrackStatus(tag)
  }

  openPanel(type) {
    if (type == 'detailed_view') {
      this.detailed_view_panel = true;
      this.market_movements_questions_panel = false;
      this.region_question_panel = false;
    }
    if (type == 'market_movements_questions') {
      this.detailed_view_panel = false;
      this.market_movements_questions_panel = true;
      this.region_question_panel = false;
    }
    if (type == 'region_question') {
      this.region_question_panel = true;
      this.market_movements_questions_panel = false;
      this.detailed_view_panel = false;
    }
  }

  closepdf() {
    this.haspdf = false;
    this.detailed_view_panel = false;
    this.market_movements_questions_panel = false;
  }

  setQustion(path, page_num, index = -1) {
    this.haspdf = true;
    if (index != -1) {
      this.isClicked = [];
      this.isClicked[index] = true;
    }
    this.pdfdata = {};
    this.pdflayout = true;
    this.pdfdata = { 'path': path, 'page_num': page_num };
    // console.log('pdfdata: ', this.pdfdata);
    this.pfdCall(this.pdfdata);
    // window.scrollBy(0, 300);
  }

  closeQustion() {
    this.pdflayout = false;
    this.pdfdata = {}
  }

  closeLOBpopUp() {
    this.showLOBmsg = false;
  }

  pfdCall(PData) {
    this.path = '../../' + PData.path;
    console.log('pfdCall funn call');
    this.PData = PData;
    // this.path = 'assets/CI_Scan_Live.pdf';
    this.isLoaded = true;
    this.page = PData.page_num;

  }

  afterLoadComplete(pdfData: any) {
    console.log('pdfData',pdfData)
    this.totalPages = pdfData.numPages;
    this.isLoaded = true;
    setTimeout(() => {
      this.page = this.PData.page_num;
      // console.log('timeeeeeeeeeeeeeeee');
      this.pdfloader =  false;
    }, 1000);
  }


  nextPage() {
    this.page++;
  }

  prevPage() {
    this.page--;
  }

  NumberNotFound(val: any) {
    console.log('call',val)
    if (val > this.totalPages) {
      alert('page not found');
      console.log('call2',val)
      this.page = this.totalPages;
    }
  }




  public setDefaultTab() {
    switch (this.tabName) {
      case "newstag":
        if (!this.newHasData) {
          this.expandanim(this.newstag.nativeElement, 'open', this.tabName);
        }
        break;
      case "contactsTag":
        if (!this.contactsHasData) {
          this.expandanim(this.contactsTag.nativeElement, 'open', this.tabName);
        }
        break;
      case "weeklyTag":
        if (!this.weeklyHasData) {
          this.expandanim(this.weeklyTag.nativeElement, 'open', this.tabName);
        }
        break;
      case "casestudiesTag":
        if (!this.casestudiesHasData) {
          this.expandanim(this.casestudiesTag.nativeElement, 'open', this.tabName);
        }
        break;
      case "icptag":
        if (!this.ICPHasData) {
          this.expandanim(this.icptag.nativeElement, 'open', this.tabName);
        }
        break;
      case "contracts_info_dataTag":
        if (!this.contractsinfoHasData) {
          // open one tab by default
          this.VendorType(this.contracts_info_dataTag.nativeElement, 'Software Install');
        }
        break;
      case "competitorTag":
        if (!this.competitorsDataHasData) {
          this.openpdf('competitorTag');
          // this.expandanim(this.competitorTag.nativeElement,'open', this.tabName);
        }
        break;
      case "relationshipTagTag":
        if (!this.relationshipHasData) {
          this.showpop();
          // this.sendTrackStatus(this.tabName);
        }
        break;
      default:
        break;
    }
  }


  public resetAllValue() {

    this.newHasData = false;
    this.commonHasData = false;
    this.selectOppHasData = false;
    this.productHasData = false;
    this.totaloppHasData = false;
    this.chaseoppHasData = false;
    this.contactsHasData = false;
    this.contractHasData = false;
    this.ICPHasData = false;
    this.analystHasData = false;
    this.convPointHasData = false;
    this.competitorsHasData = false;
    this.RevenueHasData = false;
    this.revenueHasData = false;
    this.stepHasData = false;
    this.showstep = false;
    this.contractsinfoHasData = false;
    this.competitorsDataHasData = false;
    this.SoftwareInstall = false;
    this.ICTContracts = false;
    this.hidevender = true;
    this.hidecontractict = true;
    this.detailed_view = false;
    this.market_movements_questions = false;
    this.region_question = false;
    this.haspdf = false

    this.opportunitiesArr = [];
    this.opportunitiesNamesArr = [];
    this.opportunitiesIdsArr = {};
    this.stepArr = [];
    this.stepClassArr = [];
    this.products = [];
    this.chaseArr = [];
    this.contacts_list = [];
    this.icp_data = [];
    this.relationshipDataTable = [];
    this.revenue_analysis = [];
    this.RevenueKeyArr = [];
    this.RevenueVallArr = [];
    this.case_studies = [];
    this.toRequestSentDataArr = [];
    this.newDataReqArr = [];
    this.contractsKey = [];
    this.contractsKey = [];
    this.hotTipArr = [];
    this.hotTipClickArr = [];
    this.newslist = [];
    this.stepArr = ['identified', 'qualified', 'shortlisted', 'proposal sent', 'verbal agreement'];
    this.stepClassArr = ['steps', 'steps-1', 'relative', 'Unidentied-step'];
    this.stepClassObj = {};
    this.setDefaultClasses();

    this.intentChart = {};
    this.ict_data = {};
    this.contracts_info_data = {};
    this.relationshipData = {};
    this.vendorData = {};
    this.competitorsDataObj = {};
    this.pdfdata = {}

    this.product_lob = "";
    this.bid_category = "";
    this.region = "";
    this.owner_name = "";
    this.total_mrc = "";
    this.stage_name = "";
    this.allNewsData = '';
    this.contactStatement = '';
    this.totalContacts = "";
    this.excel_link = "";
    this.detailed_view_statement = "";
    this.market_movements_questions_statement = "";
    this.region_question_statement = "";
    clearInterval(this.popuntime);
    this.toRequestSentDataArr = [];
    this.newDataReqArr = [];

    this.page = 0;
    this.totalPages = 0;
    this.isLoaded = false;
    this.path = '';
    this.pdfloader = true;
    this.interval = '';
  }

  toRequestSentDataArrFun(type) {
    this.toRequestSentDataArr.push(type);
  }

  // set data requests
  data_requests(object) {

    this.newDataReqArr = []

    for (let i = 0; i < this.toRequestSentDataArr.length; i++) {
      this.newDataReqArr.push({ name: this.toRequestSentDataArr[i].name, key: this.toRequestSentDataArr[i].key, newArray: [] })
      if (object !== null) {

        for (const key in object) {
          if (object.hasOwnProperty(key)) {
            const vall = object[key];
            const OBJkey = key;
            if (OBJkey === this.toRequestSentDataArr[i].key) {
              this.newDataReqArr[i] = { name: this.toRequestSentDataArr[i].name, key: this.toRequestSentDataArr[i].key, newArray: vall }
            }
          }
        }
      }
    }
    // console.log('this.newDataReqArr',this.newDataReqArr);
  }

  // set set data req
  sendDataReq(tag, item, ArrData) {

    tag.classList.remove('loading')
    if (!ArrData.length) {
      let newObj = <any>{};

      newObj['widget_key'] = item;
      this.recommendationService.sendInit({ "request_call": newObj, "opportunity_id": this.opportunityId });

      tag.innerText = "Requesting...";
      tag.classList.add('loading');
      setTimeout(() => {
        tag.classList.remove('loading')
        tag.innerText = "Request Sent";
        tag.classList.add('notallowed');
      }, 600);
      ArrData.push(newObj);
    } else {
      tag.classList.add('notallowed');
      tag.classList.remove('loading')
      tag.innerText = "Request Sent";
    }

  }

  // set data status for emailer
  setDataStatus(tabName) {
    if (this.common.opportunityPageDataStatus.indexOf(tabName) === -1) {
      this.common.opportunityPageDataStatus.push(tabName);
    }
  }

  //create recommendation data
  createRecommendations(key, data) {
    //create hottips
    this.addToHottip(data['analyst_recommendations']);

    let obj = {};
    obj['opportunity_id'] = this.opportunityId;
    obj['widget_key'] = key;
    obj['recommendations'] = (!this.common.isEmpty(data['analyst_recommendations'])) ? data['analyst_recommendations'] : [];
    obj['recommendations_length'] = obj['recommendations'].length;
    return obj;
  }

  //create hottips
  addToHottip(data) {
    // console.log("data", data);
    if (!this.common.isEmpty(data)) {
      data.forEach(element => {
        if (element.flag) {
          this.hotTipArr.push(element.statement);

          let obj = {};
          obj['params'] = [];
          obj['params'].push(element.widget_key);
          this.hotTipClickArr.push(obj);
          // this.hotTipClickArr.push({});
        }
      });
    }
  }

  public showpop() {  
    this.shoeRelationpop = !this.shoeRelationpop;
    if (this.shoeRelationpop) {
      document.getElementsByTagName('body')[0].style.overflowY = 'hidden';
      this.sendTrackStatus('relationshipTagTag');
    } else {
      document.getElementsByTagName('body')[0].style.overflowY = 'auto';
    }
  }

  public initRelationshipData(object) {
    this.relationshipHeadArr = [];
    this.relationshipInsightsArr = [];
    let relationShipIndex = 0;

    // console.log("object",object);

    for (const key in object) {
      if (!this.common.isEmpty(object[key])) {
        const element = object[key];
        let heading = element.heading
        if (heading != undefined) {
          // console.log('type',key)
          let type = key;
          let head = heading;
          let insights = element.statement;
          if (!this.common.isEmpty(insights)) {
            this.hotTipArr.push(insights);
            // this.hotTipClickArr.push('');
            let obj = {};
            obj['functionName'] = 'statementClick';
            obj['params'] = [];
            obj['params'].push(type);
            obj['params'].push(relationShipIndex);
            this.hotTipClickArr.push(obj);
            this.relationshipInsightsArr.push(insights);
          }

          this.relationshipHeadArr.push({ 'type': type, 'heading': head, 'insights': insights })
          this.pannelClass.push('ui styled fluid accordion custom-panel in');
          relationShipIndex++;
        }
      }

    }
    this.pannelClass[this.activeIndex] = 'ui styled fluid accordion custom-panel activePanel in';
    if (!this.common.isEmpty(this.relationshipHeadArr[0])) {
      console.log('+++++++++++++++++');
      this.initMapData(this.relationshipHeadArr[0].type, 0);
    }
  }

  public statementClick(type, i) {
    this.showpop();
    this.initMapData(type, i, 'tileClick');
  }

  public initMapData(type, i, newtype: any = '') {

    if (newtype === 'tileClick') {
      this.pannelClass[this.activeIndex] = 'ui styled fluid accordion custom-panel in';
      this.pannelClass[i] = 'ui styled fluid accordion custom-panel activePanel in blink_me';

      this.activeIndex = i;
    } else {
      this.pannelClass[this.activeIndex] = 'ui styled fluid accordion custom-panel in';
      this.pannelClass[i] = 'ui styled fluid accordion custom-panel activePanel in';

      this.activeIndex = i;
    }

    if (!this.common.isEmpty(type) && !this.common.isEmpty(this.relationshipData) && !this.common.isEmpty(this.relationshipData[type])) {
      this.mapData = {};
      this.mapData['data'] = this.relationshipData;
      this.mapData['key'] = type;
      this.mapData['selected_lob'] = this.product_lob;
    }
    //  console.log('mapData',this.mapData);

  }



  public createContractTable(object) {
    // console.log('contracts_info_data',object);
    for (const key in object) {
      if (object.hasOwnProperty(key) && (key != "analyst_recommendations")) {
        const keyValue = key;
        this.contractsKey.push(keyValue);
        this.contractHeadings[keyValue] = [];
        this.contractHeadings[keyValue] = this.createHeadings(object[key]);
        this.contractRows[keyValue] = [];
        this.contractRows[keyValue] = object[key];
      }
    }
    this.contractsKeySelected = this.contractsKey;
  }



  createHeadings(data) {
    let headings = [];
    if (!this.common.isEmpty(data) && !this.common.isEmpty(data[0])) {
      headings = Object.keys(data[0]);
    }
    return headings;
  }





  VendorType(e, type) {
    this.expandanim(e, 'open', 'contracts_info_dataTag');
    // console.log('type=========',type);
    if (type === "Software Install") {
      this.ICTContracts = false;
      this.SoftwareInstall = true;
    }
    if (type === "ICT Contracts") {
      this.SoftwareInstall = false;
      this.ICTContracts = true;
    }
  }


  vendersFiltertArr: any = [];
  productCategaryArr: any = [];
  accountsInfoArr: any = [];
  mainAccountsInfoArr: any = [];

  companiesArr: any = [{ "name": "Legend1", "class": this.activeProductCategory }, { "name": "Legend2", "class": this.activeProductCategory }];

  setVendorData(object, flag) {

    this.vendersFiltertArr = ['All'];
    this.productCategaryArr = [];
    this.accountsInfoArr = [];
    for (const key in object) {
      if (!this.common.isEmpty(key) && key != "analyst_recommendations" && key != "default_filter_value") {
        this.vendersFiltertArr.push(key)
        let productTempArr = object[key]['product_categories'];
        let accountsTempArr = object[key]['accounts_info'];
        if (!this.common.isEmpty(productTempArr) && !this.common.isEmpty(accountsTempArr)) {
          for (let index = 0; index < productTempArr.length; index++) {
            let obj = { "name": productTempArr[index], "class": this.activeProductCategory }
            this.productCategaryArr.push(obj);
          }
          for (let index = 0; index < accountsTempArr.length; index++) {
            this.accountsInfoArr.push(accountsTempArr[index]);
            this.mainAccountsInfoArr.push(accountsTempArr[index]);
          }
        }
      }
    }

    if (!this.common.isEmpty(object.default_filter_value) && flag != true) {
      this.selectedOption_venders = object.default_filter_value;
      this.changedvendersValue(this.selectedOption_venders);
    }

  }

  changedvendersValue(e) {
    this.selectedOption_venders = e;
    this.changeProductCategaryArr(this.selectedOption_venders);
  }

  changeProductCategaryArr(value) {
    this.productCategaryArr = [];
    this.accountsInfoArr = [];
    this.mainAccountsInfoArr = [];
    if (('All' === value)) {
      this.setVendorData(this.vendorData, true);
    } else {
      for (const key in this.vendorData) {
        if (!this.common.isEmpty(key) && (key == value)) {
          let productTempArr = this.vendorData[key]['product_categories'];
          let accountsTempArr = this.vendorData[key]['accounts_info'];
          if (!this.common.isEmpty(productTempArr) && !this.common.isEmpty(accountsTempArr)) {
            for (let index = 0; index < productTempArr.length; index++) {
              let obj = { "name": productTempArr[index], "class": this.activeProductCategory }
              this.productCategaryArr.push(obj);
            }
            for (let index = 0; index < accountsTempArr.length; index++) {
              this.accountsInfoArr.push(accountsTempArr[index]);
              this.mainAccountsInfoArr.push(accountsTempArr[index]);
            }
          }
        }
      }
    }
  }

  vandarCategaryFilter(item) {

    this.accountsInfoArr = [];

    //change class
    item.class = (item.class == this.deactiveProductCategory) ? this.activeProductCategory : this.deactiveProductCategory;

    //add & remove deactivate category from deactivateCategoryArr
    if ((item.class == this.deactiveProductCategory) && this.deactivateCategoryArr.indexOf(item.name) == -1) {
      this.deactivateCategoryArr.push(item.name);
    } else if ((item.class == this.activeProductCategory) && this.deactivateCategoryArr.indexOf(item.name) != -1) {
      let elementIndex = this.deactivateCategoryArr.indexOf(item.name);
      this.deactivateCategoryArr.splice(elementIndex, 1);
    }

    //create new accountsInfoArr
    this.mainAccountsInfoArr.forEach(element => {
      let tempArr = element.products_list;

      let productArr = [];
      tempArr.forEach(product => {
        if ((item.class == this.activeProductCategory)) {

          if (this.deactivateCategoryArr.length == 0) {
            productArr.push(product);
          } else if (!this.common.isEmpty(this.deactivateCategoryArr) && (this.deactivateCategoryArr.indexOf(product.category_name) == -1)) {
            productArr.push(product);
          }

        } else if ((item.class == this.deactiveProductCategory) && (this.deactivateCategoryArr.indexOf(product.category_name) == -1)) {
          productArr.push(product);
        }
      });

      if (productArr.length) {
        let obj = {};
        obj['vendor_name'] = element.vendor_name;
        obj['products_list'] = productArr;
        this.accountsInfoArr.push(obj);
      }

    });

    if (this.deactivateCategoryArr.length) {
      this.showClearVendor = true;
    } else {
      this.showClearVendor = false;
    }

  }






  public createRevenueList(object) {
    for (const key in object) {
      if (object.hasOwnProperty(key)) {
        if ((key === "Total Revenue")) {
          continue;
        } else {
          this.RevenueKeyArr.push(key);
          this.RevenueVallArr.push(object[key])
        }
      }
    }
  }




  setDefaultClasses() {
    let cnt = 0;
    for (const step of this.stepArr) {
      this.stepClassObj[cnt] = ['steps', 'relative', 'Unidentied-step'];
      cnt++;
    }
  }
  setStepFinder(stepname: string) {
    let index = this.stepArr.indexOf(stepname);
    if (index !== -1) {
      // this.setStepStatus(stepname);
    } else { // dynamic step found
      this.stepArr.push(stepname);
    }
    // set all classes
    this.setStepStatus(stepname);

  }
  // check all classes of steps
  setStepStatus(stepname) {
    let index = this.stepArr.indexOf(stepname);
    if (index !== -1) {
      // match found so add active class
      this.stepClassObj[index] = ['steps', 'relative', 'Unidentied-step'];
      this.stepClassObj[index].push("active-step");
      // done class in all older steps
      for (let ind = index - 1; ind >= 0; ind--) {
        this.stepClassObj[ind] = ['steps', 'relative', 'Unidentied-step'];
        this.stepClassObj[ind].push("identied-step");
      }
    }
  }



  selectOpp(value) {
    // this.companyDetailsService.sendInit({"query": "", "account_id": this.accId, "opportunity_flag": true, "opportunity_id": value});
    this.loaderMsg = this.oppchangeMsg;
    clearTimeout(this.clearTime);
    let oppId = "";
    for (let key in this.opportunitiesIdsArr) {
      if (this.opportunitiesIdsArr[key] === value) {
        oppId = key;
      }
    }
    // this.loaderMsg = this.loadOppMsg;
    this.commonHasData = true;
    this.router.navigate(['/show-opportunities/' + this.accId + '/' + oppId]);
  }

  scrollToTop(element) {
    this.scrollService.scrollTo(element, 600, -100);
  }
  sendTrackStatus(tagName) {
    let data = {};
    data['tabname'] = tagName;
    data['page'] = 'opportunity_page';
    data['opportunityId'] = this.opportunityId;
    data['accountId'] = this.accId;
    data['source'] = this.sourceFlag;
    data['emailerId'] = this.emailerId;
    this.opService.saveTrcking(data)

    if (this.sourceFlag != 'web') {
      this.router.navigate([], { queryParams: { source: 'web' }, queryParamsHandling: 'merge' });
    }

    if (!this.common.isEmpty(this.emailerId)) {
      this.router.navigate([], { queryParams: { emailerId: '' }, queryParamsHandling: 'merge' });
    }

    this.setTurlInParam();
  }

  public expandanim(expandtag, type, tagName) {

    this.setTypeExpand(expandtag, type);
    if (type === 'open') {
      expandtag.id = 'makefull';
      setTimeout(() => {
        expandtag.children[0].firstChild.classList.remove('thumbnailShow');
        expandtag.children[0].firstChild.classList.add('thumbnailHide');
        expandtag.children[0].lastChild.style.display = 'block';
        setTimeout(() => {
          expandtag.children[0].firstChild.style.display = 'none';
        }, 100);
        setTimeout(() => {
          expandtag.children[0].lastChild.classList.remove('slidehide');
          expandtag.children[0].lastChild.classList.add('slideshow');
        }, 300);
        this.scrollToTop(expandtag);
        this.sendTrackStatus(tagName);
      }, 300);
    }

    if (type === 'close') {
      expandtag.children[0].lastChild.classList.remove('slideshow');
      expandtag.children[0].lastChild.classList.add('slidehide');
      setTimeout(() => {
        expandtag.id = 'custom-padd';
        setTimeout(() => {
          expandtag.children[0].lastChild.style.display = 'none';
          expandtag.children[0].firstChild.classList.remove('thumbnailHide');
          expandtag.children[0].firstChild.classList.add('thumbnailShow');
        }, 300);
        setTimeout(() => {
          expandtag.children[0].firstChild.style.display = 'block';
        }, 100);
      }, 400);
    }
  }

  setTypeExpand(key, type) {

    switch (key) {
      case "contracts_info_dataTag":
        // this.selectContractNme
        if (type == "open") {
          // this.contractsKeySelected = this.contractsKey;
        } else {
          this.contractsKeySelected = this.contractsKey;
        }
        break;

      default:
        break;
    }
  }


  classAddRemovefun(classname, type) {
    const animCards = document.getElementsByClassName(classname);
    for (let i = 0; i < animCards.length; i++) {
      if (type === 'add') {
        this.addClass(animCards[i], i, classname);
      }
      if (type === 'remove') {
        this.removeClass(animCards[i], i, classname);
      }
    }
  }

  addClass(el, i, classname) {
    setTimeout(() => {
      if (classname === 'segment') {
        el.classList.add('in');
      }
    }, 60 * i);
  }

  removeClass(el, i, classname) {
    setTimeout(() => {
      if (classname === 'segment') {
        el.classList.remove('in');
      }
    }, 60 * i);
  }

  displayHotTip(item) {
    if (item.operation == "delete" || ((!item.flag) && item.operation == "edit")) {
      this.hotTipArr.forEach(element => {
        if (element === item.statement) {
          let index = this.hotTipArr.indexOf(element);
          this.hotTipArr.splice(index, 1);
          this.hotTipClickArr.splice(index, 1);
        }
      });

    } else if (item.flag) {
      if (item.operation == "edit") {
        // let index = (item.oldValue) ? this.hotTipArr.indexOf(item.oldValue) : -1;

        let indexes = this.getAllIndexes(item.oldValue);

        if(!indexes.length){
          this.hotTipArr.push(item.statement);

          let obj = {};
          obj['params'] = [];
          obj['params'].push(item.widget_key);
          this.hotTipClickArr.push(obj);
        } else {
          indexes.forEach(el => {
            if(this.hotTipClickArr[el].params[0] == item.widget_key){
              this.hotTipArr[el] = item.statement;
              // let obj = {};
              // obj['params'] = [];
              // obj['params'].push(item.widget_key);
              // this.hotTipClickArr.push(obj);
            }
          });
        }

        // if (index == -1) {
        //   console.log("hi", item);
        //   this.hotTipArr.push(item.statement);
        //
        //   let obj = {};
        //   obj['params'] = [];
        //   obj['params'].push(item.widget_key);
        //   this.hotTipClickArr.push(obj);
        //
        //   // this.hotTipClickArr.push({});
        // } else {
        //   console.log("hi2", item, this.hotTipArr);
        //   //same statement for different widget
        //   if(this.hotTipClickArr[index] == item.widget_key){
        //     this.hotTipArr[index] = item.statement;
        //     let obj = {};
        //     obj['params'] = [];
        //     obj['params'].push(item.widget_key);
        //     this.hotTipClickArr.push(obj);
        //   } else {
        //     this.hotTipArr.push(item.statement);
        //     // this.hotTipClickArr.push({});
        //     let obj = {};
        //     obj['params'] = [];
        //     obj['params'].push(item.widget_key);
        //     this.hotTipClickArr.push(obj);
        //   }
        //
        //   // this.hotTipClickArr[index] = {};
        // }

      } else {
        this.hotTipArr.push(item.statement);
        // this.hotTipClickArr.push({});
        let obj = {};
        obj['params'] = [];
        obj['params'].push(item.widget_key);
        this.hotTipClickArr.push(obj);
      }


    }

    // if(item.operation == "save" && item.widget_key == "relationship_analysis"){
    //   this.recommendationData["relationship_analysis"]["recommendations"].push(item);
    // }

    if (item.widget_key === "predictive_data") {
      this.recommendationData['predictive_data']['recommendations_length'] = item.length;
    }

    if (item.widget_key === "case_studies") {
      this.recommendationData['case_studies']['recommendations_length'] = item.length;
    }

    if (item.widget_key === "contacts") {
      this.recommendationData['contacts']['recommendations_length'] = item.length;
    }

    if (item.widget_key === "competitors_data") {
      this.recommendationData['competitors_data']['recommendations_length'] = item.length;
    }

    if (item.widget_key === "vendor_data") {
      this.recommendationData['vendor_data']['recommendations_length'] = item.length;
    }

    if (item.widget_key === "contracts_info") {
      this.recommendationData['contracts_info']['recommendations_length'] = item.length;
    }

    if (item.widget_key === "recent_news") {
      this.allNewsData['recommendations_length'] = item.length;
    }

    if (item.widget_key === "blended_intent") {
      this.intentChart['recommendations_length'] = item.length
    }

    if (item.widget_key === "relationship_analysis") {
      this.recommendationData['relationship_analysis']['recommendations_length'] = item.length;
    }

  }

  getAllIndexes(value){
    var indexes = [], i = -1;
    while ((i = this.hotTipArr.indexOf(value, i+1)) != -1){
        indexes.push(i);
    }
    return indexes;
  }

  clearVendorFilters() {

    this.accountsInfoArr = [];

    this.deactivateCategoryArr = [];

    this.productCategaryArr.forEach(element => {
      element.class = this.activeProductCategory;
    });

    //create new accountsInfoArr
    this.mainAccountsInfoArr.forEach(element => {
      let tempArr = element.products_list;

      let productArr = [];
      tempArr.forEach(product => {
        productArr.push(product);

      });

      if (productArr.length) {
        let obj = {};
        obj['vendor_name'] = element.vendor_name;
        obj['products_list'] = productArr;
        this.accountsInfoArr.push(obj);
      }

    });

    this.showClearVendor = false;
  }

  //create company list for competitors after select product from dropdown
  changedProductValue(value) {
    this.companiesArr = [];
    this.gertnerReports = [];

    this.activeCompatitorCompany = {}
    this.compatitorsData = [];
    this.compatitorCompaniesArr = [];//for company names
    this.firstCompatitor = {};
    this.secondCompatitor = {};

    for (let key in this.productObj) {
      if (key === value) {
        this.createCompanyArr(this.productObj[key]);
      }
    }

    this.competitorsList = {};
    //competitors list
    this.competitorsList['data'] = this.competitorsDataObj.competitors_list;
    this.competitorsList['opportunity_id'] = this.opportunityId;
    // this.competitorsList['product'] = this.selectedOption;

  }

  createCompanyArr(data) {

    data.forEach(element => {
      let obj = {};
      obj['name'] = element;
      obj['class'] = this.classForCompany;
      this.companiesArr.push(obj);
    });
  }



  //add active inactive class
  competitorCompanyFilter(item, product) {
    if (!this.common.isEmpty(this.activeCompatitorCompany)) {
      this.activeCompatitorCompany.class = this.classForCompany;
    }
    item.class = this.classForActiveCompany;

    this.activeCompatitorCompany = item;

    let competitor_request = {};
    competitor_request['operation'] = 'get_data';
    competitor_request['product_name'] = product;
    competitor_request['competitor_name'] = item.name;

    this.recommendationService.sendInit({ 'competitor_request': competitor_request, 'opportunity_id': this.opportunityId });

    //get data to show table
    this.opSubscription = this.recommendationService.getCompetitors().subscribe((msg: any) => {
      if (!this.common.isEmpty(msg)) {

        //create compatitiors data
        this.createCompatitorsData(msg);

      }
    });

  }

  //create compatitiors data
  createCompatitorsData(data) {

    this.gertnerReports = (!this.common.isEmpty(data) && !this.common.isEmpty(data['gartner_reports'])) ? data['gartner_reports'] : [];

    this.compatitorsData = (!this.common.isEmpty(data) && !this.common.isEmpty(data['comparison_data'])) ? data['comparison_data'] : [];
    this.compatitorCompaniesArr = [];//for company names
    this.firstCompatitor = {};
    this.secondCompatitor = {};

    let index = 0;
    if (this.compatitorsData.length) {

      this.compatitorsData.forEach(element => {
        let companyNameObj = {};
        if (index == 0) {
          companyNameObj['style'] = { "color": "#7f7f7f !important;", "font-family": "semibold-font;", "font-weight": "400;" };
          companyNameObj['class'] = "";

          //create key array
          this.createCompatitorKeys(element.competitor_data);
          this.firstCompatitor = element.competitor_data;

        } else {
          companyNameObj['style'] = { "font-family": "semibold-font;", "font-weight": "400;" };
          companyNameObj['class'] = "color-light-red";

          this.secondCompatitor = element.competitor_data;
        }

        companyNameObj['name'] = element.company_name;
        this.compatitorCompaniesArr.push(companyNameObj);
        index++;
      });
    }

  }

  //to create compatitior keys
  createCompatitorKeys(data) {
    this.compatitorKeyArr = [];
    if (!this.common.isEmpty(data)) {
      for (let key in data) {
        this.compatitorKeyArr.push(key);
      }
    }
  }

  //create product list for competitors product dropdown
  createCompetitorProducts() {
    this.competitorsProductsArr = [];
    this.companiesArr = [];

    for (let key in this.productObj) {
      this.competitorsProductsArr.push(key);
    }
    //set default selected option
    this.selectedOption = this.competitorsProductsArr[0];
    // this.competitorsList['product'] = this.selectedOption;

    this.changedProductValue(this.selectedOption);
  } 

  triggerClick(index, item) {

    // console.log('loggggg==>', item);
    // console.log('index==>', index);
    // debugger;
    let obj = <any>{};
    obj = this.hotTipClickArr[index];
    if (obj['functionName'] === 'statementClick') {
      // console.log('=====>', obj.params[0], obj.params[1]);
      this.statementClick(obj.params[0], obj.params[1]);
    } else {
      // console.log("param", obj);
      if(!this.common.isEmpty(obj) && obj.params[0] == 'contacts'){
        this.tabName = "contactsTag";
        this.setDefaultTab();
      }else if(!this.common.isEmpty(obj) && obj.params[0] == "predictive_data"){
        this.tabName = "icptag";
        this.setDefaultTab();
      }else if(!this.common.isEmpty(obj) && obj.params[0] == "competitors_data"){
        this.tabName = "competitorTag";
        this.setDefaultTab();
      }else if(!this.common.isEmpty(obj) && obj.params[0] == "vendor_data"){
        this.tabName = "contracts_info_dataTag";
        this.setDefaultTab();
      }else if(!this.common.isEmpty(obj) && obj.params[0] == "recent_news"){
        this.tabName = "newstag";
        this.setDefaultTab();
      }else if(!this.common.isEmpty(obj) && obj.params[0] == "blended_intent"){
        this.tabName = "weeklyTag";
        this.setDefaultTab();
      }else if(!this.common.isEmpty(obj) && obj.params[0] == "relationship_analysis"){
        this.tabName = "relationshipTagTag";
        this.setDefaultTab();
      }else if(!this.common.isEmpty(obj) && obj.params[0] == "case_studies"){
        this.tabName = "casestudiesTag";
        this.setDefaultTab();
      }
    }

  }



}
