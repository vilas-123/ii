import { Component, OnInit } from '@angular/core';
import { Chart } from 'chart.js';
import { CompetitorDashboardService } from '../../services/competitor-dashboard.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-competitor-dashboard',
  templateUrl: './competitor-dashboard.component.html',
  styleUrls: ['./competitor-dashboard.component.css']
})
export class CompetitorDashboardComponent implements OnInit {

  lineChart: Chart;
  analysisChart: Chart;
  menuArr = [];
  activeMenuArr = [true, false, false, false, false];
  getDataSubscription : Subscription;
  getTwitterDataSubscription: Subscription;
  showLoader = true;
  wordCloudImg = "";
  recent_tweets = [];
  analysisChartLabels = [];
  analysisChartData = [];
  analysisColors = [];
  selectedFilters = {};

  //variables for filters
  filterList: any = [];
  filterValueList: any = [];
  fitersObj: any = {};
  dashboardData = {};
  showClearFilter = false;
  filtericon:string;

  //variables for scroll twitter
  totalCount = 100;
  offset= 1;
  recordLimit = 5;
  showTwitterLoader = false;
  imgBasePath = "http://192.168.1.155:7054/";

  constructor(private competitorDashboardService: CompetitorDashboardService, public common : CommonServiceService) { }

  ngOnInit() {
    this.filtericon = 'assets/images/filter-icon.svg';
    this.emptyData();

    this.getData();
    this.createChart();
  }

  //get twitter data after scroll
  getTwitterData(){
    this.competitorDashboardService.sendTwitterRequest({'filters': this.selectedFilters, 'offset': this.offset});

    if(this.getTwitterDataSubscription){
      this.getTwitterDataSubscription.unsubscribe();
    }

    this.getTwitterDataSubscription = this.competitorDashboardService.getTwitterData().subscribe(
      (msg: any)  => {
        console.log("jkdsssssssssssss111111111111111", msg);
        this.showTwitterLoader = false;

        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){
          //get recent tweets
          if(!this.common.isEmpty(msg.competition_view_data.tweets)){
            // this.recent_tweets = msg.competition_view_data.tweets;
            for(let i=0; i< msg.competition_view_data.tweets.length; i++){
              this.recent_tweets.push(msg.competition_view_data.tweets[i]);
            }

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
            this.recent_tweets = msg.competition_view_data.tweets;
          }

          //get total number of tweets
          if(msg.competition_view_data.hasOwnProperty('total_tweets')){
            this.totalCount = msg.competition_view_data.total_tweets;
          }

          //get wordcloud img
          if(!this.common.isEmpty(msg.competition_view_data.wordcloud)){
            this.wordCloudImg = msg.competition_view_data.wordcloud;
          }

          //get analysis chart data
          if(!this.common.isEmpty(msg.competition_view_data.twitter_analysis)){
            this.createAnalysisChartData(msg.competition_view_data.twitter_analysis);
            this.createAnalysisBarColors();
            this.createAnlysisChart();
          }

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
        if(!this.common.isEmpty(data[subrow]) && subrow != 'theme') {
          filters.push(subrow);
        }

      }
    }

    this.filterList = Object.assign([], filters);
    // this.filterValueList = Object.assign([], filters);
    this.fitersObj = Object.assign({}, data);

      for(let i=0; i<this.filterList.length; i++){
        this.filterValueList[i] = (this.selectedFilters.hasOwnProperty(this.filterList[i]) && this.selectedFilters[this.filterList[i]]) ? this.selectedFilters[this.filterList[i]] : "";
      }


  }

  //create analysis chart data
  createAnalysisChartData(data){
    for(let key in data){
      let newKey = key.replace('_', ' ');
      this.analysisChartLabels.push(newKey);
      this.analysisChartData.push(Math.round(data[key]*100));
    }
  }

  //create analysis chart colors
  createAnalysisBarColors(){
    for (let i = 0; i < this.analysisChartData.length; i++) {
      this.generateColorsArr();
    }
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
    this.wordCloudImg = "";
    this.analysisChartLabels = [];
    this.analysisChartData = [];
    this.analysisColors = [];
    this.selectedFilters = {};
    this.dashboardData = {};
    this.showLoader = true;
  }

  //set active menu
  setActiveMenu(index){
    this.activeMenuArr.forEach((element,i)=>{
      this.activeMenuArr[i] = (i == index) ? true : false;
    })
    this.selectedFilters['theme'] = this.menuArr[index];
    this.getData();
  }

