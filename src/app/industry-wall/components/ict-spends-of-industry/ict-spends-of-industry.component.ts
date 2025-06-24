import { Component, OnInit, Input, SimpleChange,ViewChild, ElementRef, Output,EventEmitter } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';
import { Chart } from 'chart.js';
import 'chartjs-plugin-labels';
@Component({
  selector: 'app-ict-spends-of-industry',
  templateUrl: './ict-spends-of-industry.component.html',
  styleUrls: ['./ict-spends-of-industry.component.css']
})
export class IctSpendsOfIndustryComponent implements OnInit {
  @Input() industrySectionName:string;
  @Input() topFilterValueChange:string;
  @Output() onICTDataNotFoundFlag = new EventEmitter<any>();
  selectedWidgetFilters:any = [];
  reqWidgetFilters:any = [];
  widgetFilter:any = [];
  showLoader:boolean = true;
  filtericon = 'assets/images/filter-icon.svg';
  showInnerClearFilter:boolean = false;
  changeTopFilterVal:boolean = false;
  widget_name = 'ICT_Data';
  sub_widget_name = 'ICT_Data';
  getIctSubscription:Subscription;

  @ViewChild('childComponent') childComponent: ElementRef;
  barChart:any;
  barChartData: any = [];
  dataNotFound:boolean = false;
  legendsVal:boolean = true;
  constructor(
    public industryWallService: IndustryWallService,
    public common : CommonServiceService,) { }

