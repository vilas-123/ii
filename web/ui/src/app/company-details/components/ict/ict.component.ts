import { Component, OnInit, Input, OnChanges, Optional } from '@angular/core';
import { Chart } from 'chart.js';
import { SimpleChanges } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { PipeTransform } from '@angular/core';
import { Pipe } from '@angular/core';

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
  // tslint:disable-next-line:no-inferrable-types
  doughnutChartType: string = 'doughnut';
  doughnutChartOptions: any = { responsive: true,maintainAspectRatio: true };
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
    
    console.log('functionChartLabels',this.ictDatas);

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
      console.log('functionChartLabels',this.ictDatas.company_data.bySegment);
    }


     // Define a plugin to provide data labels
    //  this.charttext = new Chart.plugins.register({
    //   afterDatasetsDraw: function(chart) {
    //     var ctx = chart.ctx;
    //     chart.data.datasets.forEach(function(dataset, i) {
    //       console.log('dataset=============>',dataset,i)

    //       var meta = chart.getDatasetMeta(i);
    //       if (!meta.hidden) {
    //         meta.data.forEach(function(element, index) {
    //           // Draw the text in black, with the specified font
    //           ctx.fillStyle = '#333';

    //           var fontSize = 12;
    //           var fontStyle = '300';
    //           var fontFamily = 'regular-font';
    //           // ctx.font = Chart.helpers.fontString(fontSize, fontStyle, fontFamily);

    //           // Just naively convert to string for now
    //           var dataString = dataset.data[index].toString();

    //           // Make sure alignment settings are correct
    //           ctx.textAlign = 'center';
    //           ctx.textBaseline = 'middle';

    //           var padding = 5;
    //           var position = element.tooltipPosition();
    //           ctx.fillText(dataString, position.x, position.y - (fontSize / 2) - padding + 10);
    //         });
    //       }else{
    //         ctx.fillText("", "", "");
    //       }
    //     });
    //   }
    // });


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
    for (let j = 0; j < e.length; j++) {
      if(e[j].name !== "Total ICT Expenditure") {
        this.channelChartLabels.push(e[j].name);
        this.channelChartData.push(parseFloat(e[j].y));
      }else{        
        this.functionTotal = e[j].y;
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

    for ( let  j = 0; j < e.length ; j++) {
      if(e[j].name != "Total ICT Expenditure") {
        this.functionChartLabels.push(e[j].name);
        this.functionChartData.push(parseFloat(e[j].y));
      }else{
        this.functionTotal = e[j].y;
      }
    }

    // function getSum(total, num) {
    //   return total + num;
    // }
    // this.functionTotal = this.functionChartData.reduce(getSum).toFixed(2)
    
    //if data present then show chart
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
