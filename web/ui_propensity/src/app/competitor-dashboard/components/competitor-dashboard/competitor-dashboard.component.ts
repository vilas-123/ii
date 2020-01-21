import { Component, OnInit, Renderer2, ViewChild, ElementRef } from '@angular/core';
import { Chart } from 'chart.js';
import { CompetitorDashboardService } from '../../services/competitor-dashboard.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { reduce } from 'rxjs/operators';
import { Options, LabelType } from 'ng5-slider';
import { ChartsModule } from 'ng2-charts';
import * as d3 from 'd3';
import * as d3Cloud from "d3-cloud";

@Component({
  selector: 'app-competitor-dashboard',
  templateUrl: './competitor-dashboard.component.html',
  styleUrls: ['./competitor-dashboard.component.css']
})
export class CompetitorDashboardComponent implements OnInit {

  lineChart: Chart;
  analysisChart: Chart;
  bubbleChart: Chart;
  menuArr = [];
  activeMenuArr = [true, false, false, false, false];
  getDataSubscription : Subscription;
  getTwitterDataSubscription: Subscription;
  showLoader = true;
  showThemes: boolean = true;
  showTwitterAnalysis: boolean = true;
  showTweets: boolean = true;
  showWordCloudD3: boolean = true;
  wordCloudImg:any = [];
  recent_tweets = [];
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
  recordLimit = 5;
  showTwitterLoader = false;
  imgBasePath = "http://192.168.1.190:7054/";
  quarterRange: any = [];
  rangeOptions: Options = {
    floor: 0,
    ceil: 10,
  }
  isScroll:boolean =  true;
  stopScroll: boolean;
  constructor(private competitorDashboardService: CompetitorDashboardService, public common : CommonServiceService, public renderer: Renderer2) { }

