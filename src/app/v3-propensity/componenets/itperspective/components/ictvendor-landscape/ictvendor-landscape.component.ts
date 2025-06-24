import { Component, OnInit, OnChanges, SimpleChanges, Input, ElementRef, ViewChild } from '@angular/core';
import { Chart } from 'chart.js';
import 'chartjs-plugin-labels';
import { ChartsModule } from 'ng2-charts';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';

@Component({
  selector: 'app-ictvendor-landscape',
  templateUrl: './ictvendor-landscape.component.html',
  styleUrls: ['./ictvendor-landscape.component.css']
})
export class ICTVendorLandscapeComponent implements OnInit, OnChanges {

  barChart:any;
  @Input() ictVendorData: any;
  barChartData: any = [];
  tabData: any = [];
  showIctData: boolean = true;
  vendorDecision: any = [];
  @ViewChild('childComponent') childComponent: ElementRef;

  sectionName: any; //prerana 30-10-2020
  subSectionName: any; //prerana 30-10-2020
  widgetName: any; // prerana 30-10-2020
  localData: any; //prerana 30-10-2020
  interval: any; //prerana 30-10-2020

  constructor(private common: CommonServiceService, private v3propensityService : V3PropensityService) { }

  ngOnChanges(changes: SimpleChanges) {
    const currentValue = changes['ictVendorData']['currentValue'];
    const previousValue = changes['ictVendorData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      if (!this.common.isEmpty(this.ictVendorData)){
        this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
        this.subSectionName = "ICT Vendor Landscape";
        this.showIctData =  true;
        this.widgetName = this.ictVendorData['widgets_data'][0]['widget_data']['widget_name']; // prerana 30-10-2020
        this.barChartData = this.ictVendorData['widgets_data'][0]['widget_data'];
        this.tabData = this.ictVendorData['widgets_data'][1]['widget_data'];
        this.vendorDecision = this.ictVendorData['widgets_data'][2]['widget_data'];
        console.log("vendor decision..... ",this.vendorDecision);

        // this.sendTrackData(); //prerana 30-10-2020
      }else{
        this.showIctData = false;
      }
    }
  }

  //prerana 30-10-2020
  sendTrackData(widget="", key=""){
    let wid = (widget) ? widget : this.widgetName;
    let filters = [];
    if(key)
      filters.push(key);
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "IT Perspective", this.subSectionName, wid, filters);
  }
  
  ngOnInit() {
    this.sectionName = "IT Perspective";
    this.subSectionName = "ICT Vendor Landscape";
  }

  ngAfterViewInit(){
    if (!this.common.isEmpty(this.ictVendorData)){
      this.barChartData = this.ictVendorData['widgets_data'][0]['widget_data'];
      if (this.barChartData.length > 0){
        this.createBarChart(this.barChartData);
      }
    }
  }
  
  createBarChart(addressableData){
    
    if (this.barChart) {
      this.barChart.destroy();
    }

    // const e2 = <HTMLCanvasElement> document.getElementById('bar-chart');
    // var ctx = e2.getContext('2d');
    var ctx = this.childComponent.nativeElement.getContext("2d");
    
    //twitterAnalysisChart
    
    let addressable_budget = []
    let ict_budget = []
    let labels = []

    addressableData.map(res=>{
        labels.push(res['lob']);
        ict_budget.push(res['ict_budget']);
        if (res['addressable_budget'] == "")
        res['addressable_budget'] = 0;
        addressable_budget.push(res['addressable_budget']);

    })

   
    this.barChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [
        {
            label: 'Addressable Budget',
            data: addressable_budget,
						backgroundColor: "#737373", //#C4C4C4
        },
        {
          label: 'ICT Budget',
          data: ict_budget,
          backgroundColor: "#000000", //#5B5A5A
        }
      ]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
     		animation: {
          duration: 10,
        },
        tooltips: {
					mode: 'label',
          callbacks: {
          label: function(tooltipItem, data) { 
            return data.datasets[tooltipItem.datasetIndex].label + ": " + tooltipItem.yLabel;
          }
          }
         },
        scales: {
          xAxes: [{ 
            stacked: false,
            ticks:{
              fontColor: '#737373' //#747272
            }, 
            gridLines: { 
              display: false,
            },
            barPercentage: 1,
            }],
          yAxes: [{ 
            stacked: false,
            ticks:{
              fontColor: '#737373', //#747272
              padding: 10
            },
            gridLines: { 
              display: true,
              // borderDash: [4, 2],
              // color: '#fff',
              drawBorder: false,
              zeroLineColor: '#000000',
              // zeroLineBorderDash: [4,2],
              // borderDashOffset: 10   
            }
          },
            
          ],
        }, // scales
        legend: {
          display: true,
          labels:{
            fontColor: '#737373' //#747272
          }
        },
        plugins: {
          labels: {
            render: () => {}
          }
        }
    }
    });

    

  }
  onImgError(event) { 
    event.target.src = 'assets/images/v3/ict_mobility_lob.png';
  }
}
