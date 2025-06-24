import { Component, OnInit,SimpleChanges, Inject } from '@angular/core';
import { Router, ActivatedRoute ,NavigationEnd ,UrlTree , UrlSegmentGroup,UrlSegment,PRIMARY_OUTLET} from '@angular/router';
import { HeaderService } from '../../services/header-service/header.service'
import { CommonServiceService } from '../../services/common/common-service.service';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { Params } from '@angular/router';
import { map, filter,} from 'rxjs/operators';
import { Observable } from 'rxjs';
import { OnDestroy } from '@angular/core';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';

import { ConfirmModal } from '../modal-popup/modal-popup.component';
import { ViewChild, ElementRef } from '@angular/core';
import { SuiModalService, ModalSize } from 'ng2-semantic-ui';
import { MailerComponent } from '../mailer/mailer.component';
import { AfterViewInit } from '@angular/core';
import { RecommendationService } from '../../services/recommendation/recommendation.service';
import { MarketingViewComponent } from '../../../marketing-view/components/marketing-view/marketing-view.component';
import { MarketingService } from '../../../marketing-view/services/marketingService/marketing.service';
import { ModalService } from '../../services/modal-service/modal.service';
import {MatDialog, MatDialogRef, MAT_DIALOG_DATA} from '@angular/material/dialog';
import { HelpComponent } from '../help/help.component';
import * as introJs from 'intro.js/intro.js';
import {SettingformComponent} from '../settingform/settingform.component';

import * as jspdf from 'jspdf';
import html2canvas from 'html2canvas';
import 'jspdf-autotable';
import { EventEmitterService } from '../../services/event-emitter/event-emitter.service';
import * as d3 from 'd3';
import * as svg from 'save-svg-as-png';
import htmlToImage from 'html-to-image';
import pptxgen from "pptxgenjs";
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { HttpClient } from '@angular/common/http';
import { UploadglobaldataComponent } from 'src/app/shared/components/uploadglobaldata/uploadglobaldata.component';

declare function require(path: string);
@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
  styleUrls: ['./header.component.css']
})
export class HeaderComponent implements OnInit, OnDestroy{

  @ViewChild(MailerComponent)
  private mailComp : MailerComponent;
  private marketingComp : MarketingViewComponent;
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
  campaignListSubscription : Subscription;
  uploadeExcelPopup:boolean = false;
  userType: string = "";
  emailerData: any = [];
  allEmailerData: any = {};
  btnClases: any = [];
  mainBtnClases: any = [];
  mainLoader: boolean = true;
  prviewReqFlag : boolean = false;
  showSearchBar:boolean = false;
  isaccess :boolean = false;
  isPropensityUrl:boolean = false;
  goToPropensityHome:boolean = false;
  privType:any = "";
  requestedCount = 0;
  
  public url = 'https://asmiuat.com/autocomplete';
  
  public search = '';
  public size:ModalSize = ModalSize.Normal;
  AccessReqData:any[];
  AccessReqInterval: any;
  AccessReqDatatype:boolean = false;
  showMarketingViewButton = true;
  tableData: any = [];
  uniqueId = "";
  accessEmailArray = ['drishti.bhattarai@tatacommunications.com','shernia.sawhney@tatacommunications.com', 'raunaq.bathija@tatacommunications.com','mitali.juneja1@tatacommunications.com', 'padmanabhan.nammalwar@tatacommunications.com', 'Girish.Shukla@contractor.tatacommunications.com',
  'Shitij.Kakkar@contractor.tatacommunications.com',
  'Ankita.Sinha2@contractor.tatacommunications.com',
  'Rakesh.Kumar8@contractor.tatacommunications.com',
  'Arihant.Arora@contractor.tatacommunications.com',
  'shivam.bhardwaj@contractor.tatacommunications.com',
  'rahul.puri@contractor.tatacommunications.com',
  'mohit.parvanda@contractor.tatacommunications.com',
  'Praveen.Tripathi@contractor.tatacommunications.com',
  'Pallavi.Chauhan@contractor.tatacommunications.com',
  'Neeraj.Jain@contractor.tatacommunications.com',
  'Tanvi.Anand@contractor.tatacommunications.com',
  'pawan.kumar12@contractor.tatacommunications.com',
  'Sugandh.Srivastava@contractor.tatacommunications.com',
  'rishabh.dikshit@contractor.tatacommunications.com',
  'Anjali.Chola@contractor.tatacommunications.com',
  'Avirup.Chakraborty@contractor.tatacommunications.com',
  'Isha.Singh@contractor.tatacommunications.com',
  'mohit.negi@contractor.tatacommunications.com',
  'sahil.kalia@contractor.tatacommunications.com',
  'Saptarshi.Mitra@contractor.tatacommunications.com',
  'Shitij.Kakkar@contractor.tatacommunications.com',"sanjeev.menon@contractor.tatacommunications.com", "joseph.davis@tatacommunications.com", "divya.raghu@contractor.tatacommunications.com", "murali.a1@tatacommunications.com", "sumeet.khanna@contractor.tatacommunications.com"
 , 'Swati.Kumar@contractor.tatacommunications.com'];
  topAccountsViewArr = ['Sashi.Mohanty@tatacommunications.com', 'Drishti.Bhattarai@tatacommunications.com', 'shilpi.thakur@tatacommunications.com',  "joseph.davis@tatacommunications.com", "sanjeev.menon@contractor.tatacommunications.com", "divya.raghu@contractor.tatacommunications.com", "murali.a1@tatacommunications.com",];
  campaincenteraccess = ["pritesh.saparia@contractor.tatacommunications.com","Yukti.Kalra@tatacommunications.com", "girish.shukla@contractor.tatacommunications.com",
   "pallavi.chauhan@contractor.tatacommunications.com", "swati.kumar@contractor.tatacommunications.com", "Kapil.Baghel@tatacommunications.com",
   "neeraj.jain@contractor.tatacommunications.com", "Pushkal.Gupta@evalueserve.com", "Sourav.Mitra@tatacommunications.com",
    "Sakshi.Bakshi@tatacommunications.com", "isha.singh@contractor.tatacommunications.com", "Tanvi.anand@contractor.tatacommunications.com",
     "Prakhar.Shukla2@tatacommunications.com", "sakshi.gupta@contractor.tatacommunications.com", "Tushar.Deore2@tatacommunications.com",
      "Anandita.Kumari@tatacommunications.com", "Ankit.Kahol@tatacommunications.com", "Praveen.Tripathi@tatacommunications.com",
       "Shitij.Kakkar@contractor.tatacommunications.com", "jaideep.bajwa@tatacommunications.com", "Shubham.Pandey2@tatacommunications.com", 
       "Isha.Gulati@tatacommunications.com", "Neha.Mahajan@tatacommunications.com", "Harshit.Agarwal@tatacommunications.com", 
       "shiva.Gandhi@tatacommunications.com", "Arjun.Jadhav@tatacommunications.com", "Anamika.Bandyal@tatacommunications.com", 
       "Udiksha.Chandra@tatacommunications.com", "Rohit.Joshi3@tatacommunications.com", "Rishab.Sinha@tatacommunications.com", 
       "Aparna.Kashyap@tatacommunications.com", "Richa.Ganeriwala@tatacommunications.com", "Devrat.Parmar@tatacommunications.com",
       "Sashi.Mohanty@tatacommunications.com", "abhinav.saxena@tatacommunications.com", "Drishti.Bhattarai@tatacommunications.com",
        "Abhinav.Shukla@tatacommunications.com", "abhishek.nagar@tatacommunications.com", "Abhishek.Raj2@tatacommunications.com",
         "Ajeet.Dhale@tatacommunications.com", "akshay.dhamdhere@tatacommunications.com", "Alan.Tan@tatacommunications.com",
          "Alexander.Dsouza@tatacommunications.com", "Allen.Gojar@tatacommunications.com", "ameya.gondhalekar@tatacommunications.com",
           "Amit.Janmejai@tatacommunications.com", "sharma.amit@tatacommunications.com", "amit.sinharoy@tatacommunications.com",
            "Amrita.Dixit@tatacommunications.com", "anamika.shishodia@tatacommunications.com", "anindya.poddar@tatacommunications.com",
             "ankita.bhatia@tatacommunications.com", "Anuj.Verma@tatacommunications.com", "Aparna.Ghosh@tatacommunications.com",
              "Aparna.Kulkarni@tatacommunications.com", "Apoorva.Ahluwalia@tatacommunications.com", "Ashish.Kumar3@tatacommunications.com",
               "Ashutosh.Pathak@tatacommunications.com", "Asutosh.Kumar@tatacommunications.com", "Avijit.Saxena@tatacommunications.com",
                "Avinash.Ayyagari@tatacommunications.com", "Barbara.Ferlazzo@tatacommunications.com", "Ben.Bannister@tatacommunications.com",
                 "bijaya.basu@tatacommunications.com", "Bing.Tan@tatacommunications.com", "Bishwaroop.C@tatacommunications.com",
                  "David.Messenger@tatacommunications.com", "deepak.meher1@tatacommunications.com", "divya.anand@tatacommunications.com",
                   "Ekta.Shetty@tatacommunications.com", "Evelyn.Ang@tatacommunications.com", "Faisal.Mahmud@tatacommunications.com",
                    "Gaurav.Mahajan2@tatacommunications.com", "gautam.jha@tatacommunications.com", "Giovanni.Milo@tatacommunications.com",
                     "Janminder.Singh@tatacommunications.com", "Jimit.Goradia@tatacommunications.com", "Joey.Tan@tatacommunications.com",
                     "Justine.Manche@tatacommunications.com", "Kaveri.Krishnan@tatacommunications.com", "keyur.shah@tatacommunications.com",
                      "Kirsten.Megahan@tatacommunications.com", "Kostas.Kalkandis@tatacommunications.com", "Manesha.Banwait@tatacommunications.com", 
                      "manila.rauniyar@tatacommunications.com", "Mariana.Kaftan@tatacommunications.com", "Massimo.Farina@tatacommunications.com", 
                      "megha.dhawan@tatacommunications.com", "MEHUL.KAPADIA@tatacommunications.com", "michele.cotton@tatacommunications.com", 
                      "Mohit.Srivastava@tatacommunications.com", "namita.bahire@tatacommunications.com", "Narendra.Singh3@tatacommunications.com",
                       "Neeraj.Bihany@tatacommunications.com", "Perun.Dev@tatacommunications.com", "Pooja.Sharma1@tatacommunications.com",
                        "Pracheta.Mada@tatacommunications.com", "Prachi.Devkar@tatacommunications.com", "Praful.Gopal@tatacommunications.com", 
                        "pritam.onsker@tatacommunications.com", "rajarshi.p@tatacommunications.com", "rahul.agarwal1@tatacommunications.com",
                         "Raminder.Mamick@tatacommunications.com", "rashmi.idnani@tatacommunications.com", "Raunaq.Bathija@tatacommunications.com", 
                         "Richa.Gauba@tatacommunications.com", "Rinkle.Raval@tatacommunications.com", "ritesh.khobragade@tatacommunications.com", 
                         "roy.fernandes@tatacommunications.com", "Ruchi.Jain2@tatacommunications.com", "Sagar.Khandekar@tatacommunications.com", 
                         "saikat.das1@tatacommunications.com", "Sameer.Devnani@tatacommunications.com", "sangeetha.beedu@tatacommunications.com", 
                         "shaiwalini.tripathi@tatacommunications.com", "Shakti.Shivam@tatacommunications.com", "Shernia.Sawhney@tatacommunications.com", 
                         "Shilpi.Chaudhry@tatacommunications.com", "Shishir.Garg@tatacommunications.com", "shrutika.katkar@tatacommunications.com", 
                         "Siddharth.Gautam@tatacommunications.com", "Smita.Dave@tatacommunications.com", "Sonali.Pathak@tatacommunications.com", 
                         "Spriha.SarinMendiratta@tatacommunications.com", "stafford.trinidade@tatacommunications.com", "Steve.Brown@tatacommunications.com", 
                         "Suchi.Parth@tatacommunications.com", "Sudhir.Garg@tatacommunications.com", "Sukant.Sharma@tatacommunications.com",
                          "Teddy.Choi@tatacommunications.com", "Tushar.Raut@tatacommunications.com", "Vaibhav.Godbole@tatacommunications.com", 
                          "vidya.aranha@tatacommunications.com", "Vijay.Thomas@tatacommunications.com", "Vinoth.Tamilselvan@tatacommunications.com", 
                          "Vipin.Kumar2@tatacommunications.com", "Yateesh.Shetty@tatacommunications.com", "Yogesh.Pawar2@tatacommunications.com",
                           "Zuhamy.Villasenor@tatacommunications.com", "mohit parvanda@contractor.tatacommunications.com", "aritro.chatterjee@contractor.tatacommunications.com",
                            "pawan.kumar12@contractor.tatacommunications.com", "rishabh.dikshit@contractor.tatacommunications.com", 
    "praveen.tripathi@contractor.tatacommunications.com", "Anjali.Chola@contractor.tatacommunications.com", "tarun.sharma5@contractor.tatacommunications.com",
     "Shivam.bhardwaj@contractor.tatacommunications.com", "avron.fernandes@tatacommunications.com", "michael.ambrose@tatacommunications.com",
      "ingrid.eigenraam@tatacommunications.com", "karan.batra@tatacommunications.com", "manas.thube@tatacommunications.com", 
      "pranesh.kumar@tatacommunications.com", "Garima.Gaind@contractor.tatacommunications.com", "hemant.nikam@tatacommunications.com", 
      "janminder.singh@contractor.tatacommunications.com", "namita.bahire@contractor.tatacommunications.com", "prachi.devkar@contractor.tatacommunications.com", 
      "rashmi.idnani@contractor.tatacommunications.com", "vidulasantosh.yadav@contractor.tatacommunications.com", "Aakanksha.Gupta@tatacommunications.com",
       "Ajit.Nair@tatacommunications.com", "aman.agrawal@tatacommunications.com", "Amrita.Dixit@contractor.tatacommunications.com", 
       "Annu.Alexander@tatacommunications.com", "Anshul.Kaushesh@tatacommunications.com", "ashley.peterson@tatacommunications.com", 
       "ashraf.shaikh1@contractor.tatacommunications.com", "devashish.sharma@tatacommunications.com", "Louise.Crawford@tatacommunications.com", 
       "Megh.Amin@tatacommunications.com", "Mohsin.Khan2@tatacommunications.com", "Namita.Tiwari@tatacommunications.com", "nidhi.chauhan@tatacommunications.com",
        "Niket.Mohan@tatacommunications.com", "nishi.nangia@tatacommunications.com", "padmanabhan.nammalwar@tatacommunications.com", "pallavi.saxena@tatacommunications.com", 
        "piyush.advani@tatacommunications.com", "Pooja.Gupta@tatacommunications.com", "Pracheta.Mada@contractor.tatacommunications.com", "Prajakta.Ghone@tatacommunications.com",
         "ravi.pragasam@tatacommunications.com", "Sagar.Khandekar@contractor.tatacommunications.com", "sanjay.grover@tatacommunications.com", 
         "Satish.Mishra@tatacommunications.com", "saugata.bagchi@tatacommunications.com", "shilpi.thakur@tatacommunications.com", 
         "Shishir.Saxena@tatacommunications.com", "Sonali.Pathak@contractor.tatacommunications.com", "suvajit.de@tatacommunications.com", 
         "tanuj.gidwani@tatacommunications.com", "vasudev.kamath@tatacommunications.com", "Vijayendra.Singh@tatacommunications.com", 
         "vishal.tripathi@tatacommunications.com", "yuvesh.naik@tatacommunications.com","sanjeev.menon@contractor.tatacommunications.com",
         "arpit.sharma@contractor.tatacommunications.com", "divya.raghu@contractor.tatacommunications.com", "murali.a1@tatacommunications.com", "sumeet.khanna@contractor.tatacommunications.com",
  "joseph.davis@tatacommunications.com","yogesh.shivale@contractor.tatacommunications.com","sumeet.khanna@contractor.tatacommunications.com","sanjeev.nair2@contractor.tatacommunications.com"];


