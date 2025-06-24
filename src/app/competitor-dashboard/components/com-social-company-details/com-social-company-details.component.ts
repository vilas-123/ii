import { Component, OnInit, Renderer2, ViewChild, ElementRef, OnDestroy, AfterViewInit, AfterContentChecked, HostListener } from '@angular/core';
import { Chart } from 'chart.js';
import { CompetitorDashboardService } from '../../services/competitor-dashboard.service';
import { CompetitorNameService} from '../../../services/competitor-name.service'
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { reduce } from 'rxjs/operators';
import { Options, LabelType } from 'ng5-slider';
import { ChartsModule } from 'ng2-charts';
import * as d3 from 'd3';
import * as d3Cloud from "d3-cloud";
import 'chartjs-plugin-labels';
import * as moment from 'moment';
import 'chartjs-plugin-piechart-outlabels';
import 'chartjs-plugin-doughnutlabel';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { ActivatedRoute, Router } from '@angular/router';
import { COMPONENT_FACTORY_RESOLVER } from '@angular/core/src/render3/ng_module_ref';
import { V3PropensityService } from '../../../v3-propensity/services/v3-propensity.service';

@Component({
  selector: 'app-social-company-details',
  templateUrl: './com-social-company-details.component.html',
  styleUrls: ['./com-social-company-details.component.css']
})

export class ComSocialCompanyDetailsComponent implements OnInit, OnDestroy {
  lineChart: Chart;
  sectionName: any;
  subSectionName:any;
  widgetName: any;
  localData: any; 
  analysisChart: Chart;
  bubbleChart: Chart;
  menuArr = [];
  companyDetails:any[] = []; //
  filterfortracking = []
  activeMenuArr = [true, false, false, false, false];
  getDataSubscription : Subscription;
  getTwitterDataSubscription: Subscription;
  getBlogDataSubscription: Subscription;
  getThemesDataSubscription: Subscription;
  getTwitterAnalysisDataSubscription: Subscription;
  showLoader = true;
  showThemes: boolean = true;
  showTwitterAnalysis: boolean = true;
  showTweets: boolean = true;
  showBlogs: boolean = true;
  showWordCloudD3: boolean = true;
  wordCloudImg:any = [];
  recent_tweets = [];
  recent_blogs = [];
  themesData = [];
  analysisChartLabels = [];
  analysisChartData = [];
  tweetsCount:any = [];
  analysisColors = [];
  selectedFilters = {};
  analyticsToolTipData:any = [];
  multiSelectFilter: any = [];
  showWordcloudChart: boolean =false;
  matrixOf: any = { y: 3, x: 3 };
  chartData = [];
  matrixXLabels:any = []
  matrixYLabels:any = []
  minValue: number = 0;
  maxValue: number = 10;
  showDateRange: boolean = false;
  showDateRangeSubmitBtn: boolean = false;
  basepath: any;
  filterType = [];
  //variables for filters
  filterList: any = [];
  filterValueList: any = [];
  fitersObj: any = {};
  dashboardData = {};
  showClearFilter = false;
  filtericon:string;
  //variables for scroll twitter
  totalCount = 100;
  offset= 0;
  offset_blog = 0;
  recordLimit = 5;
  showTwitterLoader = false;
  showBlogsLoader = false;
  imgBasePath = "http://192.168.1.190:7054/";
  quarterRange: any = [];
  rangeOptions: Options = {
    floor: 0,
    ceil: 10,
  }
  isScroll:boolean =  true;
  isBlogScroll: boolean = true;
  stopScroll: boolean;
  stopBlogScroll: boolean;
  regions = [
    { id: 1, name: 'APAC' },
    { id: 2, name: 'Americas' },
    { id: 3, name: 'Europe' },
    { id: 4, name: 'India' }
  ];
  themeCategoryToggleOptions: Array<String> = ["Technology", "Business", "Testimony"];
  themeObjectiveToggleOptions: Array<String> = ["Awareness", "Consideration", "Decision"];
  selectedValueThemeCategory:any;
  selectedValueThemeObjective : String[];
  themeChartContent;
  lobItemTheme1:any = {};  lobItemTheme2:any = {};  lobItemTheme3:any = {};
  themeGraphCaption1:any; themeGraphCaption2:any; themeGraphCaption3:any;
  themeExpandCollapse:boolean;
  
  themesSubFilter = {};
  multipleThemeCategory:boolean = true;
  moduleRequest:any = 'all';
  disableSlider: boolean = false; // added to disable slider
  showThemesLoader:boolean =  true;
  showTwitterAnalysisLoader:boolean =  true;
  setExpand:boolean =  true;
  
