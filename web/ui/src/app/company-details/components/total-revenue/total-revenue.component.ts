import { Component, OnInit , AfterContentInit, Input, SimpleChanges } from '@angular/core';
// import { ApiDataService } from '../../services/api-data.service';
import { map } from 'rxjs/operators';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-total-revenue',
  templateUrl: './total-revenue.component.html',
  styleUrls: ['./total-revenue.component.css']
})
export class TotalRevenueComponent implements OnInit{
  @Input() revenueR;
  countryPieDict:any = [];
  pieChartLabels:any = [];
  pieChartData:any = [];
  pieChartType:string = 'pie';
  yearlychardHead:any = [];
  quarterlychardHead:any = [];
  public barChartOptions:any = {
    scaleShowVerticalLines: false,
    responsive: true
  };
  public barChartType:string = 'bar';
  public barChartLegend:boolean = true;

  yearlytempArr:any = [];
  quarterlytempArr:any = [];

  opSubscription : Subscription;
  showPieChart:boolean = false; 
  doughnutChartType: string = 'doughnut';

  constructor(private common : CommonServiceService) { }

  ngOnChanges(changes: SimpleChanges){
    let yearlydata = {};
    let quarterlydata = {};
    if(this.revenueR && this.revenueR.hasOwnProperty('company_data')){
      // console.log('revenueR',this.revenueR)
      if(this.revenueR.company_data.hasOwnProperty('country_pie_dict') && !this.common.isEmpty(this.revenueR.company_data.country_pie_dict)){
        this.countryPieDict = this.revenueR.company_data.country_pie_dict;
        this.channelDataInit(this.countryPieDict);
      }

      if(this.revenueR.company_data.hasOwnProperty('yearly') && !this.common.isEmpty(this.revenueR.company_data.yearly)){
        yearlydata = this.revenueR.company_data.yearly;

        if(yearlydata){
          for (let row in yearlydata) {
            this.yearlychardHead.push(row);
            this.createArray(yearlydata[row],row,'yearly');
          }
        }

      }

      if(this.revenueR.company_data.hasOwnProperty('quarterly') && !this.common.isEmpty(this.revenueR.company_data.quarterly)){
        quarterlydata = this.revenueR.company_data.quarterly;

        if(quarterlydata){
          for (let row in quarterlydata) {
                this.quarterlychardHead.push(row);
                this.createArray(quarterlydata[row],row,'quarterly');
          }
        }
      }

    }
  }

  ngOnInit() {
    this.showPieChart = false;
  }

  ngAfterContentInit() {
  }



  public createArray(yearly,row,Datatype) {
    let funTempArr = [];
    var cnt = 0
    let datalable = [];
    let dataValue = [];
    let dataOBJ = {};
    dataOBJ['data'] = [];
    yearly.forEach(element => {
      if(cnt != 0 ){
        datalable.push(Object.keys(element)[0]);
        dataOBJ['data'].push(Object.values(element)[0]);
        dataOBJ['label'] = row;
      }
      cnt++;
    });
    dataValue.push(dataOBJ);
    funTempArr.push(datalable)
    funTempArr.push(dataValue)
    if(Datatype === 'yearly'){
      this.yearlytempArr.push(funTempArr);
    }
    if(Datatype === 'quarterly'){
      this.quarterlytempArr.push(funTempArr);
    }
  }


  // events
  public chartClicked(e:any):void {
    console.log(e);
  }

  public chartHovered(e:any):void {
    console.log(e);
  }

  public sEmpty(object) {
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

  public channelDataInit(e) {
    let arr = [];
    for (let i = 0; i < e.length; i++) {
      this.pieChartLabels.push(e[i].country_name);
      arr[i] = ''+ e[i].revenue;
    }
    this.pieChartData = arr;
    this.pieChartLabels ;

    //if data present then show chart
    if(this.pieChartData.length){
      this.showPieChart = true;
    } else {
      this.showPieChart = false;
    }

  }


}
