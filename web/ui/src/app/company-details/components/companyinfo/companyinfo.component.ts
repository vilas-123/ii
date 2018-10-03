import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { SlideInOutAnimation } from './../animations/animations';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { CompanyDetailsService } from "../../services/company-details.service";
import { Subscription } from 'rxjs';
import { OpportunitiesService } from "../../../shared/services/opportunities-service/opportunities.service";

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
  financeData:any;
  sharePointData:any;
  heatmapData:any = {};
  allData:any = {"user_statistics":{}, "companies":[]}
  newslist: any = [];
  swotData:any;
  showNewsBlock:boolean = false;
  constructor(private route: ActivatedRoute, private companyDetailsService : CompanyDetailsService, private router: Router, private common : CommonServiceService, private opService: OpportunitiesService,) {
   }
 
  ngOnInit() {
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
    this.classAddRemovefun('segment', 'add');

    //get routing parameters
    this.route.params.subscribe((params: Params) => {
      if(params['id']){
        this.accId = params['id'];
        this.companyDetailsService.sendInit({"query": "", "account_id": params['id']});

        this.opSubscription = this.opService.getInit().subscribe(
            (msg: any)  => {
                  this.common.showloader = false;
                 this.allData = msg;
                 if(msg && msg.hasOwnProperty('companies') && msg.companies.length){
                   //store in local storage
                   localStorage.setItem("searchData", JSON.stringify(msg));
                   this.router.navigate(['/']);
                 }
             }
          );

        //get overview of company
        this.opSubscription = this.companyDetailsService.getOverview().subscribe(
            (msg: any)  => {
                 this.companyOverView = msg;
                 if(msg && msg.hasOwnProperty('company_name')){
                   this.CompanyName = msg.company_name;
                 }

                 if(msg && msg.hasOwnProperty('company_data') && msg.company_data.hasOwnProperty('overview') && msg.company_data.overview.hasOwnProperty('summarized_description'))
                 {
                   this.aboutCompany = msg.company_data.overview.summarized_description;
                 }

             }
          );

          //to get logo & opportunuty details
          this.opSubscription = this.companyDetailsService.getLogo().subscribe((msg: any)  => {
              this.logo = msg.logo_path;
              this.currentOpp = msg.opportunities_in_pipelines;
              this.mrc = msg.mrc;
          });

          //to get ICT data
          this.opSubscription = this.companyDetailsService.getIctData().subscribe((msg: any)  => {
              if(msg && msg.hasOwnProperty('ict_data')){
                this.ictData = msg.ict_data;
              }

          });

          //to get get RecentDevelopment Data
          this.opSubscription = this.companyDetailsService.getRecentDevelopmentData().subscribe((msg:any)  => {
            if(msg && msg.hasOwnProperty('recent_development_data')){
              this.recentDevelopmentData = msg.recent_development_data;
            }
              // to get news list
              if(msg && msg.hasOwnProperty('recent_development_data')
                && msg.recent_development_data.hasOwnProperty('company_data')
                && msg.recent_development_data.company_data.hasOwnProperty('data')
                && msg.recent_development_data.company_data.hasOwnProperty('widget_data')){
                  this.allNewsData = msg.recent_development_data.company_data.data;
                  this.newslist =  msg.recent_development_data.company_data.widget_data;
                  this.showNewsBlock = true;
              }
          })

          //to get Finance data
          this.opSubscription = this.companyDetailsService.getFinanceData().subscribe((msg: any)  => {
              if(msg && msg.hasOwnProperty('finance')){
                this.financeData = msg.finance;
              }
          });

          //to get SWOT data 
          this.opSubscription = this.companyDetailsService.getSwotData().subscribe((msg: any)  => {
            if(msg && msg.hasOwnProperty('company_data')){
              this.swotData = msg.company_data
            }
           
        });
          //to get Sharepoint data
          this.opSubscription = this.companyDetailsService.getSharepointData().subscribe((msg: any)  => {
            if(msg && msg.hasOwnProperty('data')){
              this.sharePointData = msg.data;
            }
          }); 

          //to get heatmap data
          this.opSubscription = this.companyDetailsService.getHeatmapData().subscribe((msg: any)  => {
            if(msg && msg.hasOwnProperty('data')){
              this.heatmapData = msg.data;
              // console.log('heatmapData',this.heatmapData)
            }
          });

      } else {
        this.router.navigate(['/']);
      }
    })

  }


  public readmore(readmoretag, divName: string) {

    if (!this.readmoreclick) {
      readmoretag.innerText = 'Read Less';
      this.readmoreclick = true;
    } else {
      readmoretag.innerText = 'Read More';
      this.readmoreclick = false;
    }

    if (divName === 'overview-div') {
      this.animationState = this.animationState === 'out' ? 'in' : 'out';
    }

  }


  public expandanim(expandtag, type) {

    if (type === 'open') {
      expandtag.id = 'makefull';
      // console.dir(expandtag.previousElementSibling.style.display = "none")
      // console.dir(expandtag.nextElementSibling.style.display = "none")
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
      }, 300);
    }

    if (type === 'close') {
      expandtag.children[0].lastChild.classList.remove('slideshow');
      expandtag.children[0].lastChild.classList.add('slidehide');
      setTimeout(() => {
        expandtag.id = 'custom-padd';
        // console.dir(expandtag.previousElementSibling.style.display = "block")
        // console.dir(expandtag.nextElementSibling.style.display = "block")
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
    // this.router.navigateByUrl('/show-opportunities');
    let data = {"query": "", "account_id": this.accId, "opportunity_flag": true, "opportunity_id": ""};
    this.companyDetailsService.sendInit(data);

    //redirect to opprtunity page
    this.opSubscription = this.companyDetailsService.getOpportunities().subscribe(
      (msg: any)  => {
            if(msg){
              this.router.navigate(['/show-opportunities/'+this.accId]);
            }
        }
    );
  }

}
