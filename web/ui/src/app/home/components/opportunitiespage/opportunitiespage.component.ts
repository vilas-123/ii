import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Params } from '@angular/router';
import { CompanyDetailsService } from '../../../company-details/services/company-details.service';
import { Subscription } from 'rxjs';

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

  opportunitiesArr:any = [];

  constructor(private route: ActivatedRoute, private companyDetailsService : CompanyDetailsService) {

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
    // tslint:disable-next-line:max-line-length
    this.aboutCompany = 'Apple Inc. (Apple) Designs, Manufactures, And Markets Mobile Communication And Media Devices, Personal Computers (Pcs), And Portable Digital Music Players, And Sells A Variety Of Related Software, Services, Accessories, Networking Solutions, And Third-Party Digital Content And Applications.';

    //get routing parameters
    this.route.params.subscribe((params: Params) => {
      if(params['id']){
        this.accId = params['id'];
        //send init
        this.companyDetailsService.sendInit({"query": "", "account_id": params['id'], "opportunity_flag": true, "opportunity_id": ""});

        this.opSubscription = this.companyDetailsService.getOpportunities().subscribe((msg: any)  => {
            if(msg && msg.hasOwnProperty('opportunity_data') && msg.opportunity_data.hasOwnProperty('opportunities_list')){
              this.opportunitiesArr = msg.opportunity_data.opportunities_list;
            }

        });

      }
    });
  }

  selectOpp(event){
    this.companyDetailsService.sendInit({"query": "", "account_id": this.accId, "opportunity_flag": true, "opportunity_id": event.target.value});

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
