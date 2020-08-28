import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-v3-marketing-campaign',
  templateUrl: './v3-marketing-campaign.component.html',
  styleUrls: ['./v3-marketing-campaign.component.css']
})
export class V3MarketingCampaignComponent implements OnInit {
  tableLoader: boolean = false;
  filtersData = {};
  selectedFilters = {};
  filterValueList: any = [];
  @Input () marketingData:any;
  subSectionFilterData: any = [];
  tableData: any;
  filtersSelectedObj: any = [];
  tempfilterSelectedObj: any = {};
  sectionName: any = "Customer Intent";
  subSectionName:any;
  widgetName: any;
  datatosend:any;
  opSubscription: Subscription;
  widgetFilters:any=[];
  filterIcon: boolean = false;
  clearFilterIconPath:string;
  showLoader: boolean = true;
  //filtersObj = [{filter_value:['Attended']},{filter_value:[]},{filter_value:['Digital Campaign']}];

  constructor(private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
    private v3propensityService : V3PropensityService ) {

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
    console.log("Reset all filtes =======>");
    this.filtersSelectedObj = [];
    this.widgetFilters = [];    
    this.subSectionName = "Marketing Campaign";
    this.widgetName = "Marketing Campaign";
    this.datatosend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : this.widgetName,
      "asmi_v3_call_type" : "filter",
      "widget_filter" : this.widgetFilters,
      "account_id" : this.common.accountId,
    };

    console.log("AFTER RESET ALL FILTERS DATA TO BE SEND=========>",this.datatosend);
    //To send Requsett

    this.tableLoader = true;
    this.filterIcon = false;
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        this.marketingData = msg;
        //console.log("NG sub SECTION DATA1:",this.marketingData['section_data']['sub_section_data']);
        this.subSectionFilterData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];        
        
        this.tableData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
        if (!this.common.isEmpty(this.tableData)) {
          this.tableLoader = false;
        }
        //console.log("marketing Campaign tableData===================>",this.tableData);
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

    //console.log("WIDGET FILTER===========>",this.widgetFilters);

    this.subSectionName = "Marketing Campaign";
    this.widgetName = "Marketing Campaign";
    this.datatosend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : this.widgetName,
      "asmi_v3_call_type" : "filter",
      "widget_filter" : this.widgetFilters,
      "account_id" : this.common.accountId,
    };

    // console.log("AFTER APPLY THIS DATA TO BE SEND",this.datatosend);
    //To send Requsett

    this.tableLoader = true;
    this.filterIcon = false
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        this.marketingData = msg;
        this.showLoader = false;
        //console.log("NG sub SECTION DATA1:",this.marketingData['section_data']['sub_section_data']);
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
        //console.log("marketing Campaign tableData===================>",this.tableData);
     });

  }

  ngOnInit() {
    console.log("Inside campaign v3 component :",this.marketingData);
    this.clearFilterIconPath = 'assets/images/filter.svg';
  }

  ngOnChanges(changes: SimpleChanges){
    this.tableLoader = true;
    this.filterIcon = false;
    this.showLoader = true;
    if (!this.common.isEmpty(this.marketingData)) {      
      // console.log('On change marketing Campaign data===================>',this.marketingData); 
      this.subSectionFilterData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
      this.showLoader = false;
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
    else if (this.common.isEmpty(this.marketingData)) {
      //this.showLoader = false;
    }
  }
}