  //create chart
  createChart(){
    // let data = [
    //   {
    //     count: 0,
    //     x: 1,
    //     y: 10
    //   },
    //   {
    //     count: 10,
    //     x: 2,
    //     y: 50
    //   },
    //   {
    //     count: 5,
    //     x: 3,
    //     y: 25
    //   },
    //   {
    //     count: 2,
    //     x: 4,
    //     y: 70
    //   },
    //   {
    //     count: 1,
    //     x: 5,
    //     y: 40
    //   }
    // ];

    let data = {
  datasets: [{
        label: 'John',
        data: [
          {
            x: 3,
            y: 7,
            r: 10
          }
        ],
        backgroundColor:"#ff6384",
      },
      {
        label: 'Paul',
          data: [
            {
              x: 6,
              y: 2,
              r: 10
            }
          ],
          backgroundColor:"#ff6384",
      },
      {
        label: 'George',
          data: [
            {
              x: 2,
              y: 6,
              r: 10
            }
          ],
          backgroundColor:"#ff6384",
      },
      {
        label: 'Ringo',
          data: [
            {
              x: 5,
              y: 3,
              r: 10
            }
          ],
          backgroundColor:"#ff6384",
      },
      {
        label: 'John',
          data: [
            {
              x: 2,
              y: 1,
              r: 10
            }
          ],
          backgroundColor:"#ff6384",
      },
      {
        label: 'George',
          data: [
            {
              x: 1,
              y: 3,
              r: 10
            }
          ],
          backgroundColor:"#ff6384",
      },
      {
        label: 'Ringo',
          data: [
            {
              x: 1,
              y: 1,
              r: 10
            }
          ],
          backgroundColor:"#ff6384",
      },
      {
        label: 'George',
          data: [
            {
              x: 1,
              y: 2,
              r: 10
            }
          ],
          backgroundColor:"#ff6384",
  }]
};


    let x_labels = ["match1", "match2", "match3", "match4", "match5"];
    let y_labels = ["team1", "team2", "team3", "team4", "team5", "team6", "team7", "team8"];

    // let pointIndexArr = this.createIndex(data);


    let divId = 'first_chart';
    let chartObject : Chart;

    if (this.lineChart) {
      this.lineChart.destroy();
    }

    Chart.defaults.global.defaultFontFamily = 'semibold-font';
    Chart.defaults.global.defaultFontSize = 10;

    const el = <HTMLCanvasElement> document.getElementById(divId);

    var ctx = el.getContext('2d');
    chartObject = new Chart(ctx, {
      type: 'bubble',
      // data: {
      //   labels: x_labels,
      //   datasets: [
      //     {
      //       label: "TeamA Score",
      //       data: [1, 5, 2, 7, 4],
      //       pointRadius: 0,
      //       backgroundColor: ["blue", "red", "yellow", "pink", "grey"],
      //       pointBorderColor: ["blue", "red", "yellow", "pink", "grey"],
      //       borderColor: "grey",
      //       borderWidth: 0.5,
      //       fill: false,
      //       lineTension: 0,
      //     }
      //   ]
      //   datasets: bubbleChartData
      // },
      data: data,
      options: {
        legend: {
          onClick: function(event, legendItem) {},
          labels : {
            boxWidth: 10,
          }
        },
        layout: {
          padding: {
              right: 10
          }
        },
        responsive: true,
        maintainAspectRatio: false,
      }
    });

    this.lineChart = chartObject;
  }

  //for twitter analysis chart
  createAnlysisChart(){
    let divId = 'analysis_chart';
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
                max: 100
            }
          }]
        },
        layout: {
          padding: {
              left: 10,
              bottom: 10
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
                var label = dataset.data[i] + "%";
                ctx.fillText(label, left+5, model.y + 8);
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
    event.preventDefault();
    if (event.target.offsetHeight + event.target.scrollTop >= event.target.scrollHeight) {
      // console.log("end");
      this.showTwitterLoader = true;
      if(((this.totalCount - (this.offset * this.recordLimit)) > 1) && this.recent_tweets.length < this.totalCount){
        this.getTwitterData();
        this.offset++;
      }
    }  else {
      // console.log("not end");
    }
  }

  //when filter value changed
  changedMainValue(value, filterValue) {
    this.showLoader = true;
    let newSelectedFilters = Object.assign({}, this.selectedFilters)
    let theme = newSelectedFilters['theme'];
    this.selectedFilters = {};
    this.setFilterValues();
    this.selectedFilters['theme'] = theme;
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
    let theme = this.selectedFilters['theme'];

    this.selectedFilters = {};

    //clear all filter values
    for(let i=0; i< this.filterList.length; i++){
      this.filterValueList[i] = "";
    }

    this.selectedFilters['theme'] = theme;
    this.showClearFilter = false;
    this.showLoader = true;
    this.getData();

  }

}
