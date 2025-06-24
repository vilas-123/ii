import { Component, OnInit, Output, EventEmitter } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { SlideInOutAnimation } from './slideInOutAnimation';
import { ToastrService } from 'ngx-toastr';
import { ClickEvent, HoverRatingChangeEvent, RatingChangeEvent } from 'angular-star-rating';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { ResearchpptPopupComponent } from 'src/app/shared/components/researchppt-popup/researchppt-popup.component';
import { MatDialog } from '@angular/material';
import { environment } from 'src/environments/environment';
import { IPopup } from 'ng2-semantic-ui';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { DatePipe } from '@angular/common';
import { NewRequestFormComponent } from 'src/app/shared/components/new-request-form/new-request-form.component';
import { THIS_EXPR } from '@angular/compiler/src/output/output_ast';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { LocalStorageService } from '../../services/local-storage.service';
const AccountUrl = environment.api_url;

let headers = new HttpHeaders({  
  'Accept':'*/*'
});

let options = {
  headers: headers
}
@Component({
  selector: 'app-home',
  templateUrl: './home.component.html',
  styleUrls: ['./home.component.css'],
  animations: [SlideInOutAnimation],
  providers:[DatePipe]
})
export class HomeComponent implements OnInit {    
  @Output() insightReportItem: EventEmitter<any> = new EventEmitter();
  myCarouselOptions = {
    items: 1, 
    dots: true, 
    nav: true,
    responsiveClass:true,
    responsive:{
        0:{

            items:1
        },
        480:{

            items:1
        },
        568:{

            items:1
        },
        667:{

            items:1
        },
        768:{

            items:1
        },
        1024:{
            items:1
        }
    },
    onTranslate: (event) => {
      var currentslideIndex = event.item.index;
      this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "Home", this.subSectionName, "Opportunities Areas", [], "", "", this.oppAreaData[currentslideIndex].fid);
   }
    // navText: ["<i aria-hidden='true' class='fa fa-caret-left prev' id='prev'>Prev</i>","<i aria-hidden='true' class='fa fa-caret-right next'>Next</i>"],
    // navClass: ['owl-prev', 'owl-next']
  }; //  {items: 1, dots: true, nav: true};
  myCarouselData =["ss1","ss2","ss3","sdf4","sdfdf5","ffff6"];
  loadProductFitment: boolean;
  siteCompanyLogoImg:string =  '';
  
  sitemapContentInfo = { "sitemapheadtitle": "Sitemap",
    sitemapInfoList: [
  {
    "sitemaptitle": "Account Overview",
    "sitemapsubtitle": "Company Overview",
    "sitemapdesc": "The first step to discovering your customer is knowing about them",
    "sitemapKey": 'account-overview'
  },
  {
    "sitemaptitle": "Customer Intent",
    "sitemapsubtitle": "Analyse The Customer’s Intent",
    "sitemapdesc": "What is the customer searching for? How is marketing engaging with them?",
    "sitemapKey": 'customer-intent'
  },
  {
    "sitemaptitle": "Business perspective",
    "sitemapsubtitle": "Understand Customer’s Market, Business And Strategy",
    "sitemapdesc": "To build a PoV, one needs to know the long-term and short-term plans of the company. Let ASMI help you “Qualify the Impact” of your solution.",
    "sitemapKey": 'business-perspective'
  },
  {
    "sitemaptitle": "Potential Opportunities",
    "sitemapsubtitle": "What Can Tata Communications Do For Customers",
    "sitemapdesc": "What is the next proposition we could pitch to the account and why",
    "sitemapKey": 'potential-opportunities'
  },
  {
    "sitemaptitle": "Existing Relationship",
    "sitemapsubtitle": "Current Account Relationship",
    "sitemapdesc": "Pipeline analysis: a view of product sold, regional breakdown, campaigns influenced and ongoing opportunities",
    "sitemapKey": 'account-engagement'
  },
  {
    "sitemaptitle": "IT Perspective",
    "sitemapsubtitle": "Understand Customer’s It Landscape, Digital Strategy And Related Challenges",
    "sitemapdesc": "Who are they buying from? How digitally mature is the company? What issues are they facing digitally? Let ASMI help you streamline the product bundle",
    "sitemapKey": 'it-perspective'
  }
  ]
  };
  accountId:string;
  v3CompanyLogoName:string;
  datatosend:any;
  homePageSubscription: Subscription;
  showLoader: boolean = true;
  dataNotFound: boolean = false;
  oppAreaData:any = [];
  productFitmentData:any = [];
  intentSummaryInfo:any = [];
  researchReportTableData:any = [];
  accResearchReportCount:any = 0;
  animationState = 'out';
  researchPptPopup:IPopup;
  newInsightsForm: FormGroup;
  insightsFormSubmited:boolean = false;
  userEmailId:string = '';
  lastUpdatedDate:string = '';
  lastUpdatedByName:string = '';

  subSectionName: any; //Prerana 30-10-2020
  widgetName: any; //prerana 30-10-2020
  localData: any; //Prerana 30-10-2020
  currentUrlStr:string = '';
  following = false;
  followLabel = "Following";
  constructor(
    public common: CommonServiceService, 
    private route: ActivatedRoute,  
    private router: Router, 
    private v3propensityService : V3PropensityService,
    private http: HttpClient,
    private toastr: ToastrService,
    private fb: FormBuilder, 
    private datePipe: DatePipe,
    private opService: OpportunitiesService,
    private localStorageService: LocalStorageService,
    public dialog: MatDialog
    ) { }
  ngOnInit() {
    var currentUrl = this.router.url.split('/');
    this.currentUrlStr = (currentUrl[2])  ? currentUrl[2] : '';
    
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020

    this.sendTrackStatus(); //added prerana 4-11-2020

    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }else{
      this.accountId = this.common.accountId
    }
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      this.userEmailId = userData.email;
    }
    // console.log("inside home component ::: "+this.localStorageService.get('account_id'),this.accountId);

    if(this.localStorageService.get('tab_home') && this.localStorageService.get('account_id') == this.accountId){
      var homeResData = this.localStorageService.get('tab_home');
      if(!this.common.isEmpty(homeResData)){
        if(homeResData.section_name == "Home"){
          //console.log("section_name................. ",homeResData.section_name);
          if(!this.common.isEmpty(homeResData.section_data)){
            //console.log("section_data................. ",homeResData.section_data);
            if(homeResData.section_data.sub_section_name == "Home" && this.isInArray("Home",homeResData.section_data.sub_sections_present) && !this.common.isEmpty(homeResData.section_data.sub_section_data)){

              //Prerana 30-10-2020
              this.subSectionName = homeResData.section_data.sub_section_data.sub_section_name;


              //console.log("sub - section_data................. ",homeResData.section_data.sub_section_data);
              if(!this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data) && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_name)){
                // console.log("widgets_data - ................. ",homeResData.section_data.sub_section_data.widgets_data);
                var widgetsNameArr = homeResData.section_data.sub_section_data.widgets_name;
                widgetsNameArr.forEach((wele,indx) => {
                  // console.log('index==>'+indx, wele);
                  if(wele == 'Opportunities Areas'){
                    this.widgetName = 'Opportunities Areas'; //prerana 30-10-2020

                    if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.oppAreaData = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data; 

                      this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name;

                      this.oppAreaData.map( categoryData=>{
                        var themeName = categoryData.category;
                        if(themeName.toUpperCase() == 'BORDERLESS GROWTH'){
                          categoryData['txtcolor'] = '#ffcd00';
                        }else if(themeName.toUpperCase() == 'DELIVER CUSTOMER EXPERIENCE AND PRODUCT INNOVATION'){
                          categoryData['txtcolor'] = '#af328a';
                        }else if(themeName.toUpperCase() == 'ENHANCE PRODUCTIVITY AND EFFICIENCY'){
                          categoryData['txtcolor'] = '#ea7926';
                        }else if(themeName.toUpperCase() == 'MANAGE RISKS'){
                          categoryData['txtcolor'] = '#00008b';
                        }else if(themeName.toUpperCase() == 'BUILD AGILITY'){
                          categoryData['txtcolor'] = '#006400';
                        }else{
                          categoryData['txtcolor'] = this.getRandomRolor();
                        }
                        // if(categoryData.focus_areas.length > 1){
                        //   categoryData['area_focus_length'] = 1;
                        //   categoryData['read_text'] = "Read More";
                        // }else{
                        //   categoryData['area_focus_length'] = 1;
                        //   categoryData['read_text'] = '';
                        // }
                      });
                    }
                  }else if(wele == 'Portfolio Penetration'){

                    this.widgetName = 'Portfolio Penetration'; //prerana 30-10-2020

                    if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.productFitmentData = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data; 

                      this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name; 
                    }
                  }else if(wele == 'Qualified Lead From Marketing'){

                    this.widgetName = 'Qualified Lead From Marketing'; //prerana 30-10-2020

                    if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.intentSummaryInfo = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data;
                      
                      this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name;
                    }
                  }else if(wele == 'Account Last Update Status'){

                    this.widgetName = 'Account Last Update Status'; //prerana 30-10-2020

                    if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      var ldate = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data.last_updated_date;
                      //this.lastUpdatedDate = this.datePipe.transform(ldate, 'dd-MM-yyyy, hh:mm a'); 
                      this.lastUpdatedDate = ldate;
                      this.lastUpdatedByName = (homeResData.section_data.sub_section_data.widgets_data[indx].widget_data.last_updated_by) ? homeResData.section_data.sub_section_data.widgets_data[indx].widget_data.last_updated_by : ''; 
                    }
                  }else if(wele == 'Research Report'){


                    this.widgetName = 'Analyst Created Reports'; //prerana 30-10-2020

                    if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.researchReportTableData = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data; 

                      this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name;

                      if(!this.common.isEmpty(this.researchReportTableData)){
                        this.accResearchReportCount = Object.keys(this.researchReportTableData).length;
                      }else{
                        this.accResearchReportCount = 0;
                      }
                    }
                  } else if(wele == 'Account Follow Status'){
                    this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name;
                    var followingData = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data; 
                    if (!this.common.isEmpty(followingData) && followingData.hasOwnProperty('following')) {
                      this.following = followingData.following;
                    }
                  }
                });
              }
            }
          }
          if(homeResData.hasOwnProperty('account_name') && homeResData.hasOwnProperty('account_logo')){
            var v3companyLogo = homeResData.account_logo+'#@@@#'+homeResData.account_name;
            this.v3propensityService.v3SendData(v3companyLogo);
            this.siteCompanyLogoImg = homeResData.account_logo;
            this.v3CompanyLogoName = homeResData.account_name;
          }
          this.showLoader = false;            
        }else{
          if(this.currentUrlStr == this.accountId){
            this.getHomeData();
          }else{
            this.showLoader = false;  
          }
        }
      }else{
        this.showLoader = false;           
      }
    }else{
      this.getHomeData();
      //Response of account home 
      this.homePageSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
        (msg: any)  => {
          var homeResData = msg;
          console.log("Home data................. ",msg);
          if(!this.common.isEmpty(homeResData)){
            if(homeResData.section_name == "Home"){
              this.localStorageService.set('tab_home', homeResData);
              //console.log("section_name................. ",homeResData.section_name);
              if(!this.common.isEmpty(homeResData.section_data)){
                //console.log("section_data................. ",homeResData.section_data);
                if(homeResData.section_data.sub_section_name == "Home" && this.isInArray("Home",homeResData.section_data.sub_sections_present) && !this.common.isEmpty(homeResData.section_data.sub_section_data)){
  
                  //Prerana 30-10-2020
                  this.subSectionName = homeResData.section_data.sub_section_data.sub_section_name;
  
  
                  //console.log("sub - section_data................. ",homeResData.section_data.sub_section_data);
                  if(!this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data) && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_name)){
                    console.log("widgets_data - ................. ",homeResData.section_data.sub_section_data.widgets_data);
                    var widgetsNameArr = homeResData.section_data.sub_section_data.widgets_name;
                    widgetsNameArr.forEach((wele,indx) => {
                      console.log('index==>'+indx, wele);
                      if(wele == 'Opportunities Areas'){
                        this.widgetName = 'Opportunities Areas'; //prerana 30-10-2020
  
                        if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.oppAreaData = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data; 
  
                          this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name;
  
                          this.oppAreaData.map( categoryData=>{
                            var themeName = categoryData.category;
                            if(themeName.toUpperCase() == 'BORDERLESS GROWTH'){
                              categoryData['txtcolor'] = '#ffcd00';
                            }else if(themeName.toUpperCase() == 'DELIVER CUSTOMER EXPERIENCE AND PRODUCT INNOVATION'){
                              categoryData['txtcolor'] = '#af328a';
                            }else if(themeName.toUpperCase() == 'ENHANCE PRODUCTIVITY AND EFFICIENCY'){
                              categoryData['txtcolor'] = '#ea7926';
                            }else if(themeName.toUpperCase() == 'MANAGE RISKS'){
                              categoryData['txtcolor'] = '#00008b';
                            }else if(themeName.toUpperCase() == 'BUILD AGILITY'){
                              categoryData['txtcolor'] = '#006400';
                            }else{
                              categoryData['txtcolor'] = this.getRandomRolor();
                            }
                            // if(categoryData.focus_areas.length > 1){
                            //   categoryData['area_focus_length'] = 1;
                            //   categoryData['read_text'] = "Read More";
                            // }else{
                            //   categoryData['area_focus_length'] = 1;
                            //   categoryData['read_text'] = '';
                            // }
                          });
                        }
                      }else if(wele == 'Portfolio Penetration'){
  
                        this.widgetName = 'Portfolio Penetration'; //prerana 30-10-2020
  
                        if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.productFitmentData = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data; 
  
                          this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name; 
                        }
                      }else if(wele == 'Qualified Lead From Marketing'){
  
                        this.widgetName = 'Qualified Lead From Marketing'; //prerana 30-10-2020
  
                        if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.intentSummaryInfo = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data;
                          
                          this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name;
                        }
                      }else if(wele == 'Account Last Update Status'){
  
                        this.widgetName = 'Account Last Update Status'; //prerana 30-10-2020
  
                        if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          var ldate = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data.last_updated_date;
                          //this.lastUpdatedDate = this.datePipe.transform(ldate, 'dd-MM-yyyy, hh:mm a'); 
                          this.lastUpdatedDate = ldate;
                          this.lastUpdatedByName = (homeResData.section_data.sub_section_data.widgets_data[indx].widget_data.last_updated_by) ? homeResData.section_data.sub_section_data.widgets_data[indx].widget_data.last_updated_by : ''; 
                        }
                      }else if(wele == 'Research Report'){
  
  
                        this.widgetName = 'Analyst Created Reports'; //prerana 30-10-2020
  
                        if(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(homeResData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.researchReportTableData = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data; 
  
                          this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name;
  
                          if(!this.common.isEmpty(this.researchReportTableData)){
                            this.accResearchReportCount = Object.keys(this.researchReportTableData).length;
                          }else{
                            this.accResearchReportCount = 0;
                          }
                        }
                      } else if(wele == 'Account Follow Status'){
                        this.widgetName = homeResData.section_data.sub_section_data.widgets_data[indx].widget_name;
                        var followingData = homeResData.section_data.sub_section_data.widgets_data[indx].widget_data; 
                        if (!this.common.isEmpty(followingData) && followingData.hasOwnProperty('following')) {
                          this.following = followingData.following;
                        }
                      }
                    });
                  }
                }
              }
              if(homeResData.hasOwnProperty('account_name') && homeResData.hasOwnProperty('account_logo')){
                var v3companyLogo = homeResData.account_logo+'#@@@#'+homeResData.account_name;
                this.v3propensityService.v3SendData(v3companyLogo);
                this.siteCompanyLogoImg = homeResData.account_logo;
                this.v3CompanyLogoName = homeResData.account_name;
              }
              this.showLoader = false;            
            }else{
              if(this.currentUrlStr == this.accountId){
                this.getHomeData();
              }else{
                this.showLoader = false;  
              }
            }
          }else{
            this.showLoader = false;           
          }
        },(error: any) => {
          console.log('API ERROR : ',error); 
          this.showLoader = false;         
        }
      );
    }
    
    this.newInsightsForm = this.fb.group({
      insightText: [null, Validators.required]
    }); 
  }
  getHomeData(){
    this.datatosend = {
      "section_name" : "Home",
      "sub_section_name" : "",
      "widget_name" : "",
      "asmi_v3_call_type" : "section_fresh_job",
      "widget_filter" : [],
      "account_id" : this.accountId,
    }
    
    //To send Request
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
  }
  //prerana 30-10-2020
  sendTrackStatus(widget = "", word=""){
    let widgetN = (widget) ? widget : this.widgetName
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "Home", this.subSectionName, widgetN, [], "", word);
  }

  addNewInsights(){

    this.sendTrackStatus("New Insight"); //prerana 30-10-2020

    this.insightsFormSubmited = true;
    if (this.newInsightsForm.invalid) {
      return;
    }
    
    var formData: any = new FormData();
    
    formData.append("account_name", this.v3CompanyLogoName);
    formData.append("account_id",this.accountId);
    formData.append("requester_email_id", this.userEmailId);
    formData.append("text", this.newInsightsForm.value.insightText);
    
    this.http.post(AccountUrl+'/scratchpad/save_new_insight',formData,options)
    .subscribe(
      (reqData1: any) => {
        console.log(reqData1);          
        if(reqData1.status == 200){
          this.toastr.success('', 'New insight added successfully...!');
          setTimeout(() => {
            this.insightsFormSubmited = false;
            this.newInsightsForm.patchValue({
              insightText: ''
            });
          }, 0);   
        }else{
          this.toastr.error('', reqData1.message+', Please try again later !');
        }          
      },
      (error:any) => {
        console.log('error',error);
        this.toastr.error('', error.message+', Please try again later !');
      }
    ); 
  }
  onClickResult: ClickEvent;
  onHoverRatingChangeResult: HoverRatingChangeEvent;
  onRatingChangeResult: RatingChangeEvent;
  onClick = ($event: ClickEvent, doc_id, prevRatingVal, i) => {
    //console.log('onClick $event: '+doc_id +'@@@@@@'+prevRatingVal, $event);
    let userData: any = this.common.getLocalData(0);
    this.onClickResult = $event;
    var rating = JSON.stringify(this.onClickResult.rating);    
    const formData = new FormData();
    formData.append('doc_id', doc_id);
    formData.append('rating', rating);
    formData.append('email_id', userData.email);
    
    this.http.post<any>(environment.api_url+'/asmi/update_req_report', formData).subscribe((data:any) => {
      //console.log('------ RATING --->',data);
      if(data.status == 200){
        this.toastr.success('', 'Rating added successfully!');
      }else{
        prevRatingVal = data.data.rating;
        this.researchReportTableData[i]['rating'] = prevRatingVal;
        this.toastr.error('', data.message+', Please try again later !');
        return false;
      }
    });
  };

  onRatingChange = ($event: RatingChangeEvent) => {
    //console.log('onRatingUpdated $event: ', $event);
    this.onRatingChangeResult = $event;
  };

  onHoverRatingChange = ($event: HoverRatingChangeEvent) => {
    this.onHoverRatingChangeResult = $event;
  };

  openReasearchPPTPopup(event , document_link, doc_id, doc_name, pdf_link, showDownloadBtnFlag, i){

    this.sendTrackStatus(); //prerana 30-10-2020

    let userData: any = this.common.getLocalData(0);
    //console.log(document_link,doc_id);
    if(this.researchPptPopup){
      this.researchPptPopup.close();
    }
    const dialogRef = this.dialog.open(ResearchpptPopupComponent, {
      width: '70%',
      disableClose: true,
      data: {
        'document_link':document_link,
        'pdf_link':pdf_link,
        'doc_id': doc_id, 
        'doc_name': doc_name,
        'email':userData.email,
        'show_download_btn_flag': showDownloadBtnFlag
      }
    });
    dialogRef.afterClosed().subscribe(result => {
      //console.log('Dialog result:', result);
      if(result.downloadFlag){
        this.researchReportTableData[i]['feedback_ques'] = false;
      }
    });
  }
  toggleShowDiv(divName: string) {
    if (divName === 'researchReportWrapperDiv') {
      console.log(this.animationState);
      this.animationState = this.animationState === 'out' ? 'in' : 'out';
      console.log(this.animationState);
    }
    if(this.animationState == "in")
      this.sendTrackStatus("Analyst Created Reports"); //prerana 30-10-2020
  }
  onReadMore(opprotunity, length, index){
    if (opprotunity.read_text == "Read More"){
      opprotunity.area_focus_length = length;
      opprotunity.read_text = "Read Less";
    }else{
      opprotunity.area_focus_length = 1;
      opprotunity.read_text = "Read More";
    }
  }

  redirectTabsMenu(selectedMenuName){
    // this.sendTrackStatus(); //prerana 30-10-2020
    this.router.navigate(['/v3-propensity/'+selectedMenuName, this.accountId]);
  }

  ngOnDestroy(): void {
    if(this.homePageSubscription){
      this.homePageSubscription.unsubscribe();
    }
  }

  isInArray(value, array) {
    return array.indexOf(value) > -1;
  }
  getRandomRolor() {
    var letters = '012345'.split('');
    var color = '#';        
    color += letters[Math.round(Math.random() * 5)];
    letters = '0123456789ABCDEF'.split('');
    for (var i = 0; i < 5; i++) {
        color += letters[Math.round(Math.random() * 15)];
    }
    return color;
  } 

  openNewRequestForm(){

    this.sendTrackStatus("New Request"); //prerana 30-10-2020

    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(NewRequestFormComponent, {
      width: '50%',
      disableClose: true,
      data: {
        accountId: this.accountId,
        accountName: this.v3CompanyLogoName,
        reuesterEmailId: userEmailId,
        section: "Home",
        subsection: this.subSectionName,
        widget: "New Request",
        zone: ""
      }
    });
  }
  
  insightReportGeneration(){
    this.insightReportItem.emit({ key: 'callInsightReportGerenationFunc'});

    this.sendTrackStatus("Generate Report"); //prerana 30-10-2020
  }
  //function to change follow button label
  changeFollowLabel(){
    this.followLabel = (this.followLabel == "Following") ? "Unfollow": "Following";
  }

  //function for follow/unfollow
  sendFollowStatus(e){
    e.preventDefault();
    // console.log("dfdfdf", e)
    let action = (this.followLabel == "Following") ? "follow" : 'unfollow';
    this.opService.sendFollowRequest({"follow_request":true,"account_id":this.accountId,"action":action});
    this.following = false;
  }
  sendFollow(e){
    let action = "follow";
    this.opService.sendFollowRequest({"follow_request":true,"account_id":this.accountId,"action":action});
    this.following = true;
    this.followLabel = "Following";
  }
}
