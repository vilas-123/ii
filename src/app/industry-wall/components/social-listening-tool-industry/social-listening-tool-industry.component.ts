import { Component, Input, OnInit, SimpleChange } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';

@Component({
  selector: 'app-social-listening-tool-industry',
  templateUrl: './social-listening-tool-industry.component.html',
  styleUrls: ['./social-listening-tool-industry.component.css']
})
export class SocialListeningToolIndustryComponent implements OnInit {
  @Input() industrySectionName:string;
  @Input() topFilterValueChange:string;
  selectedWidgetFilters:any = [];
  reqWidgetFilters:any = [];
  getSLTSubscription:Subscription;
  widgetFilter:any = [];
  socialListeningData:any = [];
  minValue: number = 0;
  maxValue: number = 10;
  showDateRange: boolean = false;
  showDateRangeSubmitBtn: boolean = false;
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
    console.log('on init socail listening tool');
    this.setInitialCall();
  }
  ngOnChanges(changes: SimpleChange){
    if (changes.hasOwnProperty('topFilterValueChange')){
      const currentValue_topFilterValueChange = changes['topFilterValueChange']['currentValue'];
      if(currentValue_topFilterValueChange){
        // this.showTableLoader = true;
        this.setInitialCall();  
      }
    }
  }
  
  setInitialCall(){
    let sendData = {
      'job_type':'widget_data_request',
      'widget_name':'Social-Listening-Tool',
      'sub_widget_name':'',
      'filters' : this.reqWidgetFilters
    };
    
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(sendData);
    if(this.getSLTSubscription){
      this.getSLTSubscription.unsubscribe();
    }
    this.getSLTSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        console.log("social listening tool response==>", msg);
        if(!this.common.isEmpty(msg)){
          if(!this.common.isEmpty(msg.widgets_data)){
            if(msg.widgets_data[0]['widget_name'] == 'Social-Listening-Tool')
            {
              if(!this.common.isEmpty(msg.widgets_data[0].widget_data)){
                this.socialListeningData = msg.widgets_data[0].widget_data;                
              }
              if(!this.common.isEmpty(msg.widgets_data[0].filters)){
                this.widgetFilter = msg.widgets_data[0].filters;
              }
            }
          }
        }         
      });
  }
  onChangedWidgetFilterValue(event, slt_wideget_filter_v, f_i){
    console.log('fffffffffffffffff'+f_i,event);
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
            'widget_name' : 'Social-Listening-Tool',
            'sub_widget_filter' : false,
            'filter_values':this.selectedWidgetFilters[k]
          };
          this.reqWidgetFilters.push(tmp);
        }
      });
      this.setInitialCall();
    }
  }  
  onUserChange(){
    this.showDateRangeSubmitBtn = true;
  }
  ngOnDestroy(): void {
    if(this.getSLTSubscription){      this.getSLTSubscription.unsubscribe();    }
  }
}
