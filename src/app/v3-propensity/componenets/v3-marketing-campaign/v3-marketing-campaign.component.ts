import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';

@Component({
  selector: 'app-v3-marketing-campaign',
  templateUrl: './v3-marketing-campaign.component.html',
  styleUrls: ['./v3-marketing-campaign.component.css']
})
export class V3MarketingCampaignComponent implements OnInit {
  localData: any; //declare variable Prerana 30-10-2020
  tableLoader: boolean = false;
  filtersData = {};
  selectedFilters = {};
  filterValueList: any = [];
  @Input() marketingData:any;
  @Input() sectionName: any;
  subSectionFilterData: any = [];
  tableData: any = [];
  filtersSelectedObj: any = [];
  tempfilterSelectedObj: any = {};
  // sectionName: any = "Customer Intent";
  subSectionName:any;
  widgetName: any;
  datatosend:any;
  opSubscription2: Subscription;
  widgetFilters:any=[];
  filterIcon: boolean = false;
  clearFilterIconPath:string;
  dataNotFound: boolean = false; 
  mobileView: boolean = false;
  
  constructor(private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
    private v3propensityService : V3PropensityService,
    public breakpointObserver: BreakpointObserver
    ) {
  }

  pushToArray ( arr, obj ) {
    var existingIds = arr.map((obj) => obj.filter_name);  
      if (! existingIds.includes(obj.filter_name)) {
        arr.push(obj);
      } else {
        arr.forEach((element, index) => {
          if (element.filter_name === obj.filter_name) {
            arr[index] = obj;
          };
        });
      };
    return arr;
  };

  resetvAllV3Filter() {
    this.filtersSelectedObj = [];
    this.widgetFilters = [];    
    this.subSectionName = "Marketing Engagement";
    this.widgetName = "Marketing Engagement";
    this.datatosend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : this.widgetName,
      "asmi_v3_call_type" : "filter",
      "widget_filter" : this.widgetFilters,
      "account_id" : this.common.accountId,
    };
    
    //To send Requsett
    this.tableLoader = true;
    this.filterIcon = false;
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);

    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, this.widgetFilters);

    //Response of customer intent
    this.opSubscription2 = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        if (msg['section_data']['sub_section_name'] == 'Marketing Engagement'){
          this.marketingData = msg;
          this.subSectionFilterData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];        
          this.tableData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
          
          if (!this.common.isEmpty(this.tableData)) {
            this.tableLoader = false;
          }
        }
      });
  }
    
  applyCampaignFilter(selectOptionArg,selectedFilterName) {
    
    this.tempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
    this.filtersSelectedObj = this.pushToArray(this.filtersSelectedObj, this.tempfilterSelectedObj );
    
    this.widgetFilters = this.filtersSelectedObj.filter(res=>{
      if (res.filter_selected.length > 0){
        return res;
      }
    });
    
    this.subSectionName = "Marketing Engagement";
    this.widgetName = "Marketing Engagement";
    this.datatosend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : this.widgetName,
      "asmi_v3_call_type" : "filter",
      "widget_filter" : this.widgetFilters,
      "account_id" : this.common.accountId,
    };

    //To send Requsett
    this.tableLoader = true;
    this.filterIcon = false
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);

    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, this.widgetFilters);
    
    //Response of customer intent
    this.opSubscription2 = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        if (msg['section_data']['sub_section_name'] == 'Marketing Engagement'){
          this.marketingData = msg;
          this.subSectionFilterData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
          
          // TO show filter Icon if filters are selected
          for(let filtercnt = 0;filtercnt < this.subSectionFilterData.length; filtercnt++ ) {
            if(!this.common.isEmpty(this.subSectionFilterData[filtercnt].filter_selected)){
              this.filterIcon = true;
            }          
          }
          this.tableData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
          if (!this.common.isEmpty(this.tableData)) {
            this.tableLoader = false;
          }
        } 
      });
  }

  ngOnInit() {
    this.clearFilterIconPath = 'assets/images/filter.svg';
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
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

  ngOnChanges(changes: SimpleChanges){
    const currentValue = changes['marketingData']['currentValue'];
    const previousValue = changes['marketingData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      this.filterIcon = false;
      if (!this.common.isEmpty(this.marketingData)) {
        this.subSectionFilterData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
        this.dataNotFound = false;
        // TO show filter Icon if filters are selected
        for(let filtercnt = 0;filtercnt < this.subSectionFilterData.length; filtercnt++ ) {
          if(!this.common.isEmpty(this.subSectionFilterData[filtercnt].filter_selected)){
            this.filterIcon = true;
          }          
        }
        this.tableData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];     
      }
      else  {
        this.dataNotFound = true;
      }
    } 
  }
  ngOnDestroy(){
    if (this.opSubscription2){
      this.opSubscription2.unsubscribe();
    }
  }
}
