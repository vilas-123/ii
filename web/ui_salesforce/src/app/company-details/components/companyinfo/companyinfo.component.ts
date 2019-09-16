import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { SlideInOutAnimation } from './../animations/animations';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Location } from '@angular/common';
import { CompanyDetailsService } from "../../services/company-details.service";
import { Subscription } from 'rxjs';
import { OpportunitiesService } from "../../../shared/services/opportunities-service/opportunities.service";
import { Pipe, PipeTransform } from '@angular/core';
import { RecommendationService } from '../../../shared/services/recommendation/recommendation.service';
import { ElementRef } from '@angular/core';
import { ViewChild } from '@angular/core';
import { ScrollToService } from 'ng2-scroll-to-el';

@Component({
  selector: 'app-companyinfo',
  templateUrl: './companyinfo.component.html',
  animations: [SlideInOutAnimation]
})
export class CompanyinfoComponent implements OnInit {
  accId = 0;
  animationState = 'out';
  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  overview: string;
  readmoreclick: boolean;
  aboutCompany: string = "";
  CompanyName: string = "";
  opSubscription : Subscription;
  companyOverView = <any>{};
  logo = "";
  currentOpp = "";
  mrc="";
  recentDevelopmentData = "";
  allNewsData:any;
  ictData:any={};
  total_ict_expenditure:number;
  financeData:any;
  sharePointData:any;
  heatmapData:any = {};
  allData:any = {"user_statistics":{}, "companies":[]}
  newslist: any = [];
  swotData:any;
  StrategyData:any;
  TotalfinanceData:string;
  financeDataType:string;
  showLogoAndOpp:boolean = false;
  showLogoAndOppCom:boolean = false;
  loadOverview:boolean = false;
  ShowHeatMap:boolean = false;
  showRevenue:boolean = false;
  showICT:boolean = false;
  showIntent:boolean = false;
  showsharePoint:boolean = false
  showNewsBlock:boolean = false;
  ShowswotData:boolean = false;
  ShowStrategyData:boolean = false;
  commonLength:number = 4;

  Strategyhasdat:boolean = false;
  geoData:boolean = false;
  swothasdata:boolean = false;
  newHasData:boolean = false;
  LogoAndOpphasdata:boolean = false;
  LogoAndOpphasdataOv: boolean = false;
  HeatMaphasdata:boolean = false;
  Revenuehasdata:boolean = false;
  ICThasdata:boolean = false;
  IntentHasdata:boolean = false;
  sharePointhasdata:boolean = false
  showcheckBox:any
  clickVaue:boolean = true;
  newDataReqArr:any = [];
  companySub: Subscription;

  opportunityId = "" //to redirect show opportunity page

  mapData : any = {};//to show map
  tabName: string = "";
  sourceFlag : string = "";
  emailerId : string = "";
  notfoundimg : string;
  @ViewChild('expandtag') expandtag: ElementRef;
  @ViewChild('Revenuetag') Revenuetag: ElementRef;
  @ViewChild('newstag') newstag: ElementRef;
  currentId: string = '';

  intentChart: any = {};
  priorityArr = ["ict", "intent", "finance", "news", "geo", "overview", "swot", "strategy"];
  numberOfPriorityWidgets = 3;
  widgetDisplayed = [];

  constructor(private route: ActivatedRoute, private companyDetailsService : CompanyDetailsService, private router: Router,
    public common : CommonServiceService, private opService: OpportunitiesService,
    private recommendationService: RecommendationService, private scrollService: ScrollToService,   private location: Location) {
   }

   ngOnDestroy(): void{
    if(this.opSubscription) {
        this.opSubscription.unsubscribe();
      }
   }

  ngOnInit() {
    this.common.showHeader = false;
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt + 20;
    }
    this.classAddRemovefun('segment', 'add');
    this.common.currentReportBtnType.subscribe(res => {
        this.showcheckBox = res;
    })

