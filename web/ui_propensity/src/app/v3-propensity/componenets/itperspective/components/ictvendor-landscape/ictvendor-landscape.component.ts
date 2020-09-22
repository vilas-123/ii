import { Component, OnInit, OnChanges, SimpleChanges, Input, ElementRef, ViewChild } from '@angular/core';
import { Chart } from 'chart.js';
import 'chartjs-plugin-labels';
import { ChartsModule } from 'ng2-charts';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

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

  constructor(private common: CommonServiceService) { }

  ngOnChanges(changes: SimpleChanges) {
    const currentValue = changes['ictVendorData']['currentValue'];
    const previousValue = changes['ictVendorData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      if (!this.common.isEmpty(this.ictVendorData)){
        this.showIctData =  true;
        this.barChartData = this.ictVendorData['widgets_data'][0]['widget_data'];
        this.tabData = this.ictVendorData['widgets_data'][1]['widget_data'];
        this.vendorDecision = this.ictVendorData['widgets_data'][2]['widget_data'];
        console.log("vendor decision..... ",this.vendorDecision);
      }else{
        this.showIctData = false;
      }
    }
  }
  
  ngOnInit() {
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
            stacked: true,
            ticks:{
              fontColor: '#737373' //#747272
            }, 
            gridLines: { 
              display: false,
            },
            barPercentage: 0.4,
            }],
          yAxes: [{ 
            stacked: true,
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

}