  showTopAccounts = false;
  hidden: boolean;
  hide = '';
  showLearningDashboard = false;
  showcampainDashboard = false;
  campaignsMenu = [];
  historyData = [{'name' : 'aaaa aaaa', 'tactic': 'Insights', 'created_date': '02/04/2019', 'download': 'sssssss', 'tracking_status': 'Track'}]

  showHistoryLoader = false;
  showDeleteHistoryPopup = false;
  deleteCampaignId = "";
  listPopup: IPopup;
  menuListPopup:IPopup;
  sPopup: IPopup;
  questions = <any>[];
  disableHeader = false;
  modalType = '';
  modalMsg = '';
  settingPopup:IPopup;

  @ViewChild('samplePopup') samplePopup: ElementRef;
  @ViewChild('query') queryInput: ElementRef;
  @ViewChild('hamburgerIcon') hamburgerIcon: ElementRef;

  // CommonServiceService: boolean;
  feedbackPopup: boolean;
  helpInfo: any;
  sampleImg: string;
  settingIconImg: string;
  newGifIconImg: string;
  hideVal: boolean;
  interval: any;

  pdfElementsArr = ['ictChart1', 'ictChart2', 'geographical_presence_graph', 'weeklyChart'];
  // pdfElementsArr = ['ictChart1', 'ictChart2'];
  pdfElementsUrlArr = [];
  downloadaccessuserids = [];
  createdWeekly = <any>[];
  checkWeekly = true;
  relationShipTable = false;
  showStartDiv = true;
  accountName = 'Oracle';
  weeklyY = <any>30;
  swotY = <any>40;
  chectIctInPdf = true;
  ictChartCount = <any>0;
  widgetsValue: any=[];
  keysOfPdfWidgets: any=[];
  propensityGraphData: any=[];
  propensityRelationshipSummeryChartBase64: any;
  showCompetitionAnalysisDataPopup:IPopup;
  showcompetitionAnalysisTemplate = false;
  showGenerateReportLink: boolean = false;
  relationRenderSub: any;
  displayState: Array<String> = ["none","none","none"];
  searchBarDisplay: String = "none";
  logoVisibility: String = "visible";
  searchIconDisplay: String = "block";
  mobileView: boolean = false;
  constructor(
    private  router: Router,
    private _routerAct: ActivatedRoute,
    private headerService : HeaderService,
    public common : CommonServiceService,
    private opService : OpportunitiesService,
    private route: ActivatedRoute,
    public modalService:SuiModalService,
    private recommendationService: RecommendationService,
    private globalConfig:SuiPopupConfig,
    private marketingService: MarketingService,
    public customModalService:ModalService,
    public dialog: MatDialog,
    private eventEmitterService: EventEmitterService,
    public breakpointObserver: BreakpointObserver,
    private http: HttpClient
    )
    {
      this.common.currentType.subscribe(type => this.type = type)
      this.common.currentmsgType.subscribe(res => {this.showmsg = res;})
      // this.common.tourHeaderWindow = true;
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
      if (this.relationRenderSub){
        this.relationRenderSub.unsubscribe();
      }
      this.propensityGraphData = [];
    }


    openHelpPopup(e){
      this.closeModal('helpModal');
      setTimeout(()=>{ // this will make the execution after the above boolean has changed
        // this.queryInput.nativeElement.focus();
      },0);
      // this.samplePopup.nativeElement.open();
      // this.sPopup = this.samplePopup.nativeElement;
      // this.sPopup.open();
      // console.log("jkkkkkkkkkkkkkkkkkkkkkk", this.samplePopup.nativeElement)
    }

    toggleSubMenu(index:number){
      this.displayState[index] = this.displayState[index] == "none" ? "block" : "none";
    }
    expandSearchBar(){
      this.searchBarDisplay = "block";
      this.searchIconDisplay = "none";
      this.logoVisibility =  "hidden";
    }
    collapseSearchBar(){
        this.searchBarDisplay = "none";
        this.searchIconDisplay = "block";
        this.logoVisibility = "visible";
    }

