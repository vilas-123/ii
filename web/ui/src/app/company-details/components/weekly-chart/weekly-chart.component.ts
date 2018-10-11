import { map } from 'rxjs/operators';
import { Component, OnInit } from '@angular/core';
import { Chart } from 'chart.js';
import { ViewChild } from '@angular/core';
import { ElementRef } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OnChanges } from '@angular/core';
import { Input } from '@angular/core';

@Component({
  selector: 'app-weekly-chart',
  templateUrl: './weekly-chart.component.html',
  styleUrls: ['./weekly-chart.component.css']
})
export class WeeklyChartComponent implements OnChanges, OnInit {
    @Input() chartData: any;
  chart: Chart ; // This will hold our chart info
  temp_max: any;
  temp_min: any;
  alldates: any;
  weatherDates: any; 
  catList: any = [];
  topicList: any = [];

  selectedOption : any;
  selectedTopic: any;
  filteredOptions:any[] = ['a','b','c','d']
  @ViewChild('myCanvas') canvasRef: ElementRef;
  constructor(private elementRef: ElementRef, private common : CommonServiceService) { }

  ngOnInit() {
    // if (!this.common.isEmpty(this.chartData)) {
    //
    //
    //       this.createCatList(this.chartData);
    // }


  }
  ngOnChanges(){
    // console.log("================iiiiiiiiiiiiiikkkkkkkkk", this.chartData);

    if (!this.common.isEmpty(this.chartData)) {


          this.createCatList(this.chartData);
    }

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
  changedValue(e){
    if (e) {

      this.topicList =this.chartData[e].map(x => x.topic_name);
      this.createLabel(this.chartData[e], this.topicList[0]);
    }

  }
  changedTopicValue(e) {
      if(this.selectedOption && e) {
          this.createLabel(this.chartData[this.selectedOption], e);
      }

  }
  createCatList(data){
      if (!this.common.isEmpty(data)) {
        let list = Object.keys(data);
        let list1 = [];
        for (let i = 0; i < list.length; i++) {
              if (!this.common.isEmpty(data[list[i]])) {
                  list1.push(list[i]);
              }
        }
        this.catList = list1;

        for (let i = 0; i < this.catList.length; i++) {
            if (!this.common.isEmpty(data[this.catList[i]])) {

              this.selectedOption = this.catList[i];
              this.topicList = data[this.catList[i]].map(x => x.topic_name);
              this.createLabel(data[this.catList[i]], this.topicList[0]);
              break;
            }
        }
      }

      // console.log("==============", this.catList, this.topicList);
  }
   dynamicColors () {
            var r = Math.floor(Math.random() * 255);
            var g = Math.floor(Math.random() * 255);
            var b = Math.floor(Math.random() * 255);
            return "rgb(" + r + "," + g + "," + b + ")";
         };

  createLabel(data, topic){
    // console.log("dattatatatata", data);
    let intentList = [];
    this.selectedTopic = topic;
    if (!this.common.isEmpty(data)) {
      for (let i = 0; i < this.topicList.length; i++) {
          if (!this.common.isEmpty(data[i].topic_name == topic)) {
              intentList = data[i].intent_list;
              break;
          }
        }

        let labels = intentList.map(x => { return x.from_date + " to "+ x.to_date});
        let thrd_score =intentList.map(x => { return x.t_score; });
        let fst_score = intentList.map(x => { return x.f_score; });
        // this.createDataset(data, fst_score, thrd_score);
        // console.log("iiiiiiiiiiiiiiiiiiiiiii", this.createDataset(data, fst_score, thrd_score), labels);
        this.chartinIt(this.createDataset(data, fst_score, thrd_score), labels);
    }
  }

  createDataset(data, fst_score, thrd_score){
      let dataSet = [];
      // for (let row of data) {
      let cl = this.dynamicColors();
        dataSet.push({
          label: 'First Score',
          backgroundColor: cl,
          data: fst_score,
          borderColor: cl,
          fill: false,
          pointStyle: 'rectRot'
        });
        cl = this.dynamicColors();
        dataSet.push({
          label: 'Third Score',
          backgroundColor: cl,
          data: thrd_score,
          borderColor: cl,
          fill: false,
          pointStyle: 'rectRot'
        });
      // }
      return dataSet;
  }

 public chartinIt (dataSet, labels) {
   if (this.chart) {
        this.chart.destroy();
   }

    Chart.defaults.global.defaultFontFamily = 'semibold-font';
    Chart.defaults.global.defaultFontSize = 10;

    const el = <HTMLCanvasElement> document.getElementById('myChart');

    var ctx = el.getContext('2d');
    this.chart = new Chart(ctx, {
     type: 'line',
     data: {
       labels: labels,
       datasets: dataSet
     },
     options: {
       responsive: true,
       tooltips: {
         mode: 'index',
         intersect: false,
       },
       layout: {
            padding: {
                left: 20,
                right: 20,
                top: 0,
                bottom: 0
            }
        },
       title: {
         display: false,
         text: 'Dummay Text'
       },
       legend: {
         display: true,
         labels: {
           usePointStyle: false,
           defaultFontSize: 14
         }
       },
       scales: {
         xAxes: [{
           display: true,
            scaleLabel: {
              fontSize: 4
            }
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
