import {
  Component,
  Input,
  OnInit,
  AfterViewInit,
  ElementRef,
  ViewChild,
  OnDestroy,
} from "@angular/core";
import { CommonServiceService } from "../../../shared/services/common/common-service.service";
import {
  animate,
  state,
  style,
  transition,
  trigger,
  group,
} from "@angular/animations";
import { CompanyDetailsService } from "../../services/company-details.service";
import { CompetitorDashboardService } from "../../../competitor-dashboard/services/competitor-dashboard.service";
import { Chart } from "chart.js";
declare var google: any;
// import Chart from 'chart.js/auto';

import { Subscription } from "rxjs";
@Component({
  selector: "app-job-analytics",
  templateUrl: "./job-analytics.component.html",
  styleUrls: ["./job-analytics.component.css"],
  animations: [
    trigger("openClose", [
      state(
        "open",
        style({
          height: "*",
          opacity: 1,
        })
      ),
      state(
        "closed",
        style({
          height: "0",
          opacity: 0,
        })
      ),
      transition("open => closed", [
        group([
          animate(
            "600ms ease-in-out",
            style({
              height: "0",
            })
          ),
          animate(
            "400ms ease-in-out",
            style({
              opacity: "0",
            })
          ),
        ]),
      ]),
      transition("closed => open", [
        group([
          animate(
            "600ms ease-in-out",
            style({
              height: "*",
            })
          ),
          animate(
            "800ms ease-in-out",
            style({
              opacity: "1",
            })
          ),
        ]),
      ]),
    ]),
  ],
})
export class JobAnalyticsComponent implements OnInit, AfterViewInit, OnDestroy {
  @Input() CompetitorName: string;
  topFilterValueChange: string;
  showLoader: boolean = true;
  CxoDetails: any[] = [];
  noData: boolean = false;
  jobStatTableData: any[] = [];
  jobLocationData: any[] = [];
  jobOccupationData: any[] = [];
  themeData: any[] = [];
  TabularData: any[] = [];
  TabularData2: any;
  TabularData1: any;
  TabularData3: any;
  TabularData4: any;
  chart: Chart;
  displayMode: string = "chart";
  displayMode1: string = "grid";
  displayMode2: string;
  displayMode3: string = "grid1";
  flag: boolean = true;
  jobGeoLocationData: any = [];
  public map_ChartData = [
    ["Country", "Popularity"],
    ["Germany", 200],
    ["United States", 300],
    ["Brazil", 400],
    ["Canada", 500],
    ["France", 600],
    ["RU", 700],
  ];
  public map_ChartOptions = {};
  jobAnalyticsResponse: any;

  getAnalysisDataSubscription: Subscription;
  @Input() content: string;
  @Input() limit: number;
  @Input() completeWords: boolean;

  isContentToggled: boolean;
  nonEditedContent: string;
  @ViewChild("comboChart") comboChart: ElementRef;
  // @ViewChild('myCanvas') canvasRef: ElementRef;
  constructor(
    public common: CommonServiceService,
    private companyDetailsService: CompanyDetailsService,
    private competitorDashboardService: CompetitorDashboardService
  ) {
    // Chart.register(...registerables);
  }

  ngAfterViewInit(): void { 
    this.getJobAnalyticsData();  
    this.onDisplayModeChange2('map');
  }

  ngOnInit(): void {
    //this.getTabDetails();

    this.nonEditedContent = this.content;
    this.content = this.formatContent(this.content);
    // this.getJobAnalyticsData();  

  }

  drawRegionsMap() { 
    let mapData = JSON.parse(sessionStorage.getItem("mapData"));
    // console.log("** map Data in draw--", mapData);
    if (google) {
      var data = google.visualization.arrayToDataTable(mapData);

      var options = {};

      var chart = new google.visualization.GeoChart(
        document.getElementById("regions_div")
      );

      chart.draw(data, options);
    }
  }

