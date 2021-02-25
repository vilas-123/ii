import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-industry-trends',
  templateUrl: './industry-trends.component.html',
  styleUrls: ['./industry-trends.component.css']
})
export class IndustryTrendsComponent implements OnInit {
  @Input () industryTrendsData:any;   
  subSectionWidgetData: any = [];
  intialsubSectionWidgetData: any = [];
  trendsDataNotFound: boolean = false;
  currentPopUpOpenFlag: boolean = false;
  industryTrendsIcon : any = {
    "industrytrends" : "assets/images/v3/industrytrends.svg",
    "proofpoints" : "assets/images/v3/industrytrends-proofpoints.svg",
    "competitionstrategy" : "assets/images/v3/industrytrends-strategy.svg",
    "initiatives" : "assets/images/v3/industrytrend-initiatives.svg"
  };
  constructor(private common: CommonServiceService, private v3propensityService : V3PropensityService ) {}

  sendTrackData(word){
    let localData = this.common.getLocalData(0);
    this.v3propensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], "Business Perspective", "Industry Trends", "Industry Trends", [], "", word);
  }

  TrendsSelected(widgetdata, i) {
    let filters = [];
    filters.push(widgetdata.industry_trend[0].name);
    this.sendTrackData(filters)
    //For All industry trend data will not appear.
    // for (let indcount = 0; indcount < widgetdata.industry_trend.length;indcount++){
    //   widgetdata.industry_trend[indcount].togglestatus = false;
    // }

    console.log("SELECTED WIDGET: ", widgetdata);
    if (!this.common.isEmpty(widgetdata.industry_trend)) {      
      for(let trendcounter=0; trendcounter < widgetdata.industry_trend.length; trendcounter++) {
        //if(!this.currentPopUpOpenFlag){
          widgetdata.industry_trend[trendcounter].togglestatus = !widgetdata.industry_trend[trendcounter].togglestatus;
        //}
      }
    }
    if (!this.common.isEmpty(this.subSectionWidgetData)) {      
      for(let wdgcounter=0; wdgcounter < this.subSectionWidgetData.length; wdgcounter++) {
        if(wdgcounter != i){
          this.subSectionWidgetData[wdgcounter].industry_trend[0].togglestatus = false;
        }
      }
    }
  }
  ngOnInit() { }

  ngOnChanges(changes: SimpleChanges){
    const currentValue = changes['industryTrendsData']['currentValue'];
    const previousValue = changes['industryTrendsData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      this.trendsDataNotFound = false;
      if (!this.common.isEmpty(this.industryTrendsData)) {
        console.log('opSubscription industry Trends Data ===================>', this.industryTrendsData); 
        if(!this.common.isEmpty(this.industryTrendsData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'])) {
          this.intialsubSectionWidgetData = this.industryTrendsData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
          for(let trendcounter=0; trendcounter < this.intialsubSectionWidgetData.length; trendcounter++) {
            // To add toggle status along with industry trend
            let tempcatArray=[]; 
            tempcatArray.push({
              name:this.intialsubSectionWidgetData[trendcounter]["industry_trend"],
              togglestatus: false
            });
            this.intialsubSectionWidgetData[trendcounter]["industry_trend"] = tempcatArray;
          }
          this.subSectionWidgetData = this.intialsubSectionWidgetData;
          console.log('opSubscription industry Trends Widget Data ===================>', this.subSectionWidgetData); 
        }
      }else{
        this.trendsDataNotFound = true;
      }
    }  

  }
  
  loadAccInitiativeDetails(popup:IPopup, widgets){
    popup.close();
    console.log('IT widgets==>',widgets);
    this.currentPopUpOpenFlag = true;    
    popup.open();
  }
  
  accItPopUpClose(popup:IPopup, widgets){
    popup.close();
    this.currentPopUpOpenFlag = false;
    // this.TrendsSelected(widgets);
  }

}