  ngOnInit() {
    // this.common.sharedData$
    //   .subscribe(sharedData => this.sharedData = sharedData);
    this.pdfElementsUrlArr = [];
    this.sampleImg = 'assets/images/helpIcon.png';
    this.settingIconImg = 'assets/images/gearIcon.png';
    this.newGifIconImg ='assets/images/new_icon.png';
    this.AccessReqData = [];
    this.tableData = [];
    this.modalType = '';
    this.modalMsg = '';
    this.hideVal = this.common.getHideHelpIconValue();
    this.showcompetitionAnalysisTemplate = true;
    this.opService.getPropensityGraphData().subscribe((msg: any)  => {
      this.propensityGraphData = msg;
    });
    this.relationRenderSub = this.common.currentRelationSummary.subscribe(value=>{
      if (value){
        this.showGenerateReportLink = value;
        this.common.isRelationsummaryRender.next(false);
      }
    })
    this.accessEmailArray = this.common.getMarketingEmailIds();  
    this.topAccountsViewArr = this.accessEmailArray;  
    
    
    // console.log('hederflag',this.hideVal)
    if (this.hideVal == true ){
      this.hide= 'hidden';
    }
    else if (this.hideVal == false || (this.questions == []) ){
      this.hide = '';
    }

    this.AccessReqInterval = setInterval(() => {
      this.AccessReqData = this.common.getAccesReqData();
      if(this.AccessReqData !== undefined && this.AccessReqData.length !== 0){
        clearInterval(this.AccessReqInterval);
        // console.log('AccessReqData==========>\n',this.AccessReqData);
        this.setReqCount(this.AccessReqData);
        if(this.AccessReqData.length > 0){
          this.AccessReqDatatype = true;
        }
      };
    }, 500);
    // let hiddenVal =this.common.getHiddenValue();
    // this.hidden = hiddenVal;
    // console.log("hide",this.hidden);
    // console.log("dsgf sdfg ksdjhfksjd skdfhsdjf");

    this.btnClases = ['ui', 'button', 'headCustomBtn', 'addbtn', 'pointer'];
    this.mainBtnClases = ['ui', 'button', 'headCustomBtn'];
    // this.mainLoader = true;

    // this.showcampainDashboard = this.campaincenteraccess.find(el=>el.toLowerCase()==''.toLowerCase()).length>0;
    // console.log(this.showcampainDashboard, "hvgugugjknkj")

    this.router.events.pipe(filter(event => event instanceof NavigationEnd)).subscribe((event) => {
        // console.log("OnInit router events", event);
        let userData: any = this.common.getLocalData(0);
        //console.log("events11 == ",userData.email);
        if(!this.common.isEmpty(userData)) {
          
          this.opSubscription = this.opService.getInit().subscribe(
            (msg: any)  => {
              if(msg.hasOwnProperty('download_report_and_upload_data')){
                //console.log('g50_access_list == ',msg.g50_access_list);
                this.downloadaccessuserids = msg.g50_access_list;  
                
                //console.log('userData.email is in lowercash ==',userData.email.toLowerCase());

                if(this.downloadaccessuserids.includes(userData.email.toLowerCase())){
                //if(this.downloadaccessuserids.includes(userData.email)){
                  this.isaccess = true;
                }

              }

              if(msg.hasOwnProperty('home_page')){
                if(msg.home_page){
                  if(msg.hasOwnProperty('marketing_user_email_id') && !this.common.isEmpty(msg.marketing_user_email_id)){
                    let marketingids = [];
                    marketingids = msg.marketing_user_email_id;
                    this.common.setMarketingEmailIds(marketingids);
                    this.topAccountsViewArr = marketingids;
                  }else{
                    let marketingids = [];
                    this.common.setMarketingEmailIds(marketingids);                
                    this.topAccountsViewArr = marketingids;
                  }
                  this.accessEmailArray = this.common.getMarketingEmailIds();
                  this.topAccountsViewArr = this.accessEmailArray;
                  this.showLearningDashboard = (this.accessEmailArray.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
                  this.showcampainDashboard = (this.campaincenteraccess.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
                  // this.showcampainDashboard = (this.cicButton.indexOf(userData.email)!= -1) ? true : false;
                  
                  
                  //Download report and upload/update data
                  if(msg.hasOwnProperty('download_report_and_upload_data') && !this.common.isEmpty(msg.download_report_and_upload_data)){
                    let download_report_and_upload_dataids = [];
                    download_report_and_upload_dataids = msg.download_report_and_upload_data;
                    this.common.setDownloadReportAndUploadDataEmailIds(download_report_and_upload_dataids);
                  }else{
                    let download_report_and_upload_dataids = [];
                    this.common.setMarketingEmailIds(download_report_and_upload_dataids);                
                  }
                }
              }
            });

            this.showTopAccounts = (this.topAccountsViewArr.indexOf(userData.email) != -1) ? true : false;

            if(userData.usertype){
              this.userType = userData.usertype; 
              // call for email data
              this.emailerData = []; 
              if (this.userType == "analyst") {
                  this.showSearchBar = true;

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
                      // console.log("fhh jfhg fjhgkjfd gdfhggf", this.prviewReqFlag);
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
          // this.location like : ('/team;id=33')
          this.isPropensityUrl =  (url.indexOf("propensity_home") !== -1);

          ///// only for Propensity////////////////
            if((url.indexOf("home") !== -1)){
              this.router.navigate(['/']);
            }
          ////////////////////////////////////////

          //show or hide marketing view button
          if((url.indexOf("marketing-view") !== -1)){
            this.showMarketingViewButton = false;
          } else {
            this.showMarketingViewButton = true;
          }

          this.goToPropensityHome = (url.indexOf("propensity") !== -1);
          if (url.indexOf("company-details") !== -1) {
              this.location = "company-details";
          }
          else if (url.indexOf("show-opportunities") !== -1) {
            this.location = "show-opportunities";
          } else if (url.indexOf("marketing-view") !== -1) {
            this.location = "marketing-view";
          } else {
              this.location = "";
          }
        }
      });

      //set excel upload history data
      this.getUploadExcelCall();

      //set mobileView boolean using breakpoint
      this.breakpointObserver
      .observe(['(min-width: 769px)'])
      .subscribe((state: BreakpointState) => {
        if (state.matches) {
          this.mobileView = false;
        } else {
          this.mobileView = true;
        }
      });
  }
  terrr:boolean=true;
  datas:boolean=false;
  matrix:string="matrx"
  // sharedData: string;
  showAccountTemplates(){  
    //this.common.sendClickEvent(this.terrr);
    this.router.navigate(['/summary-view']); 
  }
  showaccountGridTemplate(){
    //console.log('header components ts == this.datas ==',this.datas);
    //this.common.sendClickEvent(this.datas); 
    this.router.navigate(['/deep-dive']);
  }
  showAccountMatrix(){
   // this.common.sendClickEvent(this.matrix); 
    this.router.navigate(['/matrix-view']); 
  }
  ngAfterViewInit(){
    
    setTimeout(() => {
      // this.openDialog();
      this.common.headerStyle = true;

      //this.questions.question = ''
      localStorage.setItem('showHelpTour', 'true');

      this.questions = this.common.getQuestionsArr();

      if(window.location.href.indexOf("company-info") == -1){
        if(this.common.questions.length)
        {
          this.openModal('helpModal');
        }
      }


      // if(this.questions.length != 0)
      // {
      //   this.openModal('helpModal');
      // }
      const nextintroval = this.common.getNextIntroValue()
      this.hideVal = this.common.getHideHelpIconValue();
      // console.log('hederflag',this.hideVal);
      // console.log('headerintro',nextintroval)
      // if (this.hideVal == true && nextintroval == false){
      //   this.hide= 'hidden';
      // }
      // else if(this.hideVal == false ){
      //   this.hide = '';this.common.setHideHelpIconValue('false');
      // }
    },1500);
  }

  openHelpTour(event){
    //helptourbutton click

    this.common.setHiddenValue(true);
    this.common.setNextIntroValue(true);
    localStorage.setItem('enableTour','true');
    // console.log(localStorage.setItem('enableTour','true'),"stdfhhggnnn")
    localStorage.setItem('showHelpTour', 'true');
    if(window.location.href.indexOf("company-info") == -1){
      let headerClass = document.getElementsByClassName('header-section')[0];
      headerClass.classList.remove("header-class");
      this.common.intro.start().goToStep(1);

        this.feedbackPopup = false;

    }
    else {
      this.common.intro.setOptions({
        doneLabel:'Done'
      });

      this.interval = setInterval(() => {

                if(this.common.widgetsLoaded){
                  clearInterval(this.interval);
                  this.common.intro.start().goToStep(2);
                }
              }, 2000);

      //this.common.intro.start().goToStep(2);
    }
  }

  firstComponentFunction(e){
    this.eventEmitterService.onFirstComponentButtonClick(e);
  }

  //generate propensity div page
  generatePropensityCanvas(pdf){
    var _thisEle = this;
    var opService = this.opService;
    let plusEle: HTMLElement;
    plusEle = document.getElementsByClassName('plus square')[0] as HTMLElement;
    plusEle.style.display = 'none';
    
    htmlToImage.toPng(document.querySelector("#propensityChart"))
      .then((dataUrl) => {

        if(this.widgetsValue[this.keysOfPdfWidgets.indexOf("affinity")]){
          pdf.addPage();
          pdf.setFontSize(20);
          pdf.text('Product Affinity Matrix', 20, 25);

          pdf.addImage(dataUrl, 'PNG', 20, 40, 180, 80);
        }

        plusEle.style.display = 'block';

        //create relationship table
        if(!this.common.isEmpty(this.common.relationshipProds) && this.widgetsValue[this.keysOfPdfWidgets.indexOf("relation")]){
          pdf.addPage();
          pdf.setFontSize(20);
          pdf.text('Relationship Summary', 13, 25);
          this.addRelationshipTable(pdf);
        }

        //create overView table
        this.addOverviewTable(pdf);
        
        // Marketing Activites and Engagement AND relationship summery graph
        if(!this.common.isEmpty(this.propensityGraphData.graph_data)){
          this.addMarketingActivitesAndEngagementTable(pdf);

          if(!this.common.isEmpty(this.propensityRelationshipSummeryChartBase64)){
            if (this.propensityRelationshipSummeryChartBase64.length > 7){
              pdf.addPage();
              pdf.setFontSize(20);
              pdf.text('Relationship Summary', 15, 25);
              pdf.addImage(this.propensityRelationshipSummeryChartBase64, 'PNG', 10, 30, 200, 160);
            }
          }
        }
        
        //create swot page
        if(this.widgetsValue[this.keysOfPdfWidgets.indexOf("swot")]){
          this.generateSwotPage(pdf);
        }

        //generate other pages
        this.generatePdfPages(pdf);
        
        //download pdf
        this.interval = setInterval(() => {
          if(this.checkWeekly && (this.pdfElementsArr.length == this.pdfElementsUrlArr.length)){
            clearInterval(this.interval);
            this.convertImgToDataURLviaCanvas( './assets/images/thanks.png', function( base64_data ) {
                  // console.log( "=========",base64_data );
                  pdf.addPage();
                  pdf.addImage(base64_data, 'PNG', 20, 40, 180, 80);
		              var base64pdf = btoa(pdf.output());
                  pdf.save('asmi_report.pdf'); // Generated PDF
                  var asmiData = {
                    'asmi_generated_report_data': base64pdf
                  };
                  opService.sendGneratedPdfData(asmiData);
                  
                  /* Close Tab */
                  _thisEle.closeTabsAfterReprtGeneration(_thisEle);
              });
            this.common.propLoader = false;
          }
        }, 1500);

      })
      .catch(function (error) {
        _thisEle.common.propLoader = false;
        alert('Report not generated...Something went wrong! Please try again');
        console.error('oops, something went wrong!', error);
      });

      // html2canvas(document.getElementById("propensityChart")).then(canvas => {
      //
      //     // Few necessary setting options
      //     let productAffinityDataURL = canvas.toDataURL('image/png')
      //     pdf.addPage();
      //     pdf.setFontSize(20);
      //     pdf.text('Product Affinity Matrix', 20, 25);
      //
      //     pdf.addImage(productAffinityDataURL, 'PNG', 20, 40, 180, 80);
      //
      //     //create relationship table
      //     if(!this.common.isEmpty(this.common.relationshipProds)){
      //       pdf.addPage();
      //       pdf.text('Relationship Summary', 20, 25);
      //       this.addRelationshipTable(pdf);
      //     }
      //
      //     //create overView table
      //     pdf.addPage();
      //     this.addOverviewTable(pdf);
      //
      //     //generate other pages
      //     this.generatePdfPages(pdf);
      //
      //     //download pdf
      //     this.interval = setInterval(() => {
      //       if(this.checkWeekly && (this.pdfElementsArr.length == this.pdfElementsUrlArr.length)){
      //         clearInterval(this.interval);
      //         this.convertImgToDataURLviaCanvas( './assets/images/thanks.png', function( base64_data ) {
      //               // console.log( "=========",base64_data );
      //               pdf.addPage();
      //               pdf.addImage(base64_data, 'PNG', 20, 40, 180, 80);
      //               pdf.save('MYPdf.pdf'); // Generated PDF
      //           });
      //         this.common.propLoader = false;
      //       }
      //     }, 1500);
      //
      // });
  }

  generatePdfPages(pdf){
    this.pdfElementsArr.forEach((e) => {
      let i = 0;
      this.weeklyY = 30;
      this.createdWeekly = [];
      if(e.indexOf('weekly') != -1){
      this.checkWeekly = false;

      this.common.weeklyMainIntentList.forEach((ele) => {
        let intr = setInterval(() => {
          if(this.createdWeekly.length == i){
            clearInterval(intr);
            this.firstComponentFunction(this.common.weeklyMainIntentList[i]);
            if(i == this.common.weeklyMainIntentList.length-1){
              this.addPdfPages(e, pdf, true);
              setTimeout(()=>{
                this.checkWeekly = true;
              }, 1500); // old value 1200

            } else {
               this.addPdfPages(e, pdf, false);
            }
            i += 1;
          }
        }, 1500);
      })

      } else {


        let intr1 = setInterval(() => {
            if(this.checkWeekly){
              // console.log("rrrrrrrrrrrrrrrrrrrr"+e, this.ictChartCount, this.chectIctInPdf)
              clearInterval(intr1);
              this.addPdfPages(e, pdf, true);
            }
          }, 1500);

      }
    });
  }

  //generate executive summary page in pdf
  generateExecutiveSummary(pdf){
    pdf.addPage();
    pdf.setFontSize(20);
    pdf.text('Executive Summary', 20, 25);

    pdf.setFontSize(15);
    pdf.text('\u2022 Portfolio Penetration-> '+ this.common.portfolioPenetration.join(','), 20, 40);

    pdf.setFontSize(15);
    pdf.text('\u2022 Total ICT spend of the company is-> $'+this.common.totalIct+' Million', 20, 50);

    // pdf.setFontSize(15);
    // pdf.text('\u2022 Account showing high interest in->', 20, 60);

    pdf.setFontSize(15);
    pdf.text('\u2022 Key insights->', 20, 70);

    if(this.common.compKeyInsights.length){
      let y = 80;
      this.common.compKeyInsights.forEach((e) => {
        pdf.setFontSize(12);
        var splitTitle = pdf.splitTextToSize(e, 160);
        splitTitle[0] = '\u2022' + ' ' + splitTitle[0];
        pdf.text(splitTitle, 30, y);
        y += (7 * splitTitle.length)
      });

    }
  }

  //update pdf element array
  updatePdfArr(){
    this.pdfElementsArr = [];
    let cnt = 0;
    this.common.reportForWidgets = this.getUniqueReportWidgets(this.common.reportForWidgets, ['key', 'value']);
    for(let row of this.common.reportForWidgets) {
        if(this.widgetsValue[cnt]) {
            if(['geographical_presence_graph', 'weeklyChart'].indexOf(row.key) != -1){
              this.pdfElementsArr.push(row.key);
            } else if(row.key == "ictChart1"){
              this.pdfElementsArr.push(row.key);
              this.pdfElementsArr.push("ictChart2");
              this.chectIctInPdf = false;
              this.ictChartCount = 0;
            }
        }
        cnt ++;
    }
  }

  generatePdfReport(popup:IPopup){
    popup.close();
    this.relationShipTable = false;
    this.swotY = 40; //re-initialize swotY value


    this.common.propLoader = true;
    this.common.propGridMsg = "Generating Report...";
    this.pdfElementsUrlArr = [];

    //remove 'All' from array
    if(this.common.weeklyMainIntentList.indexOf('All') != '-1'){
      this.common.weeklyMainIntentList.splice(this.common.weeklyMainIntentList.indexOf('All'), 1);
    }

    //update pdf element array
    this.updatePdfArr()

    this.keysOfPdfWidgets = this.common.reportForWidgets.map((e)=>{ return e.key;});

    let pdf = new jspdf(); // A4 size page of PDF

    let element: HTMLElement;
    element = document.getElementById("startPage") as HTMLElement;
    element.style.display = "block";
    this.generateScreenShotOfRelationshipSummeryChartGraph();    
    //generate first page
    html2canvas(document.getElementById("startPage")).then(canvas => {
      let statPageUrl = canvas.toDataURL('image/png');
      pdf.addImage(statPageUrl, 'PNG', 20, 40, 180, 80);
      element.style.display = "none";      
      this.generateExecutiveSummary(pdf);
      this.generatePropensityCanvas(pdf);
    });

  }
  
  generateScreenShotOfRelationshipSummeryChartGraph(){
    this.propensityRelationshipSummeryChartBase64 = '';
    if(!this.common.isEmpty(this.propensityGraphData.graph_data)){
      if(!this.common.isEmpty(this.propensityGraphData.graph_data.product_lob_counts.data) 
      || (!this.common.isEmpty(this.propensityGraphData.graph_data.opportunity_owner_region_counts.data))
      || (!this.common.isEmpty(this.propensityGraphData.graph_data.product_name_counts))
      ) {
        var _thisEle = this;
        var propensityRelationshipSummeryChartEle: HTMLElement;
        propensityRelationshipSummeryChartEle = document.getElementById('propensityRelationshipSummeryChart') as HTMLElement;
        propensityRelationshipSummeryChartEle.style.visibility = 'visible';
        propensityRelationshipSummeryChartEle.style.display = 'block';
        htmlToImage.toPng(document.querySelector("#propensityRelationshipSummeryChart")).then((dataUrl) => {
          // console.log('P-Relationship-Summery-Chart created---->');
            this.propensityRelationshipSummeryChartBase64 = dataUrl;
            propensityRelationshipSummeryChartEle.style.display = 'none';
          }).catch(function (error) {
            console.error('ERROR: In Relationship Summary Graph Image!', error);
            propensityRelationshipSummeryChartEle.style.display = 'none';
            _thisEle.propensityRelationshipSummeryChartBase64 = '';
        });
      }
    }
  }
  //generate swot page for pdf
  generateSwotPage(pdf){
    pdf.addPage();
    this.setFontSizeForText('swot', pdf);
    if(!this.common.isEmpty(this.common.pdfSwotData)){
       // show strength
       if(!this.common.isEmpty(this.common.pdfSwotData.strengths)){
          this.generateSwotData('strengths', pdf, this.common.pdfSwotData.strengths);
       }

       if(!this.common.isEmpty(this.common.pdfSwotData.threats)){
         this.generateSwotData('threats', pdf, this.common.pdfSwotData.threats);
       }

      if(!this.common.isEmpty(this.common.pdfSwotData.weaknesses)){
        this.generateSwotData('weaknesses', pdf, this.common.pdfSwotData.weaknesses);
      }

       if(!this.common.isEmpty(this.common.pdfSwotData.opportunities)){
         this.generateSwotData('opportunities', pdf, this.common.pdfSwotData.opportunities);
       }

    }
  }

  //generate swot page for pdf
  generateSwotData(key, pdf, data){
    let str = "";
    for(let i=0; i<2; i++){
      if(data[i]){
        str += '\u2022' + ' ' +  data[i]['Description'];
  
        if(i == 0){
          str += '\n\n';
        }
      }
    }

    pdf.autoTable({
          body: [[key[0].toUpperCase() + key.slice(1), str]],

          startY: this.swotY,
          // Default for all columns
          styles: {overflow: 'linebreak'},

          tableLineColor: [189, 195, 199],

          tableLineWidth: 0.75,

          // Override the default above for the text column
          columnStyles: {
              text: {cellWidth: 'wrap'},
              0: {
                    cellWidth: 30,
                    fillColor: [41, 128, 185],
                    textColor:[255],
                    fontStyle: "bold"
                },
              1:{
                cellWidth: 150
              }
            }
        });
      this.swotY = pdf.lastAutoTable.finalY + 20;
  }

  //convert img to url
  convertImgToDataURLviaCanvas(url, callback) {
  var img = new Image();

  img.crossOrigin = 'Anonymous';

  img.onload = function() {
    var canvas = <HTMLCanvasElement>document.createElement('CANVAS');
    var ctx = canvas.getContext('2d');
    var dataURL;
    canvas.height = img.height;
    canvas.width = img.width;
    ctx.drawImage(img, 0, 0);
    dataURL = canvas.toDataURL();
    callback(dataURL);
    canvas = null;
  };

  img.src = url;
}

  //set font size for label in pdf
  setFontSizeForText(e, pdf){
    //console.log('createdWeekly====>',this.createdWeekly);
    pdf.setFontSize(20);
    if(e.indexOf('geo') != -1){
      pdf.text('Geographical Presence', 13, 25);
    } else if(e == 'swot'){
      pdf.text('SWOT', 13, 25);
    } else if(e.indexOf('weekly') != -1  && this.createdWeekly.length == 1){
      pdf.text('Weekly Intent', 20, 25);
    } else if(e != "ictChart2" && e.indexOf('weekly') == -1) {
      pdf.text('ICT Spend Break-up', 20, 25);
    }
  }

  //add images in pdf
  addImagesToPdf(e, pdf, imgUrl){
    if(e == "weeklyChart"){
      pdf.addImage(imgUrl, 'PNG', 20, this.weeklyY, 180, 120);
      this.weeklyY = (this.weeklyY == 30) ? 160 : 30;
    } else if(e.indexOf('geo') != -1) {
      pdf.addImage(imgUrl, 'PNG', 20, 40, 180, 80);
    } else if(["ictChart1", "ictChart2"].indexOf(e) != -1) {
      if(!this.chectIctInPdf){
        pdf.addImage(imgUrl, 'PNG', 20, 40, 180, 110);
      } else {
        pdf.addImage(imgUrl, 'PNG', 20, 40, 180, 110);
        // pdf.addImage(imgUrl, 'PNG', 20, 120, 180, 80);
      }
    }
  }

  //add remove weekly classes
  removeCssForWeeklyChart(element){
    let legendDiv: HTMLElement = document.getElementsByClassName('legendDiv')[0] as HTMLElement;
    legendDiv.style.display = 'block';

    let weeklyDiv: HTMLElement = document.getElementsByClassName('weeklyChartDiv')[0] as HTMLElement;
    let topicDiv: HTMLElement = document.getElementsByClassName('topicDiv')[0] as HTMLElement;
    topicDiv.style.display = "block";
    // console.log("classssssss", weeklyDiv.classList['value'])
    weeklyDiv.className = "ten wide computer sixteen wide tablet sixteen wide mobile column weeklyChartDiv";

    let titleDiv: HTMLElement = element.getElementsByClassName('card-header')[1] as HTMLElement;
    titleDiv.style.display = "block";

    //set dropdown design
    let dropdownDiv: HTMLElement = element.getElementsByClassName('CustomlabelField')[0] as HTMLElement;
    dropdownDiv.style.display = "block";

    let dropdownIcon: HTMLElement = element.getElementsByClassName('dropdown icon')[0] as HTMLElement;
    dropdownIcon.style.display = "block";

    let dropdownText: HTMLElement = element.getElementsByClassName('text')[0] as HTMLElement;

    dropdownText.style.fontSize = "14px";
    dropdownText.style.fontWeight = "500";
  }

  //close open widget
  closeWidget(lastChild, element, firstChild){
    lastChild.classList.remove('slideshow');
    lastChild.classList.add('slidehide');
    element.setAttribute('id', 'custom-padd');
    lastChild.style.display = 'none';
    firstChild.classList.remove('thumbnailHide');
    firstChild.classList.add('thumbnailShow');
    firstChild.style.display = 'block';
  }

  //to open widget
  openWidget(element, firstChild, lastChild){
    element.setAttribute('id', 'makefull');

    firstChild.classList.remove('thumbnailShow');
    firstChild.classList.add('thumbnailHide');

    lastChild.style.display = 'block';
    firstChild.style.display = 'none';

    lastChild.classList.remove('slidehide');
    lastChild.classList.add('slideshow');
  }

  //add css to weekly chart to take screeshot for pdf
  addCssForWeeklyChart(element){
    let legendDiv: HTMLElement = document.getElementsByClassName('legendDiv')[0] as HTMLElement;
    legendDiv.style.display = 'none';

    let weeklyDiv: HTMLElement = document.getElementsByClassName('weeklyChartDiv')[0] as HTMLElement;
    let topicDiv: HTMLElement = document.getElementsByClassName('topicDiv')[0] as HTMLElement;
    topicDiv.style.display = "none";
    // console.log("classssssss", weeklyDiv.classList['value'])
    weeklyDiv.className = "sixteen wide computer sixteen wide tablet sixteen wide mobile column weeklyChartDiv";

    let titleDiv: HTMLElement = element.getElementsByClassName('card-header')[1] as HTMLElement;
    titleDiv.style.display = "none";

    //set dropdown design
    let dropdownDiv: HTMLElement = element.getElementsByClassName('CustomlabelField')[0] as HTMLElement;
    dropdownDiv.style.display = "none";

    let dropdownIcon: HTMLElement = element.getElementsByClassName('dropdown icon')[0] as HTMLElement;
    dropdownIcon.style.display = "none";

    let dropdownText: HTMLElement = element.getElementsByClassName('text')[0] as HTMLElement;
    dropdownText.style.fontSize = "20px";
    dropdownText.style.fontWeight = "600";
  }

  //add screenshots to pdf
  addPdfPages(e, pdf, flag){
    var _thisEle = this;
    let element: HTMLElement;

    if(['ictChart1', 'ictChart2'].indexOf(e) == -1){
      element = document.getElementsByClassName(e)[0] as HTMLElement;
    } else {
      this.ictChartCount += 1;
      element = document.getElementsByClassName('ictChart')[0] as HTMLElement;
    }


    let lastChild: HTMLElement = element.children[0].lastChild as HTMLElement;
    let firstChild: HTMLElement = element.children[0].firstChild as HTMLElement;

    this.openWidget(element, firstChild, lastChild);

    if(e == "weeklyChart"){
      this.addCssForWeeklyChart(element);
    }

    setTimeout(() => {

      htmlToImage.toPng(document.getElementById(e))
      .then((dataUrl) =>{

        if((e == "weeklyChart" && this.weeklyY == 30) || (e.indexOf("ictChart") != -1 && !this.chectIctInPdf) || (e != "weeklyChart")){
          pdf.addPage();
        }

        //push in array
        if(flag){
          this.pdfElementsUrlArr.push(dataUrl);
        } else {
          this.createdWeekly.push(dataUrl);
        }

        //set font size for labels
        this.setFontSizeForText(e, pdf);

        //add images to pdf
        this.addImagesToPdf(e, pdf, dataUrl);

        //add or remove classes for weekly chart
        if(e == "weeklyChart"){
          this.removeCssForWeeklyChart(element);
        }

        //add table for geo
        if(e.indexOf('geo') != -1){
          let headerWidthArr = {'Continent Name' : 65, 'Presence': 165};
          let headers = this.createPdfHeaders(['Continent Name', 'Presence'], headerWidthArr);

          let data = this.createPdfTableData();
          this.addPdfTable(pdf, headerWidthArr, headers, data);
        }

        if(e.indexOf("ictChart") != -1 && !this.chectIctInPdf){
          this.chectIctInPdf = true;
        }

        // setTimeout(() => {
        //   this.closeWidget(lastChild, element, firstChild);
        // }, 2500);


      })
      .catch(function (error) {
        _thisEle.common.propLoader = false;
        alert('Report not generated...Something went wrong! Please try again');
        console.error('oops, something went wrong!', error);
      });
    }, 4000);

  }

  //to create overview headers
  createOverViewData(){
    let data = [];
    let keys = Object.keys(this.common.compOverviewData);
    keys.splice(keys.indexOf('description'), 1);
    // console.log("qqqq1111", keys)
    keys.forEach((e) => {
      let obj = {};
      let newKey = e.replace(/_/g, " ");

      data.push([newKey.charAt(0).toUpperCase() + newKey.slice(1) + " : ", this.common.compOverviewData[e]])
    })

    return data;

  }

  //create overview table
  addOverviewTable(pdf){
    pdf.addPage();
    pdf.setFontSize(20);
    pdf.text('Firmographics', 13, 15);
    pdf.autoTable({
        // head: [['Name', 'Value']],
        body: [['Overview', this.common.compOverviewData['description']]],
        startY: 20,
        // Default for all columns
        styles: {overflow: 'linebreak'},

        tableLineColor: [189, 195, 199],

        tableLineWidth: 0.75,

        // Override the default above for the text column
        columnStyles: {
            text: {cellWidth: 'wrap'},
            0: {
                  cellWidth: 30,
                  fillColor: [41, 128, 185],
                  textColor:[255],
                  fontStyle: "bold"
              },
            1:{
              cellWidth: 150
            }
          }
      });



  pdf.autoTable({
        // head: [['Name', 'Value']],
        body: this.createOverViewData(),
        startY: 100,
        // Default for all columns
        styles: {overflow: 'linebreak'},

        tableLineColor: [189, 195, 199],

        tableLineWidth: 0.75,

        // Override the default above for the text column
        columnStyles: {
            text: {cellWidth: 'wrap'},
            0: {
                  cellWidth: 80,
                  fillColor: [41, 128, 185],
                  textColor:[255],
                  fontStyle: "bold"
              },
            1:{
              cellWidth: 80
            }
          }
      });
  }

  //create relationship table
  addRelationshipTable(pdf){
    var columns = [
      {title: "Product", dataKey: "product"},
      {title: "Opportunity Owner Region", dataKey: "opportunity_owner_region"},
      {title: "Stage Name", dataKey: "stage_name"},
      {title: "Opportunity Type", dataKey: "opportunity_type"},
      {title: "LOB", dataKey: "product_lob"},
      //{title: "MRC(USD Converted)", dataKey: "mrc"}
    ];
    var rows = this.common.relationshipProds;

    pdf.autoTable(columns, rows,{
      startY: 30,
      // Default for all columns
      styles: {overflow: 'linebreak'},
      // Override the default above for the text column
      columnStyles: {
          text: {cellWidth: 'wrap'},
          0: {
                cellWidth: 35
            },
          1:{
            cellWidth: 35
          },
          2:{
            cellWidth: 35
          },
          3:{
            cellWidth: 35
          },
          4:{
            cellWidth: 35
          },
          // 5:{
          //   cellWidth: 30
          // },
        }
    });

    this.relationShipTable = true;
  }



  createPdfTableData(){
    let data = [];
    let keys = Object.keys(this.common.continent_data);
    keys.splice(keys.indexOf('source_link'), 1);
    keys.forEach((e) => {
      let obj = {};
      obj['Continent Name'] = e;
      obj['Presence'] = this.common.continent_data[e].map((ele) => ele.name).join();

      data.push([e, this.common.continent_data[e].map((ele) => ele.name).join()])
    })

    return data;
  }

  //add table in pdf
  addPdfTable(pdf, headerWidthArr, headers, data){

    pdf.autoTable({
          head: [['Continent Name', 'Presence']],
          body: data,
          startY: 120,
          // Default for all columns
          styles: {overflow: 'linebreak'},
          // Override the default above for the text column
          columnStyles: {
              text: {cellWidth: 'wrap'},
              0: {
                    cellWidth: 30
                },
              1:{
                cellWidth: 150
              }
            }
        });
  }

  createPdfHeaders(keys, widthArr){
    return keys.map(key => ({
      'name': key,
      'prompt': key,
      'width':widthArr[key],
      'align':'center',
      'padding':0
    }));
  }

  //get list of uploaded excel
  getUploadExcelCall(){
    this.opService.uploadExcel({"request_type": "status", "upload_sheet": "", "uploaded_file_name":"", "unique_id": this.uniqueId, "user_specific": "yes", "timestamp": new Date().getTime()});
    this.opSubscription = this.opService.getUploadedExcelData().subscribe(
      (data: any) => {
        // console.log("hhhh",data)
        this.mainLoader = false;

        this.uniqueId = (data.unique_id) ? data.unique_id : "";
        // this.sheets_in_report = (data.sheets_in_report) ? data.sheets_in_report : [];
        // this.widgetsValue = (data.sheets_in_report) ? data.sheets_in_report : [];

        if(!this.common.isEmpty(data) && data.hasOwnProperty('history') && !this.common.isEmpty(data.history)){
          this.tableData = data.history;
        } else if(!this.common.isEmpty(data) && data.hasOwnProperty('data_status')){
          if(data.data_status.toLowerCase() == "valid"){
            // this.showErrorMsg = false;
            // this.emailText = (data.email_id) ? data.email_id : "";
            // this.openModal('custom-modal-1') //open email model
          } else {
            // this.showErrorMsg = true;
          }
        }
      }
    );
  }

  setReqCount(arr){
    arr.map(data => {
      if(data.access == 'requested'){
        this.requestedCount ++;
      };
    });
  }

  onAllowChange(i,data,type){

      let obj = {
        access: type,
        account_id: data.account_id,
        account_name: data.account_name,
        email_id: data.email_id,
        time: data.time,
        resolved_by: {
          access: type,
          email_id: data.email_id,
          time: new Date().getTime(),
          username: data.account_name,
        },
        username: data.username
      }

      this.privType = type;
      this.requestedCount = 0;
      this.AccessReqData[i] = obj;

      let setdatr = {
        "account_id": data.account_id,
        'time' : data.time,
        'email_id': data.email_id,
        'access':type
      }
      this.setReqCount(this.AccessReqData);
      this.recommendationService.sendInit({ "account_access_action": setdatr, 'page': 'propensity'});
  }

  uploadExcel() {
      this.uploadeExcelPopup = true;
  }
  getList(popup:IPopup) {
    this.listPopup = popup;
    this.getUploadExcelCall();
    this.mainLoader = true;
    this.listPopup.open();
    // this.opService.requestEmailerList(this.common.opportunityId);
    this.sendTrackStatus();
  }

  //send track status
  sendTrackStatus() {
    let data = {};
    data['tabname'] = 'account_enrichment';
    data['page'] = 'propensity_page';
    data['opportunityId'] = "";
    data['accountId'] = "";
    data['source'] = "web";
    data['emailerId'] = "";
    this.opService.saveTrcking(data);
  }
  // exit(){
  //   introJs().exit();
  // }
  hideMailerPopup(vall) {
    this.uploadeExcelPopup = vall.emailPopup;
    if(vall.mainPopup){
      if(this.listPopup){
        this.listPopup.close();
      }

      if(this.menuListPopup){
        this.menuListPopup.close();
      }

    } else if(vall.showErrorModal){
      this.disableHeader = true;

      if(vall.msgType == 'error'){
        this.modalType = 'error';
        this.modalMsg = 'Invalid File';
      } else if(vall.msgType == 'success'){
        this.modalType = 'success';
        this.modalMsg = 'You will receive a mail after some time';
      }

      this.openModal('custom-modal-2');
    }
  }


  generateReport() {
    this.showcheckbox = !this.showcheckbox;
    this.common.checkBoxType(this.showcheckbox);
  }

  // normal

  // sendQuery(query){

  //   if(query) {
  //     this.search = query;
  //     this.common.changeMsgType(false)
  //     this.common.changeType(true)
  //     if (this.isPropensityUrl || this.goToPropensityHome) {
  //       let data = {"query": query,"page": 'propensity_page'};
  //       this.headerService.sendQuery(data);
  //       this.router.navigate(['/propensity_home']);
  //     }
  //     else {
  //       let data = {"query": query};
  //       this.headerService.sendQuery(data);
  //       this.router.navigate(['/home']);
  //     }

  //   }
  // }


    // only for Propensity
 sendQuery(query){
   if(query) {
    
    // console.log('send_query===>',query);
    this.headerService.setSendInit('searchCall');
    // console.log("headerpath",this.common.tourHeaderWindow);
    // if(this.common.tourHeaderWindow == false){
    //   introJs.addStep({
    //     element: '#custom-padd',
    //     intro: 'Get it, use it.'
    //   });}

    // console.log('initial_call ====>\n');
    this.search = query;
    this.common.changeMsgType(false);
    this.common.changeType(true);
    //stop tour
    this.common.intro.exit();
    if(!this.common.isEmpty(this.common.questions) && localStorage.getItem('showHelpTour') == 'true' && !this.mobileView){
      localStorage.setItem('enableTour', 'true');
    }
    let data = {"query": query,"page": 'propensity_page'};
    this.headerService.sendQuery(data);
    this.router.navigate(['/']);
    setTimeout(() => this.collapseSearchBar(), 3000);
  }
}

  //normal go to home
  // goToHome(){
  //   if (this.isPropensityUrl || this.goToPropensityHome) {
  //     this.router.navigate(['/propensity_home']);
  //   }else if (this.userType == "analyst") {
  //     this.router.navigate(['/analyst-page']);
  //   }else {
  //     this.router.navigate(['/home']);
  //   }
  // }


  // only for Propensity
  goToHome(){
      this.headerService.setSendInit('logoCall')
      this.router.navigate(['/']);
      // this.common.tourHeaderWindow = true;
  }


  // preview of emailer
  getPreview(id, popup){
    // if(this.opPrSubscription){
    //   this.opPrSubscription.unsubscribe();
    // }
    this.prviewReqFlag = true;
    this.opService.requestEmailerPreview(id, this.common.opportunityId);

    popup.close();
    // this.uploadeExcelPopup = !this.uploadeExcelPopup;
  }

  public open(data, flag):void {
    // console.log("dattatatatata", flag);
    data['flag'] =flag;
    this.modalService
        .open(new ConfirmModal(data.html, data.emailer_id, this.size, data.flag))
        .onApprove(result => {
            // console.log("dattatatatata", flag);

            if(flag == 'send') {
              if(this.mailComp) {
                this.mailComp.saveEmailer(flag);
              }

            }
            // console.log("result----------", result);
            this.uploadeExcelPopup = false;
        })
        .onDeny(result => console.log("---------deny", result));
    }
    //redirect to marketing page
    showMarketingData(popup:IPopup){
      // this.router.navigate(['/campaign-builder']);
      this.menuListPopup = popup;
      

      this.opService.requestForCampaignMenu({'get_flow_questions': true});

      //get campaign builder menu list
      if(this.campaignListSubscription) {
        this.campaignListSubscription.unsubscribe();
      }

      this.menuListPopup.open();

      this.campaignListSubscription = this.opService.getCampaignMenuList().subscribe((msg: any)  => {
          if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.marketing_view_data) && !this.common.isEmpty(msg.marketing_view_data.flow_questions)){
            this.campaignsMenu = msg.marketing_view_data.flow_questions;
            console.log(JSON.stringify(this.campaignsMenu) , "yyytrdfdfgfg")
          }
          // let menuobj1 = {'flow_key': 'campaign_builder', 'question': 'History'};
          // this.campaignsMenu.push(menuobj1);
      });
    }

    //redirect to competitor analysis
    // showAnalysisData(){ 
    //   this.showCompetitionAnalysisDataPopup.close(); 
    //   this.router.navigate(['/learning-dashboard']);
    // }
    showAnalysisData(){ 
      this.showCompetitionAnalysisDataPopup.close(); 
      this.router.navigate(['/competition-market-positioning']);
    }
    // showMobileAnalysisData(){ 
    //   this.collapseSidebar();
    //   this.router.navigate(['/learning-dashboard']);
    // }
    
    showCompetitionAnalysisData(popup:IPopup){
       this.showcompetitionAnalysisTemplate = true;
       this.showCompetitionAnalysisDataPopup = popup;
       this.showCompetitionAnalysisDataPopup.open();      
    }
    showCompetitorDashboard(){
      this.showCompetitionAnalysisDataPopup.close(); 
      this.router.navigate(['/social-listening-tool']);
    }

    showaccountGridTemplateview(){ 
      this.showCompetitionAnalysisDataPopup.close();  
      //this.router.navigate(['/social-listening-g50']);
      this.router.navigate(['/account-deep-dive']);
   }

    showSocialListeningG50(){ 
      this.showCompetitionAnalysisDataPopup.close();  
      //this.router.navigate(['/social-listening-g50']);
      this.router.navigate(['/com-social-listening-g50']);
   }

   
    showMobileCompetitorDashboard(){
      this.collapseSidebar();
      this.router.navigate(['/competition-market-positioning']);
    }

    showCustomerReference(){
      this.collapseSidebar();
      //this.showCompetitionAnalysisDataPopup.close(); 
      this.router.navigate(['/customer-reference']);
    }

    addExcel(popup:IPopup) {
      // popup.close();
      this.uploadeExcelPopup = true;
    }

    //show account view
    showAccountView(){
      this.collapseSidebar();
      this.router.navigate(['/top-account-view']);
    }

    showExecutiveProfilesG50(){ 
      this.collapseSidebar();
      this.router.navigate(['/executive-profiles']);
     }
    //Collapse sidebar
    collapseSidebar(){
      this.hamburgerIcon.nativeElement.click();
    }
    redirectToCampaignBuilder(){
      //get history data
      if(this.campaignListSubscription) {
        this.campaignListSubscription.unsubscribe();
      }

      if(this.marketingComp){
        this.marketingComp.ngOnDestroy();
      }
      this.common.accountsTableLoader = true;

      this.sendCampaignRequest();
      this.collapseSidebar();
    }
    redirectToCampaignAnalyzer(){
      this.collapseSidebar();
      this.router.navigate(['/campaign-analyzer']);
    }
    redirectToEncrichmentSection(){
      this.collapseSidebar();
      this.sendTrackStatus();
      this.router.navigate(['/campaign-intelligence-center/account-enrichment']);
  
    }
    redirectToHistorySection(){
      this.collapseSidebar();
      this.router.navigate(['/campaign-intelligence-center/account-history']);
    }

    //redirect to url
    redirectToUrl(popup:IPopup, val){

      if(val == 'campaign_builder'){

        //get history data
        if(this.campaignListSubscription) {
          this.campaignListSubscription.unsubscribe();
        }

        if(this.marketingComp){
          this.marketingComp.ngOnDestroy();
        }
        this.common.accountsTableLoader = true;

        this.sendCampaignRequest();
      } else if(val == 'campaign_analyzer'){
        this.router.navigate(['/campaign-analyzer']);
      }
      popup.close();
    }

    //load history
    loadHistory(){
      this.showHistoryLoader = true;
      this.opService.requestForCampaignMenu({'flow_key': 'campaign_history'});

      //get history data
      if(this.campaignListSubscription) {
        this.campaignListSubscription.unsubscribe();
      }
      this.campaignListSubscription = this.opService.getCampaignHistory().subscribe((msg: any)  => {
          this.showHistoryLoader = false;
          if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.marketing_view_data) && !this.common.isEmpty(msg.marketing_view_data.campaign_history)){
            this.historyData = msg.marketing_view_data.campaign_history;
          }
      });
    }

