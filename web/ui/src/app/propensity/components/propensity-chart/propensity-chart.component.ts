import { Component, OnInit, Input, SimpleChanges, ViewChild, ElementRef } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';


@Component({
  selector: 'app-propensity-chart',
  templateUrl: './propensity-chart.component.html',
  styleUrls: ['./propensity-chart.component.css']
})
export class PropensityChartComponent implements OnInit {

  @Input() chartData;
  setChartData: any = {};
  showStatusBar = false;
  row03 = [3,2,1,0];
  row13 = [1,2,3];
  color = [{'border-color':'rgb(225, 252, 231)'},{'border-color':'rgb(168, 247, 185)'},{'border-color':'rgb(106, 240, 134)'},{'border-color':'rgb(48, 234, 80)'}]
  matrixData = {};

  constructor(private elementRef: ElementRef, private common: CommonServiceService) { }

  ngOnInit() {
  }


  ngOnChanges(changes: SimpleChanges) {
    this.setChartData = {};
    this.setChartData = this.chartData;
    if (!this.common.isEmpty(this.setChartData)) {
      this.chartinIt(this.setChartData);
    }

  }

  createMatrix(matData){
    for(let i=1; i<=3; i++ ) {
      matData[i] = {};
      for(let x=0; x<=3; x++){
        matData[i][x] = [{ product: "", tooltip: []}];
      }
    }
    return matData;
  }

  chartinIt(setChartData) {
    this.showStatusBar = false;
    let matData = {};
    matData = this.createMatrix(matData);    
    for (const key in setChartData) {
      if (setChartData.hasOwnProperty(key)) {
        matData[parseInt(setChartData[key].icp_rating)][parseInt(setChartData[key].engagment_rating)].push({"product": key, "tooltip": setChartData[key].tooltip_data}); 
        this.matrixData = matData;         
      }
    }
    this.showStatusBar = true;
  }

}
