import { Component, OnInit, Input, OnChanges } from '@angular/core';
import { Chart } from 'chart.js';
import { SimpleChanges } from '@angular/core';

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
  functionChartData:number[] = [];
  // tslint:disable-next-line:no-inferrable-types
  doughnutChartType: string = 'doughnut';
  doughnutChartOptions: any = { responsive: true };
  // tslint:disable-next-line:no-inferrable-types
  doughnutChartLegend: boolean = true;
  showByFunctionChart: boolean = false;
  showByChannelChart: boolean = false;

  forTwoStyle = {"width":"100%","margin": "0 auto"};
  forOneStyle = {"width":"50%","margin": "0 auto"};

  constructor() {
  }

  ngOnChanges(changes: SimpleChanges){
    //for byfunction data
    if(this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('byFunction')){

      let functionList  =   this.ictDatas.company_data.byFunction;
      this.functionDataInit(functionList);
    }

    //for bychannels data
    if(this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('byChannel')){

      let functionList  =   this.ictDatas.company_data.byChannel;
      this.channelDataInit(functionList);
    }

  }

  ngOnInit() {
          this.showByFunctionChart = false;
  //   this.apidata.getIctData().subscribe(
  //     (data) => {
  //       this.ictDatas = data;
  //       // console.log(this.ictDatas);
  //         for (let i = 0; i < this.ictDatas.length; i++) {
  //           // tslint:disable-next-line:prefer-const
  //           let channelList = this.ictDatas[i].company_data.byChannel ;
  //           // tslint:disable-next-line:prefer-const
  //           let functionList  =   this.ictDatas[i].company_data.byFunction;
  //           this.channelDataInit(channelList);
  //           this.functionDataInit(functionList);
  //         }
  //     });
  //
  }

  public channelDataInit(e) {
    for (let j = 0; j < e.length; j++) {
      this.channelChartLabels.push(e[j].name);
      this.channelChartData.push(e[j].y);
    }

    //if data present then show chart
    if(this.channelChartData.length){
      this.showByChannelChart = true;
    } else {
      this.showByChannelChart = false;
    }
  }

  public functionDataInit(e) {

    for ( let  j = 0; j < e.length ; j++) {
      this.functionChartLabels.push(e[j].name);

        this.functionChartData.push(e[j].y);


    }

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
