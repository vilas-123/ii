import { Component, OnInit } from '@angular/core';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ActivatedRoute, Router } from '@angular/router';
import { HeaderService } from 'src/app/shared/services/header-service/header.service';

@Component({
  selector: 'app-propensity-home',
  templateUrl: './propensity-home.component.html',
  styleUrls: ['./propensity-home.component.css']
})
export class PropensityHomeComponent implements OnInit {


  title = 'ASMI';
  winHT:number;
  winWT:number;
  headerHt:number;
  resultHT:number;
  headSpace:number;
  allData:any = {"user_statistics":{}, "companies":[]}
  propensity_page: boolean = true;

  opportunitie :any = {"opportunities_in_pipelines": {}, "total": {}};
  opSubscription : Subscription;
  collectionnum:number;
  headingText: any;

  constructor(
    private opService: OpportunitiesService,
    private common : CommonServiceService,
    private route: ActivatedRoute,
    private router: Router,
    private headerService : HeaderService,
  ) { }
  ngOnDestroy(): void {
    if(this.opSubscription){
      this.opSubscription.unsubscribe();
    }

  }

  ngOnInit() {
    this.common.showGenerateReport = false;
    this.common.showIntro = true;
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    this.resultHT = this.winHT - this.headerHt;
    if(this.winWT <= 768){
      this.headSpace = this.headerHt+30;
    } else {
      // this.headSpace = this.headerHt;
      this.headSpace = this.headerHt-20;
    }

    this.common.changeMsgType(false);

    if(this.headerService.getSendInit() !== 'searchCall'){
      let data = {"query": "","page": 'propensity_page'};
      this.headerService.sendInit(data);
    }



    //check already present in localstorage
    if(localStorage.getItem("searchData")){
      this.allData = JSON.parse(localStorage.getItem("searchData"));
      localStorage.removeItem("searchData");
    } else {
      // this.opService.sendInit({});
      // this.common.showloader = fa;
      this.opSubscription = this.opService.getInit().subscribe(
          (msg: any)  => {
             console.log('callllllllllllll',msg, this.common.questions);

             //msg.asmi_intro=[];
             if(msg.hasOwnProperty('asmi_intro')){
              this.common.setQuestionsArr(msg.asmi_intro);
            }

             if(!this.common.isEmpty(msg) && msg.home_page && this.common.isEmpty(msg.companies)){

              this.common.changeMsgType(false);
                this.common.changeType(false);
             }else if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.companies)){
                this.common.changeMsgType(false);
                this.common.changeType(false)
                this.allData = msg;
                if(!this.common.isEmpty(msg.page) && msg.page == 'propensity_page'){
                  this.propensity_page = true;
                }else{
                  this.propensity_page = false;
                }
                if(msg.hasOwnProperty('count')){
                  this.collectionnum = msg.count;
                }else{
                  this.collectionnum = 0;
                }

                if(msg.hasOwnProperty('heading')){
                  this.headingText = msg.heading;
                }else{
                  this.headingText = "Your Accounts";
                }

                if(msg.hasOwnProperty('access_requests') && !this.common.isEmpty(msg.access_requests)){
                  let AccData =[];
                  AccData = msg.access_requests;
                  this.common.setAccesReqData(AccData);
                }else{
                  let AccData =[];
                  this.common.setAccesReqData(AccData);
                }

                if(msg.hasOwnProperty('marketing_user_email_id') && !this.common.isEmpty(msg.marketing_user_email_id)){
                  let marketingids = [];
                  marketingids = msg.marketing_user_email_id;
                  this.common.setMarketingEmailIds(marketingids);
                }else{
                  let marketingids = [];
                  this.common.setMarketingEmailIds(marketingids);
                }

              } else {
                this.common.changeMsgType(true);
                setTimeout(() => {
                  this.common.changeMsgType(false);
                },3000);
                this.common.changeType(false)
              }

              //questions are empty then run help tour
              //console.log("pppppppppppppppppppppp", this.common.questions)
              setTimeout(()=>{
                if(!this.common.isEmpty(this.common.questions) && this.common.getHiddenValue() == true && msg.heading == "Search Results" && this.common.getNextIntroValue() == true  && localStorage.getItem('enableTour') == 'true'){
                  this.common.intro.start().goToStepNumber(2);
                }
              }, 500)

           }
        );
    }

  }

  navigateToUrl(id){
    // changes the route without moving from the current view or
    // triggering a navigation event
    this.router.navigate([], {
     relativeTo: this.route,
     queryParams: {
       id: id
     },
     queryParamsHandling: 'merge',
     // preserve the existing query params in the route
     skipLocationChange: true
     // do not trigger navigation
   });
  }

}
