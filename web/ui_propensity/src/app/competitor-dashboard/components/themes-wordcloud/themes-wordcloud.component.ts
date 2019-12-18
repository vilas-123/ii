import { Component, OnInit, Input, SimpleChanges, ViewChild, ElementRef, Output, EventEmitter } from '@angular/core';
import { Subscription } from 'rxjs';
import { IPopup } from 'ng2-semantic-ui';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-themes-wordcloud',
  templateUrl: './themes-wordcloud.component.html',
  styleUrls: ['./themes-wordcloud.component.css']
})
export class ThemesWordcloudComponent implements OnInit {

  @Input() chartData;
  @Input() matrixOf;
  @Input() productArr;
  @Input() accId;
  @Input() matrixXLabels;
  @Input() matrixYLabels;

  setChartData: any = {};
  showStatusBar = false;
  yAxis:any = [3,2,1];
  xAxis:any = [1,2,3];
  yAxislenght = 3;
  xAxislenght = 3;
  matrixData = {};
  showYaxisLable: boolean = true;
  showLagend: boolean = false;
  color = ['rgb(225, 252, 231)','rgb(168, 247, 185)','rgb(106, 240, 134)','rgb(48, 234, 80)']
  colorObj = {'1':'#dcde1e','2':'#32c96d','3':'#3f86ed'};

  Level = 'low';
  MLevel = 'low';
  RComment = '';
  MComment = '';
  addProductComment = '';
  productName = '';
  addnewClick = true;
  hideAddFrom = true;
  hideRemoveFrom = true;
  hideModifyFrom = true;
  chartFlag = "";
  getMarketingSubscription: Subscription;
  checkRatingArr = <any>[];
  checkedBoxArr = <any>[];
  chatBlockStyle = {};
  productData = {};
  
  constructor(private common: CommonServiceService) { }

  ngOnInit() {
  }
  ngOnChanges(changes: SimpleChanges) {
    
    this.checkRatingArr = [];
    if (!this.common.isEmpty(this.matrixOf)) {
      for (const key in this.matrixOf) {
        if (this.matrixOf.hasOwnProperty(key)) {
          const element = this.matrixOf[key];
          if(key === 'y'){
            this.yAxis = [];
            this.yAxislenght = element ;
            for (let y = element; y >= 1; y--) {
              this.yAxis.push(y);
            }
          }else if(key === 'x'){
            this.xAxislenght = element;
            this.xAxis = [];
            for (let x = 1; x <= element; x++) {
              this.xAxis.push(x)
            }
          }
        }
      }
    }
    this.setChartData = {};
    this.setChartData = this.chartData;
    // if (!this.common.isEmpty(this.setChartData)) {
      this.chartinIt(this.setChartData);
    // }
  }

  createMatrix(matData){
    if(this.yAxislenght != 1){
      this.showYaxisLable =  true;
      this.showLagend = false;
    }else{
      this.showYaxisLable =  false;
      this.showLagend = true;
    }
    for(let i=1; i<=this.yAxislenght; i++ ) {
      matData[i] = {};
      for(let x=0; x<=this.xAxislenght; x++){
        matData[i][x] = [{ product: "", tooltip: [],color:''}];
      }
    }
    return matData;
  }

  chartinIt(setChartData) {
    
    this.matrixData = {};
    this.showStatusBar = false;
    let matData = {};
    matData = this.createMatrix(matData);
    for (const key in setChartData) {
      if (setChartData.hasOwnProperty(key) && key != 'data_requests' && key != 'flag' && key != 'checkRatingArr') {
        let tooltipData = (!this.common.isEmpty(setChartData[key].tooltip_data)) ? setChartData[key].tooltip_data : [];
        let productName = (setChartData[key].hasOwnProperty('count')) ? setChartData[key]['count'].toString() : key;
        let color = setChartData[key].color;
        if(setChartData[key].hasOwnProperty('box_type') && setChartData[key].hasOwnProperty('box_type')){
          color = this.colorObj[setChartData[key]['box_type']];
          this.chatBlockStyle['padding-top'] = '20px';
        }
        matData[parseInt(setChartData[key].icp_rating)][parseInt(setChartData[key].engagment_rating)].push({"product": productName, "tooltip": tooltipData,'color': color} );
        this.matrixData = matData;
        if(this.checkedBoxArr.indexOf(parseInt(setChartData[key].icp_rating)) == -1){
          this.checkedBoxArr[parseInt(setChartData[key].icp_rating)] = [];
        }
        this.checkedBoxArr[parseInt(setChartData[key].icp_rating)][parseInt(setChartData[key].engagment_rating)] = false;
      }
      if(setChartData.hasOwnProperty(key) && key == 'flag'){
        this.chartFlag = setChartData[key];
      }
    }
    this.showStatusBar = true;
  }
}
