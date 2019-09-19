import { Component, OnInit,SimpleChanges } from '@angular/core';
import { Router, ActivatedRoute ,NavigationEnd ,UrlTree , UrlSegmentGroup,UrlSegment,PRIMARY_OUTLET} from '@angular/router';
import { HeaderService } from '../../services/header-service/header.service'
import { CommonServiceService } from '../../services/common/common-service.service';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { Params } from '@angular/router';
import { map, filter,} from 'rxjs/operators';
import { Observable } from 'rxjs';
import { OnDestroy } from '@angular/core';
import { IPopup } from 'ng2-semantic-ui';

import { ConfirmModal } from '../modal-popup/modal-popup.component';
import { ViewChild } from '@angular/core';
import { SuiModalService, ModalSize } from 'ng2-semantic-ui';
import { AfterViewInit } from '@angular/core';
declare function require(path: string);
@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
})
export class HeaderComponent implements OnInit, OnDestroy{

  logo_path:string;
  userName:string;
  location:string;
  type:any;
  showmsg:any = false;
  showcheckbox = false;
  opSubscription : Subscription;
  opListSubscription : Subscription;
  opPrSubscription : Subscription;
  Subscription : Subscription;
  mailerpopup:boolean = false;
  userType: string = "";
  emailerData: any = [];
  allEmailerData: any = {};
  btnClases: any = [];
  mainBtnClases: any = [];
  mainLoader: boolean = true;
  prviewReqFlag : boolean = false;
  showSearchBar:boolean = false;
  isPropensityUrl:boolean = false;
  goToPropensityHome:boolean = false

  // public url = 'http://35.230.19.148:7054/autocomplete';
  public url = 'https://asmiuat.com/autocomplete';
  // public url = 'http://115.110.89.110:7054/autocomplete';

  public search = '';

    public size:ModalSize = ModalSize.Normal;
  constructor(
    private  router: Router,
    private _routerAct: ActivatedRoute,
    private headerService : HeaderService,
    public common : CommonServiceService,
    private opService : OpportunitiesService,
    private route: ActivatedRoute,
    public modalService:SuiModalService,

    )
    {


    }

    ngOnDestroy(): void {
      if(this.opSubscription){
        this.opSubscription.unsubscribe();
      }
      if (this.opListSubscription) {
          this.opListSubscription.unsubscribe();
      }
      if (this.opPrSubscription) {
          this.opPrSubscription.unsubscribe();
      }
    }

  ngOnInit() {
    this.common.showHeader = false;
    this.btnClases = ['ui', 'button', 'headCustomBtn', 'addbtn', 'pointer'];
    this.mainBtnClases = ['ui', 'button', 'headCustomBtn'];
    this.mainLoader = true;

    //check limited flag present in url or not
    // if(this.route.snapshot.queryParamMap.get("limited_view")){
    //   this.common.showHeader = false;
    // } else {
    //   this.common.showHeader = true;
    // }

    this.router.events.pipe(
             filter(event => event instanceof NavigationEnd)
         ).subscribe((event) => {
          //  console.log("events", event);

          if(event['url'].indexOf('company-details') == -1){
            this.common.showHeader = true;
          }

        let userData: any = this.common.getLocalData(0);
        console.log("events",userData);
        if(!this.common.isEmpty(userData)) {
            if(userData.usertype){
              this.userType = userData.usertype;

              // call for email data
              this.emailerData = [];
              if (this.userType == "analyst") {
                  this.opListSubscription = this.opService.getEmailerList().subscribe((msg: any)  => {
                        this.mainLoader = false;

                        this.mainBtnClases = ['ui', 'button', 'headCustomBtn'];
                        this.emailerData = msg;
                  });
              }
            }
        }

    });


    this.emailerData = [];




    this.logo_path = require('../../../../assets/images/assistLogo.png');
    this.userName = "A";
    this.router.events.subscribe(events => {
      if (events instanceof NavigationEnd) {
          let url = events.url;
          // this.location like : ('/team;id=33')
          this.isPropensityUrl =  (url.indexOf("propensity_home") !== -1);

          this.goToPropensityHome = (url.indexOf("propensity") !== -1);
          if (url.indexOf("company-details") !== -1) {
              this.location = "company-details";
          }
          else if (url.indexOf("show-opportunities") !== -1) {
            this.location = "show-opportunities";
          } else {
              this.location = "";
          }
          this.changeSearchBarValue(this.isPropensityUrl,this.goToPropensityHome,this.userType)
        }
      });

      // console.log('this.search',this.search);


  }

  ngOnChanges(changes: SimpleChanges) {
    this.changeSearchBarValue(this.isPropensityUrl,this.goToPropensityHome,this.userType);
     // //to get Sharepoint data
          // this.opSubscription = this.companyDetailsService.getHomeInitData().subscribe((msg: any)  => {
          //     if(msg.companies.length == 0){
          //       this.common.changeMsgType(true);
          //       this.common.changeType(false)
          //     }
          // });

  }

  changeSearchBarValue(isPropensityUrl,goToPropensityHome,userType){
    console.log('====>',isPropensityUrl || goToPropensityHome || userType == "analyst");

    if(isPropensityUrl || goToPropensityHome || userType == "analyst"){
      this.showSearchBar = true;
    }else{
      this.showSearchBar = false;
    }
  }





  getList(popup:IPopup) {
    this.mainLoader = true;
    this.opService.requestEmailerList(this.common.opportunityId);

  }
  hideMailerPopup(vall) {
    this.mailerpopup = vall;
  }
  generateReport() {
    this.showcheckbox = !this.showcheckbox;
    this.common.checkBoxType(this.showcheckbox);
  }


  sendQuery(query){

    if(query) {
      this.search = query;
      this.common.changeMsgType(false)
      this.common.changeType(true)
      // if (this.isPropensityUrl || this.goToPropensityHome) {
      //   let data = {"query": query,"page": 'propensity_page'};
      //   this.headerService.sendQuery(data);
      //   this.router.navigate(['/propensity_home']);
      // }
      // else {
        let data = {"query": query};
        console.log('data',data);
        this.headerService.sendQuery(data);
        this.router.navigate(['/home']);
      // }
      this.common.currentType.subscribe(type => this.type = type)
      this.common.currentmsgType.subscribe(res => {this.showmsg = res;})
    }
  }


  goToHome(){
    // if (this.isPropensityUrl || this.goToPropensityHome) {
    //   this.router.navigate(['/propensity_home']);
    // }else if (this.userType == "analyst") {
    //   this.router.navigate(['/analyst-page']);
    // }else {
      this.router.navigate(['/home']);
    // }
  }



  // preview of emailer
  getPreview(id, popup){
    // if(this.opPrSubscription){
    //   this.opPrSubscription.unsubscribe();
    // }
    this.prviewReqFlag = true;
    this.opService.requestEmailerPreview(id, this.common.opportunityId);

    popup.close();
    // this.mailerpopup = !this.mailerpopup;
  }

  public open(data, flag):void {
    console.log("dattatatatata", flag);
    data['flag'] =flag;
    this.modalService
        .open(new ConfirmModal(data.html, data.emailer_id, this.size, data.flag))
        .onApprove(result => {
            console.log("dattatatatata", flag);

            // if(flag == 'send') {
            //   if(this.mailComp) {
            //     this.mailComp.saveEmailer(flag);
            //   }

            // }
            console.log("result----------", result);
            this.mailerpopup = false;
        })
        .onDeny(result => console.log("---------deny", result));
    }



}
