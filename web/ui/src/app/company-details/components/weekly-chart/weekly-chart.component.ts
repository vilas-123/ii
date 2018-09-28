import { map } from 'rxjs/operators';
import { Component, OnInit } from '@angular/core';
import { Chart } from 'chart.js';
import { ViewChild } from '@angular/core';
import { ElementRef } from '@angular/core';

@Component({
  selector: 'app-weekly-chart',
  templateUrl: './weekly-chart.component.html',
  styleUrls: ['./weekly-chart.component.css']
})
export class WeeklyChartComponent implements OnInit {
  chart = []; // This will hold our chart info
  temp_max: any;
  temp_min: any;
  alldates: any;
  weatherDates: any;
  @ViewChild('myCanvas') canvasRef: ElementRef;
  constructor(private elementRef: ElementRef) { }

  ngOnInit() {

    this.chartinIt();


    // this.ApiData.dailyForecast()
    //   .subscribe((res) => {
    //
    //     // console.log('daly', res);
    //     this.temp_max = res['list'].map(res => res.main.temp_max);
    //     this.temp_min = res['list'].map(res => res.main.temp_min);
    //     this.alldates = res['list'].map(res => res.dt);
    //
    //     this.weatherDates = [];
    //     this.alldates.forEach(res => {
    //       let jsdate = new Date(res * 1000);
    //       this.weatherDates.push(jsdate.toLocaleTimeString('en', { year: 'numeric', month: 'short', day: 'numeric' }));
    //     });
    //     this.chartinIt(this.weatherDates, this.temp_max, this.temp_min);
    //
    //   });

      // this.ApiData.getRecentDevelopmentData().subscribe(
      //   ( data ) => {
      //     console.log('getRecentDevelopmentData', data);
      //     console.log('code data', data['recent_development_data']['company_data']['data']['news of the week'].map( res => console.log(res)));
      //   }
      // );



  }


  public isEmpty(object) {
    // check empty array
    if(object instanceof Array){
      return object.length > 0 ? false : true;
    } else if(object instanceof Object){ //check empty object
      if(Object.keys(object).length){
        return false;
      } else {
        return true;
      }
    } else {
      return true;
    }
  }

 public chartinIt () {


    Chart.defaults.global.defaultFontFamily = 'semibold-font';
    Chart.defaults.global.defaultFontSize = 10;

    const el = <HTMLCanvasElement> document.getElementById('myChart');

    var ctx = el.getContext('2d');
    this.chart = new Chart(ctx, {
     type: 'line',
     data: {
       labels: ['jan 20,2017','jan 21,2017','jan 24,2017','jan 26,2017','jan 28,2017','jan 29,2017'],
       datasets: [
         {
           label: 'Temp Max',
           backgroundColor: '#3cba9f',
           data: ['264.946','272.597','260.15','282.597','278.15','282.597'],
           borderColor: '#3cba9f',
           fill: false,
           pointStyle: 'rectRot'
         },
         {
           label: 'Temp Min',
           backgroundColor: '#ffcc00',
           data: ['279.946','282.597','278.15','282.597','278.15','282.597'],
           borderColor: '#ffcc00',
           fill: false
         },
         {
          label: 'New Temp',
          backgroundColor: '#e95180',
          data: ['260.946','272.597','279.15','260.946','272.597','279.15'],
          borderColor: '#e95180',
          fill: false
        }
       ]
     },
     options: {
       responsive: true,
       tooltips: {
         mode: 'index',
         intersect: false,
       },
       title: {
         display: false,
         text: 'Dummay Text'
       },
       legend: {
         display: true,
         labels: {
           usePointStyle: false
         }
       },
       scales: {
         xAxes: [{
           display: true
         }],
         yAxes: [{
           display: true,
           scaleLabel: {
             display: true,
             labelString: 'Engagement Point'
           }
           // ticks: {
           //   min: 0,
           //   max: 100,
           //   stepSize: 10
           // }
         }],
       }
     }
   });

 }

}
