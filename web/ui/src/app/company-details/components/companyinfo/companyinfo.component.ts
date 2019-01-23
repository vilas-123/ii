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
import { e } from '@angular/core/src/render3';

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
  showsharePoint:boolean = false
  showNewsBlock:boolean = false;
  ShowswotData:boolean = false;
  ShowStrategyData:boolean = false;
  commonLength:number = 4;

  Strategyhasdat:boolean = false;
  swothasdata:boolean = false;
  newHasData:boolean = false;
  LogoAndOpphasdata:boolean = false;
  LogoAndOpphasdataOv: boolean = false;
  HeatMaphasdata:boolean = false;
  Revenuehasdata:boolean = false;
  ICThasdata:boolean = false;
  sharePointhasdata:boolean = false
  showcheckBox:any
  clickVaue:boolean = true;
  newDataReqArr:any = [];

  opportunityId = "" //to redirect show opportunity page

  mapData : any = {};//to show map
  tabName: string = "";
  sourceFlag : string = "";
  emailerId : string = "";
  notfoundimg : string;
  @ViewChild('expandtag') expandtag: ElementRef;
  @ViewChild('Revenuetag') Revenuetag: ElementRef;
  @ViewChild('newstag') newstag: ElementRef;
  pptDataArr:any = [];
  toRequestSentDataArr = [];
  firstArrr = [];
  priviesId: string = '';
  currentId: string = '';
  

  constructor(private route: ActivatedRoute, private companyDetailsService : CompanyDetailsService, private router: Router,
    private common : CommonServiceService, private opService: OpportunitiesService,
    private recommendationService: RecommendationService, private scrollService: ScrollToService,   private location: Location) {
   }

  ngOnInit() {
    this.route.paramMap.subscribe(params => {
      let accountId = params.get("id");
      this.opService.setAcId(accountId);
    })

    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
    this.classAddRemovefun('segment', 'add');
    this.common.currentReportBtnType.subscribe(res => {
        this.showcheckBox = res;
    })

    this.notfoundimg = 'assets/images/not-found.png';
    //get routing parameters
    this.route.params.subscribe((params: Params) => {
      if(params['id']){
        this.accId = params['id'];
        this.companyDetailsService.sendInit({"query": "", "account_id": params['id']});

        this.tabName = this.route.snapshot.queryParamMap.get("tabname");
        this.sourceFlag = this.route.snapshot.queryParamMap.get("source") ? this.route.snapshot.queryParamMap.get("source") : "web";
        this.emailerId = this.route.snapshot.queryParamMap.get("emailerId") ? this.route.snapshot.queryParamMap.get("emailerId") : "";


        //get overview of company
        this.opSubscription = this.companyDetailsService.getOverview().subscribe(
            (data: any)  => {
                let msg;
                msg = Object.assign({},data);
                this.companyOverView = msg;

                 if(!this.common.isEmpty(msg)) {
                  if(!this.common.isEmpty(msg.company_data) || !this.common.isEmpty(msg.company_name || !this.common.isEmpty(msg.company_name))) {
                    
                    let dataId = msg.company_id;
                    if(this.currentId == dataId){
                      // console.log('dataId',dataId);
                      this.CompanyName = msg.company_name;
                      this.aboutCompany = msg.company_data.overview.summarized_description;
                      this.loadOverview = true;
                      this.pptDataArr.push('Overview');
                      this.checkPPTandREQData('Overview','','if_case');
                    }

                  }else {
                    this.loadOverview = true;
                    this.LogoAndOpphasdataOv = true;
                    this.checkPPTandREQData('Overview','overview','else_case')
                   }
                 }

             }
          );

          //to get logo & opportunuty details
          this.opSubscription = this.companyDetailsService.getLogo().subscribe((data: any)  => {
              let msg;
              msg = Object.assign({},data);

              
              if(!this.common.isEmpty(msg)) {
                if (!this.common.isEmpty(msg.logo_path)) {
                    this.logo = msg.logo_path;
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
          this.opSubscription = this.companyDetailsService.getIctData().subscribe((data: any)  => {
              let msg;

              msg = Object.assign({},data);
              
              if(!this.common.isEmpty(msg)
                && !this.common.isEmpty(msg.ict_data)
                && !this.common.isEmpty(msg.ict_data.company_data)
                && ( !this.common.isEmpty(msg.ict_data.company_data.byChannel)
                || !this.common.isEmpty(msg.ict_data.company_data.byFunction)
                || !this.common.isEmpty(msg.ict_data.company_data.bySegment))) {

                let dataId = msg.ict_data.company_id;


                if(this.currentId == dataId){
                  this.ictData = Object.assign({},msg.ict_data);
                  this.ictData['opportunity_id'] = this.opportunityId;//set opportunity id for recommendations
                  this.total_ict_expenditure = msg.ict_data.widget_data.total_ict_expenditure;
                  this.showICT = true;
                  this.ICThasdata = false;
                  this.checkPPTandREQData('ICT Expense','','if_case');  
                }

              } else {
                // console.log('call');
                
                this.showICT = true;
                this.ICThasdata = true;
                this.checkPPTandREQData('ICT Expense','ict_data','else_case')
               
              }
          });

          //to get get RecentDevelopment Data
          this.opSubscription = this.companyDetailsService.getRecentDevelopmentData().subscribe((data:any)  => {
            let msg;
              msg = Object.assign({},data);

            if(!this.common.isEmpty(msg)
              && !this.common.isEmpty(msg.recent_development_data)
              && !this.common.isEmpty(msg.recent_development_data.company_data)
              && !this.common.isEmpty(msg.recent_development_data.company_data.widget_data)) {
                let dataId = msg.company_id;
                if(this.currentId == dataId){
                  this.allNewsData = {};
                  this.newslist = {};
                  this.allNewsData = msg.recent_development_data.company_data.data;
                  this.newslist =  msg.recent_development_data.company_data.widget_data;
                  this.showNewsBlock = true;
                  this.checkPPTandREQData('News','ict_data','if_case');
                }
              } else {
                this.newHasData = true;
                this.showNewsBlock = true;

                this.checkPPTandREQData('News','recent_development_data','else_case');
              }

          })

          //to get Finance data
          this.opSubscription = this.companyDetailsService.getFinanceData().subscribe((data: any)  => {
            let msg;
           
            
            msg = Object.assign({},data);

            if(!this.common.isEmpty(msg)
              && !this.common.isEmpty(msg.company_data)
              && (!this.common.isEmpty(msg.company_data.quarterly) ||!this.common.isEmpty(msg.company_data.yearly)|| !this.common.isEmpty(msg.company_data.country_pie_dict))
            ) {
              let dataId = msg.company_id;
              if(this.currentId == dataId){
                this.financeData = {};
                this.financeData = msg;
                this.TotalfinanceData = msg.company_data.widget_data.total_revenue;
                this.financeDataType = msg.company_data.format;
                this.showRevenue = true;
                this.checkPPTandREQData('Total Revenue','','if_case');
              }
              
            } else {
              this.showRevenue = true
              this.Revenuehasdata = true;
              
              this.checkPPTandREQData('Total Revenue','total_revenue','else_case');
            }

          });

          //to get SWOT data
          this.opSubscription = this.companyDetailsService.getSwotData().subscribe((data: any)  => {
            let msg;
            msg = Object.assign({},data);
              if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.company_data)) {
                let dataId = msg.company_id;
                if(this.currentId == dataId){
                  this.swotData = msg.company_data
                  this.ShowswotData = true;
                  this.checkPPTandREQData('SWOT Analysis','','if_case');
                }
              } else {
                this.swothasdata = true;
                this.ShowswotData = true;
               
                this.checkPPTandREQData('SWOT Analysis','swotData','else_case');

              }
          });

          //to get Strategy data
          this.opSubscription = this.companyDetailsService.getStrategyData().subscribe((data: any)  => {
            let msg;
            msg = Object.assign({},data);

              if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.company_data) && !this.common.isEmpty(msg.company_data.strategy)) {
                let dataId = msg.company_id;
                if(this.currentId == dataId){
                  this.StrategyData = [];
                  this.StrategyData = msg.company_data.strategy
                  this.ShowStrategyData = true;
                  this.checkPPTandREQData('Strategy','','if_case')
                }
            } else {
              this.Strategyhasdat = true;
              this.ShowStrategyData = true;
             
              this.checkPPTandREQData('Strategy','StrategyData','else_case');
              
            }
        });

          //to get Sharepoint data
          this.opSubscription = this.companyDetailsService.getSharepointData().subscribe((data: any)  => {
            let msg;
            msg = Object.assign({},data);

            if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.data)) {
              let dataId = msg.company_id;
              if(this.currentId == dataId){
                this.sharePointData = [];
                this.sharePointData = msg.data;
                this.showsharePoint = true;
                this.checkPPTandREQData('Sharepoint Assets','','if_case');
              }
              
            } else {
              this.showsharePoint = true;
              this.sharePointhasdata = true;
              this.checkPPTandREQData('Sharepoint Assets','sharePointData','else_case')
            }
          });

          //to get heatmap data
          this.opSubscription = this.companyDetailsService.getHeatmapData().subscribe((data: any)  => {
            let msg;
              msg = Object.assign({},data);

            if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.data)){
                let dataId = msg.company_id;
                if(this.currentId == dataId){
                  this.heatmapData = msg.data;
                  this.ShowHeatMap = true;
                }
              

            }else{
              this.ShowHeatMap = true;
              this.HeatMaphasdata = true;
             
            }
          });

          //to get Sharepoint data
          this.opSubscription = this.companyDetailsService.getHomeInitData().subscribe((data: any)  => {
            let msg;
              msg = Object.assign({},data);

              if(msg.companies.length == 0){
                this.common.changeMsgType(true);
                this.common.changeType(false)
              }
          });

          //get location map data
          this.opSubscription = this.companyDetailsService.getLocationMap().subscribe(
              (data: any)  => {
                let msg;
              msg = Object.assign({},data);
                    this.mapData = {};
                   if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.geographic_presence_data) && !this.common.isEmpty(msg.geographic_presence_data.company_data_v2)){
                    let dataId = msg.company_id;
                    if(this.currentId == dataId){
                      this.mapData.key = "";
                      this.mapData.data = msg.geographic_presence_data['company_data_v2'];
                      this.checkPPTandREQData('Geographic Presence','','if_case')
                    }
                   }else {
                      this.mapData.key = "";
                      this.mapData.data = [];
                      this.checkPPTandREQData('Geographic Presence','geographic_presence_data','else_case')
                      
                   }
               }
            );

            this.setDefaultTab();
            this.opService.setpptDataList(this.pptDataArr);
      } else {
        this.router.navigate(['/']);
      }
    })



  } 



  checkPPTandREQData(name_vall,key_vall,case_vall) {
    if(case_vall === 'if_case' && !this.pptDataArr.includes(name_vall)){
        this.pptDataArr.push(name_vall);
        for(var i = 0; i < this.toRequestSentDataArr.length; i++) {
          if(this.toRequestSentDataArr[i].name == name_vall) {
            this.toRequestSentDataArr.splice(i, 1);
              break;
          }
        }
        // console.log(name_vall,'if call')
    }
    if(case_vall === 'else_case' && !this.toRequestSentDataArr.find(item => item.name == name_vall)){
        this.toRequestSentDataArrFun({name:name_vall,key:key_vall});
        for(var i = 0; i < this.pptDataArr.length; i++) {
          if(this.pptDataArr[i] == name_vall) {
            this.pptDataArr.splice(i, 1);
              break;
          }
        }
        // console.log(name_vall,'else call')
    }
  }
  

  toRequestSentDataArrFun (type) {   
    this.toRequestSentDataArr.push(type);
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
        this.router.navigate([], { queryParams: { source: 'web' }, queryParamsHandling: 'merge' });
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
       this.common.setoppId(this.opportunityId);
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
