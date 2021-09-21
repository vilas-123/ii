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
  tweets_data:any = [];
  tweets_count:any = 0;
  tweets_offset:any = 0;
  themes_expand:boolean = false;
  widgetNameArr:any = [];
  showLoader:boolean = true;
  selectedWidgetTabIndex:number = 0;
  widget_name = 'Twitter';
  sub_widget_name = '';

  showTwitterLoader = false;
  offset= 0;
  recordLimit = 5;
  totalCount = 100;
  isScroll:boolean =  true;
  stopScroll: boolean;
  tweets_call:boolean =  false;
  themes_data:any = [];

  themeExpandCollapse:boolean;
  multipleThemeCategory:boolean = true; //true;
  showThemesLoader:boolean =  true;
  themeCategoryToggleOptions: Array<String> = ["Technology", "Business", "Testimony"];
  themeObjectiveToggleOptions: Array<String> = ["Awareness", "Consideration", "Decision"];
  selectedValueThemeCategory:any;
  selectedValueThemeObjective : String[];
  lobItemTheme1:any = {};  lobItemTheme2:any = {};  lobItemTheme3:any = {};
  themeGraphCaption1:any; themeGraphCaption2:any; themeGraphCaption3:any;
  themesSubFilter = {};
  TAExpandCollapse: boolean = false;
  setExpand:boolean =  true;
  filtericon = 'assets/images/filter-icon.svg';
  showTweetsClearFilter:boolean = false;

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
    this.getSLTSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        this.showLoader = false;
        this.showTwitterLoader = false;
        console.log("social listening tool response==>", msg);
        if(!this.common.isEmpty(msg)){
          if(!this.common.isEmpty(msg.widgets_data)){
            var socail_listening_data =  (msg.widgets_data[0]) ? msg.widgets_data[0] : [];
            if(socail_listening_data['widget_name'] == 'Twitter')
            {
              this.widgetNameArr = socail_listening_data['sub_widget_names_datapresent']
              if(!this.common.isEmpty(msg.widgets_data[0].widget_data.hasOwnProperty('tweets_data'))){
                this.tweets_data = msg.widgets_data[0].widget_data.tweets_data.data;
                this.tweets_count = msg.widgets_data[0].widget_data.tweets_data.count;
                this.tweets_call = false;
                // this.socialListeningData = msg.widgets_data[0].widget_data;                
              }
              if(!this.common.isEmpty(msg.widgets_data[0].widget_data.hasOwnProperty('themes_data'))){
                this.themes_data = msg.widgets_data[0].widget_data.themes_data.data;
                this.themeExpandCollapse = msg.widgets_data[0].widget_data.themes_data.themes_expand; 
                // if(msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes) {
                //   this.selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes;
                // } 
                // if(msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives) {
                //   this.selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;
                // } 
                setTimeout(() => {
                  if(this.themeExpandCollapse) {
                    this.multipleThemeCategory = false;
                    setTimeout(() => {
                      if(typeof msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes == 'string'){
                        this.selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes;
                        this.selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;
                      }else{
                        this.selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes[0];
                        this.selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;
                      }
                    }, 400);
                  } else {
                    this.multipleThemeCategory = true;
                    setTimeout(() => {
                      this.selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes;
                      this.selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;
                    }, 400);
                  }
                }, 200);
              }
              if(!this.common.isEmpty(msg.widgets_data[0].filters)){
                this.widgetFilter = msg.widgets_data[0].filters;
              }
            }
          }
        }         
      });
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
      'widget_name': this.widget_name, //'Social-Listening-Tool',
      'sub_widget_name':this.sub_widget_name,
      'filters' : this.reqWidgetFilters,
      'tweets_offset':this.offset,
      'themes_expand': this.themes_expand,
      'tweets_call':this.tweets_call,
      // 'themes_sub_filter':this.themesSubFilter
    };
    
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(sendData);
    
  }
  onChangedWidgetFilterValue(event, slt_wideget_filter_v, f_i, w_name){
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
            'widget_filter' : false,
            'widget_name' : this.widget_name,
            'sub_widget_filter' : true,
            'sub_widget_name' : w_name,
            'filter_values':this.selectedWidgetFilters[k]
          };
          this.reqWidgetFilters.push(tmp);
        }
      });
      this.showTweetsClearFilter = true;
      this.showLoader = true;
      this.setInitialCall();
    }
  } 
  //on scroll twitter div
  onScroll(event, w_name){
    this.sub_widget_name = w_name;
    if (!this.stopScroll){
      event.preventDefault();
      if (event.target.offsetHeight + event.target.scrollTop >= event.target.scrollHeight) {
        this.showTwitterLoader = true;
        this.tweets_call = true;
        if(((this.totalCount - (this.offset * this.recordLimit)) > 1) && this.tweets_data.length < this.totalCount && this.isScroll){
          this.offset++;
          this.setInitialCall();
        }
      }  else {
        this.isScroll = true;
      }
    }
  } 
  onUserChange(){
    this.showDateRangeSubmitBtn = true;
  }
  ngOnDestroy(): void {
    if(this.getSLTSubscription){      this.getSLTSubscription.unsubscribe();    }
  }
  onChangeWidgetTab(ind, w_name){
    this.selectedWidgetTabIndex = ind;
    this.sub_widget_name = w_name;
    this.selectedWidgetFilters = [];
    this.widgetFilter = [];
    this.showLoader = true;
    this.tweets_call = false;
    this.setInitialCall();
  }
  toggleExpanCollpaseTA(){
    this.TAExpandCollapse = !this.TAExpandCollapse;    
  }
  toggleExpanCollpase(w_name) {
    setTimeout(() => {
      // CHANGE THE NAME OF THE BUTTON.
      this.themeExpandCollapse = !this.themeExpandCollapse;
      if(this.themeExpandCollapse)  { // expand true
        this.multipleThemeCategory = false;
      } else {
        this.multipleThemeCategory = true;
      }
      this.themes_expand = this.themeExpandCollapse;
      this.themesSubFilter = {};
      this.setExpand = true;
      // this.getThemesData();    
      this.setFilterWithThemes(w_name);    
    }, 100);
  }
  selectionChangedThemeCategory(item, w_name) {
    console.log('item cat ====================>',item);
    if(!item.source.checked){
      if(this.selectedValueThemeCategory.length){
        this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
      } else{
        item.source.checked = true;
        this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
      } 
    }else{
      this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
      this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
    }
    console.log('themes theme====================>',this.themesSubFilter);
    this.sub_widget_name = w_name;
    this.setExpand = false;
    this.setFilterWithThemes(w_name);
    // this.getThemesData(); 
  } 
  
  selectionChangedThemeObjective(item, w_name){
    if(!item.source.checked){
      if(this.selectedValueThemeObjective.length){
        this.themesSubFilter['themes'] = this.selectedValueThemeCategory
        this.themesSubFilter['objectives'] = this.selectedValueThemeObjective
      } else{
        item.source.checked = true;
        this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
      } 
    }else{
      this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
      this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
    }
    console.log('themes objective====================>',this.themesSubFilter);
    this.sub_widget_name = w_name;
    this.setExpand = false;
    this.setFilterWithThemes(w_name);
    // this.getThemesData(); 
  }
  setFilterWithThemes(w_name){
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
          'widget_filter' : false,
          'widget_name' : this.widget_name,
          'sub_widget_filter' : true,
          'sub_widget_name' : w_name,
          'filter_values':this.selectedWidgetFilters[k]
        };
        this.reqWidgetFilters.push(tmp);
      }
    });
    
    if(!this.common.isEmpty(this.themesSubFilter['themes'])){
      var tmp = {
        'filter_name' : 'themes',
        'top_filter' : false,
        'widget_filter' : false,
        'widget_name' : this.widget_name,
        'sub_widget_filter' : true,
        'sub_widget_name' : this.sub_widget_name,
        'filter_values': this.themesSubFilter['themes']
      };
      this.reqWidgetFilters.push(tmp);
    }
    if(!this.common.isEmpty(this.themesSubFilter['objectives'])){
      var tmp = {
        'filter_name' : 'objectives',
        'top_filter' : false,
        'widget_filter' : false,
        'widget_name' : this.widget_name,
        'sub_widget_filter' : true,
        'sub_widget_name' : this.sub_widget_name,
        'filter_values': this.themesSubFilter['objectives']
      };
      this.reqWidgetFilters.push(tmp);
    }
    
    this.setInitialCall();
  }
  clearTweetsFilters(){
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.selectedWidgetFilters = [];
    this.showTweetsClearFilter = false;
    this.showLoader = true;
    this.setInitialCall();
  }
}
