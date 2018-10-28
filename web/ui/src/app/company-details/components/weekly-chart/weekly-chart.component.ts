import { map } from 'rxjs/operators';
import { Component, OnInit } from '@angular/core';
import { Chart } from 'chart.js';
import { ViewChild } from '@angular/core';
import { ElementRef } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OnChanges } from '@angular/core';
import { Input, Output, EventEmitter } from '@angular/core';

@Component({
  selector: 'app-weekly-chart',
  templateUrl: './weekly-chart.component.html',
  styleUrls: ['./weekly-chart.component.css']
})
export class WeeklyChartComponent implements OnChanges, OnInit {
  thirdChart: Chart;
  @Input() chartData: any;
  @Output() valueChange = new EventEmitter();
  @Output() hottipChange = new EventEmitter();
  chart: Chart ; // This will hold our chart info
  temp_max: any;
  temp_min: any;
  alldates: any;
  weatherDates: any;
  catList: any = [];
  mainCatList: any = [];
  topicList: any = [];
  legends: any = [];
  selectedOption : any;
  selectedTopic: any;
  menuClasses: any = {};
  topicClasses: any = {};
  catCount: any = {};
  mainCatCount: any = {};
  dynamicColosrArr:any[] = [];
  recommendationData = {};

  @ViewChild('myCanvas') canvasRef: ElementRef;
  constructor(private elementRef: ElementRef, private common : CommonServiceService) { }

  ngOnInit() {

  }

  ngOnChanges(){
    if (!this.common.isEmpty(this.chartData)) {
      this.createMainList(this.chartData);

      this.recommendationData ={};
      this.recommendationData['opportunity_id'] = this.chartData.opportunity_id;
      this.recommendationData['widget_key'] = "blended_intent";
      this.recommendationData['recommendations'] = this.chartData.analyst_recommendations;

    }
    // console.log('topicClasses',this.topicClasses);
  }

