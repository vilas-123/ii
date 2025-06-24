import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';

@Component({
  selector: 'app-itchallenges',
  templateUrl: './itchallenges.component.html',
  styleUrls: ['./itchallenges.component.css']
})
export class ITChallengesComponent implements OnInit {
  @Input () itChallengesData:any; 
  subSectionWidgetData: any = [];
  initialsubSectionWidgetData: any = []
  keyInsight:any = [];
  keyInsightShow: boolean = false;  
  showITChallengeData : boolean = true;
  itChallengesIcon = {
    "Application Challenges" : "assets/images/v3/itchallenges-applicationchallenges.svg",
    "Bandwidth Issues" : "assets/images/v3/itchallenges-bandwidthissues.svg",
    "Budget Constraint" : "assets/images/v3/itchallenges-budgetconstraints.svg",
    "Data Management" : "assets/images/v3/itchallenges-datamanagement.svg",
    "Legacy System" : "assets/images/v3/itchallenges-legacysystem.svg",
    "Multi - Vendor / Vendor Consolidation" : "assets/images/v3/itchallenges-multivendorconsolidation.svg",
    "New Technology Adoption" : "assets/images/v3/itchallenges-newtechnologyadoption.svg",
    "Others" : "assets/images/v3/itchallenges-others.svg",
    "Poor Service Delivery" : "assets/images/v3/itchallenges-poorservicedelivery.svg",
    "Regulatory / Governance Issues" : "assets/images/v3/itchallenges-regulatorygovernanceissues.svg",
    "Security" : "assets/images/v3/itchallenges-security.svg",
    "Slas/ Tat" : "assets/images/v3/itchallenges-slas.svg",
    "System Works In Silos" : "assets/images/v3/itchallenges-systemworkssilios.svg",
    "Vendor Capability Issues" : "assets/images/v3/itchallenges-vendorcapabilityissue.svg",
    "Region: Global" : "assets/images/v3/region.png",
    "Region: Europe & Uki" : "assets/images/v3/region.png",
    "Region: India" : "assets/images/v3/region.png",
    "Region: APAC" : "assets/images/v3/region.png",
    "Region: Europe & UKI" : "assets/images/v3/region.png",
    "Region: MECCA" : "assets/images/v3/region.png",
    "Region: Americas" : "assets/images/v3/region.png", 
    "Cyber-risks/ Breaches" : "assets/images/v3/itchallenges-applicationchallenges.svg"
    };
  sectionName: any; //prerana 30-10-2020
  subSectionName: any; //prerana 30-10-2020
  widgetName: any; //prerana 30-10-2020
  account_name:any;
  constructor(private common: CommonServiceService, private v3propensityService : V3PropensityService ) {}

  sendTrackData(filters,onClick=""){
    let localData = this.common.getLocalData(0);
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], "IT Perspective", "IT Challenged", "", filters,'',onClick);
  }


  selectedITChallengeWidget(subcategoryselected, widgetdata) {
    let filters = [];
    filters.push(subcategoryselected);
    this.sendTrackData(filters)
    console.log(" SELECTED IT CHALLENGES ",widgetdata);
    console.log(" SELECTED IT CHALLENGES ",subcategoryselected);
    widgetdata.showhidestatus = !widgetdata.showhidestatus;
    for(let showcnt= 0;showcnt < this.subSectionWidgetData.length;showcnt++) {
      if(this.subSectionWidgetData[showcnt].sub_mod_name!= subcategoryselected)  this.subSectionWidgetData[showcnt].showhidestatus = false;
    }

    if(this.keyInsight.length > 0) {
      this.keyInsightShow = true;
    }

    for(let showcnt= 0;showcnt < this.subSectionWidgetData.length;showcnt++) {
      if(this.subSectionWidgetData[showcnt].showhidestatus)  this.keyInsightShow = false;
    }
    
  }
  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){
    const currentValue = changes['itChallengesData']['currentValue'];
    const previousValue = changes['itChallengesData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      if (!this.common.isEmpty(this.itChallengesData)){

        //prerana 30-10-2020
        if(this.itChallengesData.hasOwnProperty('account_name')){
          this.account_name = this.itChallengesData.account_name;
        }
        this.sectionName = (this.itChallengesData['section_name']) ? this.itChallengesData['section_name'] : "";
        this.subSectionName = (this.itChallengesData['section_data']['sub_section_name']) ? this.itChallengesData['section_data']['sub_section_name'] : "";
        this.widgetName = (this.itChallengesData['section_data']['sub_section_data']['widgets_name'][0]) ? this.itChallengesData['section_data']['sub_section_data']['widgets_name'][0]['widget_name'] : "";

        this.initialsubSectionWidgetData = this.itChallengesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];
        this.showITChallengeData = true;
        this.subSectionWidgetData = [];
        this.keyInsight = [];
        this.keyInsightShow = false;
        if(!this.common.isEmpty(this.itChallengesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['key_insights'])) {
          this.keyInsight = this.itChallengesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['key_insights'];
        }

        if(this.keyInsight.length > 0) {
          this.keyInsightShow = true;
        }

        for(let itchalcounter = 0; itchalcounter < this.initialsubSectionWidgetData.length; itchalcounter++) {
            let tempArray = {};
            let tempInsights={};
            let showhideflag = false;

            if(!this.keyInsightShow && itchalcounter==0) {
              showhideflag = true;
            } 
            console.log("KEY INSDIGT FLAG=====>",this.keyInsightShow);  
            tempArray = {
              sub_mod_id: this.initialsubSectionWidgetData[itchalcounter]['sub_mod_id'],
              sub_mod_name: this.initialsubSectionWidgetData[itchalcounter]['sub_mod_name'],
              insights: this.initialsubSectionWidgetData[itchalcounter]['insights'],
              showhidestatus: showhideflag  
            };          
            this.subSectionWidgetData.push(tempArray);          
        }      
        console.log("subsection widget data ",this.subSectionWidgetData.length);
        if(this.subSectionWidgetData.length < 0) {
          this.showITChallengeData = false;
        }
        //this.subSectionWidgetData = this.initialsubSectionWidgetData;
        //this.keyInsight = this.itChallengesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['key_insights'];
        console.log("Insight data :",this.keyInsight);
        console.log('opSubscription IT Challenges subSectionWidgetData Data ===================>', this.subSectionWidgetData); 
      } 
    }

  }
  openMailTo(insightdata){
    var link ="mailto:"+((insightdata.user_email) ? insightdata.user_email : '') +"?subject=Sources requested : "+this.account_name +"&body="+this.sectionName + ' -- '+ this.subSectionName +'%0D%0A%0D%0A'+ insightdata.insight;
    this.sendTrackData([] , link );
    const windowRef = window.open(link, '_blank');
    windowRef.focus();
    setTimeout(function(){
      if(!windowRef.document.hasFocus()) {
          windowRef.close();
      }
    }, 500);
  }
}