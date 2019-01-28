import { Component, OnInit, Input, OnChanges, Optional } from '@angular/core';
import { Chart } from 'chart.js';
import { SimpleChanges } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { PipeTransform } from '@angular/core';
import { Pipe } from '@angular/core';
import 'chartjs-plugin-labels';

@Component({
  selector: 'app-ict',
  templateUrl: './ict.component.html'
})
export class IctComponent implements OnChanges {
  @Input() ictDatas: any;
  Labelsist: any = [];
  list: any = [];
  channelChartLabels: any = [];
  channelChartData: any = [];
  functionChartLabels:string[] = [];
  functionChartData:any = [];
  doughnutChartType: string = 'doughnut';
  doughnutChartOptions: any = {
    responsive: true,
    maintainAspectRatio: true,
    plugins: {
      labels: {
        render: function (args) {
          // return  args.value+'%';
          return  args.value;
        },
        fontSize: 8,
        fontColor: '#333',
        fontStyle: 'normal',
        fontFamily: 'regular-font',
        showActualPercentages: true
      }
    }
  };
  // tslint:disable-next-line:no-inferrable-types
  doughnutChartLegend: boolean = true;
  showByFunctionChart: boolean = false;
  showByChannelChart: boolean = false;
  showTable: boolean = true;

  forTwoStyle = {"width":"100%","margin": "0 auto"};//style for both pie chart
  forOneStyle = {"width":"50%","margin": "0 auto"};//style for one pie chart

  usArr = <any>[];
  usValuesArr = <any>[];
  segmentArr = <any>[];
  subSegmentArr = <any>[];
  recommendationData = {};
  channelTotal: any;
  functionTotal: any;


  constructor(private common: CommonServiceService) {
  }

  ngOnChanges(changes: SimpleChanges){


    //for byfunction data
    if(this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('byFunction')){
      console.log("dd",this.ictDatas);
      let functionList = []
      functionList  =  this.ictDatas.company_data.byFunction;

      this.functionDataInit(functionList);
      //create recommendation data for ict
      this.recommendationData['widget_data'] = 'ict_data';
      this.recommendationData['opportunity_id'] = this.ictDatas.opportunityId;
      this.recommendationData['recommendations'] = this.ictDatas.analyst_recommendations;
    }

    //for bychannels data
    if(this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('byChannel')){
      let functionList = []
      functionList  =   this.ictDatas.company_data.byChannel;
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
    for (let j = 0; j < e.length; j++) {
      if(e[j].name !== "Total ICT Expenditure") {
        this.channelChartLabels.push(e[j].name);
        this.channelChartData.push(parseFloat(e[j].value));
      }
    }


    // function getSum(total, num) {
    //   return total + num;
    // }
    // this.channelTotal = this.channelChartData.reduce(getSum).toFixed(2)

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
    for ( let  j = 0; j < e.length ; j++) {
      if(e[j].name != "Total ICT Expenditure") {
        this.functionChartLabels.push(e[j].name);
        this.functionChartData.push(parseFloat(e[j].value));
      }

    }

    if(this.functionChartData.length){
      this.showByFunctionChart = true;
    } else {
      this.showByFunctionChart = false;
    }

  }


  public chartClicked(e: any): void {
    console.log(e);
  }

  public chartHovered(e: any): void {
    console.log(e);
  }



}
