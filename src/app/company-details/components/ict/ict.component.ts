import { Component, OnInit, Input, OnChanges } from '@angular/core';
import { Chart } from 'chart.js';
import { SimpleChanges } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { PipeTransform } from '@angular/core';
import { Pipe } from '@angular/core';
import 'chartjs-plugin-labels';

@Component({
  selector: 'app-ict',
  templateUrl: './ict.component.html',
  styleUrls: ['./ict.component.css']
})
export class IctComponent implements OnChanges {
  @Input() ictDatas: any;
  Labelsist: any = [];
  list: any = [];
  channelChartLabels: any = [];
  channelChartData: any = [];
  channelChartDataBgColors = [];
  functionChartLabels:string[] = [];
  functionChartData:number[] = [];
  functionChartDataBgColors = [];
  // tslint:disable-next-line:no-inferrable-types
  doughnutChartType: string = 'doughnut';
  doughnutChartOptions: any = {
    responsive: true,
    cutoutPercentage:50,
    // aspectRatio: 3,
    // layout: {
    //   padding: {
    //       left: 50,
    //       right: 50,
    //       top: 50,
    //       bottom: 50
    //   }
    // },
    legend: {
      display: true,
      position: 'top',
      labels:{
        boxWidth:30,
        padding:10,
        //usePointStyle:true
      }                  
    },
    plugins: {
      labels: {
        render: function (args) {
          // return  args.value+'%';
          return  args.value;
        },
        fontSize: 10,
        fontColor: '#000',
        fontStyle: 'bold',
        fontFamily: 'regular-font',
        // arc: true,
        showActualPercentages: true
      },
      outlabels: {
        display: false,
        text: '%l',
        color: 'black',
        stretch: 20,
        font: {
            resizable: true,
            minSize: 10,
            maxSize: 11
        }
      } 
    }
  };
  // tslint:disable-next-line:no-inferrable-types
  doughnutChartLegend: boolean = true;
  showByFunctionChart: boolean = false;
  showByChannelChart: boolean = false;
  showTable: boolean = true;

  forTwoStyle = {"width":"100%","margin": "0 auto","position":"relative"};//style for both pie chart
  forOneStyle = {"width":"50%","margin": "0 auto","position":"relative"};//style for one pie chart

  usArr = <any>[];
  usValuesArr = <any>[];
  segmentArr = <any>[];
  subSegmentArr = <any>[];
  recommendationData = {};
  functionTotal: any;
  ictMsg = "";
  constructor(private common: CommonServiceService) {
  }

  ngOnChanges(changes: SimpleChanges){

    //for ictMsg
    if(this.ictDatas && this.ictDatas.hasOwnProperty('data_info') && this.ictDatas.data_info){
      this.ictMsg = " Data extracted";
      if(this.ictDatas.data_info.hasOwnProperty('company_title') && this.ictDatas.data_info.company_title){
        this.ictMsg += " for "+this.ictDatas.data_info.company_title;
      }
      if(this.ictDatas.data_info.hasOwnProperty('city') && this.ictDatas.data_info.city){
        this.ictMsg += ', '+this.ictDatas.data_info.city;
      }
      if(this.ictDatas.data_info.hasOwnProperty('country') && this.ictDatas.data_info.country){
        this.ictMsg += ', '+this.ictDatas.data_info.country;
      }

      this.ictMsg += ' from '+this.ictDatas.data_info.source;
    }

    //for byfunction data
    if(this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('byFunction')){
      let functionList  =   this.ictDatas.company_data.byFunction;
      this.functionDataInit(functionList);
      //create recommendation data for ict
      this.recommendationData['widget_data'] = 'ict_data';
      this.recommendationData['opportunity_id'] = this.ictDatas.opportunityId;
      this.recommendationData['recommendations'] = this.ictDatas.analyst_recommendations;
    }

    //for bychannels data
    if(this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('byChannel')){

      let functionList  =   this.ictDatas.company_data.byChannel;
      this.channelDataInit(functionList);
    }

    //get ict table data
    if(this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('bySegment')){
      this.createTable(this.ictDatas.company_data.bySegment,'');
    }
    if(this.ictDatas && this.ictDatas.hasOwnProperty('widget_data') && this.ictDatas.widget_data.hasOwnProperty('total_ict_expenditure')){
      this.functionTotal = this.ictDatas.widget_data.total_ict_expenditure;
    }    
  }

  createTable(data,type){
      this.usArr = [];
      this.subSegmentArr = [];
      this.usValuesArr = [];
      this.segmentArr = [];

      //iterate object
      for(var prop in data){
        let values = []; // for values

        //check subSegment present or not
        if(data[prop].hasOwnProperty('subSegment')){
          values = data[prop].subSegment;

          //push segment
          this.segmentArr.push(prop);

          //push segments & sub segments
          if(!this.common.isEmpty(values)){
            let valArr = [];
            let segArr = [];
            values.forEach(element => {
              segArr.push(element.name);
              valArr.push(element.value);
            });

            //push sub segment names
            this.subSegmentArr.push(segArr);

            //push values of sub segment
            this.usValuesArr.push(valArr);
          }

        }

        if(data[prop].hasOwnProperty('value')){
          this.usArr.push(data[prop].value);
        }
      }
  }

  ngOnInit() {
          this.showByFunctionChart = false;
  }

  public channelDataInit(e) {
    this.channelChartLabels = [];
    this.channelChartData = [];
    var bgcolor = [];
    for (let j = 0; j < e.length; j++) {
      if(e[j].name != "Total ICT Expenditure") {
        this.channelChartLabels.push(e[j].name);
        this.channelChartData.push(e[j].value);
        bgcolor.push(this.dynamicColors());
      }
    }
    this.channelChartDataBgColors = [{'backgroundColor':bgcolor}];
    //if data present then show chart
    if(this.channelChartData.length){
      this.showByChannelChart = true;
    } else {
      this.showByChannelChart = false;
    }
  }

  public functionDataInit(e) {
    this.functionChartLabels = [];
    this.functionChartData = [];
    this.functionChartDataBgColors = [];
    var bgcolor = [];
    for ( let  j = 0; j < e.length ; j++) {
      if(e[j].name != "Total ICT Expenditure") {
        this.functionChartLabels.push(e[j].name);
        
        this.functionChartData.push(e[j].value);
        bgcolor.push(this.dynamicColors());
      }
    }
    this.functionChartDataBgColors = [{'backgroundColor':bgcolor}];
    
    //if data present then show chart
    if(this.functionChartData.length){
      this.showByFunctionChart = true;
    } else {
      this.showByFunctionChart = false;
    }

  }
  dynamicColors () {
    var r = Math.floor(Math.random() * 256);
    var g = Math.floor(Math.random() * 256);
    var b = Math.floor(Math.random() * 256);
    return "rgba(" + r + "," + g + "," + b + ",0.8)";
  }

  public chartClicked(e: any): void {
    // console.log(e);
  }

  public chartHovered(e: any): void {
    // console.log(e);
  }



}
