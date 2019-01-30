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
    console.log("====================================,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,");
    
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    this.resultHT = this.winHT - this.headerHt;
    if(this.winWT <= 768){
      this.headSpace = this.headerHt+30;
    } else {
      this.headSpace = this.headerHt;
    } 

    this.common.changeMsgType(false);
    
    if(this.headerService.getSendInit() !== 'searchCall'){
      let data = {"query": "","page": 'propensity_page'};
      this.headerService.sendInit(data);
    }
    
    
    console.log('this.headerService.initType',this.headerService.initType);
    
    //check already present in localstorage
    if(localStorage.getItem("searchData")){
      this.allData = JSON.parse(localStorage.getItem("searchData"));
      localStorage.removeItem("searchData");
    } else {
      // this.opService.sendInit({});
      console.log("called hherer");
      // this.common.showloader = fa;
      this.opSubscription = this.opService.getInit().subscribe(
          (msg: any)  => {
             console.log('call ==>',msg);
             if(!this.common.isEmpty(msg) && msg.home_page && this.common.isEmpty(msg.companies)){
              this.common.changeMsgType(false);
                this.common.changeType(false);
             }else if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.companies)){
                this.common.changeMsgType(false);
                this.common.changeType(false)
                this.allData = msg;
                console.log("all data", msg);
                if(!this.common.isEmpty(msg.page) && msg.page == 'propensity_page'){
                  this.propensity_page = true;
                }else{
                  this.propensity_page = false;
                }
                if(!this.common.isEmpty(msg.count)){ 
                  this.collectionnum = msg.count;
                }
                  
              } else {
                this.common.changeMsgType(true);
                setTimeout(() => {
                  this.common.changeMsgType(false);
                },3000);
                this.common.changeType(false)
              }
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
