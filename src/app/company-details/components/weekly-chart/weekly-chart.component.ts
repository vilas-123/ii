import { map } from 'rxjs/operators';
import { Component, OnInit, SimpleChanges, OnDestroy } from '@angular/core';
import { Chart } from 'chart.js';
import { ViewChild } from '@angular/core';
import { ElementRef } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OnChanges } from '@angular/core';
import { Input, Output, EventEmitter } from '@angular/core';
import { EventEmitterService } from '../../../shared/services/event-emitter/event-emitter.service';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';

@Component({
  selector: 'app-weekly-chart',
  templateUrl: './weekly-chart.component.html',
  styleUrls: ['./weekly-chart.component.css']
})
export class WeeklyChartComponent implements OnChanges, OnInit, OnDestroy {
  thirdChart: Chart;
  @Input() chartData: any;
  @Output() valueChange = new EventEmitter();
  @Output() hottipChange = new EventEmitter();
  @ViewChild('firstChart') firstChart: ElementRef;
  chart: Chart ; // This will hold our chart info
  temp_max: any;
  temp_min: any;
  alldates: any;
  weatherDates: any;
  catList: any = [];
  mainCatList: any = [];
  topicList: any = [];
  legends: any = [];
  productResponse: any = [];
  selectedOption : any;
  selectedTopic: any;
  menuClasses: any = {};
  topicClasses: any = {};
  legendClasses: any = {};
  catCount: any = {};
  mainCatCount: any = {};
  dynamicColosrArr:any[] = [];
  recommendationData = {};
  selectedOption_Intent = 'All';
  productListcount:number = 0;
  weekObj = <any>{};
  deleteProductObj = <any>{}; //for delete product
  chartminht = {
    'height': '261px'
  }

  datesArr = <any>[];

  @ViewChild('myCanvas') canvasRef: ElementRef;


  sectionName: any; //Prerana 30-10-2020
  subSectionName: any; //Prerana 30-10-2020
  widgetName: any; //Prerana 30-10-2020
  interval: any; //Prerana 30-10-2020
  localData: any; //Prerana 30-10-2020

  constructor(private elementRef: ElementRef, private common : CommonServiceService, private eventEmitterService: EventEmitterService, private v3propensityService : V3PropensityService) { }

  ngOnInit() {
    if (this.eventEmitterService.subsVar==undefined) {
      this.eventEmitterService.subsVar = this.eventEmitterService.
      invokeFirstComponentFunction.subscribe((name:string) => {
        if(name){
          this.firstFunction(name);
        }
      });
    }
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020

  }

