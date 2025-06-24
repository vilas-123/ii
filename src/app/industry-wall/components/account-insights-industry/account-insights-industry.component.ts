import { Component, OnInit, Input, SimpleChange } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';
import { ClickEvent, HoverRatingChangeEvent, RatingChangeEvent } from 'angular-star-rating';
import { environment } from 'src/environments/environment';
declare var $: any;

@Component({
  selector: 'app-account-insights-industry',
  templateUrl: './account-insights-industry.component.html',
  styleUrls: ['./account-insights-industry.component.css']
})
export class AccountInsightsIndustryComponent implements OnInit {
  @Input() industrySectionName:string;
  @Input() topFilterValueChange:string;
  selectedWidgetFilters:any = [];
  reqWidgetFilters:any = [];
  getAssetsSubscription:Subscription;
  chase_assets_data:any = [];
  selectedlobs: number;
  table_headers:any = [];
  selectedRowIndex:boolean[] = [];
  widgetFilter:any = [];
  tooltip_header_data:any = [];
  showLoader:boolean = true;
  filtericon = 'assets/images/filter-icon.svg';
  showInnerClearFilter:boolean = false;
  changeTopFilterVal:boolean = false;
  widget_name = 'Industry_Assets';
  sub_widget_name = 'Chase_Assets';
  lobs = [
    { id: 1, name: 'Security' },
    { id: 2, name: 'Network' },
    { id: 3, name: 'Mobility' },
    { id: 4, name: 'UCC' },
    { id: 4, name: 'Cloud' }
  ];
  selectedregions: number;
  regions = [
    { id: 1, name: 'APAC' },
    { id: 2, name: 'Americas' },
    { id: 3, name: 'Europe' },
    { id: 4, name: 'India' }
  ];
  chaseAssetsCarouselOptions = {
    // items: 1, 
    dots: true, 
    nav: true, 
    // navText:["<div class='nav-btn prev-slide'></div>","<div class='nav-btn next-slide'></div>"],
    navSpeed: 750,
    margin: 30,
    loop:true,
    autoplaySpeed:1000,
    autoplay:true,
    responsiveClass:true,
    responsive: {
        0: {
          items: 1 
        },
        400: {
          items: 1
        },
        767: {
          items: 1
        },
        1024: {
          items: 1
        }
    },
    onTranslate: () => {
        // console.log()
    }
  };
  widgetNameArr:any = [];
  selectedWidgetTabIndex:number = 0;
  analyst_insight_report_data:any = [];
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
    if(this.getAssetsSubscription){
      this.getAssetsSubscription.unsubscribe();
    }
    this.getAssetsSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        // console.log("chase assets response==>", msg);
        this.showLoader = false;
        if(!this.common.isEmpty(msg)){
          if(!this.common.isEmpty(msg.widgets_data)){
            msg.widgets_data.forEach(elv => {
              console.log('chase_assets_data=========>',elv);
              if(elv.widget_name == this.widget_name){
                if(elv.sub_widget_names_datapresent){
                  this.widgetNameArr = elv.sub_widget_names_datapresent;
                  if(elv.sub_widget_name == 'Chase_Assets')
                  {      
                    this.chase_assets_data = elv.widget_data;                    
                    this.widgetFilter = elv.filters;
                  } else if(elv.sub_widget_name == 'Analyst_Insight_Reports') {      
                    this.analyst_insight_report_data = elv.widget_data;                    
                    this.widgetFilter = elv.filters;
                  }
                }
              }
            });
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
      this.setInitialCall();
    }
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
  }
  onChangeWidgetTab(ind, w_name){
    this.selectedWidgetTabIndex = ind;
    this.sub_widget_name = w_name;
    this.selectedWidgetFilters = [];
    this.widgetFilter = [];
    this.showLoader = true;
    this.showInnerClearFilter = false;
    this.setInitialCall();
  }
  ngOnDestroy(): void {
    if(this.getAssetsSubscription){
      this.getAssetsSubscription.unsubscribe();
    }
  }
  setUserTracking(click_type?:any, tracking_data?:any, event_name:any = 'click'){
    this.industryWallService.setUserTracking(this.widget_name, this.sub_widget_name, this.reqWidgetFilters, click_type, tracking_data, event_name);
  }
  // Rating function
  onClickResult: ClickEvent;
  onHoverRatingChangeResult: HoverRatingChangeEvent;
  onRatingChangeResult: RatingChangeEvent;
  onClickRating = ($event: ClickEvent, doc_id, prevRatingVal, i) => {
    //console.log('onClick $event: '+doc_id +'@@@@@@'+prevRatingVal, $event);
    let userData: any = this.common.getLocalData(0);
    this.onClickResult = $event;
    // var rating = JSON.stringify(this.onClickResult.rating);    
    // const formData = new FormData();
    // formData.append('doc_id', doc_id);
    // formData.append('rating', rating);
    // formData.append('email_id', userData.email);
    
    // this.http.post<any>(environment.api_url+'/asmi/update_req_report', formData).subscribe((data:any) => {
    //   //console.log('------ RATING --->',data);
    //   if(data.status == 200){
    //     this.toastr.success('', 'Rating added successfully!');
    //   }else{
    //     prevRatingVal = data.data.rating;
    //     this.analyst_insight_report_data[i]['rating'] = prevRatingVal;
    //     this.toastr.error('', data.message+', Please try again later !');
    //     return false;
    //   }
    // });
  };

  onRatingChange = ($event: RatingChangeEvent) => {
    //console.log('onRatingUpdated $event: ', $event);
    this.onRatingChangeResult = $event;
  };

  onHoverRatingChange = ($event: HoverRatingChangeEvent) => {
    this.onHoverRatingChangeResult = $event;
  };
  downloadFile(fileVal){
    this.setUserTracking('SourceLink',{sheet_name: 'Analyst Insight Reports', document_title: fileVal.file_name, source_link: fileVal.file_path})
    var urlString = fileVal.file_path;
    let link = document.createElement("a");
    if (urlString.indexOf('http://') === 0 || urlString.indexOf('https://') === 0){
      link.href = fileVal.file_path;
    }else {
      link.href = environment.ws_url+'/'+fileVal.file_path;
    }
    link.download = fileVal.file_name;
    link.target = '_blank';
    link.click();
  }
}
