import { Component, OnInit, Input, SimpleChange } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';

@Component({
  selector: 'app-thematic-view',
  templateUrl: './thematic-view.component.html',
  styleUrls: ['./thematic-view.component.css']
})
export class ThematicViewComponent implements OnInit {
  @Input() industrySectionName:string;
  @Input() topFilterValueChange:string;
  selectedWidgetFilters:any = [];
  reqWidgetFilters:any = [];
  getTVSubscription:Subscription;
  benchmarkingData:any = [];
  table_headers:any = [];
  selectedRowIndex:boolean[] = [];
  widgetFilter:any = [];
  tooltip_header_data:any = [];
  showLoader:boolean = true;
  filtericon = 'assets/images/filter-icon.svg';
  showInnerClearFilter:boolean = false;
  changeTopFilterVal:boolean = false;
  widget_name = 'Benchmarking_input';
  sub_widget_name = '';
  constructor(
    public industryWallService: IndustryWallService,
    public common : CommonServiceService, 
  ) { }

  ngOnInit() {
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    // console.log('on init thematic view');
    this.setInitialCall();
  }
  ngOnChanges(changes: SimpleChange){
    if (changes.hasOwnProperty('topFilterValueChange')){
      const currentValue_topFilterValueChange = changes['topFilterValueChange']['currentValue'];
      if(currentValue_topFilterValueChange && !changes['topFilterValueChange']['firstChange']){
        // this.showTableLoader = true;
        this.changeTopFilterVal = true;
        this.setInitialCall();  
      }
    }
  }
  setInitialCall(){
    if(this.changeTopFilterVal){
      this.callOnlyTopFilterValue();
      this.changeTopFilterVal = false;
    }
    let sendData = {
      'job_type':'widget_data_request',
      'widget_name': this.widget_name,
      'sub_widget_name': this.sub_widget_name,
      'filters' : this.reqWidgetFilters
    };
    
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(sendData);
    if(this.getTVSubscription){ this.getTVSubscription.unsubscribe(); }
    this.getTVSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        // console.log("thematic response==>", msg);
        this.showLoader = false;
        if(!this.common.isEmpty(msg)){
          if(!this.common.isEmpty(msg.widgets_data)){
            if(msg.widgets_data[0]['widget_name'] == 'Benchmarking_input')
            {
              if(!this.common.isEmpty(msg.widgets_data[0].widget_data)){
                this.benchmarkingData = msg.widgets_data[0].widget_data;
                
                if(this.benchmarkingData[0]['technology_list']){
                  this.table_headers = []; this.tooltip_header_data = [];
                  this.table_headers = ['Company Name'];
                  var count = 0;
                  this.benchmarkingData[0]['technology_list'].forEach((elemInn,i) => {
                    this.table_headers.push(elemInn.technology);
                    count++;
                    this.tooltip_header_data[count] = elemInn.tooltip;
                    if(i == this.benchmarkingData[0]['technology_list'].length-1){
                      this.table_headers.push('Rating');
                    }
                  });
                }else{
                  this.table_headers = [];
                  this.table_headers = ['Company Name'];
                  this.table_headers.push('Rating');
                }
                
              }
              if(!this.common.isEmpty(msg.widgets_data[0].filters)){
                this.widgetFilter = msg.widgets_data[0].filters;
              }
            }
          }
        } //END OF Empyt msg DATA     
        
      });
  }
  onChangedWidgetFilterValue(event, bcm_wideget_filter_v, f_i){
    // console.log('fffffffffffffffff'+f_i,event);
    if(event){
      this.selectedWidgetFilters[f_i] = event;
      this.reqWidgetFilters = [];
      this.reqWidgetFilters = [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }];
      this.widgetFilter.forEach((elev, k) => {
        if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selectedWidgetFilters[k])){
          var tmp = {
            'filter_name' : elev.filter_name,
            'top_filter' : false,
            'widget_filter' : true,
            'widget_name' : this.widget_name,
            'sub_widget_filter' : false,
            'filter_values':this.selectedWidgetFilters[k]
          };
          this.reqWidgetFilters.push(tmp);
        }
      });
      this.showInnerClearFilter = true;
      this.showLoader = true;
      if(this.selectedRowIndex){ this.selectedRowIndex = []; }
      this.setInitialCall();
    }
  }
  setRowIndex(i, tech_V, bc_rowV){
    this.setUserTracking('Expand/Collapse',{sheet_name: 'Consolidated Sheet', company_name: bc_rowV.company_name, technology: tech_V.technology});
    this.selectedRowIndex[i] = !this.selectedRowIndex[i];
  }
  openCompanyLink(asmi_link, company_name){
    this.setUserTracking('SourceLink',{sheet_name: 'Company Details',company_name: company_name, source_link: asmi_link});
    var url = asmi_link;
    var win = window.open(url, '_blank');
    win.opener = null;
    win.focus();
  }
  clearInnerFilters(){
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.selectedWidgetFilters = [];
    this.showInnerClearFilter = false;
    this.showLoader = true;
    if(this.selectedRowIndex){ this.selectedRowIndex = []; }
    this.setInitialCall();
  }
  callOnlyTopFilterValue(){
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.selectedWidgetFilters = [];
    this.showInnerClearFilter = false;
    this.showLoader = true;
    if(this.selectedRowIndex){ this.selectedRowIndex = []; }
  }
  ngOnDestroy(): void {
    if(this.getTVSubscription){
      this.getTVSubscription.unsubscribe();
    }
  }
  setUserTracking(click_type?:any, tracking_data?:any, event_name:any = 'click'){
    this.industryWallService.setUserTracking(this.widget_name, this.sub_widget_name, this.reqWidgetFilters, click_type, tracking_data, event_name);
  }
}
