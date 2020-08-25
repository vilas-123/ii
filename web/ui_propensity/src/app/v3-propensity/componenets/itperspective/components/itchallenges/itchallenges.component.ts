import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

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
  keyInsightShow: boolean = true;
  showKeyInsightFlag : boolean = true;  
  showITChallengeData : boolean = false;
  itChallengesIcon = {
    "Application Challenges" : "assets/images/v3/itchallenges-applicationchallenges.svg",
    "Bandwidth Issues" : "assets/images/v3/itchallenges-bandwidthissues.svg",
    "Budget Constraint" : "assets/images/v3/itchallenges-budgetconstraints.svg",
    "Data Management" : "assets/images/v3/itchallenges-datamanagement.svg",
    "Legacy System" : "assets/images/v3/itchallenges-legacysystem.svg",
    "Multi - Vendor / Vendor Consolidation" : "assets/images/v3/itchallenges-multivendorconsolidation.svg",
    "New Technology Adaption" : "assets/images/v3/itchallenges-newtechnologyadoption.svg",
    "Others" : "assets/images/v3/itchallenges-others.svg",
    "Poor Service Delivery" : "assets/images/v3/itchallenges-poorservicedelivery.svg",
    "Regulatory / Governance Issues" : "assets/images/v3/itchallenges-regulatorygovernanceissues.svg",
    "Security" : "assets/images/v3/itchallenges-security.svg",
    "Slas/ Tat" : "assets/images/v3/itchallenges-slas.svg",
    "System Works In Silos" : "assets/images/v3/itchallenges-systemworkssilios.svg",
    "Vendor Capability Issues" : "assets/images/v3/itchallenges-vendorcapabilityissue.svg"
    };
  constructor(private common: CommonServiceService ) {}

  selectedITChallengeWidget(widgetdata) {
    console.log(" SELECTED IT CHALLENGES ",widgetdata);
    widgetdata.showhidestatus = !widgetdata.showhidestatus;
    // if(widgetdata.showhidestatus) {
    //   this.keyInsightShow = false;
    // }

    this.showKeyInsightFlag = true;
    for(let showcnt= 0;showcnt < this.subSectionWidgetData.length;showcnt++) {
      if(this.subSectionWidgetData[showcnt].showhidestatus)  this.showKeyInsightFlag = false;
    }
    

  }
  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){

    if (!this.common.isEmpty(this.itChallengesData)) {
      this.initialsubSectionWidgetData = this.itChallengesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];
      this.showITChallengeData = false;
      this.subSectionWidgetData = [];
      this.keyInsight = [];
      for(let itchalcounter = 0; itchalcounter < this.initialsubSectionWidgetData.length; itchalcounter++) {
          let tempArray = {};
          let tempInsights={}
          tempArray = {
            sub_mod_id: this.initialsubSectionWidgetData[itchalcounter]['sub_mod_id'],
            sub_mod_name: this.initialsubSectionWidgetData[itchalcounter]['sub_mod_name'],
            insights: this.initialsubSectionWidgetData[itchalcounter]['insights'],
            showhidestatus: false  
          };
          for(let insightcnt = 0; insightcnt< this.initialsubSectionWidgetData[itchalcounter]['insights'].length; insightcnt++){
            this.keyInsight.push(this.initialsubSectionWidgetData[itchalcounter]['insights'][insightcnt]['insight']); 
          }
          this.subSectionWidgetData.push(tempArray);          
      }

      if(this.keyInsight.length > 0) {
        this.keyInsightShow = true;
      }

      if(this.subSectionWidgetData.length > 0) {
        this.showITChallengeData = true;
      }
      //this.subSectionWidgetData = this.initialsubSectionWidgetData;
      //this.keyInsight = this.itChallengesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['key_insights'];
      console.log("Insight data :",this.keyInsight);
      console.log('opSubscription IT Challenges Data ===================>', this.subSectionWidgetData); 
    }

  }

}
