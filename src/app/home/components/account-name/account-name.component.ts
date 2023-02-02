import { Component, OnInit,SimpleChanges } from '@angular/core';
import { Router } from '@angular/router';
import { Input } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { RecommendationService } from 'src/app/shared/services/recommendation/recommendation.service';
import * as introJs from 'intro.js/intro.js';
import { ToastrService } from 'ngx-toastr';
import { MatDialog } from '@angular/material';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
import { NewRequestFormComponent } from 'src/app/shared/components/new-request-form/new-request-form.component';
import { LocalStorageService } from 'src/app/v3-propensity/services/local-storage.service';
import { DownloadUsageReportFormComponent } from 'src/app/shared/components/download-usage-report-form/download-usage-report-form.component';
import { UploadAsmiDataComponent } from 'src/app/shared/components/upload-asmi-data/upload-asmi-data.component';
import { UploadglobaldataComponent } from 'src/app/shared/components/uploadglobaldata/uploadglobaldata.component';
import { WebTrackingComponent } from 'src/app/competition-market-positioning/components/web-tracking/web-tracking.component';
@Component({
  selector: 'app-account-name',
  templateUrl: './account-name.component.html',
  styleUrls: ['./account-name.component.css'],
})
export class AccountNameComponent implements OnInit {
  @Input() companies:any;
  @Input() propensity_page:boolean;
  @Input() collectionnum:any;
  @Input() headingText:any;
  @Input() newRequestBtn:boolean;
  @Input() checkV3ShareAccountLink:any;
  title:string;

  pageIsOpen = false;
  windowWidth;
  windowHeight;
  currentCard;
  nCards;
  cards;
  cover:any;
  companyIcon:string;

  maxpage:number = 4;
  selectedPage:any;
  currentPage:any = 1;
  limit:any = 16;
  companieDataLoading = true;
  newCompaniersData = [];
  followLabel = [];
  showDownloadReportAndUpdateAsmiBtn:boolean = false;
  DownloadReportAndUpdateAsmiEmailIds:any = [];
  showUpdateAsmiBtn:boolean = false;
  showwebtrakBtn:boolean = false;
  constructor(private router: Router,
    private common : CommonServiceService,
    private oppservice:OpportunitiesService,
    private recommendationService: RecommendationService,
    private toastr: ToastrService,
    public dialog: MatDialog,
    private localStorageService:LocalStorageService,
    private v3propensityService : V3PropensityService) { }