    //track campaign
    trackCampaign(popup:IPopup,id, type){
      this.showHistoryLoader = true;
      if(type != 'default'){
        this.common.accountsTableLoader = false;
        this.opService.requestForCampaignMenu({"section":"track","flow_key":"campaign_builder", "asmi_campaign_id": id});
        localStorage.setItem('campaign_section', 'track');
      } else {
        this.common.accountsTableLoader = true;
        this.opService.requestForCampaignMenu({"flow_key":"campaign_builder", "asmi_campaign_id": id});
        localStorage.setItem('campaign_section', 'accounts');
      }

      popup.close();
      this.router.navigate(['/campaign-builder/'+id]);
    }

    //download excel
    downloadExcel(type, id){
      this.showHistoryLoader = true;
      this.opService.requestForCampaignMenu({"flow_key":"campaign_history", "asmi_campaign_id": id, "section": type, "action": "export_excel"});

      //download excel
      if(this.campaignListSubscription) {
        this.campaignListSubscription.unsubscribe();
      }
      this.campaignListSubscription = this.opService.downloadExcelCall().subscribe((msg: any)  => {
          this.showHistoryLoader = false;
          if(msg && msg.marketing_view_data && msg.marketing_view_data.excel_path){
            window.open(msg.marketing_view_data.excel_path, '_blank');
          }
      });

    }

