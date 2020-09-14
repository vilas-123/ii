import { Component, OnInit } from '@angular/core';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-itperspective',
  templateUrl: './itperspective.component.html',
  styleUrls: ['./itperspective.component.css']
})
export class ITPerspectiveComponent implements OnInit {

  ictData: any = {};
  ictVendorData = {};
  tabData: any = {}
  datatosend: any ={}
  opSubscription: Subscription;
  sectionName: any = "IT Perspective";
  subSectionName: any = "";
  selectedTab: any;
  subSectionWidgetData: any;
  itPerspectiveICTVenderLandscpaeData: any;
  itPerspectiveITInitiativesData:any;
  itPerspectiveITChallengesData: any;
  subSectionList:any =[];
  showLoader: boolean = false;
  tabLoader: boolean = false;
  callType = "section_fresh_job";
  dataNotfound: boolean = false;

  //subSectionList:any = ['ICT Vendor Landscape','IT Initiatives','IT challenges'];
  constructor( private common: CommonServiceService,     
    private v3propensityService : V3PropensityService,
    private route: ActivatedRoute,
    private router: Router ) { }

    selectedSubTab(subtab){
      this.subSectionName = subtab.tab.textLabel;
      this.callType = "sub_section_fresh_job";
    }

  onAnimationDone(){
    if(this.subSectionName){
      switch(this.subSectionName){
        case 'ICT Vendor Landscape':
          if (this.common.isEmpty(this.ictVendorData)){
            this.tabLoader = true;
            this.getItPespectiveData(msg=>{
              this.tabLoader = false;
              this.ictVendorData = msg;
            })
          }
          break;
        case 'IT Initiatives':
          if (this.common.isEmpty(this.itPerspectiveITInitiativesData)){
            this.tabLoader = true;
            this.getItPespectiveData(msg=>{
              this.tabLoader = false;
              this.itPerspectiveITInitiativesData = msg;
            })
          }
          break;
        case 'IT Challenges':
          if (this.common.isEmpty(this.itPerspectiveITChallengesData)){
            this.tabLoader = true;
            this.getItPespectiveData(msg=>{
              this.tabLoader = false;
              this.itPerspectiveITChallengesData = msg;
            })
          }
          break;
      }
      // this.datatosend = {
      //   "section_name" : this.sectionName,
      //   "sub_section_name" : this.subSectionName,
      //   "widget_name" : "",
      //   "asmi_v3_call_type" : "sub_section_fresh_job",
      //   "widget_filter" : [],
      //   "account_id" : this.common.accountId,
      // }
  
      // //console.log("Account Id =========> ",this.common.accountId);
      // console.log("AFTER Selected Tab send data ========> ",this.datatosend);
  
      // //To send Requsett
      // this.tabLoader = true;
      // this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
      // // Response of customer intent
      // this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      //   (msg: any)  => {
      //     console.log("Subsection Name ======>",this.subSectionName);
      //     console.log('<==============In IT perspective Data===========>  ',msg);
      //     this.tabLoader = false;
      //     if (!this.common.isEmpty(msg)) {
      //       if(this.subSectionName == "ICT Vendor Landscape" || this.subSectionName == "") {
      //         this.ictData = msg;
      //         this.ictVendorData = this.ictData['section_data']['sub_section_data'];
      //         this.itPerspectiveITInitiativesData = [];
      //         this.itPerspectiveITChallengesData = [];
      //         //this.ictVendorData = msg;
      //       }
      //       if(this.subSectionName == "IT Initiatives") {
      //         this.ictVendorData = [];
      //         this.itPerspectiveITChallengesData = [];
      //         this.itPerspectiveITInitiativesData = msg;
      //       }
      //       if(this.subSectionName == "IT Challenges" ) {
      //         this.itPerspectiveITChallengesData = msg;
      //         this.ictVendorData = [];
      //         this.itPerspectiveITInitiativesData = [];
      //       }
      //     }
      // });  
    }
  }
  getItPespectiveData(cb){
    
    this.datatosend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : this.callType,
      "widget_filter" : [],
      "account_id" : this.common.accountId,
    }

    //To send Requsett
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    
    // Response of customer intent
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        return cb(msg);
    });
  }
  ngOnInit() {
    //this.common.accountId = "0010O000026hyrOQAQ";

    //Get account id from url
    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.common.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }
    this.showLoader = true;
    this.getItPespectiveData(msg=>{
      this.showLoader = false;
      if (!this.common.isEmpty(msg)){
        if(!this.common.isEmpty(msg.section_data.sub_section_data)){
          this.subSectionList = msg.section_data.sub_sections_present;
        }

        if(!this.common.isEmpty(msg.section_data.sub_section_name)){
          this.subSectionName = msg.section_data.sub_section_name;
        }
        switch (this.subSectionName){
          case 'ICT Vendor Landscape':
            this.ictData = msg;
            this.ictVendorData = this.ictData['section_data']['sub_section_data'];
            break;
          case 'IT Initiatives':
            this.itPerspectiveITInitiativesData = msg;
            break;
          case 'IT Challenges':
            this.itPerspectiveITChallengesData = msg;
            break;
        }
      }else{
        this.dataNotfound = true;
      }
    })
    // this.sectionName = "IT Perspective";
    // console.log(" subSectionName ",this.subSectionName);     
    // this.datatosend = {
    //   "section_name" : this.sectionName,
    //   "sub_section_name" : this.subSectionName,
    //   "widget_name" : "",
    //   "asmi_v3_call_type" : "section_fresh_job",
    //   "widget_filter" : [],
    //   "account_id" : this.common.accountId,
    // }
    // //To send Requsett
    // this.showLoader = true;
    // this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of customer intent
    // this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
    //   (msg: any)  => {
    //     // console.log("msg........ ",msg);
    //     console.log("inside it perspective.......");
    //     this.showLoader = false;
    //     if(!this.common.isEmpty(msg.section_data.sub_section_data)){
    //       this.subSectionList = msg.section_data.sub_sections_present;
    //     }

    //     if(!this.common.isEmpty(msg.section_data.sub_section_name)){
    //       this.subSectionName = msg.section_data.sub_section_name;
    //     }
    //     if(this.subSectionName == "ICT Vendor Landscape" || this.subSectionName == "") {
    //       this.ictData = msg;
    //       this.ictVendorData = this.ictData['section_data']['sub_section_data'];
    //       this.itPerspectiveITInitiativesData = [];
    //       this.itPerspectiveITChallengesData = [];
    //       //this.ictVendorData = msg;
    //     }
    //     if(this.subSectionName == "IT Initiatives") {
    //       this.ictVendorData = [];
    //       this.itPerspectiveITChallengesData = [];
    //       this.itPerspectiveITInitiativesData = msg;
    //     }
    //     if(this.subSectionName == "IT Challenges" ) {
    //       this.itPerspectiveITChallengesData = msg;
    //       this.ictVendorData = [];
    //       this.itPerspectiveITInitiativesData = [];
    //     }

    //     // this.ictData = msg;
    //     // this.ictVendorData = this.ictData['section_data']['sub_section_data'];
    //     // console.log("ict data ",this.ictVendorData);
    // });
    }
  }