  createMainList(data, type=''){
    var list = Object.keys(data);
    let list1 = [];
    let listCount ={};
    let cnt = 0;
    for (let i = 0; i < list.length; i++) {
      if (!this.common.isEmpty(data[list[i]]) && (list[i] !== 'analyst_recommendations') && (list[i] !== 'opportunity_id')) {
        list1.push(list[i]);
        cnt ++;
      }
    }

    this.mainCatList = list1;

    if (!this.common.isEmpty(data)) {
      for (let i = 0; i < this.mainCatList.length; i++) {
          if (!this.common.isEmpty(data[this.mainCatList[i]])) {
            if(type) {
              if(this.mainCatList[i] == type) {
                  this.selectedOption = this.mainCatList[i];
                  this.createCatList(data[this.mainCatList[i]]);
              }
            } else {
                this.selectedOption = this.mainCatList[i];
              this.createCatList(data[this.mainCatList[i]]);
              break;
            }

          }
      }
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

  changedMainValue(e) {
      if(e){
          // need to add call here
          this.createMainList(this.chartData, e)
      }
  }

  changedValue(e, index,parenttab,childtab){
    if (this.selectedOption && e) {
      let data = this.chartData[this.selectedOption];
      console.log("before ======", this.topicList);

      this.topicList = data[e].map(x => x.topic_name);
      console.log("after ======", data[e]);
      this.legends = this.topicList;
      this.changeClasses(index);
      this.createLabel(data[e], this.topicList[0]);
    }
  }

  changeClasses(index){
      for (let key in this.menuClasses) {
            if(key == index) {
                this.menuClasses[key] = ["item active"];
            } else {
              this.menuClasses[key] = ["item"];
            }
      }
      console.log('menuClasses',this.menuClasses);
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
        let listCount ={};
        let cnt = 0;
        for (let i = 0; i < list.length; i++) {
            list1.push(list[i]);
            listCount[cnt] = data[list[i]].length;
            this.menuClasses[cnt] = ["item"];
            cnt ++;
        }
        this.catList = list1;
        this.catCount = listCount;

        for (let i = 0; i < this.catList.length; i++) {
            if (!this.common.isEmpty(data[this.catList[i]])) {
              this.menuClasses[i].push("active");
              this.topicList = data[this.catList[i]].map(x => x.topic_name);
              this.legends = this.topicList;
              this.createLabel(data[this.catList[i]], this.topicList[0]);
              break;
            }
        }
      }

      // console.log("==============", this.catList, this.topicList);
  }

  dynamicColors () {
    var r = Math.floor(Math.random() * 256);
    var g = Math.floor(Math.random() * 256);
    var b = Math.floor(Math.random() * 256);
    return "rgb(" + r + "," + g + "," + b + ",0.8)";
  };



  generateColorsArr(){
    let color = this.dynamicColors();
    if(this.dynamicColosrArr.indexOf(color) === -1){
      this.dynamicColosrArr.push(color);
      // console.log('color ====',color)
      return;
    }else{
      this.generateColorsArr();
    }
  }



  createLabel(data, topic){
    // console.log("dattatatatata", data);
    let intentList = [];
    this.selectedTopic = topic;
    let dataSetFirst = [];
    let dataSetThird = [];
    let labels = [];
    if (!this.common.isEmpty(data)) {
      for (let i = 0; i < this.topicList.length; i++) {
              // to generate color
              this.generateColorsArr();
              /////////////////////
              intentList = data[i].intent_list;
              labels = intentList.map(x => { return x.from_date });
              let thrd_score =intentList.map(x => { return x.t_score; });
              let fst_score = intentList.map(x => { return x.f_score; });
              let flag = false;
                this.topicClasses[i] = {
                  // border:  '1px solid ' +this.dynamicColosrArr[i],
                  // background: 'repeating-linear-gradient(#fff 0%, #fff 6%,'+this.dynamicColosrArr[i]+' 280%)',
                  // 'box-shadow': '2px 2px 4px rgba(0, 0, 0,0.2)'
                  'text-decoration': 'none'
              }
              let tDataFirst = this.createDataset(data, fst_score, this.topicList[i],this.dynamicColosrArr[i],flag);
              let tDataThird = this.createDataset(data, thrd_score, this.topicList[i],this.dynamicColosrArr[i],flag);
              dataSetFirst.push(tDataFirst);
              dataSetThird.push(tDataThird);
        }
        // create chart fom first Score
        if(!this.common.isEmpty(dataSetFirst)) {
          this.chartinIt(dataSetFirst, labels, 'Relative intrest on Tata Communications website');
        }
        if(!this.common.isEmpty(dataSetThird)) {
          this.chartinIt(dataSetThird, labels, 'Relative intrest on Third Party website');
        }
    }
  }

  createDataset(data, fst_score, type,color,flag){
    let dataSet = {};
        dataSet = {
        label: type,
        backgroundColor: color,
        data: fst_score,
        borderColor: color,
        hidden: flag,
        fill: false
      };
      // console.log(dataSet);

    return dataSet;
  }

  getTopicClass(index){
    return  this.topicClasses[index];
  }

  legendAction(index){

      if (!this.chart || !this.thirdChart) {
          return;
      }
      if(this.topicClasses[index]['text-decoration'] != 'line-through'){
        this.topicClasses[index] = {
          // border: '1px solid rgba(145, 145, 145, 0.66)',
          // background: 'transparent',
          // 'box-shadow': '0px 0px 0px rgba(0, 0, 0,0.2)'
          'text-decoration': 'line-through'
        };
      }else{
        this.topicClasses[index] = {
          // border: '1px solid '+this.dynamicColosrArr[index],
          // background: 'repeating-linear-gradient(#fff 0%, #fff 6%,'+this.dynamicColosrArr[index]+' 280%)',
          // 'box-shadow': '2px 2px 4px rgba(0, 0, 0,0.2)'
          'text-decoration': 'none'
        };
      }
      let data = this.chart.data;
      this.updateChartDatasetItem(this.chart, index);
      // this.chart.update();
      // update third chart
      data = this.thirdChart.data;
      this.updateChartDatasetItem(this.thirdChart, index);
      // this.thirdChart.update();
  }

   updateChartDatasetItem(ci, elementIndex) {
    var meta = ci.getDatasetMeta(elementIndex);
    if (meta.dataset) {
        meta.hidden = meta.hidden === null ? !ci.data.datasets[elementIndex].hidden : null;
    }
    else {
        meta.data[elementIndex].hidden = !meta.data[elementIndex].hidden;
    }
    ci.update();
}

 public chartinIt (dataSet, labels, type) {
   let divId = "";
   let chartObject: Chart;

   Chart.defaults.global.pointHitDetectionRadius = 1;


   if(type == 'Relative intrest on Tata Communications website') {
      divId = 'first_chart';
      if (this.chart) {
           this.chart.destroy();
      }
   } else {
     divId = 'third_chart';
     if (this.thirdChart) {
          this.thirdChart.destroy();
     }
   }

    Chart.defaults.global.defaultFontFamily = 'semibold-font';
    Chart.defaults.global.defaultFontSize = 10;

    const el = <HTMLCanvasElement> document.getElementById(divId);

    var ctx = el.getContext('2d');
    chartObject = new Chart(ctx, {
     type: 'line',
     data: {
       labels: labels,
       datasets: dataSet
     },
     options: {
       responsive: true,
       tooltips: {
        mode: 'point',
         enabled: true,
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
         display: false,
         labels: {
           usePointStyle: false,
           defaultFontSize: 14
         }
       },
       legendCallback: function(chart) {
            var text = [];
            for (var i = 0; i < chart.data.datasets.length; i++) {
              if (chart.data.datasets[i].label) {
                  text.push(chart.data.datasets[i].label);
                }
            }
            return text;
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
             labelString: type
           }
         }],
       }
     }
   });


   if(type == 'Relative intrest on Tata Communications website') {
      this.chart = chartObject;
   } else {
     this.thirdChart = chartObject;
   }

 }

 displayChange(item){
   console.log("hjhjhj");
   this.valueChange = item.statement;
   this.hottipChange.emit(item);
 }

}