    //open confirm dialog click on delete history
    openDeleteDialog(id){
      this.showDeleteHistoryPopup = true;
      this.deleteCampaignId = id;
    }

    //confirm delete record from history
    confirmDelete(){
      this.showDeleteHistoryPopup = false;
      this.showHistoryLoader = true;

      this.opService.requestForCampaignMenu({"flow_key":"campaign_history", "asmi_campaign_id": this.deleteCampaignId, "action": "delete"});

      let newHistoryData = Object.assign([], this.historyData);
      this.historyData = [];
      newHistoryData.forEach((element)=>{
        if(element.asmi_campaign_id != this.deleteCampaignId){
          this.historyData.push(element);
        }
      });

      this.deleteCampaignId = "";
      this.showHistoryLoader = false;

    }

    //click on cancel in delete history dialog
    hideDeletePopup(){
      this.deleteCampaignId = "";
      this.showDeleteHistoryPopup = false;
    }

    //redirect to build campaign
    buildCampaign(id){
      if(this.listPopup){
        this.listPopup.close();
      }

      if(this.menuListPopup){
        this.menuListPopup.close();
      }

      this.sendCampaignRequest(id);
    }

    //send campaign request
    sendCampaignRequest(id = ""){
      localStorage.setItem('isHeaderAction','true');

      let sendData = {};
      sendData['accounts_view'] = [];
      sendData['filters'] = {};
      sendData['offset'] = 0;
      sendData['asmi_campaign_id'] = '';
      sendData['section'] = 'accounts';
      sendData['step'] = 0;
      sendData['flow_key'] = 'campaign_builder';

      if(id){
        sendData['unique_id'] = id;
        sendData['build_campaign'] = true;
      }

      this.marketingService.sendInit(sendData);

      // this.router.navigate(['/campaign-builder']).then(() => window.location.reload());
      this.router.navigate(['/campaign-builder']);
    }

