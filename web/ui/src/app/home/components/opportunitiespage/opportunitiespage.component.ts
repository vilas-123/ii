import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Params } from '@angular/router';
import { CompanyDetailsService } from '../../../company-details/services/company-details.service';
import { Subscription } from 'rxjs';
import {FormControl} from '@angular/forms';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-opportunitiespage',
  templateUrl: './opportunitiespage.component.html',
  styleUrls: ['./opportunitiespage.component.css']
})



export class OpportunitiespageComponent implements OnInit {
  accId = 0;
  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  overview: string;
  readmoreclick: boolean; 
  aboutCompany: string; 
  CompanyName: string;
  opSubscription : Subscription;
  recentDevelopmentData = "";
  allNewsData:any;
  newslist: any = [];
   
  bid_category:any;
  product_lob:any;
  region:any;
  owner_name:any;
  total_mrc:any;
  stage_name:any;
  insights:any;
  insights_total_count:any;
  insights_total_mrc:any;
  insights_user_opportunities_count:any;
  insights_user_opportunities_mrc:any;

  showNewsBlock:boolean = false;
  newHasData:boolean = false;
  commonHasData:boolean = false;
  showCommonBlock:boolean = false;

  opportunity_id:any;
  opportunitiesArr:any = [];

  stepArr:any = [];
  showstep  = false;
  stepClassArr:any = []; 
  stepClassObj:any = {};
  constructor(private route: ActivatedRoute, private companyDetailsService : CompanyDetailsService,private common : CommonServiceService) {

   }

  ngOnInit() {

    this.stepArr = ['identified','qualified','shortlisted','proposal_sent','verbal_agreement'];
    this.stepClassArr = ['steps', 'steps-1', 'relative', 'Unidentied-step'];
    this.setDefaultClasses();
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
        //send init
        this.companyDetailsService.sendInit({"query": "", "account_id": params['id'], "opportunity_flag": true, "opportunity_id": ""});

        this.opSubscription = this.companyDetailsService.getOpportunities().subscribe((msg: any)  => {
            if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.opportunity_data)){  
              if(msg.opportunity_data.hasOwnProperty('opportunities_list')){
                this.opportunitiesArr = msg.opportunity_data.opportunities_list;
              }
              if(msg.opportunity_data.hasOwnProperty('bid_category')) {
                this.bid_category= msg.opportunity_data.bid_category;
              }
              if(msg.opportunity_data.hasOwnProperty('product_lob')) {
                this.product_lob = msg.opportunity_data.product_lob;
              }
              if(msg.opportunity_data.hasOwnProperty('region')) { 
                this.region = msg.opportunity_data.region;
              }
              if(msg.opportunity_data.hasOwnProperty('owner_name')) {               
                this.owner_name = msg.opportunity_data.owner_name;
              }
              if(msg.opportunity_data.hasOwnProperty('total_mrc')) {
                this.total_mrc= msg.opportunity_data.total_mrc;
              }
              if(!this.common.isEmpty(msg.opportunity_data.stage_name)){
                this.stage_name = msg.opportunity_data.stage_name;
                this.setStepFinder(this.stage_name);
              }
              if(msg.opportunity_data.hasOwnProperty('opportunity_id')){
                this.opportunity_id = msg.opportunity_data.opportunity_id;
              }
              if(!this.common.isEmpty(msg.opportunity_data.insights)){
                this.insights_total_count = msg.opportunity_data.insights.total_count;
                this.insights_total_mrc = msg.opportunity_data.insights.total_mrc;
                this.insights_user_opportunities_count = msg.opportunity_data.insights.user_opportunities_count;
                this.insights_user_opportunities_mrc = msg.opportunity_data.insights.user_opportunities_mrc;
              }
              this.showCommonBlock = true;
            } else {
              this.commonHasData = true;
              this.showCommonBlock = true;
            }
       
        });

      }
    });


    //to get get RecentDevelopment Data
    this.opSubscription = this.companyDetailsService.getRecentDevelopmentData().subscribe((msg:any)  => {
      console.log(msg)
      if(!this.common.isEmpty(msg)
      && !this.common.isEmpty(msg.recent_development_data) ){
        this.recentDevelopmentData = msg.recent_development_data;
      }
      if(!this.common.isEmpty(msg)
        && !this.common.isEmpty(msg.recent_development_data) 
        && !this.common.isEmpty(msg.recent_development_data.company_data)
        && !this.common.isEmpty(msg.recent_development_data.company_data.data) 
        && !this.common.isEmpty(msg.recent_development_data.company_data.data.widget_data)) {
          this.allNewsData = msg.recent_development_data.company_data.data;
          this.newslist =  msg.recent_development_data.company_data.widget_data;
          this.showNewsBlock = true;
        } else {
          this.newHasData = true;
          this.showNewsBlock = true;
        }

    })


  }

  setDefaultClasses(){
    let cnt = 0;
    for (const step of this.stepArr) {
        this.stepClassObj[cnt] = ['steps', 'relative', 'Unidentied-step'];
        cnt ++;
    }
  }
  setStepFinder(stepname:string) {
    let index = this.stepArr.indexOf(stepname);
    if( index !== -1){
      // this.setStepStatus(stepname);
    } else { // dynamic step found
      this.stepArr.push(stepname);
    }
    // set all classes
    this.setStepStatus(stepname);

  }
  // check all classes of steps
  setStepStatus(stepname){
    let index = this.stepArr.indexOf(stepname);
    if( index !== -1){
      // match found so add active class
      this.stepClassObj[index] = ['steps', 'relative', 'Unidentied-step'];
      this.stepClassObj[index].push("active-step");
      // done class in all older steps
      for(let ind = index - 1; ind >= 0; ind--){
        this.stepClassObj[ind] = ['steps', 'relative', 'Unidentied-step'];
        this.stepClassObj[ind].push("identied-step");
      }
    }
  }



  selectOpp(value){
    this.companyDetailsService.sendInit({"query": "", "account_id": this.accId, "opportunity_flag": true, "opportunity_id": value});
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

}