  ngOnInit() {
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.setInitialCall();
  }
  setInitialCall(){
    if(this.changeTopFilterVal){
      this.callOnlyTopFilterValue();
      this.changeTopFilterVal = false;
    }
    let sendData = {
      'job_type':'widget_data_request',
      'widget_name': this.widget_name,
      'sub_widget_name': this.sub_widget_name,
      'filters' : this.reqWidgetFilters
    };
    
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(sendData);
    if(this.getIctSubscription){
      this.getIctSubscription.unsubscribe();
    }
    this.getIctSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        console.log("ICT response==>", msg);
        this.showLoader = false;
        if(!this.common.isEmpty(msg)){
          if(!this.common.isEmpty(msg.widgets_data)){
            if(msg.widgets_data[0]['widget_name'] == this.widget_name)
            {
              // console.log("ICT INNER==>"+this.widget_name, msg.widgets_data[0]['widget_name']);
              if(!this.common.isEmpty(msg.widgets_data[0].widget_data)){
                this.barChartData = msg.widgets_data[0].widget_data;
                this.dataNotFound = false;
                this.createBarChart();
              }else{
                this.onICTDataNotFoundFlag.emit(true);
                this.dataNotFound = true;
              }
              if(!this.common.isEmpty(msg.widgets_data[0].filters)){
                this.widgetFilter = msg.widgets_data[0].filters;
              }
            }
          }
        } //END OF Empyt msg DATA     
        
      });
  }
  onChangedWidgetFilterValue(event, bcm_wideget_filter_v, f_i){
    // console.log('fffffffffffffffff'+f_i,event);
    if(event){
      this.selectedWidgetFilters[f_i] = event;
      this.reqWidgetFilters = [];
      this.reqWidgetFilters = [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }];
      this.widgetFilter.forEach((elev, k) => {
        if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selectedWidgetFilters[k])){
          var tmp = {
            'filter_name' : elev.filter_name,
            'top_filter' : false,
            'widget_filter' : true,
            'widget_name' : this.widget_name,
            'sub_widget_filter' : false,
            'filter_values':this.selectedWidgetFilters[k]
          };
          this.reqWidgetFilters.push(tmp);
        }
      });
      this.showInnerClearFilter = true;
      this.showLoader = true;
      this.setInitialCall();
    }
  }
  callOnlyTopFilterValue(){
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.selectedWidgetFilters = [];
    this.showInnerClearFilter = false;
    this.showLoader = true;
  }
  createBarChart(){
    if(this.industryWallService.iw_top_selected_filter && this.industryWallService.iw_top_selected_filter[0] == 'Automotive'){
      this.legendsVal = false;
    }else{
      this.legendsVal = true;
    }
    console.log('ict_data====>',this.barChartData);
    if (this.barChart) {
      this.barChart.destroy();
    }
    var ict_labels = this.barChartData && this.barChartData['labels'] ? this.barChartData['labels'] : [];
    var ict_dataset =  this.barChartData['datasets'].map(function(ele) {
      ele.backgroundColor = getRandomColor();
      return ele;
    });
    console.log(ict_labels, ict_dataset)
    // const e2 = <HTMLCanvasElement> document.getElementById('bar-chart');
    // var ctx = e2.getContext('2d');
    var ctx = this.childComponent.nativeElement.getContext("2d");
    
    this.barChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: ict_labels,
        datasets: ict_dataset
        // [
        // {
        //     label: 'Cloud & MHS',
        //     data: [20, 60, 100, 120, 160],
				// 		backgroundColor: "#35b2e6", 
        // },
        // {
        //   label: 'Security',
        //   data: [20, 40, 80, 120, 140],
        //   backgroundColor: "#8bc9aa", 
        // },{
        //   label: 'Mobility',
        //   data: [35, 65, 75, 100, 115],
        //   backgroundColor: "#e638cc", 
        // },{
        //   label:  'NWS',
        //   data: [45, 60, 100, 120, 140],
        //   backgroundColor: "#a2808b", 
        // },{
        //   label: 'UCC',
        //   data: [15, 35, 60, 80, 105],
        //   backgroundColor: "#b65b9e", 
        // }]
      },
      options : {
        scaleShowVerticalLines: false,
        responsive: true,
        scales: {
          xAxes: [{
              stacked: true,
              ticks:{
                fontColor: '#737373' //#747272
              }, 
              gridLines: { 
                display: false,
              },
              barPercentage: 0.4,
          }],
          yAxes: [{
              stacked: true,
              ticks:{
                fontColor: '#737373', //#747272
                padding: 10
              },
              scaleLabel: {
                display: true,
                labelString: '(USD m)'
              },
              gridLines: { 
                display: true,
                // borderDash: [4, 2],
                // color: '#fff',
                drawBorder: false,
                zeroLineColor: '#000000',
                // zeroLineBorderDash: [4,2],
                // borderDashOffset: 10   
              }
          }]
        },
        legend: {
          display: this.legendsVal,
          // position: 'right',
          labels:{
            fontColor: '#737373', //#747272
            boxWidth:20,
            padding:10,
          }
        },
        tooltips: {
          mode: 'label',
          callbacks: {
            label: function(tooltipItem, data) { 
              if(tooltipItem.yLabel){
                return data.datasets[tooltipItem.datasetIndex].label + ": " + tooltipItem.yLabel;
              }
            }
          }
        },
        plugins: {
          labels: {
            render: () => {}
          }
        }
      },
      
    });
  }
  ngOnChanges(changes: SimpleChange){
    if (changes.hasOwnProperty('topFilterValueChange')){
      const currentValue_topFilterValueChange = changes['topFilterValueChange']['currentValue'];
      if(currentValue_topFilterValueChange && !changes['topFilterValueChange']['firstChange']){
        // this.showTableLoader = true;
        this.changeTopFilterVal = true;
        this.setInitialCall();  
      }
    }
  }
  ngOnDestroy(): void {
    if(this.getIctSubscription){
      this.getIctSubscription.unsubscribe();
    }
  }
  setUserTracking(click_type?:any, tracking_data?:any, event_name:any = 'click'){
    this.industryWallService.setUserTracking(this.widget_name, this.sub_widget_name, this.reqWidgetFilters, click_type, tracking_data, event_name);
  }
  clearInnerFilters(){
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.selectedWidgetFilters = [];
    this.showInnerClearFilter = false;
    this.showLoader = true;
    this.setInitialCall();
  }
}
function getRandomColor() {
  var r = Math.floor(Math.random() * 256);
  var g = Math.floor(Math.random() * 256);
  var b = Math.floor(Math.random() * 256);
  return "rgba(" + r + "," + g + "," + b + ",0.8)";
//  var letters = '0123456789ABCDEF';
//  var color = '#';
//  for (var i = 0; i < 6; i++) {
//    color += letters[Math.floor(Math.random() * 16)];
//  }
//  return color;
}