    //open custom modal
    openModal(id: string) {
        this.customModalService.open(id);
    }

    //close custom modal
    closeModal(id: string) {
      this.disableHeader = false;
      this.hide = "";
      this.customModalService.close(id);
    }

    closeSecondTour(){
      this.common.setHideHelpIconValue(false);
      this.hide = '';
        this.common.setHiddenValue(false);


    }

    openDialog(): void {
      const dialogRef = this.dialog.open(HelpComponent, {
        width: '250px',
        disableClose: true,
        data: {}
      });

      dialogRef.afterClosed().subscribe(result => {
        // console.log('The dialog was closed');
        // this.animal = result;
      });
    }
    openSettingPopup(popup:IPopup){
      this.settingPopup = popup;
      this.settingPopup.open();
    }
    openEditSettingForm(){
      this.collapseSidebar();
      this.opService.getOldAsmiIntroData();

      if(this.settingPopup){
        this.settingPopup.close();
      }
      const dialogRef = this.dialog.open(SettingformComponent, {
        width: '600px',
        disableClose: true,
        data: {}
      });

      // dialogRef.afterClosed().subscribe(result => {
      //   console.log('openEditSettingForm The dialog was closed',result);
      // });

    }

    //generate menu for report generation
    generatePdfReportPopup(){
      this.common.reportForWidgets = this.getUniqueReportWidgets(this.common.reportForWidgets, ['key', 'value']);
      // console.log('report Widget@@@@@@@@@@@@@@@@@@@@@@@@@>',this.common.reportForWidgets);
      this.widgetsValue = Object.assign([], this.common.reportForWidgets);
    }