    this.notfoundimg = 'assets/images/not-found.png';
    //get routing parameters
    this.companySub = this.route.params.subscribe((params: Params) => {

      //check limited flag present in url or not
      if(this.route.snapshot.queryParamMap.get("limited_view")){
        this.common.showHeader = false;
      } else {
        this.common.showHeader = true;
      }

      if(params['id']){
        this.accId = params['id'];
        this.companyDetailsService.sendInit({"query": "", "account_id": params['id']});

        this.tabName = this.route.snapshot.queryParamMap.get("tabname");
        this.sourceFlag = this.route.snapshot.queryParamMap.get("source") ? this.route.snapshot.queryParamMap.get("source") : "salesforce";
        this.emailerId = this.route.snapshot.queryParamMap.get("emailerId") ? this.route.snapshot.queryParamMap.get("emailerId") : "";


        // this.opSubscription = this.opService.getInit().subscribe(
        //     (msg: any)  => {
        //           this.common.showloader = false;
        //          this.allData = msg;
        //          if(msg && msg.hasOwnProperty('companies') && msg.companies.length){
        //            //store in local storage
        //            localStorage.setItem("searchData", JSON.stringify(msg));
        //            this.router.navigate(['/']);
        //          }
        //      }
        //   );


        //get overview of company
        this.opSubscription = this.companyDetailsService.getOverview().subscribe(
            (msg: any)  => {
                 this.companyOverView = msg;
                //  console.log('companyOverViewddddddddddddddddd',msg);

                 if(!this.common.isEmpty(msg)) {
                  if(!this.common.isEmpty(msg.company_data) || !this.common.isEmpty(msg.company_name || !this.common.isEmpty(msg.company_name))) {

                    //check company_id = dataId
                    let dataId = msg.company_id;
                    if(this.currentId == dataId){
                      this.CompanyName = msg.company_name;
                      // console.log('CompanyName====>',this.CompanyName);
                      this.aboutCompany = msg.company_data.overview.summarized_description;
                      this.loadOverview = true;
                    }

                  }else {
                    this.loadOverview = true;
                    this.LogoAndOpphasdataOv = true;
                   }
                 }

             }
          );

          //to get logo & opportunuty details
          this.opSubscription = this.companyDetailsService.getLogo().subscribe((msg: any)  => {


              if(!this.common.isEmpty(msg)) {
                  if (!this.common.isEmpty(msg.logo_path)) {
                        this.logo = "https://asmiuat.com/" + msg.logo_path;
                  }

                  if(!this.common.isEmpty(msg.company_id)){
                    this.currentId = msg.company_id;
                    this.common.setCompanyId(this.currentId);
                  }

                this.currentOpp = msg.opportunities_in_pipelines;
                this.mrc = msg.mrc;
                // console.log('swdsdsds',JSON.stringify(msg));
                this.clickVaue = msg.opportunity_page_flag

                if(msg.opportunity_id){
                  this.opportunityId = msg.opportunity_id;
                }

                if (msg.opportunity_page_flag) {
                    this.LogoAndOpphasdata = false;
                } else {
                  this.clickVaue = msg.opportunity_page_flag
                  this.LogoAndOpphasdata = true;
                }
                this.showLogoAndOpp = true
              } else {
                this.showLogoAndOpp = true;
                this.LogoAndOpphasdata = true;
              }
              this.showLogoAndOppCom = true;
          });

          //to get ICT data
          this.opSubscription = this.companyDetailsService.getIctData().subscribe((msg: any)  => {
              if(!this.common.isEmpty(msg)
                && !this.common.isEmpty(msg.ict_data)
                && !this.common.isEmpty(msg.ict_data.company_data)
                && ( !this.common.isEmpty(msg.ict_data.company_data.byChannel)
                || !this.common.isEmpty(msg.ict_data.company_data.byFunction)
                || !this.common.isEmpty(msg.ict_data.company_data.bySegment))) {

                let dataId = msg.ict_data.company_id;

                if(this.currentId == dataId){
                  this.ictData = msg.ict_data;

                  // console.log('ictData===>',msg)

                  this.ictData['opportunity_id'] = this.opportunityId;//set opportunity id for recommendations

                  this.total_ict_expenditure = msg.ict_data.widget_data.total_ict_expenditure;
                  this.showICT = true;
                  if(!this.common.showHeader){
                    this.createWidgetArr('ict',this.showICT);
                  }
                }
              } else {
                this.showICT = true;
                this.ICThasdata = true
                this.toRequestSentDataArrFun({name:'ICT Expense',key:'ict_data'});
              }
          });

          //to get intent data
          this.opSubscription = this.companyDetailsService.getIntentData().subscribe(
            (msg: any)  => {
                if(!this.common.isEmpty(msg)
                  && !this.common.isEmpty(msg.blended_intent)
                  && !this.common.isEmpty(msg.blended_intent.intent_data)) {
                    this.intentChart = Object.assign({}, msg.blended_intent);
                    this.intentChart['opportunity_id'] = this.opportunityId;
                    this.showIntent = true;

                    if(!this.common.showHeader){
                      this.createWidgetArr('intent',this.showICT);
                    }

                } else {
                  this.showIntent = true;
                  this.IntentHasdata = true
                  this.toRequestSentDataArrFun({name:'Blended Intent',key:'blended_intent'});
                }
            }
          );

          //to get get RecentDevelopment Data
          this.opSubscription = this.companyDetailsService.getRecentDevelopmentData().subscribe((msg:any)  => {

            if(!this.common.isEmpty(msg)
              && !this.common.isEmpty(msg.recent_development_data)
              && !this.common.isEmpty(msg.recent_development_data.company_data)
              && !this.common.isEmpty(msg.recent_development_data.company_data.widget_data)) {
                let dataId = msg.company_id;
                if(this.currentId == dataId){
                  this.allNewsData = msg.recent_development_data.company_data.data;
                  this.newslist =  msg.recent_development_data.company_data.widget_data;
                  this.showNewsBlock = true;
                  if(!this.common.showHeader){
                    this.createWidgetArr('news',this.showICT);
                  }
                }
              } else {
                this.newHasData = true;
                this.showNewsBlock = true;
                this.toRequestSentDataArrFun({name:'News',key:'recent_development_data'});
              }

          })

          //to get Finance data
          this.opSubscription = this.companyDetailsService.getFinanceData().subscribe((msg: any)  => {
              if(!this.common.isEmpty(msg)
                && !this.common.isEmpty(msg.company_data)
                && (!this.common.isEmpty(msg.company_data.quarterly) ||!this.common.isEmpty(msg.company_data.yearly)|| !this.common.isEmpty(msg.company_data.country_pie_dict))
              ) {
                let dataId = msg.company_id;
                if(this.currentId == dataId){
                  this.financeData = msg;
                  // console.log('financeData===>',msg)
                  this.TotalfinanceData = msg.company_data.widget_data.total_revenue;
                  this.financeDataType = msg.company_data.format;
                  this.showRevenue = true;
                  if(!this.common.showHeader){
                    this.createWidgetArr('finance',this.showICT);
                  }
                }
              } else {
                this.showRevenue = true
                this.Revenuehasdata = true;
                this.toRequestSentDataArrFun({name:'Total Revenue',key:'total_revenue'});
              }
          });

          //to get SWOT data
          this.opSubscription = this.companyDetailsService.getSwotData().subscribe((msg: any)  => {
              if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.company_data)) {
                let dataId = msg.company_id;
                if(this.currentId == dataId){
                  this.swotData = msg.company_data
                  this.ShowswotData = true;
                  if(!this.common.showHeader){
                    this.createWidgetArr('swot',this.showICT);
                  }
                }
              } else {
                this.swothasdata = true;
                this.ShowswotData = true;
                this.toRequestSentDataArrFun({name:'SWOT Analysis',key:'swotData'});
              }
          });

          //to get Strategy data
          this.opSubscription = this.companyDetailsService.getStrategyData().subscribe((msg: any)  => {
            if(!this.common.isEmpty(msg)
                && !this.common.isEmpty(msg.company_data)
                && !this.common.isEmpty(msg.company_data.strategy)) {
              let dataId = msg.company_id;
              if(this.currentId == dataId){
                this.StrategyData = msg.company_data.strategy
                this.ShowStrategyData = true;

                if(!this.common.showHeader){
                  this.createWidgetArr('strategy',this.showICT);
                }
              }
            } else {
              this.Strategyhasdat = true;
              this.ShowStrategyData = true;
              this.toRequestSentDataArrFun({name:'Strategy',key:'StrategyData'});
            }
        });

          //to get Sharepoint data
          this.opSubscription = this.companyDetailsService.getSharepointData().subscribe((msg: any)  => {
            if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.data)) {
              let dataId = msg.company_id;
              if(this.currentId == dataId){
                this.sharePointData = msg.data;
                this.showsharePoint = true;
              }
            } else {
              this.showsharePoint = true;
              this.sharePointhasdata = true;
              this.toRequestSentDataArrFun({name:'Sharepoint Assets',key:'sharePointData'});
            }
          });

          //to get heatmap data
          this.opSubscription = this.companyDetailsService.getHeatmapData().subscribe((msg: any)  => {
            if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.data)){
              let dataId = msg.company_id;
              if(this.currentId == dataId){
                this.heatmapData = msg.data;
                this.ShowHeatMap = true;
              }
            }else{
              this.ShowHeatMap = true;
              this.HeatMaphasdata = true;
              this.toRequestSentDataArrFun({name:'Geographical Presence',key:'heatmapData'});
            }
          });


          //get location map data
          this.opSubscription = this.companyDetailsService.getLocationMap().subscribe(
              (msg: any)  => {
                    this.mapData = {};
                   if(msg && msg.hasOwnProperty('geographic_presence_data') &&
                    msg.geographic_presence_data.hasOwnProperty('company_data_v2')){
                      let dataId = msg.company_id;

                      if(this.currentId == dataId){
                        this.mapData.key = "";
                        this.mapData.data = msg.geographic_presence_data['company_data_v2'];
                        if(!this.common.showHeader){
                          this.createWidgetArr('geo',this.showICT);
                        }
                      }
                   }else {
                      this.mapData.key = "";
                      this.mapData.data = [];
                   }
               }
            );

            this.setDefaultTab();

      } else {
        this.router.navigate(['/']);
      }
    })

  }

  toRequestSentDataArr = [];

  createWidgetArr(key, flag){
    let index = this.priorityArr.indexOf(key);

    if(index == 0 && this.widgetDisplayed.indexOf(key) == -1 && this.widgetDisplayed.length < this.numberOfPriorityWidgets){
      this.widgetDisplayed.push(key);
    } else if(index > 0){
      if(this.widgetDisplayed.length == 0){
        this.widgetDisplayed.push(key);
      } else if(this.widgetDisplayed.length < this.numberOfPriorityWidgets && this.widgetDisplayed.indexOf(key) == -1){
        // this.widgetDisplayed.push(key);
        let i=0;
        let tempIndex = index;
        this.widgetDisplayed.forEach(element => {
          let currentIndex = this.priorityArr.indexOf(element);
          if(tempIndex < currentIndex && this.widgetDisplayed.indexOf(this.priorityArr[tempIndex]) == -1){
            this.widgetDisplayed[i] = this.priorityArr[tempIndex];
            tempIndex = currentIndex;
          }
          i++;
        });

        this.widgetDisplayed.push(this.priorityArr[tempIndex]);

      } else if(this.widgetDisplayed.length == this.numberOfPriorityWidgets){
        let i=0;
        let tempIndex = index;
        this.widgetDisplayed.forEach(element => {
          let currentIndex = this.priorityArr.indexOf(element);
          if(tempIndex < currentIndex && this.widgetDisplayed.indexOf(this.priorityArr[tempIndex]) == -1){
            this.widgetDisplayed[i] = this.priorityArr[tempIndex];
            tempIndex = currentIndex;
          }
          i++;
        });
      }
    }

    // console.log("widgetArr", this.widgetDisplayed);

  }

  toRequestSentDataArrFun (type) {
    this.toRequestSentDataArr.push(type);
    console.log('=====================>',this.toRequestSentDataArr);
  }


  // add turl in main url for link identifications
    setTurlInParam(){
      if(!this.route.snapshot.queryParamMap.get("tUrl")) {
          let orgUrl = this.router.routerState.snapshot.url;
            this.router.navigate([], { queryParams: { tUrl: window.location.href }, queryParamsHandling: 'merge' });
      }
    }

  setDefaultTab(){
    switch (this.tabName) {
        case "newstag":
          if(!this.newHasData) {
              this.expandanim(this.newstag.nativeElement, 'open',this.tabName);
          }
        break;
        case "Revenuetag":
          if(!this.Revenuehasdata) {
              this.expandanim(this.Revenuetag.nativeElement, 'open', this.tabName);
            }
        break;
        case "expandtag":
          if(!this.ICThasdata) {
              this.expandanim(this.expandtag.nativeElement, 'open', this.tabName);
            }
        break;
        case "weeklyTag":
          if(!this.IntentHasdata) {
              this.expandanim(this.expandtag.nativeElement, 'open', this.tabName);
            }
        break;
      default:
        break;
    }
  }


  public sendDataReq(tag){
    tag.innerText = "Requesting...";
    // this.btnLoader = true;
    tag.classList.add('loading')
    setTimeout(() => {
      // this.btnLoader = false;
      tag.classList.remove('loading')
      tag.innerText = "Request Sent";
    }, 600);
  }

  public readmore(divName: string) {
    // if (!this.readmoreclick) {
    //   readmoretag.innerText = 'Read Less';
    //   this.readmoreclick = true;
    // } else {
    //   readmoretag.innerText = 'Read More';
    //   this.readmoreclick = false;
    // }

    if (divName === 'overview-div') {
      this.animationState = this.animationState === 'out' ? 'in' : 'out';
    }
  }

  scrollToTop(element) {
      this.scrollService.scrollTo(element,600,-100);
  }

  sendTrackStatus(tagName){
      let data = {};
      data['tabname'] = tagName;
      data['page'] = 'company_info';
      data['opportunityId'] = '';
      data['accountId'] = this.accId;
      data['source'] = this.sourceFlag;
      data['emailerId'] = this.emailerId;

      this.opService.saveTrcking(data)
      if(this.sourceFlag != 'web'){
        this.router.navigate([], { queryParams: { source: 'salesforce' }, queryParamsHandling: 'merge' });
      }
      if(!this.common.isEmpty(this.emailerId))
      {
        this.router.navigate([], { queryParams: { emailerId: '' }, queryParamsHandling: 'merge' });
      }
      this.setTurlInParam();
  }

  public expandanim(expandtag, type, tagName) {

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
    setTimeout (() => {
      if (classname === 'segment') {
        el.classList.add('in');
      }
    }, 60 * i);
  }

  removeClass(el, i, classname) {
    setTimeout (() => {
      if (classname === 'segment') {
        el.classList.remove('in');
      }
    }, 60 * i);
  }

  //show opportunities
  showOpportunity(){
     if(this.opportunityId){
       this.router.navigate(['/show-opportunities/'+this.accId+'/'+this.opportunityId]);
     }

    // this.router.navigateByUrl('/show-opportunities');
    // let data = {"query": "", "account_id": this.accId, "opportunity_flag": true, "opportunity_id": ""};
    // this.companyDetailsService.sendInit(data);
    //
    // //redirect to opprtunity page
    // this.opSubscription = this.companyDetailsService.getOpportunities().subscribe(
    //   (msg: any)  => {
    //         if(msg){
    //           this.showLogoAndOpp = true;
    //           this.router.navigate(['/show-opportunities/'+this.accId]);
    //         }
    //     }
    // );
  }

}
