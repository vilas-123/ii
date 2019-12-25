import { Component, OnInit, Input, SimpleChanges, ViewChild, ElementRef, Output, EventEmitter } from '@angular/core';
import { Subscription } from 'rxjs';
import { IPopup } from 'ng2-semantic-ui';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import * as d3 from 'd3';
import * as d3Cloud from "d3-cloud";

@Component({
  selector: 'app-themes-wordcloud',
  templateUrl: './themes-wordcloud.component.html',
  styleUrls: ['./themes-wordcloud.component.css']
})
export class ThemesWordcloudComponent implements OnInit {

  @Input() chartData;
  @Input() matrixOf;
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

  ngOnInit() {}
  ngOnChanges(changes: SimpleChanges) {
    this.chartFlag = "";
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

  //ngAFterViewInit
  ngAfterContentChecked(){
    for (let i in this.matrixData){
      for (let j in this.matrixData[i])
      {
        if (this.matrixData[i][j].length > 0){
          // var words = [{text:'jQuery', size: 30, custIndex: '0'},{text:'HTML', size: 12, custIndex:'0'},{text:'Angular', size: 14, custIndex: '0'},{text:'Node JS', size: 16, custIndex: '0'},{text:'Node JS', size: 16, custIndex: '0'},{text:'Node JS', size: 16, custIndex: '0'},{text:'Node JS', size: 16, custIndex: '0'},{text:'Node JS', size: 16, custIndex: '0'}]
          var words = this.matrixData[i][j][0]['product'];
          words.map(result=>{
            result.custIndex = i+''+j;
          })
          
        d3Cloud().size([150, 70])
          .words(words)
          // .rotate(function() { return ~~(Math.random() * 2) * 90; })
          .rotate(0)
          .font("Impact")
          .fontSize(function(d) { return d.size; })
          .on("end", this.draw)
          .start();
        }
      }
    }
  }
  draw(words) {
    if (words.length > 0){
      var index = words[0].custIndex;
      var tooltipDiv = d3.select("body").append("div") 
                .attr("class", "wordcloud-tooltip");
      
      d3.select("#word-cloud-"+index).append("svg")
          .attr("width", 150) 
          .attr("height", 70)
        .append("g")
          .attr("transform", "translate(75,35)")
        .selectAll("text")
          .data(words)
        .enter().append("text")
          .style("font-size", function(d) { 
            return d['size'] + "px"; }
          )
          .style("font-family", "Impact")
          .style("fill", function(d, i) { 
            var color = ['#1f77b4','#aec7e8','#ff7f0e','#ffbb78'];
            return color[i]; 
          })
          .attr("text-anchor", "middle")
          .attr("transform", function(d) {
            return "translate(" + [d.x, d.y] + ")rotate(" + d.rotate + ")";
          })
          .text(function(d) { return d['text']; })
          .on("mouseover", function(d){
            tooltipDiv.transition()    
                .duration(200)    
                .style("opacity", .9);    
            
            tooltipDiv.html(d.tooltip_data)  
                .style("left", (d3.event.pageX) + "px")   
                .style("top", (d3.event.pageY - 28) + "px");
          // return d.text;
        })
        .on("mouseout",function(d){
          tooltipDiv.transition()
            .style("opacity",0);
        });
      }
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
        matData[i][x] = [];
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
        let productName = (setChartData[key].hasOwnProperty('count')) ? setChartData[key]['count'].toString() : setChartData[key]['product'];
        let color = setChartData[key].color;
        if(setChartData[key].hasOwnProperty('box_type') && setChartData[key].hasOwnProperty('box_type')){
          color = this.colorObj[setChartData[key]['box_type']];
          this.chatBlockStyle['padding-top'] = '20px';
        }
        matData[parseInt(setChartData[key].icp_rating)][parseInt(setChartData[key].engagment_rating)].push({'product':productName});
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