  ngOnInit() {
    this.filtericon = 'assets/images/filter-icon.svg';
    this.emptyData();
    this.getData();
  }
  //get twitter data after scroll
  getTwitterData(){
    this.competitorDashboardService.sendTwitterRequest({'filters': this.selectedFilters, 'offset': this.offset});
    if(this.getTwitterDataSubscription){
      this.getTwitterDataSubscription.unsubscribe();
    }
    this.getTwitterDataSubscription = this.competitorDashboardService.getTwitterData().subscribe(
      (msg: any)  => {
        this.showTwitterLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){
          //get recent tweets
          if(!this.common.isEmpty(msg.competition_view_data.tweets)){
            this.stopScroll = false;
            for(let i=0; i< msg.competition_view_data.tweets.length; i++){
              this.recent_tweets.push(msg.competition_view_data.tweets[i]);
            }
          }
          else{
            this.stopScroll = true;
          }
        }
      }
    )
  }
  //get all dashboard data
  getData(){
    
    this.competitorDashboardService.sendRequest({'filters': this.selectedFilters, 'offset': this.offset});
    if(this.getDataSubscription){
      this.getDataSubscription.unsubscribe();
    }
    this.emptyData();
    this.getDataSubscription = this.competitorDashboardService.getDashboardData().subscribe(
      (msg: any)  => {
        console.log("jkdsssssssssssss", msg);
        this.showLoader = false;
        this.showTwitterLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){

          this.dashboardData = msg.competition_view_data;
          //get recent tweets
          if(!this.common.isEmpty(msg.competition_view_data.tweets)){
            this.showTweets = true;
            this.recent_tweets = msg.competition_view_data.tweets;
          }else{
            this.showTweets = false;
          }
          if(!this.common.isEmpty(msg.competition_view_data.themes)){ 
            this.themesData = msg.competition_view_data.themes;
            this.showThemes = true;
            if (this.themesData['graph_type'] == 'bubble graph'){
              this.showWordcloudChart = false;
              this.createChart(this.themesData);
              if (this.themesData['data'].length == 0) 
                this.showThemes = false;
              }else{
              this.chartData = [];
              this.matrixXLabels = this.themesData['x_label'];
              this.matrixYLabels = this.themesData['y_label'];;
              if (this.themesData['data'].length > 0){
                this.themesData['data'].map(result=>{
                if (result.x != 0 && result.y != 0){
                  if (!this.common.isEmpty(result['tooltip_data']['competitors_sub_theme_count'])){
                    var product_propensity_grid = {};
                    
                    var product = [];
                    product_propensity_grid['box_type'] = 3;
                    product_propensity_grid['engagment_rating'] = result.x;
                    product_propensity_grid['icp_rating'] = result.y;
                    var productName = "";
                    for (let key in result['tooltip_data']['competitors_sub_theme_count']){
                      var wordData = {};
                      productName = key;
                      wordData['text'] = productName;
                      wordData['size'] = result['tooltip_data']['sub_themes'][key];
                      wordData['custIndex'] = '0';
                      var tooltipStr = ""; 
                      for (let i in result['tooltip_data']['competitors_sub_theme_count'][key]){
                          tooltipStr += i+" : "+result['tooltip_data']['competitors_sub_theme_count'][key][i]+', ';
                      }
                      tooltipStr = tooltipStr.slice(0, -2);
                      wordData['tooltip_data'] = tooltipStr;
                      product.push(wordData);
                      product_propensity_grid['product'] = product;
                    }
                    if (productName != "")
                      this.chartData[productName] = product_propensity_grid;
                    this.chartData['flag'] = "propensity_grid";
                  }
                }
              })
            }
            else{
              console.log("Working in not found");
              this.showThemes = false;
            }
            this.showWordcloudChart = true;
          }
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
        }
        else{
          this.wordCloudImg = [];
          this.createWordCloud(this.wordCloudImg);
          this.showWordCloudD3 = false;
        }
        //get analysis chart data
        if(!this.common.isEmpty(msg.competition_view_data.twitter_analysis)){
          this.showTwitterAnalysis = true;
          this.analysisChartLabels = [];
          this.analysisChartData = [];
          this.tweetsCount = [];
          this.createAnalysisChartData(msg.competition_view_data.twitter_analysis);
          this.createAnalysisBarColors();
          this.createAnlysisChart();
        }
        else{
          if (this.analysisChart) {
            this.analysisChart.destroy();
          }
          this.showTwitterAnalysis = false;
        }
        if (!this.common.isEmpty(msg.competition_view_data.date_range)){
          this.showDateRange = true;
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
              if(!this.common.isEmpty(msg.competition_view_data.selected_filters.theme))
              {
                let index = this.menuArr.indexOf(msg.competition_view_data.selected_filters.theme);
                this.activeMenuArr[index] = true;
              }
            }
          }
          //create filters
          if(!this.common.isEmpty(msg.competition_view_data.multiselect_filters)){
            this.multiSelectFilter = [];
            this.filterType = msg.competition_view_data.multiselect_filters;
          }
          this.createFilters(msg.competition_view_data.filters);
          }
        }
      }
    );
  }
  
  //create filters
  createFilters(data){
    let filters = [];
    if(!this.common.isEmpty(data)){
      let cnt = 0;
      for(let subrow in data) {
        if((!this.common.isEmpty(data[subrow]) || (!this.common.isEmpty(this.selectedFilters[subrow]))) && subrow != 'theme') {
          filters.push(subrow);
          this.multiSelectFilter.push(this.filterType[subrow]);
        }
      }
    }
    this.filterList = Object.assign([], filters);
    this.fitersObj = Object.assign({}, data);
    for(let i=0; i<this.filterList.length; i++){
      this.filterValueList[i] = (this.selectedFilters.hasOwnProperty(this.filterList[i]) && this.selectedFilters[this.filterList[i]]) ? this.selectedFilters[this.filterList[i]] : "";
    }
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
    this.themesData = [];
    this.wordCloudImg = [];
    this.analysisChartLabels = [];
    this.analysisChartData = [];
    this.analysisColors = [];
    this.showLoader = true;
  }

  //set active menu
  setActiveMenu(index){
    this.activeMenuArr.forEach((element,i)=>{
      this.activeMenuArr[i] = (i == index) ? true : false;
    })
    // this.selectedFilters['theme'] = this.menuArr[index];
    this.getData();
  }
  createWordCloud(words){
    var competitorWordCloud = document.getElementById('competitor-word-cloud');
    var wordcloudTooltip = document.getElementsByClassName('wordcloud-tooltip');
    
    competitorWordCloud.innerHTML = "";
    d3Cloud().size([600, 300])
      .words(words)
      .rotate(function() { return ~~(Math.random() * 2) * 90; })
      .font("Impact")
      .fontSize(function(d) { return d.size; })
      .on("end", this.draw)
      .start();
  }

  draw(words) {

    if (words.length > 0){
      var index = words[0].custIndex;
      var tooltipDiv = d3.select("body").append("div") 
                .attr("class", "wordcloud-tooltip");
      
      d3.select("#competitor-word-cloud").append("svg")
          .attr("width", 600)
          .attr("height", 300)
        .append("g")
          .attr("transform", "translate(280,150)")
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
      var ctx = e2.getContext('2d');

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
  
  //for twitter analysis chart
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
    if (!this.stopScroll){
      event.preventDefault();
      if (event.target.offsetHeight + event.target.scrollTop >= event.target.scrollHeight) {
        this.showTwitterLoader = true;
        if(((this.totalCount - (this.offset * this.recordLimit)) > 1) && this.recent_tweets.length < this.totalCount && this.isScroll){
          this.offset++;
          this.getTwitterData();
        }
      }  else {
        this.isScroll = true;
      }
    }
  }
  
  //when filter value changed
  changedMainValue(value, filterValue) {
    
    this.showLoader = true;
    this.offset = 0;
    this.isScroll = false;
    let newSelectedFilters = Object.assign({}, this.selectedFilters)
    this.selectedFilters = {};
    this.setFilterValues();
    this.filterValueList = [];
    this.getData();
  }
  setFilterValues(){
    if(!this.common.isEmpty(this.dashboardData['filters'])) {
      let allFilters = {};
      for(let key in this.dashboardData['filters']){
        if(key != "theme"){
          allFilters[key] = this.dashboardData['filters'][key];
        }
      }
      for(let key in allFilters){
        let keyIndex = this.filterList.indexOf(key)
        if(this.filterValueList[keyIndex]){
          this.selectedFilters[key] = this.filterValueList[keyIndex];
        } else {
            this.selectedFilters[key] = "";
        }
      }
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
    this.offset = 0;
    this.isScroll = false;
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
    var minDate = this.quarterRange[this.minValue];
    var maxDate = this.quarterRange[this.maxValue];
    this.selectedFilters['date_range'] = [minDate,maxDate];
    this.showDateRangeSubmitBtn = false;
    this.getData();
  }
  
  showWordCloud(e){
    var lobData = e.srcElement.innerText;
    if (lobData){
      this.offset = 0;
      this.closeBubbleTooltip();
      var lobArr = lobData.split(':');
      var item = lobArr[0].trim();
      this.selectedFilters['lob'] = item;
      console.log("Selected Filters ",this.selectedFilters);
      this.showClearFilter = true;
      this.getData();
    }
  }
  
  closeBubbleTooltip(){
    var tooltip = document.getElementById('chartjs-tooltip');
    tooltip.remove();
  }
}