  createChart(chartData) {
    let ctx: any = this.comboChart.nativeElement.getContext("2d");
    const lineCanvasEle: any = document.getElementById("line_chart");
    let chartObject: Chart;
    chartObject = new Chart(ctx, {
      type: "bar",
      data: {
        labels: chartData.Date,
        datasets: [
          {
            data: chartData.Closed,
            type: "bar",
            label: "Closed",
            backgroundColor: "#57CF64",
          },
          {
            data: chartData.Posted,
            type: "bar",
            label: "Posted",
            backgroundColor: "#4670B8",
          },
          {
            data: chartData.Active,
            type: "line",
            label: "Active",
            borderColor: "yellow",
          },
          //{ data: [1500,1600,200,50,250,1000,450,2000,4500,1500,400,4500,4200] ,type:'line', label: 'Active', borderColor: '#00DEA5' },
        ],
      },
      options: {
        // responsive: true,
        scales: {
          yAxes: [
            {
              scaleLabel: {
                display: true,
                labelString: "No Of Posted/Closed Job",
              },
            },
            // {beginAtZero: true,
            //   position: 'right',
            //   scaleLabel: {
            //     // display: true,
            //     labelString: 'Tesging'
            //   }
            // }
          ],

          // percentage: {
          //   beginAtZero: true,
          //   position: 'right',
          //   title: {
          //     display: true,

          //     text: "testing"
          //   }
          // }
        },
        plugins: {
          labels: {
            render: () => {},
          },
        },
      },
    });
    // console.log("******* chart object is --", chartObject);
    this.chart = chartObject;
  }

  toggleContent() {
    this.isContentToggled = !this.isContentToggled;
    this.content = this.isContentToggled
      ? this.nonEditedContent
      : this.formatContent(this.content);
  }

  formatContent(content :string) {
    if (this.completeWords) {
      this.limit = content.substr(0, this.limit).lastIndexOf(" ");
    }
    return `${content.substr (0, this.limit)}...`;
  }
ddss:boolean=true;
  buildThemeData(data) {
    // console.log("** theme raw data is --", tempObj);
    // let index = 0;
    data["Name"].forEach((item, index) => {
      let tempObj = {
        Name: data["Name"][index],
        "Growth": data["Growth"][index],
        "CurrentVsPreviousMonth": data["CurrentVsPreviousMonth"][index],
      };
      console.log("** theme raw data is --", tempObj.CurrentVsPreviousMonth.length);
     if(tempObj.CurrentVsPreviousMonth.length!=0){

this.ddss=false; 
      this.themeData.push(tempObj);

     }else{
      this.ddss=true; 
     }
    });
    this.flag = false;
  }
tttttr:boolean=true;
  buildJobStatData(data) {
    // console.log("** job stat data --", data);
    // let index = 0;
    data["Active"].forEach((item, index) => {
      let tempObj = {
        Active: data["Active"][index],
        Closed: data["Closed"][index],
        Posted: data["Posted"][index],
        Date: data["Date"][index],
      };
      // index++;
      if(tempObj.Active.length!=0){
        this.tttttr=false;
      this.jobStatTableData.push(tempObj);
      }else{
        this.tttttr=true;
      }
    });

    // for(let obj in data) {

    // }

    // console.log("**** theme data --", this.themeData);
  }
  mapsData:boolean=true;
  buildGeoLocationData(data) {
    // console.log("*** jobGeoMap xdata-", JSON.stringify(data));
    this.displayMode2 = "map";

    let headerData = ["Region", "Count", "Percentage"];
    data["Region"].forEach((item, index) => {
      let tempArr = [];
      tempArr.push(data["Region"][index]);
      tempArr.push(data["Count"][index]);
      tempArr.push(data["Percentage"][index]); 
      this.jobGeoLocationData.push(tempArr);
    });
     console.log("*** jobGeoMap data-", JSON.stringify(this.jobGeoLocationData));
      this.jobGeoLocationData.unshift(headerData);
      this.common.setGeoMapData(this.jobGeoLocationData);
      sessionStorage.setItem("mapData", JSON.stringify(this.jobGeoLocationData)); 
      google.charts.load("current", {
        packages: ["geochart"],
      });
      if(this.jobAnalyticsResponse.joblocation.Count.length!=0){ 
        this.mapsData=false;
        google.charts.setOnLoadCallback(this.drawRegionsMap);
      }else{
        this.mapsData=true;
      }
   
    
  }
  ddeess:boolean=true;
  buildJobLocationData(data) {
    // console.log("** job Location data --", data);
    // let index = 0;
    data["Region"].forEach((item, index) => {
      let tempObj = {
        Region: data["Region"][index],
        Count: data["Count"][index],
        Percentage: data["Percentage"][index],
      };
      if(tempObj.Count.length!=0){
        this.ddeess=false;
      this.jobLocationData.push(tempObj);
      }else{
        this.ddeess=true;
      }
    });
    this.flag = false;
  }
  eses:boolean=true;
  buildOccupationData(data) {
    // console.log("** Occupation data --", data);
    // let index = 0;
    data["Name"].forEach((item, index) => {
      let tempObj = {
        Name: data["Name"][index],
        "Growth": data["Growth"][index],
        "CurrentVsPreviousMonth": data["CurrentVsPreviousMonth"][index],
      };
      // index++;
      if(tempObj.CurrentVsPreviousMonth.length!=0){
        this.eses=false;
      this.jobOccupationData.push(tempObj);
      }else{
        this.eses=true;
      }
    });
    this.flag = false;
  }

