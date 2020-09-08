import { Component, OnInit, SimpleChange, Input } from '@angular/core';

import { Chart } from 'chart.js';



import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { V3PropensityService } from '../../../../services/v3-propensity.service';

@Component({
  selector: 'app-funnel-analysis',
  templateUrl: './funnel-analysis.component.html',
  styleUrls: ['./funnel-analysis.component.css']
})
export class FunnelAnalysisComponent implements OnInit {
  
  @Input() funnelAnalysisData;
  showRegionalSummary: boolean = false;
  relationShipData: any = []
  filtersSelectedObj: any = [];
  penetrationFiltersSelectedObj: any = [];
  widgetFilters:any=[];
  penetrationWidgetFilters: any = [];
  sectionName: string;
  subSectionName: string;
  widgetName: string;
  penetrationWidgetName: string;
  tableLoader: boolean = false;
  penetrationLoader: boolean = false;
  isResetFilter: boolean = false;
  isPenetrationResetFilter: boolean = false;
  opSubscription: any;
  filterList: any = [];
  penetrationFilter: any = []
  showRegionalPenetration: boolean = false;
  showQualifiedLeads: boolean = false;


  penetrationData: any = {};
  penetrationChartLabels:string[] = [];
  penetrationChartData:number[] = [];
  doughnutChartType:string = 'doughnut';
  doughnutChartLegend: boolean = true;
  doughnutChartOptions: any = {
    /* responsive: true,
    plugins: {
      labels: [{
        render: function (args) {
          return  args.value;
        },
        fontSize: 8,
        fontColor: '#333',
        fontStyle: 'normal',
        fontFamily: 'regular-font',
        showActualPercentages: false
      },{
        render: 'label',
        fontColor: '#000',
        position: 'outside'
      }]      
    },
    cutoutPercentage:70 */
    responsive: true,
    maintainAspectRatio: false,
    cutoutPercentage	:70,
    legend: { 
      display: true,
      position: 'right',
      align: 'end'   
    },
    layout: {
      padding: {
          left: 0,
          right: 0,
          top: 80,
          bottom: 80
      }
    },
    plugins: {
      legend: false,
      labels: [{
        render: function (args) {
          return  args.value + '%';
        },
        fontSize: 8,
        fontColor: '#333',
        fontStyle: 'normal',
        fontFamily: 'regular-font',
        showActualPercentages: false
      }],
      outlabels: {
          text:' %l',
          // backgroundColor: "transparent",
          color: '#333',
          font: {
              resizable: true,
              minSize: 12,
              maxSize: 18,
              size:12,
              weight:'bold'
          },
          stretch: 20,
          lineWidth: 2, // Thickness of line between chart arc and Label
          padding: 6,
          borderRadius:3,
          textAlign: "right"
      }      
    },

  };

  constructor(
    private common: CommonServiceService,
    private v3propensityService : V3PropensityService
  ) { }

  ngOnChanges(changes: SimpleChange){
    const currentValue = changes['funnelAnalysisData']['currentValue'];
    const previousValue = changes['funnelAnalysisData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      if (this.funnelAnalysisData['section_data']['sub_section_data']['widgets_present'].indexOf('Relationship Summary') != -1){
        console.log("funnel analysis ",this.funnelAnalysisData);
        this.showRegionalSummary = true;
        this.showQualifiedLeads = true;
        this.sectionName = this.funnelAnalysisData.section_name;
        this.subSectionName = this.funnelAnalysisData['section_data']['sub_section_name'];
        if (!this.common.isEmpty(this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][1])){
          this.filterList = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][1]['widget_filter'];
          this.widgetName = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][1]['widget_name'];
          this.relationShipData = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][1]['widget_data']['data'];
        }
        if (!this.common.isEmpty(this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2])){
          console.log("Penetration ",this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2]);  
          this.penetrationData = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2]['widget_data'];
          this.penetrationFilter = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2]['widget_filter'];
          this.penetrationWidgetName = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2]['widget_name'];
          console.log("penetrationFilter..... ",this.penetrationFilter);
          this.showRegionalPenetration = true;
          for (let key in this.penetrationData){
            console.log("key ",key);
            this.penetrationChartLabels.push(key);
            this.penetrationChartData.push(Math.trunc(this.penetrationData[key]));
          }
        }
      }
    }
  }
  
  ngOnInit() {
  }
  
  onFilterApply(selectOptionArg,selectedFilterName){
    let tempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
    this.filtersSelectedObj = this.pushToArray(this.filtersSelectedObj, tempfilterSelectedObj );
    
    this.widgetFilters = this.filtersSelectedObj.filter(res=>{
      if (res.filter_selected.length > 0){
        return res;
      }
    });

    if (!this.common.isEmpty(this.widgetFilters)){
      this.isResetFilter = true;
    }else{
      this.isResetFilter = false;
    }

    console.log("widget filter ",this.widgetFilters);

    this.requestWithFilter(this.widgetFilters, this.widgetName, 'section1');
  }
  onPenetrationFilterApply(selectOptionArg,selectedFilterName){
    let tempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
    this.penetrationFiltersSelectedObj= this.pushToArray(this.filtersSelectedObj, tempfilterSelectedObj );
    
    this.penetrationWidgetFilters = this.penetrationFiltersSelectedObj.filter(res=>{
      if (res.filter_selected.length > 0){
        return res;
      }
    });

    if (!this.common.isEmpty(this.penetrationWidgetFilters)){
      this.isPenetrationResetFilter = true;
    }else{
      this.isPenetrationResetFilter = false;
    }

    console.log("widget filter ",this.penetrationWidgetFilters);

    this.requestWithFilter(this.penetrationWidgetFilters,this.penetrationWidgetName, 'section2');
  }
  requestWithFilter(filters,widgetName, section){

    const dataToSend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : widgetName,
      "asmi_v3_call_type" : "filter",
      "widget_filter" : filters,
      "account_id" : this.common.accountId,
    };

    // //To send Requsett
    if (section == 'section1'){
      this.tableLoader = true;
    }else if (section == 'section2'){
      this.penetrationLoader = true;
    }
    console.log("data to send........ ",dataToSend);
    this.v3propensityService.requestForAsmiv3FromUItoDev(dataToSend);
    
    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        if (section == 'section1'){
          this.tableLoader = false;
        }else if (section == 'section2'){
          this.penetrationLoader = false;
        }
        
        if (!this.common.isEmpty(msg)){
          console.log("fileter response..... ",msg);
          if (section == 'section1'){
            this.filterList = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            this.relationShipData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];
          }else if (section == 'section2'){
            this.penetrationFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            this.penetrationData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];
            this.penetrationChartLabels = [];
            this.penetrationChartData = [];
            for (let key in this.penetrationData){
              this.penetrationChartLabels.push(key);
              this.penetrationChartData.push(Math.trunc(this.penetrationData[key]));
            }
          }
        }
      });
  }

  resetvRelationalFilter() {
    this.filtersSelectedObj = [];
    this.widgetFilters = [];    
    this.requestWithFilter(this.widgetFilters,this.widgetName,'section1');
  }
  
  resetvPenetrationFilter() {
    this.penetrationFiltersSelectedObj = []
    this.penetrationFilter = []
    this.requestWithFilter(this.penetrationFilter,this.penetrationWidgetName,'section2');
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
}
