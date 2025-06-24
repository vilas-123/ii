import { Component, Input, OnInit, SimpleChange, ChangeDetectorRef, HostListener } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';
import * as d3 from 'd3';
import * as d3Cloud from "d3-cloud";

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
  multipleThemeCategory:boolean = false; //true;
  showThemesLoader:boolean =  true;
  themeCategoryToggleOptions: Array<String> = ["Technology", "Business"]; //, "Testimony" //"Feedback"
  themeObjectiveToggleOptions: Array<String> = ["Awareness", "Consideration", "Decision"];
  selectedValueThemeCategory:any;
  selectedValueThemeObjective : String[];
  themeChartContent;
  lobItemTheme1:any = {};  lobItemTheme2:any = {};  lobItemTheme3:any = {};
  themeGraphCaption1:any; themeGraphCaption2:any; themeGraphCaption3:any;
  themeGraphCaption1_Complaints:any; themeGraphCaption2_Complaints:any; themeGraphCaption3_Complaints:any;
  themesSubFilter = {};
  TAExpandCollapse: boolean = false;
  setExpand:boolean =  true;
  filtericon = 'assets/images/filter-icon.svg';
  showTweetsClearFilter:boolean = false;
  loadMoreTweets_flag:boolean =  true;
  active_sub_widget_name:any = '';//"Competitor";

  // Customer
  customer_themeCategoryToggleOptions: Array<String> = ["Technology", "Feedback"]; //"Business",
  customer_themeObjectiveToggleOptions: Array<String> = ["Positive", "Neutral", "Negative"];
  customer_selectedValueThemeCategory:any;
  customer_selectedValueThemeObjective : String[];
  customer_multipleThemeCategory:boolean = false; //true;
  svgWidth = 650; // svgWidth = 500;
  svgHeight = 300; // svgHeight = 300;
  changeTabFlag:boolean = false;  
  constructor(
    public industryWallService: IndustryWallService,
    public common : CommonServiceService, 
    private cdr: ChangeDetectorRef
  ) { }

  ngOnInit() {
    this.resetOffset();
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    // console.log('on init socail listening tool');
    this.setInitialCall();
    this.getSLTSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        this.showLoader = false;
        this.showTwitterLoader = false;
        this.showThemesLoader = false;
        // console.log("social listening tool response==>", msg);
        if(!this.common.isEmpty(msg)){
          if(!this.common.isEmpty(msg.widgets_data)){
            var socail_listening_data =  (msg.widgets_data[0]) ? msg.widgets_data[0] : [];
            if(socail_listening_data['widget_name'] == 'Twitter')
            {
              this.active_sub_widget_name = socail_listening_data['sub_widget_name'];
              this.widgetNameArr = socail_listening_data['sub_widget_names_datapresent']
              if(!this.common.isEmpty(msg.widgets_data[0].widget_data.hasOwnProperty('tweets_data'))){
                this.tweets_data = msg.widgets_data[0].widget_data.tweets_data.data;
                this.tweets_count = msg.widgets_data[0].widget_data.tweets_data.count;
                this.totalCount = this.tweets_count;
                this.tweets_call = false;
                if(this.tweets_data.length == 0){ 
                  this.loadMoreTweets_flag =  false; 
                }else{
                  this.loadMoreTweets_flag = true;
                }
                // this.socialListeningData = msg.widgets_data[0].widget_data;                
              }
              if(!this.common.isEmpty(msg.widgets_data[0].widget_data.hasOwnProperty('themes_data'))){
                this.themes_data = msg.widgets_data[0].widget_data.themes_data.data;
                this.themeExpandCollapse = msg.widgets_data[0].widget_data.themes_data.themes_expand; 
                this.themeChartContent = JSON.parse(JSON.stringify(msg.widgets_data[0].widget_data.themes_data.data));
                // if(msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes) {
                //   this.selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes;
                // } 
                // if(msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives) {
                //   this.selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;
                // } 
                setTimeout(() => {
                  if(this.themeExpandCollapse) {
                    if(this.active_sub_widget_name == 'Competitor'){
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
                    }else if(this.active_sub_widget_name == 'Complaints'){
                      this.customer_multipleThemeCategory = false;
                      setTimeout(() => {
                        if(typeof msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes == 'string'){
                          this.customer_selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes;
                          this.customer_selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;

                        }else{
                          this.customer_selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes[0];
                          this.customer_selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;
                        }
                      }, 400);
                    }
                  } else {
                    if(this.active_sub_widget_name == 'Competitor'){
                      this.multipleThemeCategory = false; //true;
                      setTimeout(() => {
                        this.selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes;
                        this.selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;
  
                      }, 400);

                    }else if(this.active_sub_widget_name == 'Complaints'){
                      this.customer_multipleThemeCategory = false; //true;
                      setTimeout(() => {
                        this.customer_selectedValueThemeCategory = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.themes;
                        this.customer_selectedValueThemeObjective = msg.widgets_data[0].widget_data.themes_data.themes_sub_filter.objectives;

                      }, 400);
                    }
                    
                  }

                  this.createTheme();

                }, 200);
                this.isScroll = true;
              }
              if(!this.common.isEmpty(msg.widgets_data[0].filters)){
                this.widgetFilter = msg.widgets_data[0].filters;
              }
            }
          }
        }         
      });
  }
  createTheme(){
    Array.from(document.querySelectorAll('div.themeTooltip')).forEach(function(a){
      a.remove()
    });
    for (let i = 0; i < this.themes_data.length; i++) { 
      let cnt = i+1;
      if(!this.common.isEmpty(this.themes_data[i].lob)){
        this['lobItemTheme' + cnt] = this.themes_data[i].lob;
      }else{
        this['lobItemTheme' + cnt] = {};
      }
      this['themeGraphCaption'+cnt] = this.themes_data[i].objectives;
      if(this.active_sub_widget_name == 'Complaints'){
        this['themeGraphCaption'+cnt+'_'+this.active_sub_widget_name] = this.themes_data[i].objectives;
      }
      var idName:string = 'theme-word-cloud'+ cnt+'_'+this.active_sub_widget_name;
      // console.log('idName==>',idName);
      this.createWordCloudTheme(this.themeChartContent[i].wordcloud_data,idName);
    }
  }
  ngOnChanges(changes: SimpleChange){
    if (changes.hasOwnProperty('topFilterValueChange')){
      const currentValue_topFilterValueChange = changes['topFilterValueChange']['currentValue'];
      if(currentValue_topFilterValueChange && !changes['topFilterValueChange']['firstChange']){
        this.showLoader = true;
        this.clearTweetsFilters();
        // this.setInitialCall();  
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
    this.showThemesLoader = true;
    this.showTwitterLoader = true;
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
      this.resetOffset();
      this.showTweetsClearFilter = true;
      this.showLoader = true;
      this.setInitialCall();
    }
  } 
  //on scroll twitter div
  onScroll(event, w_name){
    this.sub_widget_name = w_name;
    // console.log('scroll:', !this.stopScroll);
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
      // setTimeout(() => {}, 500);
  } 
  onUserChange(){
    this.showDateRangeSubmitBtn = true;
  }
  ngOnDestroy(): void {
    if(this.getSLTSubscription){      this.getSLTSubscription.unsubscribe();    }
    Array.from(document.querySelectorAll('div.themeTooltip')).forEach(function(a){
      a.remove()
    });
  }
  
  onChangeWidgetTab(ind, w_name){
    this.changeTabFlag = true;
    this.selectedWidgetTabIndex = ind;
    this.sub_widget_name = w_name;
    this.selectedWidgetFilters = [];
    this.widgetFilter = [];
    this.showLoader = true;
    this.tweets_call = false;
    this.clearTweetsFilters();
    this.themesSubFilter = {};
    this.themeExpandCollapse = false; this.themes_expand = false; 
    this.setInitialCall();
  }
  toggleExpanCollpaseTA(){
    this.TAExpandCollapse = !this.TAExpandCollapse;    
  }
  toggleExpanCollpase(w_name) {
    setTimeout(() => {
      // CHANGE THE NAME OF THE BUTTON.
      this.themeExpandCollapse = !this.themeExpandCollapse;
      // if(this.themeExpandCollapse)  { // expand true
      //   this.multipleThemeCategory = false;
      // } else {
      //   this.multipleThemeCategory = true;
      // }
      this.themes_expand = this.themeExpandCollapse;
      // this.themesSubFilter = {};
      this.setExpand = true;
      // this.getThemesData();    
      this.setFilterWithThemes(w_name);    
    }, 100);
  }
  selectionChangedThemeCategory(item, w_name) {
    // console.log('item cat ====================>',item);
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
    // console.log('themes theme====================>',this.themesSubFilter);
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
    // console.log('themes objective====================>',this.themesSubFilter);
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
    this.resetOffset();
    if(this.changeTabFlag){
      this.changeTabFlag = false;
    }else{
      this.setInitialCall();
    }
  }
  createWordCloudTheme(themeWords, idName){    
    var themeWordCloud = document.getElementById(idName);
    themeWordCloud.innerHTML = ""; 
    // console.log('themeWords----------==>',themeWords);
    if(themeWords.length > 0){
      themeWordCloud.style.margin  = "0px";
      themeWordCloud.style.textAlign  = "center" // "left";      
      // var ww = Object.keys(themeWords);
      // console.log(ww);
      var fontSizeScale = d3.scaleLinear().domain([0, 1]).range([10, 80]);
      
      var words = themeWords.map(function(d) {
        var retVal = {
          text: '#'+d.name, 
          size: d.count, //10 + Math.random() * 30, 
          color: getRandomColor() ,
        }
        var tooltipStr = '<div style="text-align:left; padding:0px 10px;"><br/><b>Count : '+d.count+'</b>';
        if(d.tooltip.length){
          tooltipStr += '<hr>';
          tooltipStr += '<ul style="list-style:none; margin:0; padding:0;">';
          d.tooltip.map(function(val){
            tooltipStr += '<li style="margin:0px; padding:5px 0px;"><b>'+val.name+' : '+val.count+'</b></li>';
          });
          tooltipStr += '</ul>';
        }
        tooltipStr += '</div>';
        retVal['tooltip'] = tooltipStr ;
        return retVal;
      });
      var maxSize = d3.max(words, function (d) {
        return d.size;
      });
      var newWidth = (themeWordCloud) ? themeWordCloud.offsetWidth : this.svgWidth;
      this.svgWidth = newWidth;
      var width = this.svgWidth, height = this.svgHeight; // var width=500, height=300;
      d3Cloud().size([width, height])
      .words(words)
      .padding(2)
      .rotate(0)
      .font("Impact")
      .fontSize(function(d) { 
        return fontSizeScale(d.size / maxSize);
        // return d.size; 
      })
      .on("end", (d)=>{
        this.drawTheme(d,idName);
      })
      .start();  
    }else{
      themeWordCloud.style.margin = '120px 10px 10px 10px';
      themeWordCloud.style.textAlign = "center";
      themeWordCloud.innerHTML = "Data not found";
    }
  
  }

  drawTheme(words,idName) {
  if (words.length > 0){
    var index = words[0].custIndex;
    var tooltipDiv = d3.select("body").append("div").attr("class", "wordcloud-tooltip themeTooltip");
    var width = this.svgWidth, height = this.svgHeight; // var width=500, height=300;

    d3.select('#'+idName).append("svg")
        .attr("width", width)
        .attr("height", height)
        .attr("text-align", "center")
      .append("g")
        .attr("transform", "translate(" + [width >> 1, height >> 1] + ")")
      .selectAll("text")
        .data(words)
      .enter().append("text")
        .style("font-size", function(d) { return d.size + "px"; })
        .style("font-family", "Impact")
        .style("fill", function(d, i) { return d['color'];})
        .attr("text-anchor", "middle")
        .attr("transform", function(d) {                          
          let tmpD = "translate(" + [d.x, d.y] + ")rotate(" + d.rotate + ")";
          //let tmpD = "translate(" + [Math.abs(d.x), d.y] + ")rotate(" + d.rotate + ")";
          return tmpD;            
        })
        .text(function(d) { return d['text']; })
        .on("mouseover", function(d){
          tooltipDiv.transition()
              .duration(200)
              .style("opacity", .9);
          tooltipDiv.html(d['text']+': '+d['tooltip'])
              .style("left", (d3.event.pageX) + "px")
              .style("top", (d3.event.pageY - 28) + "px");
          // return d.text;
        })
        .on("mouseout",function(d){
          tooltipDiv.transition()
            .style("opacity",0);
        });
    }
  }
  loadMoreTweets(event, w_name){
    this.showTwitterLoader = true;
    this.tweets_call = true;
    if(((this.totalCount - (this.offset * this.recordLimit)) > 1) && this.tweets_data.length < this.totalCount){
      this.offset++;
      this.setInitialCall();
    }else{
      this.loadMoreTweets_flag = false;
      this.showTwitterLoader = false;
      // console.log('no more tweets..........');
    }
  }
  resetOffset(){
    this.tweets_offset = 0; this.offset = 0;
  }
  customer_selectionChangedThemeCategory(item, w_name) {
    // console.log('item cat ====================>',item);
    if(!item.source.checked){
      if(this.customer_selectedValueThemeCategory.length){
        this.themesSubFilter['themes'] = this.customer_selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.customer_selectedValueThemeObjective;
      } else{
        item.source.checked = true;
        this.themesSubFilter['themes'] = this.customer_selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.customer_selectedValueThemeObjective;
      } 
    }else{
      this.themesSubFilter['themes'] = this.customer_selectedValueThemeCategory;
      this.themesSubFilter['objectives'] = this.customer_selectedValueThemeObjective;
    }
    // console.log('themes theme====================>',this.themesSubFilter);
    this.sub_widget_name = w_name;
    this.setExpand = false;
    this.setFilterWithThemes(w_name);
    // this.getThemesData(); 
  } 
  
  customer_selectionChangedThemeObjective(item, w_name){
    if(!item.source.checked){
      if(this.customer_selectedValueThemeObjective.length){
        this.themesSubFilter['themes'] = this.customer_selectedValueThemeCategory
        this.themesSubFilter['objectives'] = this.customer_selectedValueThemeObjective
      } else{
        item.source.checked = true;
        this.themesSubFilter['themes'] = this.customer_selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.customer_selectedValueThemeObjective;
      } 
    }else{
      this.themesSubFilter['themes'] = this.customer_selectedValueThemeCategory;
      this.themesSubFilter['objectives'] = this.customer_selectedValueThemeObjective;
    }
    // console.log('themes objective====================>',this.themesSubFilter);
    this.sub_widget_name = w_name;
    this.setExpand = false;
    this.setFilterWithThemes(w_name);
    // this.getThemesData(); 
  }
  @HostListener('window:resize', ['$event'])
  onResize(event) {
    // console.log(event.target.innerWidth);
    this.createTheme();
  }
}
function getRandomColor() {
  // var letters = '0123456789ABCDEF';
  // var color = '#';
  // for (var i = 0; i < 6; i++) {
  //   color += letters[Math.floor(Math.random() * 16)];
  // }
  // return color;
  // return 'hsla(' + Math.floor(Math.random()*360) + ', 100%, 70%, 1)';
  var lum = -0.25;
  var hex = String('#' + Math.random().toString(16).slice(2, 8).toUpperCase()).replace(/[^0-9a-f]/gi, '');
  if (hex.length < 6) {
      hex = hex[0] + hex[0] + hex[1] + hex[1] + hex[2] + hex[2];
  }
  var rgb = "#",
      c, i;
  for (i = 0; i < 3; i++) {
      c = parseInt(hex.substr(i * 2, 2), 16);
      c = Math.round(Math.min(Math.max(0, c + (c * lum)), 255)).toString(16);
      rgb += ("00" + c).substr(c.length);
  }
  return rgb;
}