  //Prerana 30-10-2020
  sendTrackData(){
    let filters = [];
    let obj = {};
    obj['widget_filters'] = {};
  
    //prerana 30-10-2020
    obj['widget_filters']['intent_category'] = (this.selectedOption) ? this.selectedOption : "";
    obj['widget_filters']['topics'] = [];

    this.legends.forEach(e=>{
      if(this.selectedOption == "All" || (!this.common.isEmpty(this.deleteProductObj[this.selectedOption]) && this.deleteProductObj[this.selectedOption].indexOf(e) == -1))
      obj['widget_filters']['topics'].push(e);
    });

    filters.push(obj);
    if(!this.localData){
      this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
    }
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, filters);
  }

  firstFunction(name){
    this.selectedOption_Intent = name;
    this.changedMainValue(name);
  }

  ngOnChanges(changes: SimpleChanges){
    this.chartData = changes.chartData.currentValue;

    if (!this.common.isEmpty(this.chartData)) {

      //Prerana 30-10-2020
      if(this.chartData.section){
        this.sectionName = this.chartData.section;
      }

      //Prerana 30-10-2020
      if(this.chartData.subsection){
        this.subSectionName = this.chartData.subsection;
      }

      //Prerana 30-10-2020
      if(this.chartData.widget){
        this.widgetName = this.chartData.widget;
      }
      if(!this.localData){
        this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
      }
      // this.createMainList(this.chartData);
      if(!this.common.isEmpty(this.chartData.intent_data)){
        // this.createChartData(this.chartData.intent_data);
        this.recommendationData ={};
        this.recommendationData['opportunity_id'] = this.chartData.opportunity_id;
        this.recommendationData['widget_key'] = "blended_intent";
        this.recommendationData['recommendations'] = this.chartData.analyst_recommendations;

        //prerana 30-10-2020
        this.recommendationData['section'] = this.sectionName;
        this.recommendationData['subsection'] = this.subSectionName;

        if(!this.common.isEmpty(this.chartData.default_filter_value)){
          this.selectedOption_Intent = this.chartData.default_filter_value;
          this.changedMainValue(this.selectedOption_Intent);
        }else{
          this.selectedOption_Intent = 'All';
          this.createChartData(this.chartData.intent_data);
        }

        // this.changedMainValue(this.selectedOption_Intent);
        this.hidedata(this.legends);
      }

    }


  }
  
  hidedata(data){
    for (let i = 0; i < data.length; i++) {
      // const element = data[i];
      if(i > 15){
        this.legendAction(i);
      }
    }
  }

  //create chart data
  createChartData(data)
  {
    let list1 =['All'];
    // let list1 =[];

    for(let key in data){
      list1.push(key);
    } 
    this.mainCatList = list1;
    this.common.weeklyMainIntentList = list1;
    this.selectedOption = this.mainCatList[0];
    if(this.selectedOption == "All"){

      let newObj = {};
      for(let key in data){
        if(!this.common.isEmpty(data[key])){
          for(let subKey in data[key]){
            newObj[subKey] = data[key][subKey];
          }
        }
      }

      this.createProductList(newObj);

      this.createGraph(newObj);

    }else {
      this.createProductList(data[this.selectedOption]);
      this.createGraph(data[this.selectedOption]);
    }

  }

  //generate graph
  createGraph(data){
    if(!this.common.isEmpty(data)){
      let productList = [];
      let dataset = [];
      let dummyObj = {};
      this.datesArr = [];
      productList = Object.keys(data);
  
      let productCount = Object.keys(data).length;
  
      for(let i=0;i<4; i++){
        dataset[i] = {};
        dataset[i]['data'] = [];
        dataset[i]['backgroundColor'] = [];
        dataset[i]['label'] = [];
        for(let j=0; j<productCount; j++){
          dataset[i]['data'].push(10);
        }
      }
  
      if(!this.common.isEmpty(data)){
        for(let key in data){
          if(!this.common.isEmpty(data[key][0])){
            let weeklyData = data[key][0].Weekly_Status;
            if(this.datesArr){
              this.datesArr=data[key][0].sorted_dates;
            }
              dummyObj[key] = weeklyData;
          }
        }
      }
  
  
      if(!this.common.isEmpty(dummyObj)){
        let weekCount = 0;
        for(let key in dummyObj){
          // let obj = <any>{};
          let obj = Object.assign({},dummyObj[key]);
  
          for(let weekKey in obj){
            switch (weekKey){
              case 'week1':
                dataset = this.createBackground(0,dataset,dummyObj[key].week1);
                break;
  
              case 'week2':
                dataset = this.createBackground(1,dataset,dummyObj[key].week2);
                break;
  
              case 'week3':
                dataset = this.createBackground(2,dataset,dummyObj[key].week3);
                break;
  
              case 'week4':
  
                dataset = this.createBackground(3,dataset,dummyObj[key].week4);
                break;
            }
          }
  
        }
      }
      this.productListcount = productList.length;
      this.chartinIt(dataset,productList,'Relative intrest on Tata Communications website');
    }
  }

  //set background color
  createBackground(key,data,weekValue){
    let dataset = data;

    if(weekValue == "-"){ 
      dataset[key]['backgroundColor'].push("#8c8c8c");
      dataset[key]['label'].push("Unestablished");
    } else if(weekValue == "EL"){
      dataset[key]['backgroundColor'].push("#5cd65c");
      dataset[key]['label'].push("Engaging (Low)");
     } else if(weekValue == "EH"){
        dataset[key]['backgroundColor'].push("#00802b");
        dataset[key]['label'].push("Engaging (High)");
    } else if(weekValue == "RL"){
      dataset[key]['backgroundColor'].push("#ff9933");
      dataset[key]['label'].push("Researching (Low)");
    } else if(weekValue == "RH"){
      dataset[key]['backgroundColor'].push("#ff751a");
      dataset[key]['label'].push("Researching (High)");
    } else if(weekValue == "QL"){
      dataset[key]['backgroundColor'].push("#80d4ff");
      dataset[key]['label'].push("Qualifying (Low)");
    } else if(weekValue == "QH"){
      dataset[key]['backgroundColor'].push("#0039e6");
      dataset[key]['label'].push("Qualifying (High)");
    }
    //  else if(weekValue == "F"){
    //   dataset[key]['backgroundColor'].push("#cb2d21");
    //   dataset[key]['label'].push("Focusing");
    // }
    return dataset;
  }

  createProductList(productData){
    let list = [];
    this.legends = [];
    this.productResponse = [];
    if(!this.common.isEmpty(productData)){
      let index = 0;
      for(let key in productData){
        list.push(key);

        if(!this.common.isEmpty(productData[key][0]) && !this.common.isEmpty(productData[key][0]['Response'])){
          this.productResponse.push(productData[key][0]['Response']);
        }
        this.topicClasses[index] = 'active-weekend-button';
        this.legendClasses[index] = {'display':'block'};
        index++;
      }

      this.legends = list;
    }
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
    this.common.weeklyMainIntentList = list1;

    if (!this.common.isEmpty(data)) {
      for (let i = 0; i < this.mainCatList.length; i++) {
          if (!this.common.isEmpty(data[this.mainCatList[i]])) {
            if(type) {
              if(this.mainCatList[i] == type) {
                  this.selectedOption = this.mainCatList[i];
                  this.createCatList(data[this.mainCatList[i]], this.mainCatList[i]);
              }
            } else {
                this.selectedOption = this.mainCatList[i];
              this.createCatList(data[this.mainCatList[i]], this.mainCatList[i]);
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
          // this.createMainList(this.chartData, e)
          this.selectedOption = e;
          this.selectedOption_Intent = e;
          if(this.selectedOption == "All"){

            let newObj = {};
            for(let key in this.chartData.intent_data){
              if(!this.common.isEmpty(this.chartData.intent_data[key])){
                for(let subKey in this.chartData.intent_data[key]){
                  newObj[subKey] = this.chartData.intent_data[key][subKey];
                }
              }
            }

            this.createProductList(newObj);
            this.createGraph(newObj);

          } else {
            this.createProductList(this.chartData.intent_data[this.selectedOption]);
            this.createGraph(this.chartData.intent_data[this.selectedOption]);

            //declare empty array of hide products of selected option
            this.deleteProductObj[this.selectedOption] = [];
          }
          this.hidedata(this.legends);
          // this.createProductList(this.chartData.intent_data[this.selectedOption]);
          // this.createGraph(this.chartData.intent_data[this.selectedOption]);
      }

      this.sendTrackData();
  }

  changedValue(e, index,parenttab,childtab){
    if (this.selectedOption && e) {
      let data = this.chartData[this.selectedOption];

      this.topicList = data[e].map(x => x.topic_name);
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
  }


  changedTopicValue(e) {
      if(this.selectedOption && e) {
          this.createLabel(this.chartData[this.selectedOption], e);
      }

  }
  createCatList(data, type=""){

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
      return;
    }else{
      this.generateColorsArr();
    }
  }



  createLabel(data, topic){
    let intentList = [];
    this.selectedTopic = topic;
    let dataSetFirst = [];
    let dataSetThird = [];
    let labels = [];
    if (!this.common.isEmpty(data)) {
      for (let i = 0; i < this.topicList.length; i++) {
              labels.push(this.topicList[i]);

              // to generate color
              this.generateColorsArr();
              /////////////////////
              intentList = data[i].intent_list;
              // labels = intentList.map(x => { return x.from_date });
              let thrd_score =intentList.map(x => { return x.t_score; });
              let fst_score = intentList.map(x => { return x.f_score; });
              let flag = false;
              this.topicClasses[i] = 'active-weekend-button'
              this.legendClasses[i] = {'display':'block'};
              let tDataFirst = this.createDataset(data, fst_score, this.topicList[i],this.dynamicColosrArr[i],flag);
              let tDataThird = this.createDataset(data, thrd_score, this.topicList[i],this.dynamicColosrArr[i],flag);
              dataSetFirst.push(tDataFirst);
              dataSetThird.push(tDataThird);
        }
        labels.push('');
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

    return dataSet;
  }

  getTopicClass(index){
    return  this.topicClasses[index];
  }

  //show hide product on click
  legendAction(index){

      let chartData = <any>{};
      let deleteKey = "";
      deleteKey = this.legends[index];

      if(!this.deleteProductObj.hasOwnProperty(this.selectedOption) && this.selectedOption != 'All'){
        this.deleteProductObj[this.selectedOption] = [];
      }

      // if (!this.chart || !this.thirdChart) {
      //
      //     return;
      // }
      if(this.selectedOption != 'All')
      {
        // if(this.topicClasses[index]['text-decoration'] != 'line-through'){
        if(this.topicClasses[index] != 'inactive-weekend-button'){
          this.topicClasses[index] = {
            'text-decoration': 'line-through','opacity':'0.6'
          };
          this.topicClasses[index] = 'inactive-weekend-button';
          this.legendClasses[index] = {'display':'none'};

          //hide product from chart
          if(this.deleteProductObj[this.selectedOption].indexOf(deleteKey) == -1){
            this.deleteProductObj[this.selectedOption].push(deleteKey);
          }

        }else{
          this.topicClasses[index] = 'active-weekend-button';
          this.legendClasses[index] = {'display':'block'};

          //for display product on chart
          if(this.deleteProductObj[this.selectedOption].indexOf(deleteKey) !== -1){
            let delIndex = this.deleteProductObj[this.selectedOption].indexOf(deleteKey);
            this.deleteProductObj[this.selectedOption].splice(delIndex, 1);
          }
        }
      }

      //create chartData
      if(this.selectedOption == 'All'){

        let checkFlag = "";

        //show hide product
        if(this.topicClasses[index] != 'inactive-weekend-button'){
          this.topicClasses[index] = 'inactive-weekend-button';
          this.legendClasses[index] = {'display':'none'};
          checkFlag = "hide";

        }else{
          this.topicClasses[index] = 'active-weekend-button';
          this.legendClasses[index] = {'display':'block'};
          checkFlag = "show";
        }


        let newObj = {};
        for(let key in this.chartData.intent_data){

          if(!this.deleteProductObj.hasOwnProperty(key)){
            this.deleteProductObj[key] = [];
          }

          if(checkFlag == "hide"){
            //hide product from chart
            if(this.deleteProductObj[key].indexOf(deleteKey) == -1){
              this.deleteProductObj[key].push(deleteKey);
            }
          } else if(checkFlag == "show"){
            //for display product on chart
            if(this.deleteProductObj[key].indexOf(deleteKey) !== -1){
              let delIndex = this.deleteProductObj[key].indexOf(deleteKey);
              this.deleteProductObj[key].splice(delIndex, 1);
            }
          }

          if(!this.common.isEmpty(this.chartData.intent_data[key])){
            for(let subKey in this.chartData.intent_data[key]){

              if((this.deleteProductObj[key].length == 0) || (!this.common.isEmpty(this.deleteProductObj[key]) && this.deleteProductObj[key].indexOf(subKey) == -1)){
                newObj[subKey] = this.chartData.intent_data[key][subKey];
              }
            }
          }
        }

        this.createGraph(newObj);

      } else {
        for(let key in this.chartData.intent_data[this.selectedOption]){
          if((this.deleteProductObj[this.selectedOption].length == 0) || (!this.common.isEmpty(this.deleteProductObj[this.selectedOption]) && this.deleteProductObj[this.selectedOption].indexOf(key) == -1))
          {
            chartData[key] = [];
            chartData[key] = this.chartData.intent_data[this.selectedOption][key];
          }
        }

        this.createGraph(chartData);
      }

      //Prerana 30-10-2020
      this.sendTrackData();

      // let data = this.chart.data;
      // this.updateChartDatasetItem(this.chart, index);
      // // this.chart.update();
      // // update third chart
      // data = this.thirdChart.data;
      // this.updateChartDatasetItem(this.thirdChart, index);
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
   let newXLabels = this.datesArr;

  //console.log('dataSet',dataSet);
   //console.log('labels',labels);
   let barPercentage = (dataSet[0].data.length >= 3) ? 0.2 : 0.1;
   let divId = "";
   let chartObject: Chart;

   Chart.defaults.global.pointHitDetectionRadius = 1;


   // if(type == 'Relative intrest on Tata Communications website') {
      divId = 'first_chart';
      if (this.chart) {
           this.chart.destroy();
      }
   // } else {
   //   divId = 'third_chart';
   //   if (this.thirdChart) {
   //        this.thirdChart.destroy();
   //   }
   // }

    Chart.defaults.global.defaultFontFamily = 'semibold-font';
    Chart.defaults.global.defaultFontSize = 10;

    const el = <HTMLCanvasElement> document.getElementById(divId);
    var barOptions_stacked = {
        tooltips: {
            enabled: true,
            callbacks: {
                label: function(tooltipItem) {
                    return dataSet[tooltipItem.datasetIndex]['label'][tooltipItem.index];
                    
                }
              
            }
            
        },
        hover :{
            animationDuration:0
        },
        scales: {
            xAxes: [{
                ticks: {
                    beginAtZero:true,
                    fontFamily: "regular-font",
                    fontSize:11,
                    callback: function (value)
                      {
                              var label = "";
                              let newValue = <any>0;
                              newValue = parseInt(value);
                              switch (newValue)
                              {
                                  case 0:
                                      label = newXLabels[0];
                                      break;
                                  case 10:
                                      label = newXLabels[1];
                                      break;
                                  case 20:
                                      label = newXLabels[2];
                                      break;
                                  case 30:
                                      label = newXLabels[3];
                                      break;

                                  case 40:
                                      label = (newXLabels[4]) ? newXLabels[4] : "";
                                      break;

                              }
                              return label;
                          }
                },
                scaleLabel:{
                    display:true
                },
                gridLines: {
                },
                stacked: true,
            }],
            yAxes: [{
                gridLines: {
                    display:false,
                    color: "#fff",
                    zeroLineColor: "#fff",
                    zeroLineWidth: 0
                },
                barPercentage: barPercentage,
                ticks: {
                    fontFamily: "'Open Sans Bold', sans-serif",
                    fontSize:11
                },
                stacked: true
            }]
        },
        legend:{
            display:false
        },
        responsive: true,
        pointLabelFontFamily : "Quadon Extra Bold",
        scaleFontFamily : "Quadon Extra Bold",
    };


    let ctx: any;
    if (el)
      ctx = el.getContext('2d');
    else {
      ctx = this.firstChart.nativeElement.getContext("2d");
    }
      

    chartObject = new Chart(ctx, {
        type: 'horizontalBar',
        data: {
          labels: labels,
          datasets: dataSet
        },

        options: barOptions_stacked,
    });


   if(type == 'Relative intrest on Tata Communications website') {
      this.chart = chartObject;
   } else {
     this.thirdChart = chartObject;
   }

 }

 displayChange(item){
   this.valueChange = item.statement;
   this.hottipChange.emit(item);
 }
 ngOnDestroy(){
   console.log('weekly intent ngOnDestroy==>');
   if(this.chart){
    this.chart.destroy();
   }
 }
}
