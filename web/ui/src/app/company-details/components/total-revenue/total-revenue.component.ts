import { Component, OnInit , AfterContentInit } from '@angular/core';
import { ApiDataService } from '../../services/api-data.service';
import { map } from 'rxjs/operators';

@Component({
  selector: 'app-total-revenue',
  templateUrl: './total-revenue.component.html',
  styleUrls: ['./total-revenue.component.css']
})
export class TotalRevenueComponent implements OnInit{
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

  constructor(public ApiData:ApiDataService) { }

  ngOnInit() {

    this.ApiData.getTotalRevenue().subscribe(
      (data) => {
        this.countryPieDict = data['company_data']['country_pie_dict'];
        this.channelDataInit(this.countryPieDict);
        
        let yearlydata = data['company_data']['yearly'];
        let quarterlydata = data['company_data']['quarterly'];

        for (let row in yearlydata) {
          this.yearlychardHead.push(row);
          this.createArray(yearlydata[row],row,'yearly');
        }

        for (let row in quarterlydata) {
          this.quarterlychardHead.push(row);
          this.createArray(quarterlydata[row],row,'quarterly');
        }
      
      }
    );

  }

  ngAfterContentInit() {
    console.log('ngAfterContentInit');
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
  }


}