  doughnutChartLabels1:string[] = [];
  doughnutChartData1:number[] = [];
  doughnutChartLabels2:string[] = [];
  doughnutChartData2:number[] = [];
  doughnutChartLabels3:string[] = [];
  doughnutChartData3:number[] = [];
  doughnutChartType:string = 'doughnut';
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
    legend: { display: false   },
    layout: {
      padding: {
          left: 0,
          right: 0,
          top: 60,
          bottom: 40
      }
    },
    plugins: {
      legend: false,
      labels: [{
        render: function (args) {
          return  args.value;
        },
        fontSize: 8,
        fontColor: '#333',
        fontStyle: 'normal',
        fontFamily: 'regular-font',
        showActualPercentages: false
      }],
      outlabels: {
          text:' %l : %v ',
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
          padding: 4,
          borderRadius:3,
          textAlign: "right"
      }      
    },

  };
  doughnutChartLegend: boolean = false;
  showdoChart1: boolean = false;
  showdoChart2: boolean = false;
  showdoChart3: boolean = false;
  TAExpandCollapse: boolean = false;
  isSocialList: boolean = true;
  twitterAnalysisChart:any;
  onlyTweetsCount:any = 0;
  onlyBlogsCount: any = 0;
  mobileView: boolean = false;
  svgWidth = 650; // svgWidth = 500;
  svgHeight = 300; // svgHeight = 300;
  themes_data:any = [];
  wc_svgWidth = 700;
  wc_svgHeight = 300;
  // competitorName = ['Akamai','Microsoft'];
  competitorsList: Array<string> = [];
  companyName;
  noData: boolean = false;
 
  constructor(private competitorNameService:CompetitorNameService,private competitorDashboardService: CompetitorDashboardService, private route: ActivatedRoute,  private  router: Router,public common : CommonServiceService, public renderer: Renderer2, public breakpointObserver: BreakpointObserver,private v3propensityService : V3PropensityService) { }
  visible1:boolean = true;
  
  ngOnInit() { 

    // this.common.companyName.subscribe((res)=>{
    //   this.companyName = res;
    //   this.getData();
    //   // console.log("****** company name is --", this.companyName)
    // })
    //this.name = this.route.snapshot.params['name'];

  this.getcompanyDetails();
  this.common.companyName.next(this.route.snapshot.params['name']);
 

    this.companyName = this.route.snapshot.params['name'];
    //console.log('217 this.companyName==', this.companyName);
    this.getData();
    this.filtericon = 'assets/images/filter-icon.svg';
    this.emptyData();
    this.breakpointObserver
    .observe(['(min-width: 769px)'])
    .subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });
    this.selectedFilters;
    this.sectionName = 'G50 Account View';
    this.subSectionName = "G50 Social Listening";
    this.widgetName = "";
    //console.log('this.common ==',this.common);
    this.localData = this.common.getLocalData(0); // get localstorage 
    this.v3propensityService.sendUserActivityName(this.common.accountId,this.companyName,this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, []);
  }

  getcompanyDetails(){
    //this.competitorNameService.postcompitatorName(this.companyName).subscribe((data:any) => {
    this.competitorNameService.postcompitatorName(this.route.snapshot.params['name']).subscribe((data:any) => {
      this.showLoader = false;
      if(data.data.data) {
        // console.log(this.name)
        this.companyDetails= data.data.data[0];
      } else {
        console.error('Unable to fetch data!');
      }
    });
  }
       
  //get twitter data after scroll
  getTwitterData(){
    //console.log('getTwitterData');
    this.competitorDashboardService.sendTwitterRequestg50({'filters': this.selectedFilters,'module_request':'tweets', 'offset': this.offset, 'offset_blog': this.offset_blog});
    if(this.getTwitterDataSubscription){
      this.getTwitterDataSubscription.unsubscribe();
    }
    this.getTwitterDataSubscription = this.competitorDashboardService.getTwitterDatag50().subscribe(
      (msg: any)  => {
         //console.log('tweet RES ===================>',msg);
        this.showTwitterLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){
          //get recent tweets
          if(!this.common.isEmpty(msg.competition_view_data.tweets.data)){
            this.stopScroll = false;
            this.onlyTweetsCount = msg.competition_view_data.tweets.count;
            for(let i=0; i< msg.competition_view_data.tweets.data.length; i++){
              //sconsole.log('tweet RES 1===================>',msg.competition_view_data.tweets.data[i]);
              this.recent_tweets.push(msg.competition_view_data.tweets.data[i]);
            }
          }
          else{
            this.stopScroll = true;
          }
        }
      }
    )
  }
  // get blog data
  getBlogData(){

    if(this.getBlogDataSubscription){    this.competitorDashboardService.sendTwitterRequestg50({'filters': this.selectedFilters,'module_request':'blogs', 'offset': this.offset, 'offset_blog': this.offset_blog});

      this.getBlogDataSubscription.unsubscribe();
    }
    this.getBlogDataSubscription = this.competitorDashboardService.getBlogsDatag50().subscribe(
      (msg: any)  => {
        // console.log('Blogs RES ===================>',msg);
        this.showBlogsLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){
          //get recent tweets
          if(!this.common.isEmpty(msg.competition_view_data.blogs.data)){
            this.stopBlogScroll = false;
            this.onlyBlogsCount = msg.competition_view_data.blogs.count;
            for(let i=0; i< msg.competition_view_data.blogs.data.length; i++){
              this.recent_blogs.push(msg.competition_view_data.blogs.data[i]);
            }
          }
          else{
            this.stopBlogScroll = true;
          }
        }
      }
    )
  }
  //get all dashboard data
  getData(){
    this.disableSlider = true;
    this.moduleRequest = 'all';
    //this.selectedFilters['cmp'] = true;
    this.selectedFilters['g50'] = true;
    //this.selectedFilters['type'] = 'tweet';
    this.selectedFilters['company_name']=this.companyName;
    // this.selectedFilters['date_range']=["27-04-2022", "18-11-2022"];
    //"sources":["analyst_houses"]
    var filterData = {
      'filters': this.selectedFilters, 
      'offset': this.offset,
      'offset_blog': this.offset_blog,
      //"sources":["G50"],     
      'module_request':this.moduleRequest, 
    //  'expand' : this.themeExpandCollapse,
      'themes_sub_filter':this.themesSubFilter
    };
    this.competitorDashboardService.sendRequestg50(filterData);
    if(this.getDataSubscription){
      this.getDataSubscription.unsubscribe();
    }
    this.emptyData();
    this.getDataSubscription = this.competitorDashboardService.getDashboardDatag50().subscribe(
      (msg: any)  => {
        //console.log('test test');
        this.showLoader = false;
        this.showTwitterLoader = false;
        this.showBlogsLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){

          this.dashboardData = msg.competition_view_data;
          //get recent tweets
          if(!this.common.isEmpty(msg.competition_view_data.tweets.data)){
            this.showTweets = true;
            this.onlyTweetsCount = msg.competition_view_data.tweets.count;
            this.recent_tweets = msg.competition_view_data.tweets.data;
          }else{
            this.onlyTweetsCount = 0;
            this.showTweets = false;
          }
          // get recent blogs
          // if(!this.common.isEmpty(msg.competition_view_data.blogs.data)){
          //   this.showBlogs = true;
          //   this.onlyBlogsCount = msg.competition_view_data.blogs.count;
          //   this.recent_blogs = msg.competition_view_data.blogs.data;
          // }else{
          //   this.onlyBlogsCount = 0;
          //   this.showBlogs = false;
          // }

          /* GET theme Data */
          if(!this.common.isEmpty(msg.competition_view_data.themes)){
            /* START */
            this.themes_data = msg.competition_view_data.themes;
            var themes = msg.competition_view_data.themes;
            this.themeChartContent = JSON.parse(JSON.stringify(themes.data));
            this.showThemesLoader = false;
            if(themes.data.length == 0){
              this.showThemes = false;
            }else{              
              this.showThemes = true;
              this.themeExpandCollapse = themes.expand;
              
              setTimeout(() => {
                if(this.themeExpandCollapse) {
                  this.multipleThemeCategory = false;
                  setTimeout(() => {
                  this.selectedValueThemeCategory = themes.themes_sub_filter.themes[0];
                  this.selectedValueThemeObjective = themes.themes_sub_filter.objectives;
                  }, 200);
                } else {
                  this.multipleThemeCategory = true;
                  setTimeout(() => {
                    this.selectedValueThemeCategory = themes.themes_sub_filter.themes;
                    this.selectedValueThemeObjective = themes.themes_sub_filter.objectives;
                  }, 200);
                }
                this.createTheme();
                
              }, 100);
            }
          }else{
            this.showThemes = false;
          }
        //get total number of tweets
        if(msg.competition_view_data.hasOwnProperty('total_tweets')){
          this.totalCount = msg.competition_view_data.total_tweets;
        }
        //get wordcloud img
        if(!this.common.isEmpty(msg.competition_view_data.wordcloud)){
          this.showWordCloudD3 = true;
          this.wordCloudImg = msg.competition_view_data.wordcloud;
          this.createWordCloud(this.wordCloudImg);
        } else {
          this.wordCloudImg = [];
          this.createWordCloud(this.wordCloudImg);
          this.showWordCloudD3 = false;
        }
        //get analysis chart data
        if(!this.common.isEmpty(msg.competition_view_data.twitter_analysis)){
          this.showTwitterAnalysis = true;
          this.showTwitterAnalysisLoader = false;
          let tweetAnalysisData = msg.competition_view_data.twitter_analysis.twitter_analysis_chart_data;
          this.twitterAnalysisDataInit(tweetAnalysisData);
          let retweetData = msg.competition_view_data.twitter_analysis.twitter_analysis_retweets_graph;
          let hashtagsData = msg.competition_view_data.twitter_analysis.twitter_analysis_hashtags_graph;
          let mentionsData = msg.competition_view_data.twitter_analysis.twitter_analysis_mentions_graph;
          this.dountChartDataInit(retweetData,'retweets');
          this.dountChartDataInit(hashtagsData,'hashtags');
          this.dountChartDataInit(mentionsData,'mentions');
        }
        else{
          if (this.analysisChart) {
            this.analysisChart.destroy();
          }
          this.showTwitterAnalysis = false;
        }
        if (!this.common.isEmpty(msg.competition_view_data.date_range)){
          this.showDateRange = true;
          var startDate = moment(new Date()).format("DD-MM-YYYY");//msg.competition_view_data.date_range[0]
          var endDate = moment(new Date()).subtract(1,'years').format("DD-MM-YYYY");//msg.competition_view_data.date_range[1]
          // console.log(endDate, startDate);
          var newDateRage = this.generateDateRange(endDate,startDate);
          msg.competition_view_data.date_range = newDateRage;
          // selected_date
          if (msg.competition_view_data.selected_date.length > 0){
            var minDate = msg.competition_view_data.selected_date[0];
            var maxDate = msg.competition_view_data.selected_date[1];
            
            this.minValue = msg.competition_view_data.date_range.indexOf(minDate);
            this.maxValue = msg.competition_view_data.date_range.indexOf(maxDate);
            
          }
          else{
            this.maxValue = msg.competition_view_data.date_range.length - 1;
          }
          var min = msg.competition_view_data.date_range[0];
          var max = msg.competition_view_data.date_range[msg.competition_view_data.date_range.length - 1];
          this.quarterRange = msg.competition_view_data.date_range;
          this.rangeOptions = {
            floor: 0,
            ceil: msg.competition_view_data.date_range.length - 1,
            step: 1,
            showSelectionBar: true,
            translate:(value: number, label: LabelType): any => {
              switch (label) {
                  case LabelType.Low:
                    return this.quarterRange[value];
                  case LabelType.High:
                    return this.quarterRange[value];
                  default:
                    return ''+this.quarterRange[value];
                }
            }
          };
        }
        //setFilters Auto
        //set filters
        if(!this.common.isEmpty(msg.competition_view_data.filters)){
          //set theme filters
          if(!this.common.isEmpty(msg.competition_view_data.filters.theme)){
            this.menuArr = msg.competition_view_data.filters.theme;

            this.menuArr.forEach((element, i)=>{
              this.activeMenuArr[i] = false;
            })

            //set default selected menu
            if(!this.common.isEmpty(msg.competition_view_data.selected_filters)){
              this.selectedFilters = msg.competition_view_data.selected_filters;
              // console.log(this.selectedFilters, "yytytfdddu")
              if(!this.common.isEmpty(msg.competition_view_data.selected_filters.theme))
              {
                let index = this.menuArr.indexOf(msg.competition_view_data.selected_filters.theme);
                this.activeMenuArr[index] = true;
              }
            }
          }
          // //create filters
          if(!this.common.isEmpty(msg.competition_view_data.multiselect_filters)){
            this.multiSelectFilter = [];
            this.filterType = msg.competition_view_data.multiselect_filters;
          }
          this.createFilters(msg.competition_view_data.filters);
          }
        } 
        this.disableSlider = false;
      }
    );
  }
  createTheme(){
    Array.from(document.querySelectorAll('div.themeTooltip')).forEach(function(a){
      a.remove()
    });
    for (let i = 0; i < this.themes_data.data.length; i++) { 
      let cnt = i+1;
      if(!this.common.isEmpty(this.themes_data.data[i].lob)){
        this['lobItemTheme' + cnt] = this.themes_data.data[i].lob;
      }else{
        this['lobItemTheme' + cnt] = {};
      }
      this['themeGraphCaption'+cnt] = this.themes_data.data[i].objectives;
      var idName:string = 'theme-word-cloud'+ cnt;
      this.createWordCloudTheme(this.themeChartContent[i].wordcloud_data,idName);
    }
  }
  //create filters
  createFilters(data){ 
    //debugger;
    let filters = [];
    if(!this.common.isEmpty(data)){
      let cnt = 0;
      for(let subrow in data) {
        if((!this.common.isEmpty(data[subrow]) || (!this.common.isEmpty(this.selectedFilters[subrow]))) && subrow != 'theme') {
          
          if( subrow == 'region' || subrow == 'lob'  ){
           filters.push(subrow); 
           this.multiSelectFilter.push(this.filterType[subrow]);      
          }   
        }
        
      }
    }
    this.filterList = Object.assign([], filters);    
    this.fitersObj = Object.assign({}, data);
    console.log('this.fitersObj ==',this.fitersObj);
    for(let i=0; i<this.filterList.length; i++){     
      this.filterValueList[i] = (this.selectedFilters.hasOwnProperty(this.filterList[i]) && this.selectedFilters[this.filterList[i]]) ? this.selectedFilters[this.filterList[i]] : "";
     
    }
    //console.log('this.filterList ==',this.filterList);
    //console.log('this.filterValueList ==',this.filterValueList);
  }

  //create analysis chart data
  createAnalysisChartData(data){
    for(let key in data){
      if(data[key]['tooltip_data']){
        this.analyticsToolTipData[key] = data[key]['tooltip_data'][0];
      }
      else{
        this.analyticsToolTipData[key] = [];
      }
      let newKey = key.replace('_', ' ');
      this.analysisChartLabels.push(newKey);
      this.analysisChartData.push(Math.round(data[key]['percent']));
      this.tweetsCount.push(data[key]['count']);
    }
  }

  //create analysis chart colors
  createAnalysisBarColors(){
    this.analysisColors = ['#4cdc54','#8c62de','#14a0c1','#f65b95'];
  }

  //create dynamic color array
  generateColorsArr(){
    let color = this.dynamicColors();
    if(this.analysisColors.indexOf(color) === -1){
      this.analysisColors.push(color);
      return;
    }else{
      this.generateColorsArr();
    }
  }

  //create dynamic color
  dynamicColors () {
    var r = Math.floor(Math.random() * 256);
    var g = Math.floor(Math.random() * 256);
    var b = Math.floor(Math.random() * 256);
    return "rgb(" + r + "," + g + "," + b + ",0.8)";
  };

  //clear all elements
  emptyData(){
    this.recent_tweets = [];
    this.recent_blogs = [];
    this.themesData = [];
    this.wordCloudImg = [];
    this.analysisChartLabels = [];
    this.analysisChartData = [];
    this.analysisColors = [];
    this.showLoader = true;
    this.themeGraphCaption1 = '';
    this.themeGraphCaption2 = '';
    this.themeGraphCaption3 = '';
    this.lobItemTheme1 = {};
    this.lobItemTheme2 = {};
    this.lobItemTheme3 = {};
    this.onlyTweetsCount = 0;
    this.onlyBlogsCount = 0;
  }

  //set active menu
  setActiveMenu(index){
    this.activeMenuArr.forEach((element,i)=>{
      this.activeMenuArr[i] = (i == index) ? true : false;
    })
    // this.selectedFilters['theme'] = this.menuArr[index];
    this.getData();
  }
  /* WORD CLOUD */
  createWordCloud(words){
    //debugger;
    var competitorWordCloud = document.getElementById('competitor-word-cloud');
    //var wordcloudTooltip = document.getElementsByClassName('wordcloud-tooltip');
    if(competitorWordCloud){
      competitorWordCloud.innerHTML = "";
    }
    
    if(words.length > 0){
      //console.log('611 inner wordclode ==',words);
      if(competitorWordCloud){
        competitorWordCloud.style.margin  = "0px";
        competitorWordCloud.style.textAlign  = "left";
      }     
      
      var fontSizeScale = d3.scaleLinear().domain([0, 1]).range([10, 60]);
      var words = words.map(function(d) {
        var retVal = {
          text: d.text, 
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
      var newWidth = (competitorWordCloud) ? competitorWordCloud.offsetWidth : this.wc_svgWidth;
      this.wc_svgWidth = newWidth;
      var width = this.wc_svgWidth, height = this.wc_svgHeight;
      console.log('dddddddddddd ===>'+width, height);
      d3Cloud().size([width, height])
        .words(words)
        .rotate(function() { return ~~(Math.random() * 2) * 90; })
        .font("Impact")
        .fontSize(function(d) { 
          return fontSizeScale(d.size / maxSize);
          //return d.size; 
        })
        .on("end", (d)=>{
          var idName = 'competitor-word-cloud';
          this.draw(d,idName);
          console.log('line number 653  ===>',idName);
        })
        .start();
    }else{
      if(competitorWordCloud){
        competitorWordCloud.style.margin = '120px 10px 10px 10px';
        competitorWordCloud.style.textAlign = "center";
        competitorWordCloud.innerHTML = "Data not found";
      }        
    }
  }

  draw(words, idName) {
    console.log('line number 666  ===>',idName);
    if (words.length > 0){
      var index = words[0].custIndex;
      Array.from(document.querySelectorAll('div.wordCloudDiv')).forEach(function(a){
        a.remove()
      });
      var tooltipDiv = d3.select("body").append("div").attr("class", "wordcloud-tooltip wordCloudDiv");
      var width = this.wc_svgWidth;
      var height = this.wc_svgHeight;
      console.log('line 672 == draw ',width, height);
      d3.select('#'+idName).append("svg")
          .attr("width", width)
          .attr("height", height)
          .attr("text-align", "center")
        .append("g")
          .attr("transform", "translate(" + [width >> 1, height >> 1] + ")")
        .selectAll("text")
          .data(words)
        .enter().append("text")
          .style("font-size", function(d) {
            return d.size + "px"; }
          )
          .style("font-family", "Impact")
          .style("fill", function(d, i) {
            var color = ['#1f77b4','#aec7e8','#ff7f0e','#ffbb78'];
            return d['color'];
          })
          .attr("text-anchor", "middle")
          .attr("transform", function(d) {
            return "translate(" + [d['x'], d['y']] + ")rotate(" + d['rotate'] + ")";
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

  createWordCloudTheme(themeWords, idName){    
      var themeWordCloud = document.getElementById(idName);
      themeWordCloud.innerHTML = "";
      if(themeWords.length > 0){
        themeWordCloud.style.margin  = "0px";
        themeWordCloud.style.textAlign  = "left";
        // var ww = Object.keys(themeWords);
        // console.log(ww);
        var fontSizeScale = d3.scaleLinear().domain([0, 1]).range([10, 60]);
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
  
  //create chart
  createChart(themesData){
    if (this.bubbleChart) {
      this.bubbleChart.destroy();
    }

    if (!this.common.isEmpty(themesData['data'])){

      var themeData = themesData.data;
      var bubbleData = []
      var xLabels = themesData.x_label;
      var yLabels = themesData.y_label;
      this.matrixXLabels = xLabels;
      this.matrixYLabels = yLabels;
      var xMax = xLabels.length - 1;
      var yMax = yLabels.length - 1;
      var myThis = this;

      var lob_count = [];
      var isXLast = false;
      var isYLast = false;

      themeData.map(result=>{
        var final = {};
        var coordinates = {};
        var color = {};

        if (result.x == xMax){
          isXLast = true;
        }
        if (result.y == yMax){
          isYLast = true;
        }
        coordinates['x'] = result.x;
        coordinates['y'] = result.y
        coordinates['r'] =  result.r;
        final = {data:[coordinates],backgroundColor:result.color}
        bubbleData.push(final);
      })
      if (!isXLast){
        var coordinates = {}
        var final = {}
        coordinates['x'] = xMax;
        coordinates['y'] = yMax;
        coordinates['r'] =  '0';
        final = {data:[coordinates]}
        bubbleData.push(final);
      }
      if (!isYLast){
        var coordinates = {}
        var final = {}
        coordinates['x'] = xMax;
        coordinates['y'] = yMax;
        coordinates['r'] =  '0';
        final = {data:[coordinates]}
        bubbleData.push(final);
      }

      const e2 = <HTMLCanvasElement> document.getElementById('first_chart');
      if(e2){
        var ctx = e2.getContext('2d');
      }
      

      var bubbleObject = new Chart(ctx, {
        // The type of chart we want to create
        type: 'bubble',
        // The data for our dataset
        data: {
            datasets: bubbleData
        },
        // Configuration options go here
        options: {
          responsive: true,
          maintainAspectRatio: false,
          legend: { display: false },
          layout: {
            padding: {
              left: 22,
              right: 50,
              top: 25,
              bottom: 0
            }
          },
          onClick:function(e) {
            var tooltipEl: any;
            tooltipEl = document.getElementById('chartjs-tooltip');
            if (tooltipEl){
              tooltipEl.remove();
            }
            var element = this.getElementAtEvent(e);
            if (element.length > 0) {
              var lobItems:any = [];
              var subThemesItems: any = [];

              var datasetLabel = this.config.data.datasets[element[0]._datasetIndex].label;
              var data = this.config.data.datasets[element[0]._datasetIndex].data[element[0]._index];
              var xLabel = data.x;
              var yLabel = data.y;

              themeData.map(result=>{
                if (result.x == xLabel && result.y == yLabel){
                  for (var lob in result.tooltip_data.lob_count){
                    lobItems.push(lob+': '+result.tooltip_data.lob_count[lob]);
                  }
                  for (var subThemes in result.tooltip_data.sub_themes){
                    subThemesItems.push(subThemes+': '+result.tooltip_data.sub_themes[subThemes]);
                  }
                }
              })
              var left = element[0]._model.x;
              var top = element[0]._model.y;
              var myId = document.getElementById('bubble-chart-div');

              tooltipEl = document.createElement('div');
              tooltipEl.id = 'chartjs-tooltip';
              tooltipEl.style = 'background-color: #393A3B;color:#fff; padding: 10px;';
              tooltipEl.innerHTML = '<div class="themes-bubble-tooltip"></div>';
              myId.appendChild(tooltipEl);

              var innerHtml = '';
              var tweetsDiv = document.createElement('div');

              tooltipEl.appendChild(tweetsDiv);
              var tweetsTitle = document.createElement('div');
              tweetsTitle.className = "tweets-title";
              tweetsTitle.innerHTML = "Tweets";
              tweetsTitle.style.fontWeight = "700";
              tweetsTitle.style.textAlign = 'center';
              tweetsTitle.style.borderBottom = "1px solid #ffffff29";
              tweetsDiv.appendChild(tweetsTitle);

              var closeDiv = document.createElement('div');
              closeDiv.className = "close";
              closeDiv.style.position = "absolute";
              closeDiv.style.top = "-5px";
              closeDiv.style.right = "-5px";
              closeDiv.style.cursor = "pointer";
              closeDiv.innerHTML = "<img src='assets/images/de-select.png'>";

              myThis.renderer.listen(closeDiv, 'click', (event) => {
                myThis.closeBubbleTooltip();
              })
              tweetsDiv.appendChild(closeDiv);
              var tweetsSubsectionDiv = document.createElement('div');
              tweetsSubsectionDiv.className = "tweets-subsection";
              tweetsSubsectionDiv.style.marginTop = '10px';
              tweetsSubsectionDiv.style.marginBottom = '10px';
              tweetsDiv.appendChild(tweetsSubsectionDiv);

              var lobTitle = document.createElement('p')
              lobTitle.innerHTML = 'Lob Count';
              lobTitle.style.textAlign = 'left';
              lobTitle.style.margin = '0px';
              lobTitle.style.fontWeight = '600';
              tweetsSubsectionDiv.appendChild(lobTitle);
              var lobDiv = document.createElement('div');
              lobDiv.className = "lob-div";
              tweetsSubsectionDiv.appendChild(lobDiv);
              lobItems.map(item=>{
                var lobData = document.createElement('span');
                var myItem = item;

                lobData.innerHTML = '<a href="javascript:void(0);" style="color:#fff">'+item+'</a>';
                lobData.style.cursor = "pointer";
                lobData.style.padding = '1px 6px';
                lobData.style.backgroundColor = '#615b5b';
                lobData.style.borderRadius = '15px';
                lobData.style.marginRight = '5px';
                lobData.style.marginTop = '5px';
                lobData.style.display = 'inline-block';
                lobDiv.appendChild(lobData);
              });
              myThis.renderer.listen(lobDiv, 'click', (event) => {
                myThis.showWordCloud(event);
              })
              var tweetsSubsectionSub = document.createElement('div');
              tweetsSubsectionSub.className = "tweets-subsection-sub";
              tweetsSubsectionSub.style.marginTop = "15px";
              tweetsDiv.appendChild(tweetsSubsectionSub);

              var subThemesTitle = document.createElement('p');
              subThemesTitle.innerHTML = 'Sub Themes';
              subThemesTitle.style.textAlign = 'left';
              subThemesTitle.style.fontWeight = '600';
              subThemesTitle.style.marginBottom = '0px';
              tweetsSubsectionSub.appendChild(subThemesTitle);

              subThemesItems.map(item => {
                var subThemeData = document.createElement('span');
                subThemeData.innerHTML = item;
                subThemeData.style.marginRight = '10px';
                tweetsSubsectionSub.appendChild(subThemeData);
              });

              var tableRoot = tooltipEl.querySelector('.themes-bubble-tooltip');
              tableRoot.innerHTML = innerHtml;

              tooltipEl.style.fontFamily = "Helvetica Neue, Helvetica, Arial, sans-serif";
              tooltipEl.style.fontSize = '12px';
              tooltipEl.style.position = 'absolute';
              left = left - 100;
              tooltipEl.style.left = left +'px';
              tooltipEl.style.top = top + 'px';
              tooltipEl.style.padding = '10px';
              tooltipEl.style.marginTop = '2px';
              tooltipEl.style.marginLeft = '-135px';
              tooltipEl.style.width = '325px';
              tooltipEl.style.height = '161px';
              tooltipEl.style.overflowY = 'auto';
              tooltipEl.style.overflowX = 'hidden';
              tooltipEl.style.zIndex = 999;
            }
          },
          tooltips: {
          	 enabled: false,
          },
          scales: {
            xAxes: [{
              gridLines:{
                lineWidth: 0,
                drawTicks: false,
                zeroLineWidth: 0
              },
              ticks: {
                callback: function(value, index, values) {
                  if (xLabels[value]){
                    return xLabels[value];
                  }
                },
                fontColor: "#333",
                autoSkip: false,
                maxRotation: 0,
                minRotation: 0
              }
            }],
            yAxes: [{
              ticks: {
                fontColor: "#333",
                callback: function(value, index, values) {
                  if (yLabels[value]){
                    return yLabels[value];
                  }
                }
              }
            }]
          }
        }
      });
      this.bubbleChart = bubbleObject;
    }
  }

  //for twitter analysis chart old
  createAnlysisChart(){
    let divId = 'analysis_chart';
    var tooltipData = this.analyticsToolTipData;
    var tweetsCount = this.tweetsCount;
    let chartObject : Chart;
    if (this.analysisChart) {
      this.analysisChart.destroy();
    }
    const el = <HTMLCanvasElement> document.getElementById(divId);
    var ctx = el.getContext('2d');
    chartObject = new Chart(ctx, {
      type: 'horizontalBar',
      data: {
        labels: this.analysisChartLabels,
        datasets: [
          {
            label: "Population (millions)",
            backgroundColor: this.analysisColors,
            data: this.analysisChartData
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        legend: { display: false },
        title: {
          display: false,
          text: 'Predicted world population (millions) in 2050'
        },
        scales: {
          xAxes: [{
            ticks: {
                min: 0,
                max: 100,
                fontColor: "#333"
            },
            scaleLabel:{
              display:true,
                labelString: 'Percentage',
                fontColor: "#333"
            }
          }],
          yAxes:[{
            ticks:{
              fontColor: "#333"
            }
          }]
        },
        layout: {
          padding: {
              left: 10,
              bottom: 10,
              right: 10,
              top: 25
          }
        },
        tooltips: {
          enabled:false,
          custom: function(tooltipModel){
            var label = "";
            if (tooltipModel.dataPoints){
              label = tooltipModel.dataPoints[0].yLabel;
              var tooltipEl: any;
              var twitterAnalysisDiv = document.getElementById('twitter-analysis');
              tooltipEl = document.getElementById('analytics-tooltip');
              if (!tooltipEl) {
                tooltipEl = document.createElement('div');
                tooltipEl.id = 'analytics-tooltip';
                tooltipEl.style = 'background-color: #393A3B;color:#fff; text-align: center; padding: 10px;';
                tooltipEl.innerHTML = '<div class="custom-analytics-tooltip">';
                document.body.appendChild(tooltipEl);
              }
              // Hide if no tooltip
              if (tooltipModel.opacity === 0) {
                  tooltipEl.style.opacity = 0;
                  return;
              }
              if (tooltipData[label].length != 0){
                var innerHtml = '';
                for (let i in tooltipData[label]){
                  innerHtml += '<p>'+i+ ' - '+tooltipData[label][i]+'%</p>';
                }
                var tableRoot = tooltipEl.querySelector('.custom-analytics-tooltip');
                tableRoot.innerHTML = innerHtml;
                var position = this._chart.canvas.getBoundingClientRect();
                // Display, position, and set styles for font
                tooltipEl.style.opacity = 1;
                tooltipEl.style.position = 'absolute';
                var left = position.left - 100;
                tooltipEl.style.left = left + window.pageXOffset + tooltipModel.caretX + 'px';
                tooltipEl.style.top = position.top + window.pageYOffset + tooltipModel.caretY + 'px';
                tooltipEl.style.fontFamily = tooltipModel._bodyFontFamily;
                tooltipEl.style.fontSize = tooltipModel.bodyFontSize + 'px';
                tooltipEl.style.fontStyle = tooltipModel._bodyFontStyle;
                tooltipEl.style.padding = tooltipModel.yPadding + 'px ' + tooltipModel.xPadding + 'px';
                tooltipEl.style.pointerEvents = 'none';
              }
              else{
                tooltipEl.style.opacity = 0;
                return;
              }
            }
          }
        },
       events:['mousemove'],
       onHover: (event, chartElement) => {
        if (chartElement.length == 0){
          var tooltipEl = document.getElementById('analytics-tooltip');
          if (tooltipEl)
            tooltipEl.remove();
          }
        },
        animation: {
          onComplete: function () {
            var ctx = this.chart.ctx;
            ctx.font = Chart.helpers.fontString(Chart.defaults.global.defaultFontFamily, 'normal', Chart.defaults.global.defaultFontFamily);
            ctx.textAlign = 'left';
            ctx.textBaseline = 'bottom';
            this.data.datasets.forEach(function (dataset) {
              for (var i = 0; i < dataset.data.length; i++) {
                var model = dataset._meta[Object.keys(dataset._meta)[0]].data[i]._model,
                left = dataset._meta[Object.keys(dataset._meta)[0]].data[i]._xScale.left;
                ctx.fillStyle = '#000'; // label color
                // var label = dataset.data[i] + "%";
                var label = tweetsCount[i];
                ctx.fillText('Count:  '+label, left+5, model.y + 8);
              }
            });
          }
        }
      }
    });
    this.analysisChart = chartObject;
  }

  //on scroll twitter div
  onScroll(event){
    //console.log('onScroll 1214');
    
    if (!this.stopScroll){
      //console.log('onScroll 1216');
      //event.preventDefault();
      //console.log('event.target.offsetHeight ==',event.target.offsetHeight);
      //console.log('event.target.scrollTop ==',event.target.scrollTop );
      //console.log('event.target.scrollHeight ==',event.target.scrollHeight );
      if (event.target.offsetHeight + event.target.scrollTop >= event.target.scrollHeight) {
        //console.log('onScroll 1219');
        
        this.showTwitterLoader = true;
        if(((this.totalCount - (this.offset * this.recordLimit)) > 1) && this.recent_tweets.length < this.totalCount && this.isScroll){
          this.offset++;
          console.log('onScroll 1223');
          this.getTwitterData();
        }
      }  else {
        this.isScroll = true;
      }
    }
  }
  onBlogsScroll(event){
    if (!this.stopBlogScroll){
      event.preventDefault();
      if (event.target.offsetHeight + event.target.scrollTop >= event.target.scrollHeight) {
        if(((this.totalCount - (this.offset_blog * this.recordLimit)) > 1) && this.recent_blogs.length < this.totalCount && this.isBlogScroll){
          this.showBlogsLoader = true;
          this.offset_blog++;
          this.getBlogData();
        }
      }  else {
        this.isBlogScroll = true;
      }
    }
  }

  //when filter value changed
  changedMainValueOld(value) {

    this.showLoader = true;
    this.offset = 0;
    this.offset_blog = 0;
    this.isScroll = false;
    this.isBlogScroll = false;
    let newSelectedFilters = Object.assign({}, this.selectedFilters)
    this.selectedFilters = {};
    this.setFilterValues();
    this.filterValueList = [];
    this.getData();
  }

  changedMainValue(value, filterValue) { 
    this.offset = 0;
    this.offset_blog = 0;
    this.isScroll = false;
    this.isBlogScroll = false;
    this.selectedFilters = {};
    this.setFilterValues();
    this.showDateRangeSubmitBtn = true;
    this.sectionName = 'G50 Account View';
    this.subSectionName = "G50 Social Listening";
    this.widgetName = "";
    console.log('this.selectedFilters1 =',this.selectedFilters);
    this.filterfortracking  = Object.keys(this.selectedFilters).map(key => ({type: key, value: this.selectedFilters[key]}));
    console.log('this.filterfortracking4 =',this.filterfortracking);
    this.localData = this.common.getLocalData(0); // get localstorage 
    this.v3propensityService.sendUserActivityName(this.common.accountId, this.companyName, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, this.filterfortracking);
  }

  setFilterValues(){ 
    if(!this.common.isEmpty(this.dashboardData['filters'])) {
      let allFilters = {};
      for(let key in this.dashboardData['filters']){
        if(key != "theme"){
          allFilters[key] = this.dashboardData['filters'][key];
          // console.log(allFilters[key] ,"kgiuygyuguyguyguygiugi22")
        }
      }

      if(this.common.isEmpty(this.selectedFilters) || this.common.isEmpty(this.selectedFilters['date_range'])){
        var minDate = this.quarterRange[this.minValue];
        var maxDate = this.quarterRange[this.maxValue];
        this.selectedFilters['date_range'] = [minDate,maxDate];
      }
      //console.log('allFilters ==',allFilters);
      for(let key in allFilters){
        let keyIndex = this.filterList.indexOf(key)
        if(this.filterValueList[keyIndex] && this.filterValueList[keyIndex].length){
          this.selectedFilters[key] = this.filterValueList[keyIndex];
          
        } else {
          
            // this.selectedFilters[key] = "";
        }
      }
      // console.log( this.selectedFilters ,"kgiuygyuguyguyguygiugi")
    }

    let totalFilters = this.filterValueList.length;
    let filetrsNotSet = 0;
    this.filterValueList.forEach(element=>{
      if(element === ""){
        filetrsNotSet++;
      }
    });
    this.showClearFilter = (totalFilters == filetrsNotSet) ? false : true;
  }
  //clear filters
  clearFilters(){
    let newSelectedFilters = {};
    this.selectedFilters = {};
    //clear all filter values
    for(let i=0; i< this.filterList.length; i++){
      this.filterValueList[i] = "";
    }

    var minDate = this.quarterRange[this.minValue];
    var maxDate = this.quarterRange[this.maxValue];
    this.selectedFilters['date_range'] = [minDate,maxDate];

    this.offset = 0;
    this.offset_blog = 0;
    this.isScroll = false;
    this.isBlogScroll = false;
    this.showClearFilter = false;
    this.showLoader = true;
    this.showWordcloudChart = false;
    this.showDateRangeSubmitBtn = false;
    this.getData();
  }

  onUserChange(){
    this.showDateRangeSubmitBtn = true;
  }

 

  applyDateRangeFilter(){
    //debugger;
    this.offset = 0;
    this.offset_blog = 0;
    this.isScroll = false;
    this.isBlogScroll = false;
    var minDate = this.quarterRange[this.minValue];
    var maxDate = this.quarterRange[this.maxValue];
    this.selectedFilters['date_range'] = [minDate,maxDate];
    this.showDateRangeSubmitBtn = false;
    this.getData();

    this.sectionName = 'G50 Account View';
    this.subSectionName = "G50 Social Listening";
    this.widgetName = "";
    //console.log('this.selectedFilters; =',this.selectedFilters);
    this.filterfortracking  = Object.keys(this.selectedFilters).map(key => ({type: key, value: this.selectedFilters[key]}));
    //console.log('this.filterfortracking; =',this.filterfortracking);
    this.localData = this.common.getLocalData(0); // get localstorage 
    this.v3propensityService.sendUserActivityName(this.common.accountId, this.companyName, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, this.filterfortracking);
  }

  showWordCloud(e){
    var lobData = e.srcElement.innerText;
    if (lobData){
      this.offset = 0;
      this.offset_blog = 0;
      this.closeBubbleTooltip();
      var lobArr = lobData.split(':');
      var item = lobArr[0].trim();
      this.selectedFilters['lob'] = item;
      this.showClearFilter = true;
      this.getData();
    }
  }

  closeBubbleTooltip(){
    var tooltip = document.getElementById('chartjs-tooltip');
    tooltip.remove();
  }

  toggleExpanCollpaseTA(){
    this.TAExpandCollapse = !this.TAExpandCollapse;    
  }
  toggleExpanCollpase() {
    setTimeout(() => {
      // CHANGE THE NAME OF THE BUTTON.
      this.themeExpandCollapse = !this.themeExpandCollapse;
      if(this.themeExpandCollapse)  { // expand true
        this.multipleThemeCategory = false;
      } else {
        this.multipleThemeCategory = true;
      }
      this.themesSubFilter = {};
      this.setExpand = true;
      this.getThemesData();        
    }, 100);
  }
  selectionChangedThemeCategory(item) {
    // console.log('item cat ====================>',item);
    if(!item.source.checked){
      if(this.selectedValueThemeCategory.length){
        this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
      } else{
        item.source.checked = true;
        this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
        //return false;
      } 
    }else{
      /* if(typeof item.value == 'string'){
        this.selectedValueThemeCategory = item.value;
        this.themesSubFilter['themes'] = [];
        this.themesSubFilter['themes'].push(this.selectedValueThemeCategory);
      }else{
        this.selectedValueThemeCategory = item.value; 
        this.themesSubFilter['themes'] = item.value;
      } */
      this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
      this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
    }
    // console.log('this.themesSubFilter====================>',this.themesSubFilter);
    //this.moduleRequest = 'themes';
    this.setExpand = false;
    this.getThemesData(); 
  } 
  
  selectionChangedThemeObjective(item){
    if(!item.source.checked){
      if(this.selectedValueThemeObjective.length){
        //this.selectedValueThemeObjective.forEach(i => console.log(`Included Objective Item: ${i}`));
        this.themesSubFilter['themes'] = this.selectedValueThemeCategory
        this.themesSubFilter['objectives'] = this.selectedValueThemeObjective
      } else{
        item.source.checked = true;
        this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
        this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
        //return false;
      } 
    }else{
      this.themesSubFilter['themes'] = this.selectedValueThemeCategory;
      this.themesSubFilter['objectives'] = this.selectedValueThemeObjective;
    }
    //this.moduleRequest = 'themes';
    this.setExpand = false;
    this.getThemesData(); 
  }

  returnZero() {
    return 0
  }
  ngOnDestroy() {
    // unsubscribe to ensure no memory leaks
    if(this.getTwitterDataSubscription) { this.getTwitterDataSubscription.unsubscribe(); }
    if(this.getBlogDataSubscription) { this.getBlogDataSubscription.unsubscribe(); }
    if(this.getDataSubscription) { this.getDataSubscription.unsubscribe(); }
    if(this.getThemesDataSubscription) { this.getThemesDataSubscription.unsubscribe(); }
    if(this.getTwitterAnalysisDataSubscription) { this.getTwitterAnalysisDataSubscription.unsubscribe(); }
    this.emptyData();
    if(document.querySelectorAll('div.wordcloud-tooltip')){
      Array.from(document.querySelectorAll('div.wordcloud-tooltip')).forEach(function(a){      
        a.remove()
      });
    }
  }

  getThemesData(){
    var filtersThemeAll:any = {'filters': this.selectedFilters, 'offset': this.offset, 'offset_blog': this.offset_blog, 'module_request':'themes','themes_sub_filter':this.themesSubFilter};
    if(this.setExpand){
      filtersThemeAll.expand = this.themeExpandCollapse;
    }
    this.competitorDashboardService.sendRequestg50(filtersThemeAll);
    if(this.getThemesDataSubscription){ this.getThemesDataSubscription.unsubscribe(); }
    this.showThemesLoader = true;

    this.getThemesDataSubscription = this.competitorDashboardService.getThemesDatag50().subscribe((msg: any)  => {
        this.showThemesLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){
          /* GET theme Data */
          if(!this.common.isEmpty(msg.competition_view_data.themes)){
            this.showThemes = true;
            /* START */
            var themes = msg.competition_view_data.themes;
            this.themeChartContent = JSON.parse(JSON.stringify(themes.data));
            this.showThemesLoader = false;
            
            setTimeout(() => {
            if(themes.hasOwnProperty('expand')){
              this.themeExpandCollapse = themes.expand;
              if(this.themeExpandCollapse) {
                //this.multipleThemeCategory = false;
                this.selectedValueThemeCategory = themes.themes_sub_filter.themes[0];
                this.selectedValueThemeObjective = themes.themes_sub_filter.objectives;
              } else {
                //this.multipleThemeCategory = true;
                  this.selectedValueThemeCategory = themes.themes_sub_filter.themes;
                  this.selectedValueThemeObjective = themes.themes_sub_filter.objectives;
              }
            }else{
              // if(this.setExpand){
                //   setTimeout(() => {
                  //     this.selectedValueThemeCategory = themes.themes_sub_filter.themes[0];
              //     this.selectedValueThemeObjective = themes.themes_sub_filter.objectives;
              //   }, 200);
              // }else{
                //   setTimeout(() => {
                  //     this.selectedValueThemeCategory = themes.themes_sub_filter.themes;
                  //     this.selectedValueThemeObjective = themes.themes_sub_filter.objectives;
                  //   }, 200);
                  // }
                }
              }, 100);
                
              setTimeout(() => {
                Array.from(document.querySelectorAll('div.themeTooltip')).forEach(function(a){
                  a.remove()
                });
                for (let i = 0; i < themes.data.length; i++) { 
                  let cnt = i+1;
                  if(!this.common.isEmpty(themes.data[i].lob)){
                    this['lobItemTheme' + cnt] = themes.data[i].lob;
                  }else{
                    this['lobItemTheme' + cnt] = {};
                  }
                  this['themeGraphCaption'+cnt] = themes.data[i].objectives;
                  var idName:string = 'theme-word-cloud'+ cnt;
                  this.createWordCloudTheme(this.themeChartContent[i].wordcloud_data,idName);
                }
              }, 100);
          }else{
            this.showThemes = false;
          }
          /* END */
        }
    });
  }
  getTwitterAnalysisData(){
    if(this.getTwitterAnalysisDataSubscription){ this.getTwitterAnalysisDataSubscription.unsubscribe(); }

    this.getTwitterAnalysisDataSubscription = this.competitorDashboardService.getThemesDatag50().subscribe((msg: any)  => {
        this.showTwitterAnalysisLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){
            // console.log('only Twitter analysis data -----> ', msg.competition_view_data.themes);
        }
    });
  }
  dountChartDataInit(object,type) {
    if(type == 'retweets'){
      this.doughnutChartLabels1 = [];
      this.doughnutChartData1 = [];
      for (let key in object) {
        let element = object[key];
        this.doughnutChartLabels1.push(key);
        this.doughnutChartData1.push(element);
      }
      
      if(this.doughnutChartData1.length){
        this.showdoChart1 = true;
      } else {
        this.showdoChart1 = false;
      }
    }
    if(type == 'hashtags'){
      this.doughnutChartLabels2 = [];
      this.doughnutChartData2 = [];
      for (let key in object) {
        let element = object[key];
        this.doughnutChartLabels2.push(key);
        this.doughnutChartData2.push(element);
      }
      
      if(this.doughnutChartData2.length){
        this.showdoChart2 = true;
      } else {
        this.showdoChart2 = false;
      }
    }
    if(type == 'mentions'){ 
      this.doughnutChartLabels3 = [];
      this.doughnutChartData3 = [];
      for (let key in object) {
        let element = object[key];
        this.doughnutChartLabels3.push(key);
        this.doughnutChartData3.push(element);
      }
      
      if(this.doughnutChartData2.length){
        this.showdoChart3 = true;
      } else {
        this.showdoChart3 = false;
      }
    }
  }
  twitterAnalysisDataInit(twitterAnalysisData){
    // console.log("inside twitter analysis........",twitterAnalysisData)
    if(!this.common.isEmpty(twitterAnalysisData)){
      let data1 = [];
      let dataLbl = [];
      this.showTwitterAnalysis = true;
      for (let keyAll in twitterAnalysisData) {
        let dataq = [];
        for (const key in twitterAnalysisData[keyAll]) {
          let element = twitterAnalysisData[keyAll][key];
          let element1 = {t: moment(key,'DD-MMM-YYYY').valueOf(), y: element};
          dataLbl.push(key);
          dataq.push(element1);
        }
        let bgclr = this.dynamicColors();
        var d = { 
          data:dataq, 
          label: keyAll, 
          // showLine: true,
          fill: false, 
          borderColor: bgclr,
          backgroundColor:bgclr,
          pointRadius: 0,
          lineTension: 0,
          borderWidth: 2
        };
        data1.push(d);
      }  
      //console.log('line-------------------->',data1);
      if (this.twitterAnalysisChart) {
        this.twitterAnalysisChart.destroy();
      }
      const e2 = <HTMLCanvasElement> document.getElementById('twitter_analysis_chart');
      var ctx = e2.getContext('2d');
      this.twitterAnalysisChart = new Chart(ctx, {
        type: 'line',
        data: {
          datasets: data1
        },
        options : {
          responsive: true,
          elements: { point: { hitRadius: 0, hoverRadius: 0 } },
          legend: {
            display: true,
            position: 'top',
            labels: {
              fontColor: '#555',
              boxWidth:15,
              padding:20
            }        
          },
          animation: {
            duration: 0
          },
          scales: {
            xAxes: [{
              type: 'time',
              distribution: 'series',
              offset: true,
              time: {
                unit: 'day'
              },
              ticks: {
                major: {
                  enabled: false,
                  fontStyle: 'bold'
                },
                source: 'data',
                autoSkip: true,
                autoSkipPadding: 50,
                maxRotation: 0,
                sampleSize: 100
              }
            }],
            yAxes: [{
              gridLines: {
                drawBorder: false
              },
              scaleLabel: {
                display: true
              }
            }]
          },
          tooltips: {
            intersect: false,
            mode: 'index',
            callbacks: {
              label: function(tooltipItem, myData) {
                //console.log(myData,tooltipItem)
                var label = myData.datasets[tooltipItem.datasetIndex].label || '';
                if (label) {
                  label += ': ';
                }
                label += tooltipItem.yLabel;
                return label;
              }
            }
          }
        },
        plugins: [{
          beforeInit: function(twitterAnalysisChart, options) {
            twitterAnalysisChart.legend.afterFit = function() {
              this.height = this.height + 10;
            };
          }
        }]
      });
    }else{
      // console.log('twitterAnalysisDataInit ====> data not found');
      if (this.twitterAnalysisChart) {
        this.twitterAnalysisChart.destroy();
      }
      this.showTwitterAnalysis = false;
    }
    
  }
  
  chartClicked(e:any):void {
    // console.log(e);
  }
 
  chartHovered(e:any):void {
    // console.log(e);
  }  
  @HostListener('window:resize', ['$event'])
  onResize(event) {
    // console.log(event.target.innerWidth);
    //this.createTheme();
    //this.createWordCloud(this.wordCloudImg)
  }
  generateDateRange(startDate, endDate) {
    var dateArray = [];
    var currentDate = moment(startDate,'DD-MM-YYYY');
    var stopDate = moment(endDate, 'DD-MM-YYYY');
    while (currentDate <= stopDate) {
      dateArray.push( moment(currentDate).format('DD-MM-YYYY') );
      currentDate = moment(currentDate).add(1, 'days');
    }
    // console.log('newDataRangeArr===>',dateArray);
    return dateArray;
  }
}
function getRandomColor() {
  var letters = '0123456789ABCDEF';
  var color = '#';
  for (var i = 0; i < 6; i++) {
    color += letters[Math.floor(Math.random() * 16)];
  }
  return color;
}
