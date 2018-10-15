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
  thirdChart: Chart;
    @Input() chartData: any;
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
  catCount: any = {};
  mainCatCount: any = {};
  // filteredOptions:any[] = ['a','b','c','d']; 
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
    console.log("================iiiiiiiiiiiiiikkkkkkkkk", this.chartData);

    if (!this.common.isEmpty(this.chartData)) {
          this.createMainList(this.chartData);
          // this.createCatList(this.chartData);
    }

  }

  createMainList(data, type=''){
    let list = Object.keys(data);
    let list1 = [];
    let listCount ={};
    let cnt = 0;
    for (let i = 0; i < list.length; i++) {
          // if (!this.common.isEmpty(data[list[i]])) {
              list1.push(list[i]);


              cnt ++;
          // } else {

          // }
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
  changedValue(e, index){
    if (this.selectedOption && e) {
      let data = this.chartData[this.selectedOption];
      this.topicList = data[e].map(x => x.topic_name);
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
              if (!this.common.isEmpty(data[list[i]])) {
                  list1.push(list[i]);
                  listCount[cnt] = data[list[i]].length;
                  this.menuClasses[cnt] = ["item"];
                  cnt ++;
              } else {

              }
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
            var r = Math.floor(Math.random() * 255);
            var g = Math.floor(Math.random() * 255);
            var b = Math.floor(Math.random() * 255);
            return "rgb(" + r + "," + g + "," + b + ")";
         };

  createLabel(data, topic){
    // console.log("dattatatatata", data);
    let intentList = [];
    this.selectedTopic = topic;
    let dataSetFirst = [];
    let dataSetThird = [];
    let labels = [];
    if (!this.common.isEmpty(data)) {
      for (let i = 0; i < this.topicList.length; i++) {
          // if (!this.common.isEmpty(data[i].topic_name == topic)) {
              intentList = data[i].intent_list;
              labels = intentList.map(x => { return x.from_date + " to "+ x.to_date});
              let thrd_score =intentList.map(x => { return x.t_score; });
              let fst_score = intentList.map(x => { return x.f_score; });
              let tDataFirst = this.createDataset(data, fst_score, this.topicList[i]);
              let tDataThird = this.createDataset(data, thrd_score, this.topicList[i]);
              dataSetFirst.push(tDataFirst);
              dataSetThird.push(tDataThird);

          // }
        }

        // create chart fom first Score
        if(!this.common.isEmpty(dataSetFirst)) {
          this.chartinIt(dataSetFirst, labels, 'First Score');
        }
        if(!this.common.isEmpty(dataSetThird)) {
          this.chartinIt(dataSetThird, labels, 'Third Score');
        }
    }
  }

  createDataset(data, fst_score, type){
      let dataSet = {};

      let cl = this.dynamicColors();
        dataSet = {
          label: type,
          backgroundColor: cl,
          data: fst_score,
          borderColor: cl,
          fill: false,
          pointStyle: 'rectRot'
        };

      return dataSet;
  }
  legendAction(index){
      console.log("here index ", index);
      // TODO: need to add
      //set hidden attribute for meta data
      if (!this.chart || !this.thirdChart) {
          return;
      }
      let data = this.chart.data;
      this.updateChartDatasetItem(this.chart, index);
      this.chart.update();
      // update third chart
      data = this.thirdChart.data;
      this.updateChartDatasetItem(this.thirdChart, index);
      this.thirdChart.update();
  }

   updateChartDatasetItem(ci, elementIndex) {
    var meta = ci.getDatasetMeta(elementIndex);
    if (meta.dataset) {
        meta.hidden = !meta.hidden; //hidden whole dataset
    }
    else {
        meta.data[elementIndex].hidden = !meta.data[elementIndex].hidden;
    }
}

 public chartinIt (dataSet, labels, type) {
   let divId = "";
   let chartObject: Chart;

   Chart.defaults.global.pointHitDetectionRadius = 1;


   if(type == 'First Score') {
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
           // custom: function(tooltipModel) {
           //      // Tooltip Element
           //      let tooltipEl:any = document.getElementById('chartjs-tooltip');
           //      console.log("00000000000000",tooltipEl);
           //      // Create element on first render
           //      if (!tooltipEl) {
           //          tooltipEl = document.createElement('div');
           //          tooltipEl.id = 'chartjs-tooltip';
           //          tooltipEl.innerHTML = "<table></table>";
           //          document.body.appendChild(tooltipEl);
           //      }
           //
           //      // Hide if no tooltip
           //      if (tooltipModel.opacity === 0) {
           //          tooltipEl.style.opacity = 0;
           //          return;
           //      }
           //
           //      // Set caret Position
           //      tooltipEl.classList.remove('above', 'below', 'no-transform');
           //      if (tooltipModel.yAlign) {
           //          tooltipEl.classList.add(tooltipModel.yAlign);
           //      } else {
           //          tooltipEl.classList.add('no-transform');
           //      }
           //
           //      function getBody(bodyItem) {
           //          return bodyItem.lines;
           //      }
           //
           //      // Set Text
           //      if (tooltipModel.body) {
           //          var titleLines = tooltipModel.title || [];
           //          var bodyLines = tooltipModel.body.map(getBody);
           //
           //          var innerHtml = '<thead>';
           //
           //          titleLines.forEach(function(title) {
           //              innerHtml += '<tr><th>' + title + '</th></tr>';
           //          });
           //          innerHtml += '</thead><tbody>';
           //
           //          bodyLines.forEach(function(body, i) {
           //              var colors = tooltipModel.labelColors[i];
           //              var style = 'background:' + colors.backgroundColor;
           //              style += '; border-color:' + colors.borderColor;
           //              style += '; border-width: 2px';
           //              var span = '<span style="' + style + '"></span>';
           //              innerHtml += '<tr><td>sdfsdfdf' + span + body + '</td></tr>';
           //          });
           //          innerHtml += '</tbody>';
           //
           //          var tableRoot = tooltipEl.querySelector('table');
           //          tableRoot.innerHTML = innerHtml;
           //      }
           //
           //      // `this` will be the overall tooltip
           //      var position = this._chart.canvas.getBoundingClientRect();
           //
           //      // Display, position, and set styles for font
           //      tooltipEl.style.opacity = 1;
           //      tooltipEl.style.position = 'absolute';
           //      tooltipEl.style.left = position.left + tooltipModel.caretX  + 'px';
           //      tooltipEl.style.top = position.top + tooltipModel.caretY + 30+ 'px';
           //      tooltipEl.style.fontFamily = tooltipModel._bodyFontFamily;
           //      tooltipEl.style.fontSize = tooltipModel.bodyFontSize + 'px';
           //      tooltipEl.style.fontStyle = tooltipModel._bodyFontStyle;
           //      tooltipEl.style.padding = tooltipModel.yPadding + 'px ' + tooltipModel.xPadding + 'px';
           //  }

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
            // this.legends = text;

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
           // ticks: {
           //   min: 0,
           //   max: 100,
           //   stepSize: 10
           // }
         }],
       }
     }
   });
   // this.legends = chartObject.generateLegend();

   if(type == 'First Score') {
      this.chart = chartObject;
   } else {
     this.thirdChart = chartObject;
   }

 }

}