    getUniqueReportWidgets(arr, keyProps) {
      const kvArray = arr.map(entry => {
        const key = keyProps.map(k => entry[k]).join('|');
        return [key, entry];
      });
      const map = new Map(kvArray);
      return Array.from(map.values());
    }
    addMarketingActivitesAndEngagementTable(pdf){
      if(!this.common.isEmpty(this.propensityGraphData.graph_data)){
        pdf.addPage();
        pdf.setFontSize(20);
        pdf.text('Marketing Activites and Engagement', 13, 20);
        if(!this.common.isEmpty(this.propensityGraphData.graph_data.campaign_contacts)){
          var compaignHeader = this.propensityGraphData.graph_data.campaign_contacts.header;
          var campaign_contacts_data = this.propensityGraphData.graph_data.campaign_contacts;
          var rows = [];
          for(let key in campaign_contacts_data['data']){
            let str = '';
            let str1 = '';
            var rw1 = {};
            rw1['CONTACT'] = key;
            for(let key1 in campaign_contacts_data['data'][key]){
             //console.log(campaign_contacts_data['data'][key][key1]['Campaign Name']);
             var len = campaign_contacts_data['data'][key].length;
             str += '\u2022  '+campaign_contacts_data['data'][key][key1]['Campaign Name'];
             str1 += '\u2022  '+campaign_contacts_data['data'][key][key1]['Tactic Type'];
             if(parseInt(key1) < (parseInt(len) - 1)){
              str += '\n\n';
              str1 += '\n\n';
             }
            }
            rw1['CAMPAIGN_NAME'] = str;
            rw1['CAMPAIGN_TACTIC'] = str1;
           
            rows.push(rw1);
          }
          
          var columns = [{
                    title: "CONTACT",
                    dataKey: "CONTACT"
                },
                {
                    title: "CAMPAIGN NAME",
                    dataKey: "CAMPAIGN_NAME"
                },
                {
                    title: "CAMPAIGN TACTIC",
                    dataKey: "CAMPAIGN_TACTIC"
                },
            ];
            var header = function (data) {
                pdf.setFontSize(16);
                pdf.setTextColor(40);
                pdf.setFontStyle('normal');
                pdf.text(compaignHeader, data.settings.margin.left, 35);
            };
    
            pdf.autoTable(columns, rows, {
              margin: {top: 40}, 
              didDrawPage: header,
              styles: { 
                overflow: 'linebreak', 
                cellWidth: 'auto',
                cellPadding: 2,
              },
              columnStyles: { text: { cellWidth: 'auto'} },
              headStyles:{
                fillColor:[28,63,154],
              }              
            });
          
        }

        if(!this.common.isEmpty(this.propensityGraphData.graph_data.mql_data)){
          var compaignHeader = this.propensityGraphData.graph_data.mql_data.header;
          var campaign_contacts_data = this.propensityGraphData.graph_data.mql_data;
          var rows = [];
          for(let key in campaign_contacts_data['data']){
            var rw1 = {};
            rw1['LOB'] = campaign_contacts_data['data'][key]['lob'];
            rw1['LEAD_NAME'] = campaign_contacts_data['data'][key]['name'];
            rw1['LINK'] = campaign_contacts_data['data'][key]['link'];           
            rows.push(rw1);
          }
          
          var columns = [{
                    title: "LOB",
                    dataKey: "LOB"
                },
                {
                    title: "LEAD NAME",
                    dataKey: "LEAD_NAME"
                },
                {
                    title: "LINK",
                    dataKey: "LINK"
                },
            ];
            var header = function (data) {
                pdf.setFontSize(16);
                pdf.setTextColor(40);
                pdf.setFontStyle('normal');
                pdf.text(compaignHeader, data.settings.margin.left, pdf.autoTable.previous.finalY + 10);
            };
    
            pdf.autoTable(columns, rows, {
              startY: pdf.autoTable.previous.finalY + 15,
              margin: {top: 40}, 
              didDrawPage: header, 
              styles: { 
                overflow: 'hidden', 
                cellWidth: 'wrap'
              },
              columnStyles: { text: { cellWidth: 'auto'} },
              headStyles:{
                fillColor:[28,63,154]
              }              
            });
          
        }

        if(!this.common.isEmpty(this.propensityGraphData.graph_data.top_performing_tactics)){
          var compaignHeader = this.propensityGraphData.graph_data.top_performing_tactics.header;
          var campaign_contacts_data = this.propensityGraphData.graph_data.top_performing_tactics;
          var rows = [];
          for(let key in campaign_contacts_data['data']){
            var rw1 = {};
            rw1['TACTICS'] = campaign_contacts_data['data'][key][0];
            rw1['TACTICS_NAME'] = campaign_contacts_data['data'][key][1];
            rw1['TACTICS_EVENT'] = campaign_contacts_data['data'][key][2];           
            rows.push(rw1);
          }
          
          var columns = [{
                    title: "TACTICS",
                    dataKey: "TACTICS"
                },
                {
                    title: "",
                    dataKey: "TACTICS_NAME"
                },
                {
                    title: "",
                    dataKey: "TACTICS_EVENT"
                },
            ];
            var header = function (data) {
                pdf.setFontSize(16);
                pdf.setTextColor(40);
                pdf.setFontStyle('normal');
                pdf.text(compaignHeader, data.settings.margin.left, pdf.autoTable.previous.finalY + 10);
            };
    
            pdf.autoTable(columns, rows, {
              startY: pdf.autoTable.previous.finalY + 15,
              margin: {top: 40}, 
              didDrawPage: header, 
              styles: { 
                overflow: 'hidden', 
                cellWidth: 'wrap'
              },
              columnStyles: { text: { cellWidth: 'auto'} },
              headStyles:{
                fillColor:[28,63,154]
              }
            });
          
        }
      }           
    }
    closeTabsAfterReprtGeneration(_thisEle){
      /* Close ictChart element  */
      let ictElement: HTMLElement;
      ictElement = document.getElementsByClassName('ictChart')[0] as HTMLElement;
      let lastChild: HTMLElement = ictElement.children[0].lastChild as HTMLElement;
      let firstChild: HTMLElement = ictElement.children[0].firstChild as HTMLElement;
      _thisEle.closeWidget(lastChild, ictElement, firstChild);

      /* Close weeklyChart element  */
      let weeklyIntentElement: HTMLElement;
      weeklyIntentElement = document.getElementsByClassName('weeklyChart')[0] as HTMLElement;
      let lastChild1: HTMLElement = weeklyIntentElement.children[0].lastChild as HTMLElement;
      let firstChild1: HTMLElement = weeklyIntentElement.children[0].firstChild as HTMLElement;
      _thisEle.closeWidget(lastChild1, weeklyIntentElement, firstChild1);

      /* Close geographical_presence_graph element  */
      let geoElement: HTMLElement;
      geoElement = document.getElementsByClassName('geographical_presence_graph')[0] as HTMLElement;
      let lastChild2: HTMLElement = geoElement.children[0].lastChild as HTMLElement;
      let firstChild2: HTMLElement = geoElement.children[0].firstChild as HTMLElement;
      _thisEle.closeWidget(lastChild2, geoElement, firstChild2);
    }
    showCompetitionIntelligenceHubLink(){
      this.collapseSidebar();
      let link = document.createElement("a");
      link.href = 'https://myapps.microsoft.com/signin/d2282e44-a620-451e-9f3d-607d42b84330?tenantId=20210462-2c5e-4ec8-b3e2-0be950f292ca'; //'https://bit.ly/AsmiCompete';
      // console.log('link.href====>',link.href);
      link.target = '_blank';
      link.click();
    }
    pptGeneration(){
      // console.log('PPT Generation Started');
      var setFontStyle = 'Trebuchet MS';
      var tblGrayBg = '404040';
      var slideHeaderTitleClr = '002db3';//pptx.SchemeColor.accent1
      // let pptHtmlPPT:HTMLElement;
      // pptHtmlPPT = document.getElementsByClassName('pptHtmlPPTTable')[0] as HTMLElement;
      var pptx = new pptxgen();
      // START
      pptx.layout = 'LAYOUT_WIDE';
      // 1st Slide
      pptx.defineSlideMaster({
        title: 'MASTER_SLIDE',
        bkgd:  { path: require('../../../../assets/images/ppt_img/adp_img.jpg') }  ,
        objects: [
          { 'image': { path: require('../../../../assets/images/ppt_img/tata_text_logo_black.png'), x:0.7, y:0.2, w: 9, h:1.3, sizing: { type:'contain', w:3, h:1.3 } } },
          { 'image': { path: require('../../../../assets/images/ppt_img/tata_logo_img.png') , x:'90%', y:'0%' } }
				]    
      });
      var slide = pptx.addSlide('MASTER_SLIDE');
      slide.addText('ACCOUNT DEVELOPMENT PLAN', { x:0.6, y:1.2, h:1, fontSize:40 , color:'ffffff', bold:true, fontFace: setFontStyle});
      slide.addText(
        [
          { text:'<ACCOUNT NAME>', options:{ fontSize:25.5, color: 'ffffff', breakLine:true,fontFace: setFontStyle } },
          { text:'MONTH-YEAR', options:{ fontSize:18, color: 'ffffff',fontFace: setFontStyle } }
        ],
        { x:0.6, y:6.1, h:1 }
      );

      // 2nd slide
      pptx.defineSlideMaster({
        title: 'CURRENT_ACCOUNT_RELATIONSHIP_SLIDE',
        bkgd:  'ffffff'  ,
        objects: [
          { 'image': { path: require('../../../../assets/images/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
          { 'image': { path: require('../../../../assets/images/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
				]    
      });
      var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE');    
      slide.addText('CURRENT ACCOUNT RELATIONSHIP', { x:0.25, y:1.2, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
      // 1st table
      slide.addText('Q. 1', { x:0, y:1.9, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
      var arrTabRows:any[] = [
        [{ text: 'PLEASE DEFINE <ACCOUNT NAME> PROFILE', options: { colspan:2, align:'left', fontFace:setFontStyle, bold:true,fill: tblGrayBg, color: 'ffffff' } }],
        [
          { text: 'VERTICAL / INDUSTRY SEGMENT', options: { align:'right', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff' } },
          { text: 'Module: Company Overview; Sub module: Company Firmographics', options: { rowspan:4, valign:'middle', align:'left', fontFace:setFontStyle, fill:'c5dff3', color: '000000'   } },
        ],
        [{ text: 'HQ COUNTRY', options: { align:'right', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff' } }],
        [{ text: '# EMPLOYEES', options: { align:'right', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff'  } }],
        [{ text: 'LATEST TURNOVER (IN $ Mn) ', options: { align:'right', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff'}}]
      ];
      slide.addTable(arrTabRows, { x:0.50, y:1.7, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });

      // 2nd table
      slide.addText('Q. 2', { x:0, y:3.9, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
      var arrTabRows2:any[] = [
        [{ text: 'WHAT PRODUCTS / SERVICES FROM TCL DOES <ACCOUNT NAME> CURRENTLY BUY? ', options: { colspan:2, align:'left', fontFace:setFontStyle, bold:true,fill: tblGrayBg, color: 'ffffff' } }],
        [
          { text: 'PRODUCT NAME', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff' } },
          { text: 'CURRENT ANNUAL REVENUE', options: { valign:'middle', align:'center', bold:true, fontFace:setFontStyle, fill:'2185d0', color: 'ffffff'   } },
        ],
        [
          { text: 'Module: Relationship with Tata; Sub module: Closed Won', options: { align:'left', fontFace:setFontStyle, fill:'c5dff3', color: '000000' }},
          { text: '-', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:'c5dff3', color: '000000' }}
        ],
        [
          { text: 'TOTAL ANNUAL REVENUE BILLED ', options: { valign:'center', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff'}},
          { text: '-', options: { align:'center', fontFace:setFontStyle, bold:true, fill: tblGrayBg, color: 'ffffff'}}
        ]
      ];
      slide.addTable(arrTabRows2, { x:0.50, y:3.8, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });

      // 3rd table
      slide.addText('Q. 3', { x:0, y:5.9, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
      var arrTabRows3:any[] = [
        [{ text: 'WHAT IS THE STATUS OF THE CURRENT CUSTOMER RELATIONSHIP? (tick mark)', options: { colspan:3, align:'left', fontFace:setFontStyle, bold:true,fill: tblGrayBg, color: 'ffffff' } }],
        [
          { text: 'CUSTOMER HEALTH INDICATOR (HAPPY WITH TCL?)', options: { rowspan:3, valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff', margin:10 } },
          { text: '', options: { align:'center', fontFace:setFontStyle, fill:'FF0000', color: '000000' }},
          { text: '', options: { align:'center', fontFace:setFontStyle, fill:'f1f1f1', color: '000000' }},
        ],
        [
          { text: '', options: { align:'center', fontFace:setFontStyle, fill:'ffbf00', color: '000000' }},
          { text: '', options: { align:'center', fontFace:setFontStyle, fill:'f1f1f1', color: '000000' }}
        ],
        [
          { text: '', options: { align:'center', fontFace:setFontStyle, fill:'4CAF50', color: '000000' }},
          { text: '', options: { align:'center', fontFace:setFontStyle, fill:'f1f1f1', color: '000000' }}
        ]
      ];
      slide.addTable(arrTabRows3, { x:0.50, y:5.8, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });

      // 4th table
      slide.addText('Q. 4', { x:6.5, y:1.9, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
      var arrTabRows4:any[] = [
        [{ text: 'WHAT PRODUCTS / SERVICES FROM TCL DOES ARE YOU TRYING TO SELL?', options: { colspan:3, align:'left', fontFace:setFontStyle, bold:true,fill: tblGrayBg, color: 'ffffff' } }],
        [
          { text: 'PRODUCT NAME', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff'} },
          { text: 'TOTAL  ACV ($)', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'2185d0', color: 'FFFFFF' }},
          { text: 'TOTAL  MRC ($)', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'2185d0', color: 'FFFFFF' }}
        ],
        [
          { text: 'Module: Relationship with Tata; Sub module: Pipeline', options: { align:'center', fontFace:setFontStyle, fill:'c5dff3', color: '000000' }},
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:'c5dff3', color: '000000' }},
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:'c5dff3', color: '000000' }}
        ],
        [
          { text: 'TOTAL ACV POTENTIAL ($)', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:'2185d0', color: 'FFFFFF',bold:true }},
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:tblGrayBg, color: '000000' }},
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:tblGrayBg, color: '000000' }}
        ]
      ];
      slide.addTable(arrTabRows4, { x:7, y:1.7, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });

      // 5th table
      slide.addText('Q. 5', { x:6.5, y:3.9, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
      var arrTabRows5:any[] = [
        [{ text: 'WHAT ARE THE BUSINESS CHALLENGES FACED BY <ACCOUNT NAME??', options: { colspan:2, align:'left', fontFace:setFontStyle, bold:true,fill: tblGrayBg, color: 'ffffff' } }],
        [
          { text: 'BUSINESS FUNCTION', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff'} },
          { text: 'DESCRIBE THE CHALLENGE FACED', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'2185d0', color: 'FFFFFF' }}
        ],[
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:'c5dff3', color: '000000' }},
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:'c5dff3', color: '000000' }}
        ]
      ];
      slide.addTable(arrTabRows5, {  x:7, y:3.8, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });

      // 6th table
      slide.addText('Q. 6', { x:6.5, y:5.4, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });

      slide.addTable([
        [{ text: 'WHAT IS THE ICT SPEND (IN $ M) AND VENDOR LANDSCAPE?', options: { colspan:2, align:'left', fontFace:setFontStyle, bold:true,fill: { type:'solid', color:tblGrayBg }, color: 'FFFFFF' } }]
      ], {  x:7, y:5.4, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });
      
      slide.addTable([
        [{ text: 'ICT SPEND OF <ACCOUNT NAME> IN $ M', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:{ type:'solid', color:'2185d0' }, color: 'FFFFFF'} },
          { text: 'Vendor Landscape- ICT Budget', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:{ type:'solid', color:'c5dff3' }, color: '000000' }}]
      ], {  x:7, y:5.8, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });

      slide.addTable([
        [{ text: 'VENDOR / COMPETITOR NAME', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:{ type:'solid', color:'2185d0' }, color: 'FFFFFF'} },
        { text: 'PRODUCT', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:{ type:'solid', color:'2185d0' }, color: 'FFFFFF' }}],
        [{ text: 'Vendor Landscape- Vendor Name', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:{ type:'solid', color:'c5dff3' }, color: '000000'} },
        { text: 'LOB', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:{ type:'solid', color:'c5dff3' }, color: '000000' }}],
      ], {  x:7, y:6.4, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });
      // END
      
      pptx.writeFile("Sample Presentation.pptx");      
      
    }
    //show industry wall view
    showIndustryWallView(){
      this.collapseSidebar();
      this.router.navigate(['/industry-wall']);
    }

    showHorrizontalQuery(){
      this.common.showHorrizontalQuery.emit(this.search); 
    }

    goBack(){
      this.router.navigate(['/']);
    }
    
}
