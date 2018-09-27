import { Component, OnInit, Input } from '@angular/core';
import { Chart } from 'chart.js';

@Component({
  selector: 'app-ict',
  templateUrl: './ict.component.html'
})
export class IctComponent implements OnInit {
  @Input() ictDatas: any;
  Labelsist: any = [];
  list: any = [];
  channelChartLabels: any = [];
  channelChartData: any = [];
  functionChartLabels: any = [];
  functionChartData: any = [];
  // tslint:disable-next-line:no-inferrable-types
  doughnutChartType: string = 'doughnut';
  doughnutChartOptions: any = { responsive: true };
  // tslint:disable-next-line:no-inferrable-types
  doughnutChartLegend: boolean = true;
  showChart: boolean = false;

  constructor() {
  }

  ngOnChanges(){
    if(this.ictDatas && this.ictDatas.hasOwnProperty('company_data') && this.ictDatas.company_data.hasOwnProperty('byFunction')){
      console.log("hello1");
      let functionList  =   this.ictDatas.company_data.byFunction;
      // this.channelDataInit(functionList);
      this.functionDataInit(functionList);
    }

  }

  ngOnInit() {
          this.showChart = false;
    // this.apidata.getIctData().subscribe(
    //   (data) => {
    //     this.ictDatas = data;
    //     // console.log(this.ictDatas);
    //       for (let i = 0; i < this.ictDatas.length; i++) {
    //         // tslint:disable-next-line:prefer-const
    //         let channelList = this.ictDatas[i].company_data.byChannel ;
    //         // tslint:disable-next-line:prefer-const
    //         let functionList  =   this.ictDatas[i].company_data.byFunction;
    //         this.channelDataInit(channelList);
    //         this.functionDataInit(functionList);
    //       }
    //   });

  }

  public channelDataInit(e) {
    for (let j = 0; j < e.length; j++) {
      this.channelChartLabels.push(e[j].name);
      this.channelChartData.push(e[j].y);
    }
  }

  public functionDataInit(e) {

    for ( let  j = 0; j < e.length ; j++) {
      this.functionChartLabels.push(e[j].name);

        this.functionChartData.push(e[j].y.toString());


    }
    console.log("helloq",this.functionChartData);
    this.showChart = true;
  }

  public chartClicked(e: any): void {
    console.log(e);
  }

  public chartHovered(e: any): void {
    console.log(e);
  }



}
