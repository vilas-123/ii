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

  //subSectionList:any = ['ICT Vendor Landscape','IT Initiatives','IT challenges'];
  constructor( private common: CommonServiceService,     
    private v3propensityService : V3PropensityService,
    private route: ActivatedRoute,
    private router: Router ) { }

    selectedSubTab(subtab){
      this.selectedTab = subtab.tab.textLabel;    
      console.log("IT Perspective Selected Tab==========>",this.selectedTab)
      if(this.selectedTab!=''){
        this.subSectionName = this.selectedTab; 
        // if(this.selectedTab == 'ICT Vendor Landscape') {
        //   this.subSectionName = 'ict_vendor_landscape';        
        // }
        // else if(this.selectedTab == 'IT Initiatives') {
        //   this.subSectionName = 'it_initiatives';        
        // }
        // else if(this.selectedTab == 'IT challenges') {
        //   this.subSectionName = 'it_challenges';        
        // }
      }    
        
      
      this.datatosend = {
        "section_name" : this.sectionName,
        "sub_section_name" : this.subSectionName,
        "widget_name" : "",
        "asmi_v3_call_type" : "sub_section_fresh_job",
        "widget_filter" : [],
        "account_id" : this.common.accountId,
      }
  
      //console.log("Account Id =========> ",this.common.accountId);
      console.log("AFTER Selected Tab send data ========> ",this.datatosend);
  
      //To send Requsett
      this.tabLoader = true;
      this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
      // Response of customer intent
      this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
        (msg: any)  => {
          console.log("Subsection Name ======>",this.subSectionName);
          console.log('<==============In IT perspective Data===========>  ',msg);
          this.tabLoader = false;
          if (!this.common.isEmpty(msg)) {
            if(this.subSectionName == "ICT Vendor Landscape" || this.subSectionName == "") {
              this.ictData = msg;
              this.ictVendorData = this.ictData['section_data']['sub_section_data'];
              this.itPerspectiveITInitiativesData = [];
              this.itPerspectiveITChallengesData = [];
              //this.ictVendorData = msg;
            }
            if(this.subSectionName == "IT Initiatives") {
              this.ictVendorData = [];
              this.itPerspectiveITChallengesData = [];
              this.itPerspectiveITInitiativesData = msg;
            }
            if(this.subSectionName == "IT Challenges" ) {
              this.itPerspectiveITChallengesData = msg;
              this.ictVendorData = [];
              this.itPerspectiveITInitiativesData = [];
            }
          }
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
    this.sectionName = "IT Perspective";
    console.log(" subSectionName ",this.subSectionName);     
    this.datatosend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : "section_fresh_job",
      "widget_filter" : [],
      "account_id" : this.common.accountId,
    }
    //To send Requsett
    this.showLoader = true;
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of customer intent
    this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        // console.log("msg........ ",msg);
        console.log("inside it perspective.......");
        this.showLoader = false;
        if(!this.common.isEmpty(msg.section_data.sub_section_data)){
          this.subSectionList = msg.section_data.sub_sections_present;
        }

        if(!this.common.isEmpty(msg.section_data.sub_section_name)){
          this.subSectionName = msg.section_data.sub_section_name;
        }
        if(this.subSectionName == "ICT Vendor Landscape" || this.subSectionName == "") {
          this.ictData = msg;
          this.ictVendorData = this.ictData['section_data']['sub_section_data'];
          this.itPerspectiveITInitiativesData = [];
          this.itPerspectiveITChallengesData = [];
          //this.ictVendorData = msg;
        }
        if(this.subSectionName == "IT Initiatives") {
          this.ictVendorData = [];
          this.itPerspectiveITChallengesData = [];
          this.itPerspectiveITInitiativesData = msg;
        }
        if(this.subSectionName == "IT Challenges" ) {
          this.itPerspectiveITChallengesData = msg;
          this.ictVendorData = [];
          this.itPerspectiveITInitiativesData = [];
        }

        // this.ictData = msg;
        // this.ictVendorData = this.ictData['section_data']['sub_section_data'];
        // console.log("ict data ",this.ictVendorData);
    });
    }
  }