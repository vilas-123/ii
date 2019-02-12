import { Component, OnInit,SimpleChanges } from '@angular/core';
import { Router, ActivatedRoute ,NavigationEnd ,UrlTree , UrlSegmentGroup,UrlSegment,PRIMARY_OUTLET, NavigationStart} from '@angular/router';
import { HeaderService } from '../../services/header-service/header.service'
import { CommonServiceService } from '../../services/common/common-service.service';
import { Subscription, Subscriber } from 'rxjs';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { Params } from '@angular/router';
import { map, filter,} from 'rxjs/operators';
import { Observable } from 'rxjs';
import { OnDestroy } from '@angular/core';
import { IPopup } from 'ng2-semantic-ui';

import { ConfirmModal } from '../modal-popup/modal-popup.component';
import { ViewChild } from '@angular/core';
import { SuiModalService, ModalSize } from 'ng2-semantic-ui';
import { MailerComponent } from '../mailer/mailer.component';
import { AfterViewInit } from '@angular/core';
declare function require(path: string);
@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
})
export class HeaderComponent implements OnInit, OnDestroy{

  @ViewChild(MailerComponent)
  private mailComp : MailerComponent;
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
  goToPropensityHome:boolean = false;
  pptPopup:boolean = false;
  pptResData:any;
  ResData:any;
  responseText:any;
  // public url = 'http://35.230.19.148:7054/autocomplete';
  public url = 'https://asmiuat.com/autocomplete';
  // public url = 'http://115.110.89.110:7054/autocomplete'; 
  public params = {
    hl: 'en',
    ds: 'yt',
    xhr: 't',
    client: 'asmiuat'
  };

  public search = '';
  public size:ModalSize = ModalSize.Normal;
  showpptBnt: boolean = false;
  pptPath: any;
  pptDataloaded: boolean = false;
  count= 0
  data_changed:boolean = true;

