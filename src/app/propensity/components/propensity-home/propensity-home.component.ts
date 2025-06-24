import { Component, OnInit } from '@angular/core';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ActivatedRoute, Router } from '@angular/router';
import { HeaderService } from 'src/app/shared/services/header-service/header.service';
import { ClickEvent, HoverRatingChangeEvent, RatingChangeEvent } from 'angular-star-rating';
import { HttpClient } from '@angular/common/http';
import { ToastrService } from 'ngx-toastr';
import { environment } from 'src/environments/environment';
import { ResearchpptPopupComponent } from 'src/app/shared/components/researchppt-popup/researchppt-popup.component';
import { MatDialog } from '@angular/material';
import { IPopup } from 'ng2-semantic-ui';
import { NewRequestFormComponent } from 'src/app/shared/components/new-request-form/new-request-form.component';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';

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
  researchReportTableData:any = [];
  researchTableLoader = true;
  researchPptPopup:IPopup;
  newRequestBtnFlag:boolean = false;
  checkV3ShareAccountLink:any = '';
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
    }
  };
  mobileView: boolean =false;
  constructor(
    private opService: OpportunitiesService,
    public common : CommonServiceService,
    private route: ActivatedRoute,
    private router: Router,
    private headerService : HeaderService,
    private http: HttpClient,
    private toastr: ToastrService,
    public dialog: MatDialog,
    private v3propensityService : V3PropensityService,
    public breakpointObserver: BreakpointObserver
  ) { }
  ngOnDestroy(): void {
    if(this.opSubscription){
      this.opSubscription.unsubscribe();
    }

  }

  sendTrackData(widget = ""){
    console.log('sendTrackData');
    let localData = this.common.getLocalData(0);
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], "Home", "", widget, [], "", "", "", "landing page");
  }

  ngOnInit() {
    console.log('app propensity home');
    this.sendTrackData(); // added prerana 6-11-2020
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
                  // let marketingids = [];
                  // this.common.setMarketingEmailIds(marketingids);
                }
                this.researchTableLoader = false;
                if(msg.hasOwnProperty('research_ppt') && !this.common.isEmpty(msg.research_ppt)){
                  if(!this.common.isEmpty(msg.research_ppt.data)){
                    this.researchReportTableData = msg.research_ppt.data;
                    this.newRequestBtnFlag = true;
                  }
                }
                if(msg.hasOwnProperty('asmi_v3_accounts_sharepont_link') && msg.asmi_v3_accounts_sharepont_link != ''){
                  this.checkV3ShareAccountLink = msg.asmi_v3_accounts_sharepont_link;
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

  navigateToUrl(id){
    console.log('navigateToUrl id =',id)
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

  onRatingChange = ($event: RatingChangeEvent, doc_id) => {
    //console.log('onRatingUpdated $event: ', $event);
    this.onRatingChangeResult = $event;
  };

  onHoverRatingChange = ($event: HoverRatingChangeEvent) => {
    //console.log('onHoverRatingChange $event: ', $event);
    this.onHoverRatingChangeResult = $event;
  };
  openReasearchPPTPopup(event , document_link, doc_id, doc_name, pdf_link, showDownloadBtnFlag, i){
    let userData: any = this.common.getLocalData(0);
    //console.log(document_link,doc_id);
    if(this.researchPptPopup){
      this.researchPptPopup.close();
    }
    // if(!this.mobileView){
    //   const formData = new FormData();
    //   formData.append('doc_id', doc_id);
    //   formData.append('email_id', userData.email);
    //   formData.append('comment', 'Mobile-Download');
    //   formData.append('helpful', 'yes');
      
    //   this.http.post<any>(environment.api_url+'/asmi/update_req_report', formData).subscribe((data:any) => {
    //     if(data.status == 200){
    //       //  this.dialogRef.close({'downloadFlag':true});
    //       this.toastr.success('', 'Download Success');

    //     }else{
    //       this.toastr.error('', 'Download Failed...Please try again later !');
    //       // this.dialogRef.close({'downloadFlag':false});
    //       //return false;
    //     }
    //   }); 
    // }
    // else{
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
  openNewRequestForm($event){

    this.sendTrackData("New Request")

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
}
