import { Component, ElementRef, OnInit, ViewChildren, QueryList, ViewChild } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';
import {trigger, transition, animate, style, state, group} from '@angular/animations';
import { OwlCarousel } from 'ngx-owl-carousel';
declare var $: any;
@Component({
  selector: 'app-industry-wall-landing',
  templateUrl: './industry-wall-landing.component.html',
  styleUrls: [
    './industry-wall-landing.component.css'
  ],
  animations: [
    trigger('openClose', [
        state('open', style({
            height: '*',
            opacity: 1,
        })),
        state('closed', style({
            height: '0',
            opacity: 0,
        })),
        transition('open => closed', [
          group([
            animate('600ms ease-in-out', style({
                'height': '0'
            })),
            animate('400ms ease-in-out', style({
                'opacity': '0'
            }))
          ])
        ]),
        transition('closed => open', [
          group([
            animate('600ms ease-in-out', style({
                'height': '*'
            })),
            animate('800ms ease-in-out', style({
                'opacity': '1'
            }))
          ])
        ]),
    ]),
  ]
})
export class IndustryWallLandingComponent implements OnInit {
  @ViewChildren("el", { read: ElementRef }) el: QueryList<ElementRef>;
  @ViewChild('industryEventOwlCarousel') industryEventOwlCarousel: OwlCarousel; 
  topFilterValueChange:boolean = false;
  showCardBody = false;
  numMapArr:any = ['one','two','three','four','five','six'];
  accourdianIndustryData:any = [];
  industryEventsSlider:any = []; // industryEventsSlider:any = [1,2,3,4,5,6];
  myCarouselOptions = {
    items: 2, 
    dots: false, 
    nav: true, 
    // navSpeed: 750,
    margin: 3,
    loop:false,
    // autoplaySpeed:5000,
    autoplayTimeout:8000, 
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
          items: 2
        },
        1024: {
          items: 2
        }
    },
    onTranslate: () => {
        // console.log()
    }
  };
  datatosend:any;
  industryWallHomePageSubscription: Subscription;
  filtericon:string;
  job_type:string = 'initial_data_request';
  widget_name:string = ''; //'News';
  sub_widget_name:string = '';
  top_filters:any = [];

  show_value_chain_tab:boolean = false;
  show_thematic_view_tab:boolean = false;
  show_ict_spend_tab:boolean = false;
  show_acc_insight_tab:boolean = false;
  show_social_listing_tab:boolean = false;
  show_customer_reference_tab:boolean = false;

  showLoader: boolean = true;
  showLoaderEvent: boolean = true;
  dataNotFound: boolean = false;
  selectedTabIndex: string = null;
  industrySectionName:string = null;
  industryValueChainData:any = [];
  industryNewsData:any = [];
  industryNewsFilters:any = [];
  selectedIndustryNewsFilterIndex = null;
  selectedIndustryNewsFilterValue = null;
  categoryWiseNews:any = [];
  categoryNewsKeys:any = [];

  topFilters:any = [];
  topFiltersList:any = [];
  topSelectedFilters:any = [];
  showClearFilter = false;
  eventWidgetFilter:any = [];
  selected_event_widget_filters:any = []; selected_news_widget_filters:any = [];
  industry_event_loader:boolean = true;
  showEventClearFilter:boolean = false; showNewsClearFilter:boolean = false; 
  industry_summery:any;
  newsSearchText:any = '';
  ict_data_not_available_flag:boolean = false;
  constructor(
    public industryWallService:IndustryWallService,
    public common: CommonServiceService, 
    private route: ActivatedRoute,  
    private router: Router,
  ) { 
    
  }

  ngOnInit() {
    this.filtericon = 'assets/images/filter-icon.svg';
    this.setAccordianData();
    if(this.common.IndustryWallDefaultValue){
      this.topSelectedFilters[0] = this.common.IndustryWallDefaultValue;
      // this.topFilterValueChange = this.topSelectedFilters[0];
      this.industryWallService.iw_top_selected_filter[0] = this.topSelectedFilters[0];
      this.common.IndustryWallDefaultValue = null;
      this.setIndustryTopFilterValue();
      this.setInitialCall();
    }else{
      this.setInitialCall();
    }
    
    // this.setInitialCall();  
    if(this.industryWallHomePageSubscription){ this.industryWallHomePageSubscription.unsubscribe(); }
    this.industryWallHomePageSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        var industryWallHomePageData = msg;
        this.industryWallService.common_industry_wall_loader = false;
        // console.log("Industry wall landing page data :=====> ",msg);
        if(!this.common.isEmpty(industryWallHomePageData)){
          this.showLoader = false;  
          this.showLoaderEvent = false; 
          this.ict_data_not_available_flag = false; 
          if(industryWallHomePageData.widget_names_datapresent){
            if(!this.common.isEmpty(industryWallHomePageData.widget_names_datapresent)){
              if(this.isInArray("News",industryWallHomePageData.widget_names_datapresent) && !this.common.isEmpty(industryWallHomePageData.widget_names_datapresent)){
                if(!this.common.isEmpty(industryWallHomePageData.widgets_data)){
                  // console.log("widgets_data - ................. ",industryWallHomePageData.widgets_data);
                  var widgetsNameArr = industryWallHomePageData.widgets_data;
                  widgetsNameArr.forEach((wele,indx) => {
                    // console.log('index==>'+indx, wele);
                    if(wele.widget_name == 'News'){
                      if(!this.common.isEmpty(industryWallHomePageData.widgets_data[indx].widget_data)){
                        this.industryNewsData = industryWallHomePageData.widgets_data[indx].widget_data; 
                        this.industryNewsFilters = industryWallHomePageData.widgets_data[indx].filters;
                      }else{
                        this.industryNewsData = [];
                        this.industryNewsFilters = [];
                      }
                    } else if(wele.widget_name == 'Events'){
                      if(!this.common.isEmpty(industryWallHomePageData.widgets_data[indx].widget_data)){
                        this.industryEventsSlider = industryWallHomePageData.widgets_data[indx].widget_data;
                        this.eventWidgetFilter = industryWallHomePageData.widgets_data[indx].filters;
                        // if(this.industryEventsSlider.length == 1 || this.industryEventsSlider.length == 2){
                        //   this.myCarouselOptions.items = this.industryEventsSlider.length;
                        // }else{
                        //   this.myCarouselOptions.items = 3;
                        // }
                        setTimeout(() => {
                          if(this.industryEventOwlCarousel){
                            this.industryEventOwlCarousel.reInit();
                            this.industryEventOwlCarousel.refresh();
                          }
                        }, 0);
                      }else{
                        this.industryEventsSlider = [];
                        this.eventWidgetFilter = [];
                      }
                    } else if(wele.widget_name == 'Industry_Summary_Header'){
                      this.industry_summery =  wele.widget_data;
                    } else if(wele.widget_name == 'ICT_Data'){
                      if(this.common.isEmpty(wele.widget_data)){
                        this.ict_data_not_available_flag = true; 
                      }
                    }
                  });
                }
              }
            }
            
          }
          if(industryWallHomePageData.top_filters){
            this.createTopFilters(industryWallHomePageData.top_filters);
          }       
        }else{
          this.showLoader = false;           
        }
      },(error: any) => {
        console.log('API ERROR : ',error); 
        this.showLoader = false;         
      }
    );
  }
  createTopFilters(topFiltersList){
    this.topFilters = topFiltersList;
    this.industryWallService.iw_top_filter = this.topFilters;
    if(!this.common.isEmpty(this.topFilters)){
      this.topFilters.forEach((ele,i) => {
        if(!this.common.isEmpty(ele.selected_filters)){
          if(ele.filter_name == 'Industry'){
            this.topSelectedFilters[i] = ele.selected_filters[0];
          }else{
            this.topSelectedFilters[i] = ele.selected_filters;
          }
          this.showClearFilter = true;
        }
      });      
      this.industryWallService.iw_top_selected_filter = this.topSelectedFilters;
    }
  }
  setInitialCall(){
    // console.log('industry init call');
    this.industryWallService.common_industry_wall_loader = true;
    this.datatosend = {
        'job_type': this.job_type,
        'widget_name': this.widget_name,
        'sub_widget_name': this.sub_widget_name,
        'filters' : this.top_filters
    }
    
    //To send Request
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(this.datatosend);
  }
  changedTopFilterMainValue(event, filterV, indx){
    this.topSelectedFilters[indx] = event;
    if(filterV.filter_name == 'Industry'){
      this.topFilterValueChange = this.topSelectedFilters[indx];
      this.industryWallService.iw_top_selected_filter[indx] = this.topSelectedFilters[indx];
      // console.log('initial call with filters');
      this.setIndustryTopFilterValue();
      this.setInitialCall();
      // if((this.show_value_chain_tab == false) && (this.show_thematic_view_tab == false) && (this.show_ict_spend_tab == false) && (this.show_acc_insight_tab == false) && (this.show_social_listing_tab == false) && (this.show_customer_reference_tab == false)){
      //     console.log('news call');
      //   this.setInitialNewsCall();
      // }
    }
    this.showHideClearFilters();
  }
  showHideClearFilters(){
    let totalFilters = 0;

    this.topSelectedFilters.forEach(element=>{
        if(!this.common.isEmpty(element) && element.length){
          totalFilters++;
        }
    });

    this.showClearFilter = (totalFilters) ? true : false;
  }
  
  clearFilters(){
    this.topFilters.forEach((eleV,i)=>{
      this.topSelectedFilters[i] = null;
    });
    this.showClearFilter = false;
  }

  setAccordianData(){
    this.accourdianIndustryData = [
      {
        'industry_main_title': 'Value Chain of the industry',
        'industry_main_title_key': 'industry_value_chain',
        'industry_route_link': 'value-chain',
        'industry_sub_title': [],
        'industry_view_status':false,
        'industry_inner_data': []
      },
      {
        'industry_main_title': 'Thematic View',
        'industry_main_title_key': 'industry_thematic_view',
        'industry_route_link': 'thematic-view',
        'industry_sub_title': ['Benchmarking of Top 10 players in each industry'],
        'industry_view_status':false,
        'industry_inner_data': []
      },
      {
        'industry_main_title': 'ICT Spends Of The Industry',
        'industry_main_title_key': 'industry_ict_spends',
        'industry_route_link': 'ict-spends',
        'industry_sub_title': [],//'Tata Comms Addressable'
        'industry_view_status':false,
        'industry_inner_data': []
      },
      {
        'industry_main_title': 'Industry Assets',
        'industry_main_title_key':'industry_account_insights_reports',
        'industry_route_link': 'account-insights-reports',
        'industry_sub_title': [],
        'industry_view_status':false,
        'industry_inner_data': []
      },
      {
        'industry_main_title': 'Social Listening Tool',
        'industry_main_title_key':'industry_social_listening_tool',
        'industry_route_link': 'social_listening_tool',
        'industry_sub_title': ['Twitter/blog analysis'],
        'industry_view_status':false,
        'industry_inner_data': []
      },
      {
        'industry_main_title': 'Customer References',
        'industry_main_title_key':'industry_customer_reference',
        'industry_route_link':'customer-reference',
        'industry_sub_title': [],
        'industry_view_status':false,
        'industry_inner_data': []
      }
    ]
  }
  setTabIndex(val, index, iitem) {
    this.showCardBody = false;
    if(val == this.selectedTabIndex){
      this.selectedTabIndex = null;
      this.industrySectionName = null;
    }else{
      this.selectedTabIndex = val;
      this.industrySectionName = this.selectedTabIndex;
      this.showCardBody = true;
    }
    this.setActiveTabData();
  }
  setActiveTabData(){
    if(this.selectedTabIndex == 'industry_value_chain'){
      this.show_value_chain_tab = true;
      this.show_thematic_view_tab = false;
      this.show_ict_spend_tab = false;
      this.show_acc_insight_tab = false;
      this.show_social_listing_tab = false;
      this.show_customer_reference_tab = false;
    }else if(this.selectedTabIndex == 'industry_thematic_view'){
      this.show_value_chain_tab = false;
      this.show_thematic_view_tab = true;
      this.show_ict_spend_tab = false;
      this.show_acc_insight_tab = false;
      this.show_social_listing_tab = false;
      this.show_customer_reference_tab = false;
    }else if(this.selectedTabIndex == 'industry_ict_spends'){
      this.show_value_chain_tab = false;
      this.show_thematic_view_tab = false;
      this.show_ict_spend_tab = true;
      this.show_acc_insight_tab = false;
      this.show_social_listing_tab = false;
      this.show_customer_reference_tab = false;
    }else if(this.selectedTabIndex == 'industry_account_insights_reports'){
      this.show_value_chain_tab = false;
      this.show_thematic_view_tab = false;
      this.show_ict_spend_tab = false;
      this.show_acc_insight_tab = true;
      this.show_social_listing_tab = false;
      this.show_customer_reference_tab = false;
    }else if(this.selectedTabIndex == 'industry_social_listening_tool'){
      this.show_value_chain_tab = false;
      this.show_thematic_view_tab = false;
      this.show_ict_spend_tab = false;
      this.show_acc_insight_tab = false;
      this.show_social_listing_tab = true;
      this.show_customer_reference_tab = false;
    }else if(this.selectedTabIndex == 'industry_customer_reference'){
      this.show_value_chain_tab = false;
      this.show_thematic_view_tab = false;
      this.show_ict_spend_tab = false;
      this.show_acc_insight_tab = false;
      this.show_social_listing_tab = false;
      this.show_customer_reference_tab = true;
    }else{
      this.show_value_chain_tab = false;
      this.show_thematic_view_tab = false;
      this.show_ict_spend_tab = false;
      this.show_acc_insight_tab = false;
      this.show_social_listing_tab = false;
      this.show_customer_reference_tab = false;
    }
  }
  onChangeIndustryNewsFilter(event, filterValIndex,fv){
    // console.log(filterValIndex, fv);
    this.selectedIndustryNewsFilterIndex = filterValIndex;
    this.selectedIndustryNewsFilterValue = fv;
    if(!this.common.isEmpty(this.top_filters)){
      const check = this.top_filters.find((item)=>item.filter_name==='Category');
      if(check){
        this.top_filters.forEach(ev => {
          if(ev.filter_name == 'Category'){
            ev.filter_values = [this.selectedIndustryNewsFilterValue]
          }
        });
      }else{
        this.top_filters.push({
          'filter_name' : 'Category',
          'top_filter' : false,
          'widget_filter' : true,
          'widget_name' : 'News',
          'sub_widget_filter' : false,
          'filter_values':[this.selectedIndustryNewsFilterValue]
        });
      }
    }else{
      this.top_filters = [
        {
          'filter_name' : 'Industry',
          'top_filter' : true,
          'widget_filter' : false,
          'sub_widget_filter' : false,
          'filter_values': this.industryWallService.iw_top_selected_filter
        },
        {
          'filter_name' : 'Category',
          'top_filter' : false,
          'widget_filter' : true,
          'widget_name' : 'News',
          'sub_widget_filter' : false,
          'filter_values':[this.selectedIndustryNewsFilterValue]
        }
      ];
    }
    // console.log('this.top_filters',this.top_filters);
    this.job_type = 'widget_data_request';
    this.setInitialCall();
  }
  isInArray(value, array) {
    return array.indexOf(value) > -1;
  }
  ngAfterViewInit(){
    // $('.accordion').accordion({ exclusive: true });
    // $('.thematic-view .accordion').accordion({ exclusive: true });

    // // key industry slider
    // $('.key-industry-slider').slick({
    //   slidesToShow: 3,
    //   slidesToScroll: 1,
    //   autoplay: true,
    //   speed: 2000,
    //   autoplaySpeed: 3000,
    //   arrows: true,
    //   dots: false,
    //   infinite: true,
    //   cssEase: 'ease-in-out',
    //   touchThreshold: 100,
    //   responsive: [{
    //           breakpoint: 575,
    //           settings: {
    //               slidesToShow: 2,
    //               slidesToScroll: 1,
    //               infinite: true,
    //               dots: false
    //           }
    //       },
    //       {
    //           breakpoint: 420,
    //           settings: {
    //               slidesToShow: 1,
    //               slidesToScroll: 1
    //           }
    //       }
    //   ]
    // });

    // // key industry slider
    // $('.industry-event-slider').slick({
    //     slidesToShow: 3,
    //     slidesToScroll: 1,
    //     autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: false,
    //     dots: true,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     responsive: [{
    //             breakpoint: 1200,
    //             settings: {
    //                 slidesToShow: 2,
    //                 slidesToScroll: 1,
    //                 infinite: true,
    //                 dots: true
    //             }
    //         },
    //         {
    //             breakpoint: 600,
    //             settings: {
    //                 slidesToShow: 1,
    //                 slidesToScroll: 1
    //             }
    //         }
    //     ]
    // });

    // // Thematic View slider
    // $('.thematic-company-slider').slick({
    //     slidesToShow: 2,
    //     slidesToScroll: 1,
    //     autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: false,
    //     dots: false,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     verticalSwiping: false,
    //     responsive: [{
    //         breakpoint: 575,
    //         settings: {
    //             slidesToShow: 1,
    //             slidesToScroll: 1,
    //             infinite: true,
    //             dots: true
    //         }
    //     }]
    // });


    // // Customer Reference List slider
    // $('.customer-reference-list-slider').slick({
    //     slidesToShow: 1,
    //     slidesToScroll: 1,
    //     // autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: false,
    //     dots: false,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     verticalSwiping: false,
    // });

    // // Account Insights List slider
    // $('.account-insights-list-slider').slick({
    //     slidesToShow: 1,
    //     slidesToScroll: 1,
    //     // autoplay: true,
    //     speed: 2000,
    //     autoplaySpeed: 3000,
    //     arrows: false,
    //     dots: false,
    //     infinite: true,
    //     cssEase: 'ease-in-out',
    //     touchThreshold: 100,
    //     verticalSwiping: false,
    // });
  }
  ngOnDestroy(): void {
    if(this.industryWallHomePageSubscription){ this.industryWallHomePageSubscription.unsubscribe(); }
    this.resetFilters();      
  }
  resetFilters(){
    this.industryWallService.iw_top_filter = [];
    this.industryWallService.iw_top_selected_filter = [];
    this.top_filters = [];
    this.job_type = 'initial_data_request';
    this.widget_name = 'News';
    this.sub_widget_name = '';
  }
  toggleSildeTabDetails() {
    this.showCardBody = !this.showCardBody;
  }
  setInitialNewsCall(){
    this.selectedIndustryNewsFilterIndex = null;
    this.selectedIndustryNewsFilterValue = null;
      this.industryWallService.common_industry_wall_loader = true;
      var datatosend = {
          'job_type': this.job_type,
          'widget_name': this.widget_name,
          'sub_widget_name': this.sub_widget_name,
          'filters' : []
      };
      if(!this.common.isEmpty(this.topFilters)){
        this.topFilters.forEach((eleNV,i) => {
          var tmp = {
            'filter_name' : eleNV.filter_name,
            'top_filter' : true,
            'widget_filter' : false,
            'sub_widget_filter' : false,
            'filter_values':this.industryWallService.iw_top_selected_filter
          };
          datatosend.filters.push(tmp);
        });
        //To send Request
        this.industryWallService.requestForAsmiIndustryWallFromUItoDev(datatosend);
      }
  }
  onChangedNewsWidgetFilterValue($event, news_wideget_filter_v, event_f_i){
    if($event){
      this.showLoader = true;
      this.selected_news_widget_filters[event_f_i] = $event;
      var reqWidgetFilters = [];
      reqWidgetFilters = [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }];
      if(this.newsSearchText){
        reqWidgetFilters.push({
          'filter_name' : 'Search',
          'top_filter' : false,
          'widget_filter' : true,
          'widget_name' : 'News',
          'sub_widget_filter' : false,
          'filter_values': this.newsSearchText
        });
      }
      this.industryNewsFilters.forEach((elev, k) => {
        if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selected_news_widget_filters[k])){
          var tmp = {
            'filter_name' : elev.filter_name,
            'top_filter' : false,
            'widget_filter' : true,
            'widget_name' : 'News',
            'sub_widget_filter' : false,
            'filter_values':this.selected_news_widget_filters[k]
          };
          reqWidgetFilters.push(tmp);
        }
      });
      var req_data = {
        'job_type': 'widget_data_request',
        'widget_name': 'News',
        'sub_widget_name': '',
        'filters' : reqWidgetFilters
      }
      // console.log('reqWidgetFilters=====>', req_data);
      this.industryWallService.requestForAsmiIndustryWallFromUItoDev(req_data);
      if(this.selected_news_widget_filters.length == 0){
        this.showNewsClearFilter = false;
      }else{
        this.showNewsClearFilter = true;
      }
    }
  }
  clearNewsFilters(){
    this.selected_news_widget_filters = [];
    this.showNewsClearFilter = false;
    this.newsSearchText = '';
    this.setInitialNewsCall();
  }
  onChangedEventWidgetFilterValue($event, event_wideget_filter_v, event_f_i){
    if($event){
      this.showLoader = true;
      this.showLoaderEvent = true;  
      this.selected_event_widget_filters[event_f_i] = $event;
      var reqWidgetFilters = [];
      reqWidgetFilters = [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }];
      this.eventWidgetFilter.forEach((elev, k) => {
        if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selected_event_widget_filters[k])){
          var tmp = {
            'filter_name' : elev.filter_name,
            'top_filter' : false,
            'widget_filter' : true,
            'widget_name' : 'Events',
            'sub_widget_filter' : false,
            'filter_values':this.selected_event_widget_filters[k]
          };
          reqWidgetFilters.push(tmp);
        }
      });
      var req_data = {
        'job_type': 'widget_data_request',
        'widget_name': 'Events',
        'sub_widget_name': '',
        'filters' : reqWidgetFilters
      }
      // console.log('reqWidgetFilters=====>', req_data);
      this.industryWallService.requestForAsmiIndustryWallFromUItoDev(req_data);
      if(this.selected_event_widget_filters.length == 0){
        this.showEventClearFilter = false;
      }else{
        this.showEventClearFilter = true;
      }
    }
  }
  clearEventFilters(){
    this.selected_event_widget_filters = [];
    this.showEventClearFilter = false;
    this.setInitialNewsCall();
  }
  setIndustryTopFilterValue(){
    this.selected_event_widget_filters = [];
    this.showEventClearFilter = false;
    this.selectedIndustryNewsFilterIndex = null;
    this.selectedIndustryNewsFilterValue = null;
    this.top_filters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
  }
  onImgError(event){
    event.target.src = 'assets/industry-wall/images/events/event.png';
    //event.target.src = 'assets/images/no-image-icon.png';
  }
  setUserTrackingEvent(click_type?:any, tracking_data?:any, event_name:any = 'click'){
    var reqWidgetFilters = [];
    reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.eventWidgetFilter.forEach((elev, k) => {
      if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selected_event_widget_filters[k])){
        var tmp = {
          'filter_name' : elev.filter_name,
          'top_filter' : false,
          'widget_filter' : true,
          'widget_name' : 'Events',
          'sub_widget_filter' : false,
          'filter_values':this.selected_event_widget_filters[k]
        };
        reqWidgetFilters.push(tmp);
      }
    });
    this.industryWallService.setUserTracking('Events', '', reqWidgetFilters, click_type, tracking_data, event_name);
  }
  setUserTrackingNews(click_type?:any, tracking_data?:any, event_name:any = 'click'){
    var reqWidgetFilters = [];
    reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.industryNewsFilters.forEach((elev, k) => {
      if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selected_news_widget_filters[k])){
        var tmp = {
          'filter_name' : elev.filter_name,
          'top_filter' : false,
          'widget_filter' : true,
          'widget_name' : 'News',
          'sub_widget_filter' : false,
          'filter_values':this.selected_news_widget_filters[k]
        };
        reqWidgetFilters.push(tmp);
      }
    });
    this.industryWallService.setUserTracking('News', '', reqWidgetFilters, click_type, tracking_data, event_name);
  }
  
  applyNewsSearchFilter(){ // filterValue
    var filterValue = this.newsSearchText;
    if(filterValue.length > 0){
      // console.log('filterValue', filterValue);
      this.showLoader = true;
      var reqWidgetFilters = [];
      reqWidgetFilters = [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      },{
        'filter_name' : 'Search',
        'top_filter' : false,
        'widget_filter' : true,
        'widget_name' : 'News',
        'sub_widget_filter' : false,
        'filter_values': this.newsSearchText
      }];
      this.industryNewsFilters.forEach((elev, k) => {
        if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selected_news_widget_filters[k])){
          var tmp = {
            'filter_name' : elev.filter_name,
            'top_filter' : false,
            'widget_filter' : true,
            'widget_name' : 'News',
            'sub_widget_filter' : false,
            'filter_values':this.selected_news_widget_filters[k]
          };
          reqWidgetFilters.push(tmp);
        }
      });
      var req_data = {
        'job_type': 'widget_data_request',
        'widget_name': 'News',
        'sub_widget_name': '',
        'filters' : reqWidgetFilters
      }
      // console.log('reqWidgetFilters=====>', req_data);
      this.industryWallService.requestForAsmiIndustryWallFromUItoDev(req_data);
      if(this.selected_news_widget_filters.length == 0){
        this.showNewsClearFilter = false;
      }else{
        this.showNewsClearFilter = true;
      }
    }
  }
  clearSearchBoxText(){
    // this.newsSearchText = '';
    this.clearNewsFilters();
  }
  getBannerImage(banner_img){
    var str = banner_img.industry.replace(' ','-');
    var newImgUrl = 'assets/industry-wall/images/'+str+'.png';
    return newImgUrl;
  }
  givePositiveFeedback(newsV,index, type){
    var upvoteVal = 0; var downvoteVal = 0;
    if(type == 'up'){
      upvoteVal = (newsV.feedback_upvote == 1) ? 0 : 1;
    }else if(type == 'down'){
      downvoteVal = (newsV.feedback_downvote == 1) ? 0 : 1;
    }
    var reqWidgetFilters = [];
      reqWidgetFilters = [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }];
      if(this.newsSearchText){
        reqWidgetFilters.push({
          'filter_name' : 'Search',
          'top_filter' : false,
          'widget_filter' : true,
          'widget_name' : 'News',
          'sub_widget_filter' : false,
          'filter_values': this.newsSearchText
        });
      }
      this.industryNewsFilters.forEach((elev, k) => {
        if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selected_news_widget_filters[k])){
          var tmp = {
            'filter_name' : elev.filter_name,
            'top_filter' : false,
            'widget_filter' : true,
            'widget_name' : 'News',
            'sub_widget_filter' : false,
            'filter_values':this.selected_news_widget_filters[k]
          };
          reqWidgetFilters.push(tmp);
        }
      });
      var req_data = {
        'job_type': 'widget_data_request',
        'widget_name': 'News',
        'sub_widget_name': '',
        'filters' : reqWidgetFilters,
        'feedback': { "upvote": upvoteVal, "downvote":downvoteVal, 'news_id': newsV.news_id }
      }
      // newsV.feedback = { "upvote": upvoteVal, "downvote":downvoteVal };
      // console.log('reqWidgetFilters=====>', req_data);
      this.industryWallService.requestForAsmiIndustryWallFromUItoDev(req_data);
  }
  public checkIctDataFlag(flag: any):void {
    // console.log('ICT flag : ', flag);
    if(flag){
      this.ict_data_not_available_flag = true;
      this.showCardBody = false;
      this.selectedTabIndex = null;
      this.industrySectionName = null;
    }
    
  }
}