  ngOnInit() {
    this.windowWidth = window.innerWidth;
    this.windowHeight = window.innerHeight;
    this.cover = document.getElementById('cover');
    this.companyIcon = 'assets/images/company-icon.png';
    this.selectedPage = 1;
    this.localStorageService.remove('tab_home');
    this.localStorageService.remove('tab_existing_relationship');
    this.localStorageService.remove('tab_account_overview');
    this.localStorageService.remove('tab_business_perspective');
    this.localStorageService.remove('tab_it_perspective');
    this.localStorageService.remove('tab_customer_intent');
    this.localStorageService.remove('tab_potential_opportunities');
    
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      this.DownloadReportAndUpdateAsmiEmailIds = this.common.getDownloadReportAndUploadDataEmailIds();
      if(this.DownloadReportAndUpdateAsmiEmailIds.hasOwnProperty('download_access')){
        if(this.DownloadReportAndUpdateAsmiEmailIds.download_access){
          this.showDownloadReportAndUpdateAsmiBtn = (this.DownloadReportAndUpdateAsmiEmailIds.download_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
        }
      }
      if(this.DownloadReportAndUpdateAsmiEmailIds.hasOwnProperty('upload_access')){
        if(this.DownloadReportAndUpdateAsmiEmailIds.upload_access){
          this.showwebtrakBtn = (this.DownloadReportAndUpdateAsmiEmailIds.upload_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
          this.showUpdateAsmiBtn = (this.DownloadReportAndUpdateAsmiEmailIds.upload_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
        }
      }
      //console.log('---------------->'+this.showDownloadReportAndUpdateAsmiBtn,this.DownloadReportAndUpdateAsmiEmailIds);
    }
  }
  ngOnChanges(changes: SimpleChanges) {
    this.title = this.headingText;
    // console.log('collectionnum aaouut===>',this.collectionnum);
    if(this.companies.length !== 0 ){
      this.companieDataLoading = false;
    }
    if(!this.common.isEmpty(this.companies)){
      //console.log("pooooooo")

      this.newCompaniersData = [];
      this.companies.forEach(obj => {
        let account_access = true;
        let request_sent = false;
        let request_denied = false;
        let clickable = true;
        let following = false;
        let isV3 = false;

        if(obj.hasOwnProperty('following')){
          following = obj.following;
        }

        if(obj.hasOwnProperty('account_access')){
          account_access =  obj.account_access;
          clickable = false;
        }
        if(obj.hasOwnProperty('request_sent')){
          request_sent = obj.request_sent;
          clickable = false;
        }
        if(obj.hasOwnProperty('request_denied')){
          request_denied = obj.request_denied;
          clickable = false;
        }
        if (obj.hasOwnProperty('v3')){
          isV3 = obj.v3;
        }
        let newObjectData = {
          account_access,
          account_id: obj.account_id,
          account_name:obj.account_name,
          logo_path: obj.logo_path,
          request_sent,
          request_denied,
          clickable,
          following: following,
          isV3: isV3
        }
        this.newCompaniersData.push(newObjectData);
        // console.log('newCompaniersData',this.newCompaniersData);
      });
    }

    this.followLabel=[];

    if(this.newCompaniersData.length){
      this.newCompaniersData.forEach(obj => {
        this.followLabel.push("Following");
      })
    }

  }

  ngDoCheck(): void {
    if((this.currentPage !== this.selectedPage) && (this.collectionnum !== 0)){
      let pagenum = this.selectedPage;
      this.pageUpdate(pagenum);
      this.currentPage = this.selectedPage;
    }

  }

  pageUpdate(pagenum){
   let query = {
      filters:{
        offset: (pagenum - 1) * 16,
        limit: this.limit
      },
      page: 'propensity_page'
    }
  //  console.log('sendPageDta send emit',query);
   this.companieDataLoading = true;
   this.oppservice.sendInit(query);
  }

  noAccessClick(tag){
    tag.classList.add('ShowPopUP');
    // console.dir(tag.classList);
     //introJs().clear();
  }

  sendReq(e,data,i){
    e.stopPropagation();
    // console.log('data',{ "account_request": true, "account_id": data.account_id, 'page': 'propensity' });
    this.newCompaniersData[i] = {
      account_access:data.account_access,
      account_id: data.account_id,
      account_name:data.account_name,
      logo_path: data.logo_path,
      request_sent:true,
      clickable:data.clickable
    }
    this.recommendationService.sendInit({ "account_request": true, "account_id": data.account_id, 'page': 'propensity' });
  }


  /* When a card is clicked */
  public onCardClick(e, card, accountData) {
    e.preventDefault();
    if(e.target.className.indexOf("followCustomButton") == -1){
      this.currentCard = card;
      this.animateOutCard()
      setTimeout (() => {
        this.animateCoverUp(this.currentCard)
      }, 200)

      setTimeout (() => {
        this.common.intro.exit();
        if (accountData.isV3){
          this.common.accountId = accountData.account_id;
          this.router.navigate(['/v3-propensity', accountData.account_id]);
        }  
        else
          this.router.navigate(['/company-info/'+accountData.account_id]);
        this.common.setAccountId(accountData.account_id);
      }, 500);
    }

  }

  public opportunitieClick(card,accountData) {
    this.currentCard = card;
    this.animateOutCard()
    setTimeout (() => {
      this.animateCoverUp(this.currentCard)
    }, 200)

    setTimeout (() => {
      this.router.navigate(['/show-opportunities/'+accountData.account_id+'/'+accountData.opportunity_id]);
    }, 500);

  }

  public animateCoverUp(card) {
    var cardPosition = card.getBoundingClientRect();
    var cardStyle = getComputedStyle(card);
    this.setCoverPosition(cardPosition);
    this.setCoverColor(cardStyle);
    this.scaleCoverToFillWindow(cardPosition);

    setTimeout (() => {
      window.scroll(0, 0);
      this.pageIsOpen = true;
    }, 300)

  }

  public setCoverPosition(cardPosition) {
    this.cover.style.left = cardPosition.left + 'px';
    this.cover.style.top = cardPosition.top + 'px';
    this.cover.style.width = cardPosition.width + 'px';
    this.cover.style.height = cardPosition.height + 'px';
  }

  public setCoverColor(cardStyle) {
    this.cover.style.backgroundColor = cardStyle.backgroundColor;
  }

  public scaleCoverToFillWindow(cardPosition) {
    var scaleX = this.windowWidth / cardPosition.width;
    var scaleY = this.windowHeight / cardPosition.height;
    var offsetX = (this.windowWidth / 2 - cardPosition.width / 2 - cardPosition.left) / scaleX;
    var offsetY = (this.windowHeight / 2 - cardPosition.height / 2 - cardPosition.top) / scaleY;
    this.cover.style.transform = 'scaleX('+scaleX+') scaleY('+scaleY+') translate3d('+(offsetX)+'px, '+(offsetY)+'px, 0px)';
  }

  public resize() {
    if (this.pageIsOpen) {
      var cardPosition = this.cover.getBoundingClientRect();
      this.setCoverPosition(cardPosition);
      this.scaleCoverToFillWindow(cardPosition);
    }
    this.windowWidth = window.innerWidth;
    this.windowHeight = window.innerHeight;
  }


  animateOutCard() {
    var animCards = document.getElementsByClassName('card-anm');
    for (var i = 0; i < animCards.length; i++) {
       this.addClass(animCards[i])
    }
  }

  addClass(el) {
    setTimeout (() => {
      el.classList.add('out');
    }, 100)
  }

  //function for follow/unfollow
  sendFollowStatus(e, accountData, index){
    e.preventDefault();
    let filters = {};
    filters['offset'] = (this.newCompaniersData.length == 1) ? ((this.selectedPage - 2) * 16) : (this.selectedPage - 1) * 16;
    filters['limit'] = this.limit;

    // console.log("dfdfdf", e)
    if(e.target.className.indexOf("followCustomButton") != -1){
      let action = (this.followLabel[index] == "Following") ? "follow" : 'unfollow';
      this.oppservice.sendFollowRequest({"follow_request":true,"account_id":accountData.account_id,"action":action, "call_from": "landing_page", "filters": filters});
      this.companieDataLoading = true;
    }
  }

  //function to change follow button label
  changeFollowLabel(index){
    this.followLabel[index] = (this.followLabel[index] == "Following") ? "Unfollow": "Following";
  }
  openNewRequestForm($event){

    this.sendTrackData("New Request");

    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(NewRequestFormComponent, {
      width: '50%',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section: "Home",
        subsection: "Home",
        widget: "Home",
        showAccountFlag: true,
        zone: "landing page"
      }
    });
  }
  sendTrackData(widget = ""){
    let localData = this.common.getLocalData(0);
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], "Home", "", widget, [], "", "", "", "landing page");
  }
  downUsageReportForm($event){
    console.log('downUsageReportForm($event)',$event);
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(DownloadUsageReportFormComponent, {
      width: '50%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showDownloadReportAndUpdateAsmiBtn: this.showDownloadReportAndUpdateAsmiBtn
      }
    });
  }
  updateAsmiData($event){
    // console.log('updateAsmiData===>',$event);
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(UploadAsmiDataComponent, {
      width: '65%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showUpdateAsmiBtn: this.showUpdateAsmiBtn
      }
    });
  }
  upwebtrackData($event){
    // console.log('updateAsmiData===>',$event);
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(WebTrackingComponent, {
      width: '75%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showwebtrakBtn: this.showwebtrakBtn
      }
    });
  }
  updateNewAsmiData($event){
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(UploadglobaldataComponent, {
      width: '65%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showUpdateAsmiBtn: this.showUpdateAsmiBtn
      }
    });
  }
}