  onDisplayModeChange(mode) {
    this.displayMode = mode;
    if (this.displayMode == "chart") {
      setTimeout(() => {
        this.createChart(this.jobAnalyticsResponse.jobstat);
      });
    }
    // this.getJobAnalyticsData();
  }
  onDisplayModeChange1(mode) {
    this.displayMode1 = mode;
    if (this.displayMode1 == "grid" && this.flag == true) {
      setTimeout(() => {
        this.buildThemeData(this.jobAnalyticsResponse.themes);
      });
    }
  }
  onDisplayModeChange2(mode) { 
    this.displayMode2 = mode;
    if (this.displayMode2 == "map") {
      this.jobGeoLocationData = [];
     if (this.jobAnalyticsResponse.joblocation.length!=0){
      setTimeout(() => {
        this.buildGeoLocationData(this.jobAnalyticsResponse.joblocation);
      });
    }
    }
  }
  onDisplayModeChange3(mode) {
    this.displayMode3 = mode;
    if (this.displayMode3 == "grid1" && this.flag == true) {
      setTimeout(() => {
        this.buildOccupationData(this.jobAnalyticsResponse.occupation);
      });
    }
  }

  getJobAnalyticsData() { 
   

    var analyticsData = {
      company_name: this.CompetitorName,
    };
    this.competitorDashboardService.sendJobAnalyticsData(analyticsData);
    if (this.getAnalysisDataSubscription) {
      this.getAnalysisDataSubscription.unsubscribe();
    }

    this.getAnalysisDataSubscription = this.competitorDashboardService
      .getJobAnalyticsData()
      .subscribe((msg: any) => {
        this.jobAnalyticsResponse = msg;
        this.createChart(this.jobAnalyticsResponse.jobstat);
        // this.drawRegionsMap();
         
        console.log(this.jobAnalyticsResponse.joblocation.Count.length);
        this.buildThemeData(this.jobAnalyticsResponse.themes);
        this.buildJobStatData(this.jobAnalyticsResponse.jobstat);
        this.buildJobLocationData(this.jobAnalyticsResponse.joblocation);
        setTimeout(() => {
          this.buildGeoLocationData(this.jobAnalyticsResponse.joblocation);
        });

        this.buildOccupationData(this.jobAnalyticsResponse.occupation);

       
        // }
        // else {
        //   this.noData = true;
        //   console.error('Unable to fetch data!');
        // }
      });
  }

  ngOnDestroy() {
    sessionStorage.removeItem("mapData");
  }
}