  pptSubscription : Subscription;
  currentId: string;
  constructor(
    private  router: Router,
    private _routerAct: ActivatedRoute,
    private headerService : HeaderService,
    private common : CommonServiceService,
    private opService : OpportunitiesService,
    private route: ActivatedRoute,
    public modalService:SuiModalService,
 
    ) 
    {
      this.common.currentType.subscribe(type => this.type = type);
      this.common.currentmsgType.subscribe(res => {this.showmsg = res;});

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

    // this.pptSubscription = this.opService.getpptData().subscribe(data => {
    //   console.log('==========================>data',data);
    //   if(!this.common.isEmpty(data)){
    //     this.showpptBnt = this.common.isEmpty(data['last_generated']);
    //     this.ResData = data['last_generated'];
    //     this.responseText = data['response'];
    //     this.pptPath = data['last_generated']['path'];
    //     this.pptDataloaded = true;
    //   }else{
    //     this.pptDataloaded = false;
    //   }
    // });

    

    this.btnClases = ['ui', 'button', 'headCustomBtn', 'addbtn', 'pointer'];
    this.mainBtnClases = ['ui', 'button', 'headCustomBtn'];
    this.mainLoader = true;

    this.router.events.pipe(
             filter(event => event instanceof NavigationEnd)
         ).subscribe((event) => {
          //  console.log("events", event);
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

                  if(this.opPrSubscription) {
                    this.opPrSubscription.unsubscribe();
                  }
                  this.opPrSubscription = this.opService.getEmailerPreview().subscribe((msg: any)  => {

                      this.mainLoader = false;
                      if(this.mailComp) {
                        this.mailComp.mainLoader = false;

                      }
                      let flag = "";
                      if(this.prviewReqFlag) {
                          flag = "preview";
                          this.prviewReqFlag = false;
                      } else {
                          flag = "send";

                      }
                      this.open(msg, flag);

                  });


              }
            }
        }

    });


    this.emailerData = [];
    this.logo_path = require('../../../../assets/images/asmi-logo.png');
    this.userName = "A";
    


    this.router.events.subscribe(events => {
      if (events instanceof NavigationEnd) {
          let url = events.url;

          if(url.indexOf("company-details") == -1){
            this.ResData = {};
            this.responseText = "";
            this.pptPath = "";
            this.pptDataloaded = false;
            if(this.pptSubscription){
              this.pptSubscription.unsubscribe();
            }
          }else{
            this.pptSubscription = this.opService.getpptData().subscribe(data => {              
              if(!this.common.isEmpty(data)){
                
                let dataId = data['company_id'];
                
                this.currentId = this.common.getCompanyId();
                if( this.currentId == dataId){
                  this.showpptBnt = this.common.isEmpty(data['last_generated']);
                  this.ResData = data['last_generated'];
                  this.responseText = data['response'];
                  
                  if(data.hasOwnProperty('data_changed')){
                    this.data_changed = data['data_changed'];
                  }else{
                    this.data_changed = true;
                  }
                  
                  this.pptPath = data['last_generated']['path'];
                  this.pptDataloaded = true;
                }
              }else{
                this.pptDataloaded = false;
              }
            });
          } 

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
          if(url.indexOf("alexa-response") !== -1){
            this.showSearchBar = false;
          }
        }
      });

  }

  ngOnChanges(changes: SimpleChanges) {
    this.changeSearchBarValue(this.isPropensityUrl,this.goToPropensityHome,this.userType);
  }

  changeSearchBarValue(isPropensityUrl,goToPropensityHome,userType){    
    if(isPropensityUrl || goToPropensityHome || userType == "analyst"){
      this.showSearchBar = true;
    }else{
      this.showSearchBar = false;
    }
    
  }


  addMailer(popup:IPopup) {
        this.allEmailerData = {};
        this.allEmailerData['analyst_statement'] = [];
        this.allEmailerData['asmi_statement'] = [];
        this.btnClases.push("loading");
        this.opService.requestEmailerData(this.common.opportunityId);
        if(this.opSubscription) {
          this.opSubscription.unsubscribe();
        }
      this.opSubscription = this.opService.getEmailerData().subscribe((msg: any)  => {

          if (!this.common.isEmpty(msg)) {
            this.allEmailerData = {};
            this.allEmailerData['analyst_statement'] = [];
            this.allEmailerData['asmi_statement'] = [];
              this.allEmailerData = msg;

              this.allEmailerData['widgets'] = this.common.opportunityPageDataStatus;
              this.btnClases = ['ui', 'button', 'headCustomBtn', 'addbtn', 'pointer'];
              popup.close();
              this.mailerpopup = true;

          }
      });
  }
  
  generatePPT(popup:IPopup,flag) {
    popup.close();
    this.pptPopup = true;
    this.pptResData = {flag:flag,response:this.ResData}
  }

  closeVallfunn(e){
    this.pptPopup = e;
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
      this.pptPopup = false;
      if (this.isPropensityUrl || this.goToPropensityHome) {
        let data = {"query": query,"page": 'propensity_page'};
        this.headerService.sendQuery(data);
        this.router.navigate(['/propensity_home']);
      }
      else {
        let data = {"query": query};
        this.headerService.sendQuery(data);
        this.router.navigate(['/home']);
      }
 
    }
  }
 

  goToHome(){
    
    
    this.search = '';
    console.log('search vall',this.search);

    if (this.isPropensityUrl || this.goToPropensityHome) {
      this.router.navigate(['/propensity_home']);
    }else if (this.userType == "analyst") {
      this.router.navigate(['/analyst-page']);
    }else {
      this.router.navigate(['/home']);
    }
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

            if(flag == 'send') {
              if(this.mailComp) {
                this.mailComp.saveEmailer(flag);
              }

            }
            console.log("result----------", result);
            this.mailerpopup = false;
        })
        .onDeny(result => console.log("---------deny", result));
    }



}
