import { Component, OnInit, SimpleChange, Input, ViewChild, ElementRef } from '@angular/core';

import { Chart } from 'chart.js';
// import { ChartsModule } from 'ng2-charts';
// import { SingleDataSet, Label, monkeyPatchChartJsLegend, monkeyPatchChartJsTooltip } from 'ng2-charts';
import 'chartjs-plugin-labels';
import 'chartjs-plugin-piechart-outlabels';
import 'chartjs-plugin-doughnutlabel';
import * as d3 from 'd3';

import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { V3PropensityService } from '../../../../services/v3-propensity.service';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { b } from '@angular/core/src/render3';
import { ItemsList } from '@ng-select/ng-select/ng-select/items-list';
import { InitialStylingFlags } from '@angular/compiler/src/core';
import { flattenStyles } from '@angular/platform-browser/src/dom/dom_renderer';
import { ConsoleService } from '@ng-select/ng-select/ng-select/console.service';
import { Console } from 'console';
import { EMPTY } from 'rxjs';
const statictable = [
  {colorcode :'1',colorlabel:'Empty'},
  {colorcode :'1',colorlabel:'-'},
  {colorcode :'2',colorlabel:'CLOUD & Mhs'},
  {colorcode :'3',colorlabel:'Healthcare'},
  {colorcode :'4',colorlabel:'Mss'},
  {colorcode :'5',colorlabel:'Mobility'},
  {colorcode :'6',colorlabel:'Nws'},
  {colorcode :'7',colorlabel:'Others'},
  {colorcode :'8',colorlabel:'Security'},
  {colorcode :'9',colorlabel:'Ucc'},
  {colorcode :'10',colorlabel:'Voice'}
  
];


declare var Chart: any;

@Component({
  selector: 'app-funnel-analysis',
  templateUrl: './funnel-analysis.component.html',
  styleUrls: ['./funnel-analysis.component.css']
})
export class FunnelAnalysisComponent implements OnInit {
  
  @Input() funnelAnalysisData;
  showRegionalSummary: boolean = false;
  @ViewChild('childComponent') childComponent: ElementRef;
  @ViewChild('penetrationChart') penetrationChart: ElementRef<SVGElement>;
  @ViewChild('openpenetrationChart') openpenetrationChart: ElementRef<SVGElement>;
  @ViewChild('penetrationLegend') penetrationLegend: ElementRef<SVGElement>;
  @ViewChild('openpenetrationLegend') openpenetrationLegend: ElementRef<SVGElement>;
  @ViewChild('timegraph') timegraph: ElementRef<SVGAElement>;
  @ViewChild('lobPenetrationChart') lobPenetrationChart: ElementRef<SVGElement>;
  @ViewChild('openlobPenetrationChart') openlobPenetrationChart: ElementRef<SVGElement>; 
  @ViewChild('lobPenetrationLegend') lobPenetrationLegend: ElementRef<SVGElement>;
  @ViewChild('openlobPenetrationLegend') openlobPenetrationLegend: ElementRef<SVGElement>;
  @ViewChild('stageDonutPenetrationChart') stageDonutPenetrationChart: ElementRef<SVGElement>;
  @ViewChild('stageDonutPenetrationLegend') stageDonutPenetrationLegend: ElementRef<SVGElement>;
  
  
  barChart:any;
  barChartData: any = [];
  barChartDataData: any = [];
  dataNotFound:boolean = false;
  legendsVal:boolean = true;
  showView: boolean = false;
  relationShipData: any = []
  filtersSelectedObj: any = [];
  penetrationFiltersSelectedObj: any = [];
  openpenetrationFiltersSelectedObj: any = [];
  donutpenetrationFiltersSelectedObj: any = [];
  timegraphFiltersSelectedObj: any = [];
  widgetFilters:any=[];
  penetrationWidgetFilters: any = [];
  openpenetrationWidgetFilters: any = [];
  donutpenetrationWidgetFilters: any = [];
  timegraphWidgetFilters: any = [];
  sectionName: string;
  subSectionName: string;
  widgetName: string;
  penetrationWidgetName: string;
  stageDonutGraphWidgetName: string;
  timegraphWidgetName: string;
  tableLoader: boolean = false;
  penetrationLoader: boolean = false;
  timegraphLoader: boolean = false;
  isResetFilter: boolean = false;
  isPenetrationResetFilter: boolean = false;
  openisLobPenetrationResetFilter: boolean = false;
  openisRegionalPenetrationResetFilter: boolean = false;
  donutPenetrationResetFilter: boolean = false;
  openshowRegionalPenetration: boolean = false;
  isTimegraphResetFilter: boolean = false;
  opSubscription1: any;
  filterList: any = [];
  penetrationFilter: any = [];
  stageDonutGraphFilter: any = [];
  timegraphFilter: any = [];
  showRegionalPenetration: boolean = false;
  showstageDonutGraph: boolean = false;
  openshowLobPenetration: boolean = false;
  openProductTowerPenetration: boolean = false;
  showLobPenetration: boolean = false;
  lobPenetrationFilter: any = [];
  openlobPenetrationFilter: any = [];
  openRegionalPenetrationFilter: any = [];
  lobPenetrationWidgetName: string;
  openlobPenetrationWidgetName: string;
  openRegionalPenetrationWidgetName: string;
  lobPenetrationData: any = {};
  openlobPenetrationData: any = {};
  openProductTowerPenetrationData: any = {};
  openRegionalPenetrationData: any = {};
  lobPenetrationLoader: boolean = false;
  openlobPenetrationLoader: boolean = false;
  donutPenetrationLoader: boolean = false;
  openregionalPenetrationLoader: boolean = false;
  lobPenetrationFiltersSelectedObj: any = [];
  openlobPenetrationFiltersSelectedObj: any = [];
  lobPenetrationWidgetFilters: any = [];
  openlobPenetrationWidgetFilters: any = [];
  isLobPenetrationResetFilter: boolean = false;
  
  showQualifiedLeads: boolean = false;
  relationalClass: string = "sixteen";
  timegraphFresh: boolean = true;
  timegraphData: any = {}
  totalTimeGraphSlide: number;
  start: number = 0;
  end: number = 20;
  step: number = 20;
  currentSlide: number = 1;
  isPrev: boolean = false;
  isNext: boolean = true;
  timegraphProductSelected: string = "";

  penetrationSvg: any;
  qualifiedLeads: any = []
  penetrationData: any = {};
  stageDonutGraphdata: any = {};
  localData: any; //declare variable Prerana 30-10-2020
  mobileView: boolean = false;
  selectedTabIndex: string;
  productdata:any;
  productColor:any;
  arrayProductColor:any=[];

  productPresentArray:any=[];

finalArray:any=[];
  
  constructor(
    public common: CommonServiceService,
    private v3propensityService : V3PropensityService,
    public breakpointObserver: BreakpointObserver

  ) { }

  ngOnChanges(changes: SimpleChange){
    //console.log('line 130 ==');
    const currentValue = changes['funnelAnalysisData']['currentValue'];
    const previousValue = changes['funnelAnalysisData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      //if (this.funnelAnalysisData['section_data']['sub_section_data']['widgets_present'].indexOf('Relationship Summary') != -1){
        this.showView = true;
        this.sectionName = this.funnelAnalysisData.section_name;
        this.subSectionName = this.funnelAnalysisData['section_data']['sub_section_name'];
        var allWidgetsData = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'];
        let obj={};
  console.log('allWidgetsData ==',allWidgetsData);
        allWidgetsData.forEach((eleW,index) => {   
          //console.log('eleW.widget_name ==',eleW.widget_name)       
          if(eleW.widget_name == 'Qualified Lead From Marketing'){
            this.qualifiedLeads = eleW.widget_data;
            if (!this.common.isEmpty(this.qualifiedLeads)){
              this.showQualifiedLeads = true;
              this.relationalClass = 'twelve';
               
            }
          } else if(eleW.widget_name == 'Regional Penetration'){
  //console.log('Regional Penetration line 157 ==');
            this.penetrationData = eleW.widget_data;
            this.penetrationFilter = eleW.widget_filter;
            this.penetrationWidgetName = eleW.widget_name;
            if(!this.common.isEmpty(this.penetrationData)){
              this.showRegionalPenetration = true;
            }else{
              this.showRegionalPenetration = false;
            }
            
          } else if(eleW.widget_name == 'Stage Donut Graph'){
                      console.log('Stage Donut Graph 189 ==');
            this.stageDonutGraphdata = eleW.widget_data;
            this.stageDonutGraphFilter = eleW.widget_filter;
            this.stageDonutGraphWidgetName = eleW.widget_name;
            if(!this.common.isEmpty(this.stageDonutGraphdata)){
              this.showstageDonutGraph = true;
            }else{
              this.showstageDonutGraph = false;
            }
            
          } else if(eleW.widget_name == 'LOB Penetration'){
            //console.log('LOB Penetrationline 168 ==');
            this.lobPenetrationData = eleW.widget_data;
            this.lobPenetrationFilter = eleW.widget_filter;
            this.lobPenetrationWidgetName = eleW.widget_name;
            this.showLobPenetration = true;
            if(!this.common.isEmpty(this.lobPenetrationData)){
              this.showLobPenetration = true;
            }else{
              this.showLobPenetration = false;
            }
            
          } else if(eleW.widget_name == 'Open LOB Penetration'){
              //console.log('eleW.widget_data line == 175',eleW.widget_data);
              //console.log('eleW.widget_filter line == 176',eleW.widget_filter);
              this.openlobPenetrationData = eleW.widget_data;
              this.openlobPenetrationFilter = eleW.widget_filter;
              this.openlobPenetrationWidgetName = eleW.widget_name;
              this.openshowLobPenetration = true;
              if(!this.common.isEmpty(this.openlobPenetrationData)){
                this.openshowLobPenetration = true;
              }else{
                this.openshowLobPenetration = false;
              }
              
          }else if(eleW.widget_name == 'Open Regional Penetration'){
              //console.log('eleW.widget_data line == 187',eleW.widget_data);
              //console.log('eleW.widget_filter line == 188',eleW.widget_filter);
              this.openRegionalPenetrationData = eleW.widget_data;
              this.openRegionalPenetrationFilter = eleW.widget_filter;
              this.openRegionalPenetrationWidgetName = eleW.widget_name;
              this.openshowRegionalPenetration = true;
              if(!this.common.isEmpty(this.openRegionalPenetrationData)){
                this.openshowRegionalPenetration = true;
              }else{
                this.openshowRegionalPenetration = false;
              }
            
          }else if(eleW.widget_name == 'Product Timeseries'){
            
            if(eleW.widget_data_status){
              this.timegraphData = eleW.widget_data;
              this.timegraphFilter = eleW.widget_filter;
              
              this.timegraphWidgetName = eleW.widget_name;
              
              if (window.innerWidth > 1600){
                this.end = 5;
                this.step = 5;
              }
              this.totalTimeGraphSlide = Math.ceil(this.timegraphData.length / this.step);

         var productAndColorMap=new Map();
         var copyproductAndColorMap=new Map();

         this.productdata =eleW.widget_data[index].product_present[index];
         for(var i=0;i<=eleW.widget_data[index].product_present.length-1;i++){
          let prodData=eleW.widget_data[index].product_present[i];
          productAndColorMap.set(prodData,eleW.widget_data[index].product_data[prodData].product_color);
         }
		  
		      var productAndColorMap1=new Map();
		   
          statictable.map(item=>{
			     productAndColorMap1.set(item.colorcode,item.colorlabel);
          });
            }
          }else if(eleW.widget_name == 'LOB Penetration'){
            if(eleW.widget_data_status){
              this.timegraphFilter = eleW.widget_filter;
              this.timegraphWidgetName = eleW.widget_name;
              
              if (window.innerWidth > 1600){
                this.end = 5;
                this.step = 5;
              }
              this.totalTimeGraphSlide = Math.ceil(this.timegraphData.length / this.step);
            }
           
        
          }else if(eleW.widget_name == 'Relationship Summary'){
              if(eleW.widget_data_status){
                this.showRegionalSummary = true;
                this.filterList = eleW.widget_filter;
                this.widgetName = eleW.widget_name;
                this.relationShipData = eleW.widget_data;
                eleW.widget_filter.forEach(element => {
                  if(element.filter_selected.length > 0){
                    let tempfilterSelectedObj = { "filter_name": element.filter_name, "filter_selected": element.filter_selected};
                    this.filtersSelectedObj = this.pushToArray(this.filtersSelectedObj, tempfilterSelectedObj );
                  }
                });
              }
             
          }else if(eleW.widget_name == 'Open Product Tower Penetration'){
            //console.log('test');
            this.barChartData = eleW.widget_data;
            this.openProductTowerPenetrationData = eleW.widget_data;
            //this.dataNotFound = false;
            //this.createBarChart();
            this.openProductTowerPenetration = true;
            if(!this.common.isEmpty(this.openProductTowerPenetrationData)){
              this.openProductTowerPenetration = true;
            }else{
              this.openProductTowerPenetration = false;
            }
          }
         
        });
      //}
    }
  }

  ngOnInit(){
  //console.log('line 245 == ');
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
    //set mobileView boolean using breakpoint
    this.breakpointObserver
    .observe(['(min-width: 769px)'])
    .subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });
  }

  ngAfterViewInit(){
    //console.log('line 259 == ');
    //console.log('this.penetrationData== ',this.penetrationData);
    if (!this.common.isEmpty(this.penetrationData)){
      //console.log('Regional line 278 sortPenetrationData penetrationData== ');
      this.sortPenetrationData('Regional');
    }
    if (!this.common.isEmpty(this.stageDonutGraphdata)){
      console.log('Regional line 335 Stage Donut penetrationData== ');
      this.sortPenetrationData('Stage Donut');
    }
    if (!this.common.isEmpty(this.lobPenetrationData)){
      //console.log('LOB line 282 sortPenetrationData LOB== ');
      this.sortPenetrationData('LOB');
    }
    if (!this.common.isEmpty(this.openRegionalPenetrationData)){
      //console.log('LOB line 286 sortPenetrationData Open Regional== ');
      this.sortPenetrationData('Open Regional');
    }
    if (!this.common.isEmpty(this.openlobPenetrationData)){
      //console.log('LOB line 292 sortPenetrationData Open Lob== ');
      this.sortPenetrationData('Open Lob');
    }

    if (!this.common.isEmpty(this.openProductTowerPenetrationData)){
      //console.log('create bar chart == ');
      //this.sortPenetrationData('Open Lob');
      this.createBarChart();
    }


    if (!this.common.isEmpty(this.timegraphData)){
      let data = [];
      // if (this.timegraphData.length > this.step){
      //   data = this.timegraphData.slice(this.start,this.end);
      // }else{
      //   data = this.timegraphData;
      // }
      data = this.timegraphData;
      this.drawTimegraph(data);
    }

  }

  sortPenetrationData(chartType){
    //console.log('line 281 == ',chartType);
    if(chartType == 'Regional'){
  //console.log('Regional 374 ==',this.penetrationData);
      const data: any = {}
      for (let key in this.penetrationData){
        if (Math.round(this.penetrationData[key]) > 0){
          data[key] = Math.round(this.penetrationData[key]);
        }
      }
      if (!this.common.isEmpty(data)){
        this.drawRegionalPenetration(data);
      }
    }
    
    if(chartType == 'Stage Donut'){
      //console.log('stage donut 386',this.stageDonutGraphdata);
        const data: any = {}
        for (let key in this.stageDonutGraphdata){
          if (Math.round(this.stageDonutGraphdata[key]) > 0){
            data[key] = Math.round(this.stageDonutGraphdata[key]);
          }
        }
        if (!this.common.isEmpty(data)){
          this.drawStageDonutPenetration(data);
        }
      }
//     if(chartType == 'Regional'){
//       const data: any = {}
//       for (let key in this.penetrationData){
//         if (Math.round(this.penetrationData[key]) > 0){
//           data[key] = Math.round(this.penetrationData[key]);
//         }
//       }
//       if (!this.common.isEmpty(data)){
//         this.drawRegionalPenetration(data);
//       }
//     }
    if(chartType == 'Open Regional'){
        const data: any = {}
        for (let key in this.openRegionalPenetrationData){
          if (Math.round(this.openRegionalPenetrationData[key]) > 0){
            data[key] = Math.round(this.openRegionalPenetrationData[key]);
          }
        }
        if (!this.common.isEmpty(data)){
          this.drawOpenRegionalPenetration(data);
        }
      } else if(chartType == 'LOB'){
      const data: any = {}
      for (let key in this.lobPenetrationData){
        if (Math.round(this.lobPenetrationData[key]) > 0){
          data[key] = Math.round(this.lobPenetrationData[key]);
        }
      }
      if (!this.common.isEmpty(data)){
        this.drawLobPenetration(data);
      }
    }else if(chartType == 'Open Lob'){
        const data: any = {}
        for (let key in this.openlobPenetrationData){
          if (Math.round(this.openlobPenetrationData[key]) > 0){
            data[key] = Math.round(this.openlobPenetrationData[key]);
          }
        }
        if (!this.common.isEmpty(data)){
          //console.log('asdasd ==',this.transformnumber(1145021412);
          this.drawOpenLobPenetration(data);
        }
      }
  }
  
  onSlideTimegraph(slide, slideNo){
    let data = [];
    if (slide == 'next'){
      if (this.currentSlide <= this.totalTimeGraphSlide){
        this.currentSlide +=1;
        if (this.currentSlide == this.totalTimeGraphSlide){
          this.isNext = false;
        }
        this.start = this.start + this.step;
        this.end = this.end + this.step;
        this.isPrev = true;
        data = this.timegraphData.slice(this.start,this.end);
        d3.selectAll("#sf_timechart svg").remove();
        this.drawTimegraph(data);
      }
    }
    if (slide == 'prev'){
      if (this.currentSlide > 1){
        this.currentSlide -=1;
        if (this.currentSlide == 1)
          this.isPrev = false;
        this.start = this.start - this.step;
        this.end = this.end - this.step;
        this.isNext = true;
        data = this.timegraphData.slice(this.start,this.end);
        d3.selectAll("#sf_timechart svg").remove();
        this.drawTimegraph(data);
      }
    }

    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, this.filterList);
  }

  sendTrackData(word = "", filter=[]){
    let filters = (word) ? [] : this.filterList;
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, 'Qualified Leads From Marketing', filters, "", word);
  }

  ngOnDestroy(){
    if (this.opSubscription1){
      this.opSubscription1.unsubscribe();
    }
  }

  drawTimegraph(data){
    let yPosition = 175;
    let distance;
    let linkData = [];
    let circleData = [];

    //const colorArr = ['#ff9999', '#ff0000', '#6666ff', '#33cc33', '#cccc00', '#ff8000', '#4d3388', '#cc66ff', '#6600cc', '#ff6666', '#ff6699', '#c6538c']
    const colorArr = ['#f94144','#f8961e','#f9844a','#f9c74f','#90be6d','#43aa8b','#4d908e','#577590','#277da1','#6c757d']
    
const totalData = data.length - 1;
    var widthCalcDefault = 235; 
    if (window.innerWidth >= 1600) {
      // distance = 300;      
      distance = 270; 
      widthCalcDefault = 280; 
    } else {
      // distance = 210;      
      distance = 270; 
      widthCalcDefault = 280; 
    }
    var width = this.mobileView ? this.timegraphData.length*widthCalcDefault : this.timegraphData.length*widthCalcDefault; //'93%'
    var svg = d3.select(this.timegraph.nativeElement).append('svg')
      .attr('width', width)
      .attr('height', 355)

      const link = d3.linkHorizontal()
      .source(function(d) {
          return [d.source[1], d.source[0]];
      })
      .target(function(d) {
          return [d.target[1], d.target[0]];
      });
      const g = svg.append('g'); //group for product text and region
      const g1 = svg.append('g'); // group for verticle top lines
      const g2 = svg.append('g'); // group for verticle bottom lines
      
      for (var key in data){

        circleData.push(data[key]); 
        var circles = svg.selectAll('circle')
        .data(circleData);
        
        // generate a year circle
        circles.enter()
        .append('circle')
        .attr('cx',(d,i)=>{
          // create data for path generator
          let top = 160;
          let bottom = 160;
          // let topDistance = yPosition - 25;
          // let bottomDistance = yPosition + 25;
          // let endTopDistance = yPosition - (yPosition - Math.round(yPosition/4)) ;
          // let endBottomDistance = yPosition + (yPosition - Math.round(yPosition/4));
          
          var products = [];
          var counter = 0;
          if (this.timegraphFresh){
              products = d.earlybird_product;
              if (products.length > 0 && products.length <= 4){
                d.topLine = true;
                d.bottomLine = false;
              }else if (products.length > 4){
                d.topLine = true;
                d.bottomLine = true;
              }
              products = products.slice(0,8);
          }
          for(let product of products){
              if (counter < 4){ //counter to 4
                  if (this.timegraphFresh){
                    linkData.push({product_data: product, present_region: d['product_data'][product].earlybird_region, color: d['product_data'][product].product_color, source: [yPosition - top,(i * distance) + 80], target: [yPosition - top,(i * distance) + 100]});
                  }
                  top = top - 40;


              }else{
                  if (this.timegraphFresh){
                    linkData.push({product_data: product, present_region: d['product_data'][product].earlybird_region, color: d['product_data'][product].product_color, source: [yPosition + bottom,(i * distance) + 80], target: [yPosition + bottom,(i * distance) + 100]}); 
                  }
                  bottom = bottom - 40;
                }
              counter++;
            this.finalArray.push({color: d['product_data'][product].product_color});
          }
//console.log('count'+JSON.stringify(this.finalArray));
          return (i * distance) + 80;
        })
        .attr('cy', yPosition)
        .attr('r', 25)
        .attr('fill', '#ffcc00')
        .classed("custom_circle", true); 
  
        // line connector for year circle
        // var lines = svg.selectAll('line')
        g.selectAll('line')
        .data(circleData)
        .enter()
        .append('line')
        .attr('x1',(d,i)=>{
          if (i < totalData)
            return (i * distance) + 105;
        })
        .attr('y1',yPosition)
        .attr('x2',(d,i)=>{
          if (i < totalData)
            return (i * distance) + distance + 80;
        })
        .attr('y2',yPosition)
        .attr('stroke', 'grey')
        
        // verticle top lines
        g1.selectAll('line')
        .data(circleData)
        .enter()
        .append('line')
        .attr('x1',(d,i)=>{
          if (d.topLine)
              return (i * distance) + 80
        })
        .attr('y1',(d,i)=>{
          if (d.topLine)  
              return yPosition - 25
        })
        .attr('x2',(d,i)=>{
          if (d.topLine)
              return (i * distance) + 80
        })
        .attr('y2',d=>{
          if (d.topLine)  
              return yPosition - 160
        })
        .attr('stroke-width','2px')
        .attr('stroke', '#ffcc00')

        // Verticle bottom lines
        g2.selectAll('line')
        .data(circleData)
        .enter()
        .append('line')
        .attr('x1',(d,i)=>{
          if (d.bottomLine)
              return (i * distance) + 80
        })
        .attr('y1',(d,i)=>{
          if (d.bottomLine)  
              return yPosition + 25
        })
        .attr('x2',(d,i)=>{
          if (d.bottomLine)
              return (i * distance) + 80
        })
        .attr('y2',d=>{
          if (d.bottomLine)  
              return yPosition + 160
        })
        .attr('stroke-width','2px')
        .attr('stroke', '#ffcc00')

        // Show year inside circle
        var texts = svg.selectAll('text')
        .data(circleData);
  
        texts.enter()
        .append('text')
        .attr('x',(d,i)=>{
          return (i * distance) + 65;
        })
        .attr('y',(yPosition + 5))
        .attr('fill', '#000000')
        .text((d,i)=>{
          return d.year;
        })
      }

      // path generator for products line
      svg.selectAll("path")
      .data(linkData)
      .enter()
      .append("path")
      .attr('fill', 'none')
      .attr('stroke', '#ffcc00')
      .attr('stroke-width','2px')
      .attr("d", link)
      .classed("link", true);

    // line end circle
    g.selectAll("circle")
        .data(linkData)
        .enter()
        .append("circle")
        .attr("cx", d => {
          return d.target[1];
        })
        .attr("cy", d => {
          return d.target[0];
        })
        .attr("r", 3)
        .attr('fill', '#ffcc00')
        .classed("circle", true);

    // product text
    var text1 = g
      .selectAll("text")
      .data(linkData)
      .enter()
      .append('text')

    text1.append('tspan')
    .attr("font-size", "10px")
    .attr("color","#000000")
    .attr("font-weight", "600")
    .attr("letter-spacing", "1px")
    .attr("text-anchor", "right")
    .attr("fill", d=> colorArr[d.color])
    .attr('x',(d,i)=>{
      return d.target[1]+10;
    })
    .attr('y',(d,i)=>{
      return d.target[0];
    })
    .text(d => {
      return d.product_data;
    })
    
    if (this.timegraphFresh){
      text1.append('tspan')
      .attr("font-size", "10px")
      .attr("color", "#cccccc")
      .attr("text-anchor", "right")
      .attr("fill", d=> colorArr[d.color])
      .attr('x',(d,i)=>{
        return d.target[1]+10;
      })
      .attr('y',(d,i)=>{
        return d.target[0] + 15;
      })
      .text(d => {
        return d.present_region;
      })
    }
var arrFinalColorCodes:any=[];
var  isflagcolor1:boolean=true;
var  isflagcolor2:boolean=true;
var  isflagcolor3:boolean=true;
var  isflagcolor4:boolean=true;
var  isflagcolor5:boolean=true;
var  isflagcolor6:boolean=true;
var  isflagcolor7:boolean=true;
var  isflagcolor8:boolean=true;
var  isflagcolor9:boolean=true;
var  isflagcolor10:boolean=true;


//console.log('finalArray'+JSON.stringify(this.finalArray));

   this.finalArray.forEach((item,index) => {
   if(item.color==1 && isflagcolor1==true){
     arrFinalColorCodes.push(item);
     isflagcolor1=false;
   }
  else if(item.color==2 && isflagcolor2){
    arrFinalColorCodes.push(item);
    isflagcolor2=false;
  }
  else if(item.color==3 && isflagcolor3){
    arrFinalColorCodes.push(item);
    isflagcolor3=false;
  }
  else if(item.color==4 && isflagcolor4){
    arrFinalColorCodes.push(item);
    isflagcolor4=false;
  }
  else if(item.color==5 && isflagcolor5){
    arrFinalColorCodes.push(item);
    isflagcolor5=false;
  }
  else if(item.color==6 && isflagcolor6){
    arrFinalColorCodes.push(item);
    isflagcolor6=false;
  }
  else if(item.color==7 && isflagcolor7){
    arrFinalColorCodes.push(item);
    isflagcolor7=false;
  }
  else if(item.color==8 && isflagcolor8){
    arrFinalColorCodes.push(item);
    isflagcolor8=false;
  }
  else if(item.color==9 && isflagcolor9){
    arrFinalColorCodes.push(item);
    isflagcolor9=false;
  }
  else if(item.color==10 && isflagcolor10){
    arrFinalColorCodes.push(item);
    isflagcolor10=false;
  }
});

this.arrayProductColor=arrFinalColorCodes;
//console.log('item'+JSON.stringify(this.arrayProductColor));
}

drawOpenRegionalPenetration(data){
    
      var width = this.mobileView ? 370 : 450; //370
      var height = this.mobileView ? 150 : 350;
      var margin = 0;
  
      // The radius of the pieplot is half the width or half the height (smallest one). I subtract a bit of margin.
      var radius = Math.min(width, height) / 2 - margin
  
      // append the svg object to the div called 'my_dataviz'
      var svg = d3.select(this.openpenetrationChart.nativeElement)
      .append("svg")
      .attr("width", width)
      .attr("height", height)
      .append("g")
      .attr("transform", "translate(" + width / 2 + "," + height / 2 + ")");
  
      // set the color scale
      const colorsScale = ['#0066cc', '#ff5c33', '#129184', '#ffff66', '#9933ff']
      
      var color = d3.scaleOrdinal()
        .domain(data)
        .range(colorsScale);
  
      // Compute the position of each group on the pie:
      var pie = d3.pie()
        .sort(null) // Do not sort group by size
        .value(function(d) {return d.value; })
      var data_ready = pie(d3.entries(data))
  
      // The arc generator
      var arc = d3.arc()
        .innerRadius(radius * 0.5)         // This is the size of the donut hole
        .outerRadius(radius * 0.7)
  
      // Another arc that won't be drawn. Just for labels positioning
      var outerArc = d3.arc()
        .innerRadius(radius * 0.8)
        .outerRadius(radius * 0.8)
  
      // Build the pie chart: Basically, each part of the pie is a path that we build using the arc function.
      svg
        .selectAll('allSlices')
        .data(data_ready)
        .enter()
        .append('path')
        .attr('d', arc)
        .attr('fill', function(d){ return(color(d.data.key)) })
        .attr("stroke", "white")
        .style("stroke-width", "2px")
        .style("opacity", 0.7)
        .on("mouseover",function(d){
          var number = d.value;
          let hasMinus = String(number).charAt(0) === '-' ? true:false;
          number =  String(number).charAt(0) === '-' ?
                  + String(number).substring(1, number.length)  : number;
          // hundreds
          if(number <= 999){
            number = number ;
          }
          // thousands
          else if(number >= 1000 && number <= 999999){
            number = (number / 1000).toFixed(1) + 'K';
          }
          // millions
          else if(number >= 1000000 && number <= 999999999){
            number = (number / 1000000).toFixed(1) + 'M';
          }
          // billions
          else if(number >= 1000000000 && number <= 999999999999){
            number = (number / 1000000000).toFixed(1) + 'B';
          }
          d3.select("#open_regional_penetration_tooltip")
            .style("opacity", 1)
            .html('<p style="margin-bottom: 5px">'+d.data.key+'</p> <p style="margin-bottom: 5px">'+ number + '</p>');
        })
        .on("mouseout",function(d){
          d3.select("#open_regional_penetration_tooltip")
            .style("opacity", 0);
        })
  
      // Add the polylines between chart and labels:
      svg
         .selectAll('allPolylines')
         .data(data_ready)
         .enter()
         .append('polyline')
           .attr("stroke", function(d){ return(color(d.data.key)) })
           .style("fill", "none")
           .attr("stroke-width", 1)
           .attr('points', function(d) {
            var posA = arc.centroid(d) // line insertion in the slice
            var posB = outerArc.centroid(d) // line break: we use the other arc generator that has been built only for that
            var posC = outerArc.centroid(d); // Label position = almost the same as posB
           var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2 // we need the angle to see if the X position will be at the extreme right or extreme left
            posC[0] = radius * 0.70 * (midangle < Math.PI ? 1 : -1); // multiply by 1 or -1 to put it on the right or on the left
            return [posA, posB, posC]
          })
  
      // Add the polylines between chart and labels:
  var pos_1:any= [];
       svg
         .selectAll('allLabels')
         .data(data_ready)
         .enter()
         .append('text')
           .text( function(d) { 
            var number = d.value;
            let hasMinus = String(number).charAt(0) === '-' ? true:false;
            number =  String(number).charAt(0) === '-' ?
                    + String(number).substring(1, number.length)  : number;
            // hundreds
            if(number <= 999){
              number = number ;
            }
            // thousands
            else if(number >= 1000 && number <= 999999){
              number = (number / 1000).toFixed(1) + 'K';
            }
            // millions
            else if(number >= 1000000 && number <= 999999999){
              number = (number / 1000000).toFixed(1) + 'M';
            }
            // billions
            else if(number >= 1000000000 && number <= 999999999999){
              number = (number / 1000000000).toFixed(1) + 'B';
            }
             return d.data.key + '('+ number +')'
          })
           .style('font-size','10px')
          .attr('transform', function(d) {
              var pos = outerArc.centroid(d);
              var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
  
              pos_1.forEach((element,i)=>{
                if(  Math.abs(element - pos[1]) < 10){
                  pos[1] = pos[1] + 15;
                }
              })
              
               pos_1.push(pos[1]);
               pos[0] = radius * 0.74 * (midangle < Math.PI ? 1 : -1);
               return 'translate(' + pos + ')';
           })
           .style('text-anchor', function(d) {
               var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
               return (midangle < Math.PI ? 'start' : 'end')
          })
  
       const l = svg.append('g')
          	.attr('transform', `translate(0,${height-20})`);
          ;
  
       const xl = d3.scaleBand()
          	.range([0, width])
          	.padding(0.3)
          	.domain(data_ready.map((d,i) => {
          		return d.data.key;
          	}))
          ;
        // var legendHeight = this.mobileView ? '50%' : '100%';
        if(this.mobileView)
          var legendHeight = '150vw';
        else
          var legendHeight = '100%';
  
        var legend = d3.select(this.openpenetrationLegend.nativeElement).append('svg')
        .attr('width', legendHeight)
        .attr('height', 20)
  
        var circles = legend.selectAll('circle')
        .data(data_ready)
  
        circles.enter()
        .append('circle')
        .attr('cx',(d,i)=>{
          return (i * 90) + 5;
        })
        .attr('cy', 10)
        .attr('r', 5)
        .attr('fill', function(d){ return(color(d.data.key)) })
  
        var texts = legend.selectAll('text')
        .data(data_ready);
          
        texts.enter()
        .append('text')
        .attr('x',(d,i)=>{
          return (i * 90) + 15;
        })
        .attr('y',15)
        .attr('fill', '#333')
        .text((d,i)=>{
          return d.data.key 
        })
    }

  drawStageDonutPenetration(data){
      
        var width = this.mobileView ? 370 : 550; //370
        var height = this.mobileView ? 150 : 350;
        var margin = 0;
    
        // The radius of the pieplot is half the width or half the height (smallest one). I subtract a bit of margin.
        var radius = Math.min(width, height) / 2 - margin
        
        // append the svg object to the div called 'my_dataviz'
        var svg = d3.select(this.stageDonutPenetrationChart.nativeElement)
        .append("svg")
        .attr("width", width)
        .attr("height", height)
        .append("g")
        .attr("transform", "translate(" + width / 2 + "," + height / 2 + ")");
    
        // set the color scale
        const colorsScale = ['#0066cc', '#ff5c33', '#129184', '#ffff66', '#9933ff']
        
        var color = d3.scaleOrdinal()
          .domain(data)
          .range(colorsScale);
    
        // Compute the position of each group on the pie:
        var pie = d3.pie()
          .sort(null) // Do not sort group by size
          .value(function(d) {return d.value; })
        var data_ready = pie(d3.entries(data))
    
        // The arc generator
        var arc = d3.arc()
          .innerRadius(radius * 0.5)         // This is the size of the donut hole
          .outerRadius(radius * 0.7)
    
        // Another arc that won't be drawn. Just for labels positioning
        var outerArc = d3.arc()
          .innerRadius(radius * 0.8)
          .outerRadius(radius * 0.8)
    
        // Build the pie chart: Basically, each part of the pie is a path that we build using the arc function.
        svg
          .selectAll('allSlices')
          .data(data_ready)
          .enter()
          .append('path')
          .attr('d', arc)
          .attr('fill', function(d){ return(color(d.data.key)) })
          .attr("stroke", "white")
          .style("stroke-width", "2px")
          .style("opacity", 0.7)
          .on("mouseover",function(d){
            //var numbervalue = this.transformnumber(d.value);
            var number = d.value;
            let hasMinus = String(number).charAt(0) === '-' ? true:false;
            number =  String(number).charAt(0) === '-' ?
                    + String(number).substring(1, number.length)  : number;
                // hundreds
                if(number <= 999){
                  number = number ;
                }
                // thousands
                else if(number >= 1000 && number <= 999999){
                  number = (number / 1000).toFixed(1) + 'K';
                }
                // millions
                else if(number >= 1000000 && number <= 999999999){
                  number = (number / 1000000).toFixed(1) + 'M';
                }
                // billions
                else if(number >= 1000000000 && number <= 999999999999){
                  number = (number / 1000000000).toFixed(1) + 'B';
                }
                // if(hasMinus){
                //   return '-'+number;
                // }else
                // {
                //   return number;
                // }
            d3.select("#donut_penetration_tooltip")
              .style("opacity", 1)
              .html('<p style="margin-bottom: 5px">'+d.data.key+'</p> <p style="margin-bottom: 5px">'+number + '</p>');
          })
          .on("mouseout",function(d){
            d3.select("#donut_penetration_tooltip")
              .style("opacity", 0);
          })
    
        // Add the polylines between chart and labels:
         svg
           .selectAll('allPolylines')
           .data(data_ready)
           .enter()
           .append('polyline')
            .attr("stroke", function(d){ return(color(d.data.key)) })
             .style("fill", "none")
             .attr("stroke-width", 1)
             .attr('points', function(d) {
               var posA = arc.centroid(d) // line insertion in the slice
               var posB = outerArc.centroid(d) // line break: we use the other arc generator that has been built only for that
               var posC = outerArc.centroid(d); // Label position = almost the same as posB
               var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2 // we need the angle to see if the X position will be at the extreme right or extreme left
               posC[0] = radius * 0.70 * (midangle < Math.PI ? 1 : -1); // multiply by 1 or -1 to put it on the right or on the left
               return [posA, posB, posC]
             })
    
        // Add the polylines between chart and labels:
        var pos_1:any= [];
         svg
           .selectAll('allLabels')
           .data(data_ready)
           .enter()
           .append('text')
             .text( function(d) { 
            //var numbervalue = this.transformnumber(d.value);
            var number = d.value;
            let hasMinus = String(number).charAt(0) === '-' ? true:false;
            number =  String(number).charAt(0) === '-' ?
                    + String(number).substring(1, number.length)  : number;
                // hundreds
                if(number <= 999){
                  number = number ;
                }
                // thousands
                else if(number >= 1000 && number <= 999999){
                  number = (number / 1000).toFixed(1) + 'K';
                }
                // millions
                else if(number >= 1000000 && number <= 999999999){
                  number = (number / 1000000).toFixed(1) + 'M';
                }
                // billions
                else if(number >= 1000000000 && number <= 999999999999){
                  number = (number / 1000000000).toFixed(1) + 'B';
                }
              return d.data.key + '('+ number +')'
             })
             .style('font-size','10px')
             .attr('transform', function(d) {
                  var pos = outerArc.centroid(d);
                  var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
                  pos_1.forEach((element,i)=>{
                    // console.log('pos[1] ==',pos[1]);
                    // console.log('element ==',element);
                    // console.log('maths element - pos[1] ==',Math.abs(element - pos[1]));
                    // console.log('element - pos[1] ==',element - pos[1]);
  
                    if(  Math.abs(element - pos[1]) < 10){
                      pos[1] = pos[1] + 15;
                    }
                  })
    
                  pos_1.push(pos[1]);
                 pos[0] = radius * 0.74 * (midangle < Math.PI ? 1 : -1);
                 return 'translate(' + pos + ')';
            })
             .style('text-anchor', function(d) {
                 var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
                 return (midangle < Math.PI ? 'start' : 'end')
            })
    
         const l = svg.append('g')
            	.attr('transform', `translate(0,${height-20})`);
            ;
    
         const xl = d3.scaleBand()
            	.range([0, width])
            	.padding(0.3)
            	.domain(data_ready.map((d,i) => {
            		return d.data.key;
            	}))
            ;
          
          
          if(this.mobileView)
            var legendHeight = '150vw';
          else
            var legendHeight = '700px';
            //var legendHeight = '100%';
          var legend = d3.select(this.stageDonutPenetrationLegend.nativeElement).append('svg')
          .attr('width',legendHeight)
          .attr('height', 20)
    
          var circles = legend.selectAll('circle')
          .data(data_ready)
    
          circles.enter()
          .append('circle')
          .attr('cx',(d,i)=>{
            return (i * 200) + 5;
          })
          .attr('cy', 10)
          .attr('r', 5)
          .attr('fill', function(d){ return(color(d.data.key)) })
    
          var texts = legend.selectAll('text')
          .data(data_ready);
            
          texts.enter()
          .append('text')
          .attr('x',(d,i)=>{
            return (i * 200) + 15;
          })
          .attr('y',15)
          .attr('fill', '#333')
          .text((d,i)=>{
            return d.data.key;
          })
      }
  
  drawRegionalPenetration(data){
    
    var width = this.mobileView ? 370 : 450; //370
    var height = this.mobileView ? 150 : 350;
    var margin = 0;

    // The radius of the pieplot is half the width or half the height (smallest one). I subtract a bit of margin.
    var radius = Math.min(width, height) / 2 - margin

    // append the svg object to the div called 'my_dataviz'
    var svg = d3.select(this.penetrationChart.nativeElement)
    .append("svg")
    .attr("width", width)
    .attr("height", height)
    .append("g")
    .attr("transform", "translate(" + width / 2 + "," + height / 2 + ")");

    // set the color scale
    const colorsScale = ['#0066cc', '#ff5c33', '#129184', '#ffff66', '#9933ff']
    
    var color = d3.scaleOrdinal()
      .domain(data)
      .range(colorsScale);

    // Compute the position of each group on the pie:
    var pie = d3.pie()
      .sort(null) // Do not sort group by size
      .value(function(d) {return d.value; })
    var data_ready = pie(d3.entries(data))

    // The arc generator
    var arc = d3.arc()
      .innerRadius(radius * 0.5)         // This is the size of the donut hole
      .outerRadius(radius * 0.7)

    // Another arc that won't be drawn. Just for labels positioning
    var outerArc = d3.arc()
      .innerRadius(radius * 0.8)
      .outerRadius(radius * 0.8)

    // Build the pie chart: Basically, each part of the pie is a path that we build using the arc function.
    svg
      .selectAll('allSlices')
      .data(data_ready)
      .enter()
      .append('path')
      .attr('d', arc)
      .attr('fill', function(d){ return(color(d.data.key)) })
      .attr("stroke", "white")
      .style("stroke-width", "2px")
      .style("opacity", 0.7)
      .on("mouseover",function(d){
        d3.select("#penetration_tooltip")
          .style("opacity", 1)
          .html('<p style="margin-bottom: 5px">'+d.data.key+'</p> <p style="margin-bottom: 5px">'+ Math.round(d.value) + '%</p>');
      })
      .on("mouseout",function(d){
        d3.select("#penetration_tooltip")
          .style("opacity", 0);
      })

    // Add the polylines between chart and labels:
    svg
       .selectAll('allPolylines')
       .data(data_ready)
       .enter()
       .append('polyline')
         .attr("stroke", function(d){ return(color(d.data.key)) })
         .style("fill", "none")
         .attr("stroke-width", 1)
         .attr('points', function(d) {
          var posA = arc.centroid(d) // line insertion in the slice
          var posB = outerArc.centroid(d) // line break: we use the other arc generator that has been built only for that
          var posC = outerArc.centroid(d); // Label position = almost the same as posB
         var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2 // we need the angle to see if the X position will be at the extreme right or extreme left
          posC[0] = radius * 0.70 * (midangle < Math.PI ? 1 : -1); // multiply by 1 or -1 to put it on the right or on the left
          return [posA, posB, posC]
        })

    // Add the polylines between chart and labels:
var pos_1:any= [];
     svg
       .selectAll('allLabels')
       .data(data_ready)
       .enter()
       .append('text')
         .text( function(d) { 
           return d.data.key + '('+ d.value +'%)'
        })
         .style('font-size','10px')
        .attr('transform', function(d) {
            var pos = outerArc.centroid(d);
            var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2

            pos_1.forEach((element,i)=>{
              if(  Math.abs(element - pos[1]) < 10){
                pos[1] = pos[1] + 15;
              }
            })
            
             pos_1.push(pos[1]);
             pos[0] = radius * 0.74 * (midangle < Math.PI ? 1 : -1);
             return 'translate(' + pos + ')';
         })
         .style('text-anchor', function(d) {
             var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
             return (midangle < Math.PI ? 'start' : 'end')
        })

     const l = svg.append('g')
        	.attr('transform', `translate(0,${height-20})`);
        ;

     const xl = d3.scaleBand()
        	.range([0, width])
        	.padding(0.3)
        	.domain(data_ready.map((d,i) => {
        		return d.data.key;
        	}))
        ;
      // var legendHeight = this.mobileView ? '50%' : '100%';
      if(this.mobileView)
        var legendHeight = '150vw';
      else
        var legendHeight = '100%';

      var legend = d3.select(this.penetrationLegend.nativeElement).append('svg')
      .attr('width', legendHeight)
      .attr('height', 20)

      var circles = legend.selectAll('circle')
      .data(data_ready)

      circles.enter()
      .append('circle')
      .attr('cx',(d,i)=>{
        return (i * 90) + 5;
      })
      .attr('cy', 10)
      .attr('r', 5)
      .attr('fill', function(d){ return(color(d.data.key)) })

      var texts = legend.selectAll('text')
      .data(data_ready);
        
      texts.enter()
      .append('text')
      .attr('x',(d,i)=>{
        return (i * 90) + 15;
      })
      .attr('y',15)
      .attr('fill', '#333')
      .text((d,i)=>{
        return d.data.key 
      })
  }
  drawLobPenetration(data){
    
    var width = this.mobileView ? 370 : 450; //370
    var height = this.mobileView ? 150 : 350;
    var margin = 0;

    // The radius of the pieplot is half the width or half the height (smallest one). I subtract a bit of margin.
    var radius = Math.min(width, height) / 2 - margin
    
    // append the svg object to the div called 'my_dataviz'
    var svg = d3.select(this.lobPenetrationChart.nativeElement)
    .append("svg")
    .attr("width", width)
    .attr("height", height)
    .append("g")
    .attr("transform", "translate(" + width / 2 + "," + height / 2 + ")");

    // set the color scale
    const colorsScale = ['#0066cc', '#ff5c33', '#129184', '#ffff66', '#9933ff']
    
    var color = d3.scaleOrdinal()
      .domain(data)
      .range(colorsScale);

    // Compute the position of each group on the pie:
    var pie = d3.pie()
      .sort(null) // Do not sort group by size
      .value(function(d) {return d.value; })
    var data_ready = pie(d3.entries(data))

    // The arc generator
    var arc = d3.arc()
      .innerRadius(radius * 0.5)         // This is the size of the donut hole
      .outerRadius(radius * 0.7)

    // Another arc that won't be drawn. Just for labels positioning
    var outerArc = d3.arc()
      .innerRadius(radius * 0.8)
      .outerRadius(radius * 0.8)

    // Build the pie chart: Basically, each part of the pie is a path that we build using the arc function.
    svg
      .selectAll('allSlices')
      .data(data_ready)
      .enter()
      .append('path')
      .attr('d', arc)
      .attr('fill', function(d){ return(color(d.data.key)) })
      .attr("stroke", "white")
      .style("stroke-width", "2px")
      .style("opacity", 0.7)
      .on("mouseover",function(d){
        d3.select("#lobPenetration_tooltip")
          .style("opacity", 1)
          .html('<p style="margin-bottom: 5px">'+d.data.key+'</p> <p style="margin-bottom: 5px">'+ Math.round(d.value) + '%</p>');
      })
      .on("mouseout",function(d){
        d3.select("#lobPenetration_tooltip")
          .style("opacity", 0);
      })

    // Add the polylines between chart and labels:
     svg
       .selectAll('allPolylines')
       .data(data_ready)
       .enter()
       .append('polyline')
        .attr("stroke", function(d){ return(color(d.data.key)) })
         .style("fill", "none")
         .attr("stroke-width", 1)
         .attr('points', function(d) {
           var posA = arc.centroid(d) // line insertion in the slice
           var posB = outerArc.centroid(d) // line break: we use the other arc generator that has been built only for that
           var posC = outerArc.centroid(d); // Label position = almost the same as posB
           var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2 // we need the angle to see if the X position will be at the extreme right or extreme left
           posC[0] = radius * 0.70 * (midangle < Math.PI ? 1 : -1); // multiply by 1 or -1 to put it on the right or on the left
           return [posA, posB, posC]
         })

    // Add the polylines between chart and labels:
    var pos_1:any= [];
     svg
       .selectAll('allLabels')
       .data(data_ready)
       .enter()
       .append('text')
         .text( function(d) { 
          return d.data.key + '('+ d.value +'%)'
         })
         .style('font-size','10px')
         .attr('transform', function(d) {
              var pos = outerArc.centroid(d);
              var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
              pos_1.forEach((element,i)=>{
                if(  Math.abs(element - pos[1]) < 10){
                  pos[1] = pos[1] + 15;
                }
              })

              pos_1.push(pos[1]);
             pos[0] = radius * 0.74 * (midangle < Math.PI ? 1 : -1);
             return 'translate(' + pos + ')';
        })
         .style('text-anchor', function(d) {
             var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
             return (midangle < Math.PI ? 'start' : 'end')
        })

     const l = svg.append('g')
        	.attr('transform', `translate(0,${height-20})`);
        ;

     const xl = d3.scaleBand()
        	.range([0, width])
        	.padding(0.3)
        	.domain(data_ready.map((d,i) => {
        		return d.data.key;
        	}))
        ;
      
      
      if(this.mobileView)
        var legendHeight = '150vw';
      else
        var legendHeight = '100%';
      var legend = d3.select(this.lobPenetrationLegend.nativeElement).append('svg')
      .attr('width',legendHeight)
      .attr('height', 20)

      var circles = legend.selectAll('circle')
      .data(data_ready)

      circles.enter()
      .append('circle')
      .attr('cx',(d,i)=>{
        return (i * 90) + 5;
      })
      .attr('cy', 10)
      .attr('r', 5)
      .attr('fill', function(d){ return(color(d.data.key)) })

      var texts = legend.selectAll('text')
      .data(data_ready);
        
      texts.enter()
      .append('text')
      .attr('x',(d,i)=>{
        return (i * 90) + 15;
      })
      .attr('y',15)
      .attr('fill', '#333')
      .text((d,i)=>{
        return d.data.key;
      })
  }
drawOpenLobPenetration(data){
      
      var width = this.mobileView ? 370 : 450; //370
      var height = this.mobileView ? 150 : 350;
      var margin = 0;
  
      // The radius of the pieplot is half the width or half the height (smallest one). I subtract a bit of margin.
      var radius = Math.min(width, height) / 2 - margin
      
      // append the svg object to the div called 'my_dataviz'
      var svg = d3.select(this.openlobPenetrationChart.nativeElement)
      .append("svg")
      .attr("width", width)
      .attr("height", height)
      .append("g")
      .attr("transform", "translate(" + width / 2 + "," + height / 2 + ")");
  
      // set the color scale
      const colorsScale = ['#0066cc', '#ff5c33', '#129184', '#ffff66', '#9933ff']
      
      var color = d3.scaleOrdinal()
        .domain(data)
        .range(colorsScale);
  
      // Compute the position of each group on the pie:
      var pie = d3.pie()
        .sort(null) // Do not sort group by size
        .value(function(d) {return d.value; })
      var data_ready = pie(d3.entries(data))
  
      // The arc generator
      var arc = d3.arc()
        .innerRadius(radius * 0.5)         // This is the size of the donut hole
        .outerRadius(radius * 0.7)
  
      // Another arc that won't be drawn. Just for labels positioning
      var outerArc = d3.arc()
        .innerRadius(radius * 0.8)
        .outerRadius(radius * 0.8)
  
      // Build the pie chart: Basically, each part of the pie is a path that we build using the arc function.
      svg
        .selectAll('allSlices')
        .data(data_ready)
        .enter()
        .append('path')
        .attr('d', arc)
        .attr('fill', function(d){ return(color(d.data.key)) })
        .attr("stroke", "white")
        .style("stroke-width", "2px")
        .style("opacity", 0.7)
        .on("mouseover",function(d){
          //var numbervalue = this.transformnumber(d.value);
          var number = d.value;
          let hasMinus = String(number).charAt(0) === '-' ? true:false;
          number =  String(number).charAt(0) === '-' ?
                  + String(number).substring(1, number.length)  : number;
              // hundreds
              if(number <= 999){
                number = number ;
              }
              // thousands
              else if(number >= 1000 && number <= 999999){
                number = (number / 1000).toFixed(1) + 'K';
              }
              // millions
              else if(number >= 1000000 && number <= 999999999){
                number = (number / 1000000).toFixed(1) + 'M';
              }
              // billions
              else if(number >= 1000000000 && number <= 999999999999){
                number = (number / 1000000000).toFixed(1) + 'B';
              }
              // if(hasMinus){
              //   return '-'+number;
              // }else
              // {
              //   return number;
              // }
          d3.select("#open_lob_penetration_tooltip")
            .style("opacity", 1)
            .html('<p style="margin-bottom: 5px">'+d.data.key+'</p> <p style="margin-bottom: 5px">'+number + '</p>');
        })
        .on("mouseout",function(d){
          d3.select("#open_lob_penetration_tooltip")
            .style("opacity", 0);
        })
  
      // Add the polylines between chart and labels:
       svg
         .selectAll('allPolylines')
         .data(data_ready)
         .enter()
         .append('polyline')
          .attr("stroke", function(d){ return(color(d.data.key)) })
           .style("fill", "none")
           .attr("stroke-width", 1)
           .attr('points', function(d) {
             var posA = arc.centroid(d) // line insertion in the slice
             var posB = outerArc.centroid(d) // line break: we use the other arc generator that has been built only for that
             var posC = outerArc.centroid(d); // Label position = almost the same as posB
             var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2 // we need the angle to see if the X position will be at the extreme right or extreme left
             posC[0] = radius * 0.70 * (midangle < Math.PI ? 1 : -1); // multiply by 1 or -1 to put it on the right or on the left
             return [posA, posB, posC]
           })
  
      // Add the polylines between chart and labels:
      var pos_1:any= [];
       svg
         .selectAll('allLabels')
         .data(data_ready)
         .enter()
         .append('text')
           .text( function(d) { 
          //var numbervalue = this.transformnumber(d.value);
          var number = d.value;
          let hasMinus = String(number).charAt(0) === '-' ? true:false;
          number =  String(number).charAt(0) === '-' ?
                  + String(number).substring(1, number.length)  : number;
              // hundreds
              if(number <= 999){
                number = number ;
              }
              // thousands
              else if(number >= 1000 && number <= 999999){
                number = (number / 1000).toFixed(1) + 'K';
              }
              // millions
              else if(number >= 1000000 && number <= 999999999){
                number = (number / 1000000).toFixed(1) + 'M';
              }
              // billions
              else if(number >= 1000000000 && number <= 999999999999){
                number = (number / 1000000000).toFixed(1) + 'B';
              }
            return d.data.key + '('+ number +')'
           })
           .style('font-size','10px')
           .attr('transform', function(d) {
                var pos = outerArc.centroid(d);
                var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
                pos_1.forEach((element,i)=>{
                  // console.log('pos[1] ==',pos[1]);
                  // console.log('element ==',element);
                  // console.log('maths element - pos[1] ==',Math.abs(element - pos[1]));
                  // console.log('element - pos[1] ==',element - pos[1]);

                  if(  Math.abs(element - pos[1]) < 10){
                    pos[1] = pos[1] + 15;
                  }
                })
  
                pos_1.push(pos[1]);
               pos[0] = radius * 0.74 * (midangle < Math.PI ? 1 : -1);
               return 'translate(' + pos + ')';
          })
           .style('text-anchor', function(d) {
               var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
               return (midangle < Math.PI ? 'start' : 'end')
          })
  
       const l = svg.append('g')
          	.attr('transform', `translate(0,${height-20})`);
          ;
  
       const xl = d3.scaleBand()
          	.range([0, width])
          	.padding(0.3)
          	.domain(data_ready.map((d,i) => {
          		return d.data.key;
          	}))
          ;
        
        
        if(this.mobileView)
          var legendHeight = '150vw';
        else
          var legendHeight = '100%';
        var legend = d3.select(this.openlobPenetrationLegend.nativeElement).append('svg')
        .attr('width',legendHeight)
        .attr('height', 20)
  
        var circles = legend.selectAll('circle')
        .data(data_ready)
  
        circles.enter()
        .append('circle')
        .attr('cx',(d,i)=>{
          return (i * 90) + 5;
        })
        .attr('cy', 10)
        .attr('r', 5)
        .attr('fill', function(d){ return(color(d.data.key)) })
  
        var texts = legend.selectAll('text')
        .data(data_ready);
          
        texts.enter()
        .append('text')
        .attr('x',(d,i)=>{
          return (i * 90) + 15;
        })
        .attr('y',15)
        .attr('fill', '#333')
        .text((d,i)=>{
          return d.data.key;
        })
    }

  

  onFilterApply(selectOptionArg,selectedFilterName){
    
    let tempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
    this.filtersSelectedObj = this.pushToArray(this.filtersSelectedObj, tempfilterSelectedObj );
    
    this.widgetFilters = this.filtersSelectedObj.filter(res=>{
      if (res.filter_selected.length > 0){
        return res;
      }
    });
    
    if (!this.common.isEmpty(this.widgetFilters)){
      this.isResetFilter = true;
    }else{
      this.isResetFilter = false;
    }
    
    this.requestWithFilter(this.widgetFilters, this.widgetName, 'section1');
  }
  onPenetrationFilterApply(selectOptionArg,selectedFilterName){ 
    
    let tempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
    this.penetrationFiltersSelectedObj= this.pushToArray(this.penetrationFiltersSelectedObj, tempfilterSelectedObj );
    
    this.penetrationWidgetFilters = this.penetrationFiltersSelectedObj.filter(res=>{
      if (res.filter_selected.length > 0){
        return res;
      }
    });

    if (!this.common.isEmpty(this.penetrationWidgetFilters)){
      this.isPenetrationResetFilter = true;
    }else{
      this.isPenetrationResetFilter = false;
    }
    this.requestWithFilter(this.penetrationWidgetFilters,this.penetrationWidgetName, 'section2');
  }

    donutPenetrationFilterApply(selectOptionArg,selectedFilterName){ 
        let donuttempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
        this.donutpenetrationFiltersSelectedObj= this.pushToArray(this.donutpenetrationFiltersSelectedObj, donuttempfilterSelectedObj );
        
        this.donutpenetrationWidgetFilters = this.donutpenetrationFiltersSelectedObj.filter(res=>{
          if (res.filter_selected.length > 0){
            return res;
          }
        });
    
        if (!this.common.isEmpty(this.donutpenetrationWidgetFilters)){
          this.donutPenetrationResetFilter = true;
        }else{
          this.donutPenetrationResetFilter = false;
        }
        this.requestWithFilter(this.donutpenetrationWidgetFilters,this.stageDonutGraphWidgetName, 'section7');
      }

    openonPenetrationFilterApply(selectOptionArg,selectedFilterName){ 
      //console.log('openonPenetrationFilterApply 1368 ==',this.openonPenetrationFilterApply);
      let opentempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
      this.openpenetrationFiltersSelectedObj= this.pushToArray(this.openpenetrationFiltersSelectedObj, opentempfilterSelectedObj );
      
      this.openpenetrationWidgetFilters = this.openpenetrationFiltersSelectedObj.filter(res=>{
        if (res.filter_selected.length > 0){
          return res;
        }
      });
  
      if (!this.common.isEmpty(this.openpenetrationWidgetFilters)){
        this.openisRegionalPenetrationResetFilter = true;
      }else{
        this.openisRegionalPenetrationResetFilter = false;
      }
      this.requestWithFilter(this.openpenetrationWidgetFilters,this.openRegionalPenetrationWidgetName, 'section5');
    }

  onLobPenetrationFilterApply(selectOptionArg,selectedFilterName){ 
    
    let tempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
    this.lobPenetrationFiltersSelectedObj= this.pushToArray(this.lobPenetrationFiltersSelectedObj, tempfilterSelectedObj );
    
    this.lobPenetrationWidgetFilters = this.lobPenetrationFiltersSelectedObj.filter(res=>{
      if (res.filter_selected.length > 0){
        return res;
      }
    });

    if (!this.common.isEmpty(this.lobPenetrationWidgetFilters)){
      this.isLobPenetrationResetFilter = true;
    }else{
      this.isLobPenetrationResetFilter = false;
    }
    this.requestWithFilter(this.lobPenetrationWidgetFilters,this.lobPenetrationWidgetName, 'section4');
  }

openonLobPenetrationFilterApply(selectOptionArg,selectedFilterName){ 
    
      let tempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
      this.openlobPenetrationFiltersSelectedObj= this.pushToArray(this.openlobPenetrationFiltersSelectedObj, tempfilterSelectedObj );
      
      this.openlobPenetrationWidgetFilters = this.openlobPenetrationFiltersSelectedObj.filter(res=>{
        if (res.filter_selected.length > 0){
          return res;
        }
      });
  
      if (!this.common.isEmpty(this.openlobPenetrationWidgetFilters)){
        this.openisLobPenetrationResetFilter = true;
      }else{
        this.openisLobPenetrationResetFilter = false;
      }
      this.requestWithFilter(this.openlobPenetrationWidgetFilters,this.openlobPenetrationWidgetName, 'section6');
    }
  onTimegraphFilterApply(selectOptionArg,selectedFilterName){

    let tempfilterSelectedObj = { "filter_name": selectedFilterName, "filter_selected": selectOptionArg};
    this.timegraphFiltersSelectedObj= this.pushToArray(this.timegraphFiltersSelectedObj, tempfilterSelectedObj );
    
    this.timegraphWidgetFilters = this.timegraphFiltersSelectedObj.filter(res=>{
      if (res.filter_selected.length > 0){
        return res;
      }
    });

    if (!this.common.isEmpty(this.timegraphWidgetFilters)){
      this.isTimegraphResetFilter = true;
    }else{
      this.isTimegraphResetFilter = false;
    }
    this.requestWithFilter(this.timegraphWidgetFilters,this.timegraphWidgetName, 'section3');

  }
  requestWithFilter(filters,widgetName, section){
    
    const dataToSend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : widgetName,
      "asmi_v3_call_type" : "filter",
      "widget_filter" : filters,
      "account_id" : this.common.accountId,
    };

    // //To send Requsett
    if (section == 'section1'){
      this.tableLoader = true;
    }else if (section == 'section2'){
      this.penetrationLoader = true;
    }else if (section == 'section3'){
      this.timegraphLoader = true;
    }else if (section == 'section4'){
      this.lobPenetrationLoader = true; 
    }else if (section == 'section5'){
      this.openregionalPenetrationLoader = true; 
    }else if (section == 'section6'){
        this.openlobPenetrationLoader = true; 
    }else if (section == 'section7'){
        this.donutPenetrationLoader = true; 
      }
    
    this.v3propensityService.requestForAsmiv3FromUItoDev(dataToSend);

    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, widgetName, filters);
    
    //Response of customer intent
    this.opSubscription1 = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        
        if (!this.common.isEmpty(msg)){
          const currentWidget = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_name'];
          if (currentWidget == this.widgetName){
            this.tableLoader = false;
            this.filterList = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            this.relationShipData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
            var wdgtFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            wdgtFilter.forEach(element => {
              if(element.filter_selected.length > 0){
                let tempfilterSelectedObj = { "filter_name": element.filter_name, "filter_selected": element.filter_selected};
                this.filtersSelectedObj = this.pushToArray(this.filtersSelectedObj, tempfilterSelectedObj );
              }
            });
          }else if (currentWidget == this.penetrationWidgetName){
            this.penetrationLoader = false;
            this.penetrationFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            this.penetrationData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
            d3.selectAll("#my_dataviz svg").remove();
            d3.selectAll('.chart-legend svg').remove();
            // if (this.common.isEmpty(this.penetrationData)){
              this.sortPenetrationData('Regional');
            // }
          }else if (currentWidget == this.stageDonutGraphWidgetName){
              this.donutPenetrationLoader = false;
              this.stageDonutGraphFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
              this.stageDonutGraphdata = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
              d3.selectAll("#donut_my_dataviz svg").remove();
              d3.selectAll('.donut-chart-legend svg').remove();
              // if (this.common.isEmpty(this.penetrationData)){
                this.sortPenetrationData('Stage Donut');
              // }
           }else if (currentWidget == this.openRegionalPenetrationWidgetName){
              this.openregionalPenetrationLoader = false;
              this.openRegionalPenetrationFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
              this.openRegionalPenetrationData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
              d3.selectAll("#open_regional_my_dataviz svg").remove();
              d3.selectAll('.open-regional-chart-legend svg').remove();
              // if (this.common.isEmpty(this.penetrationData)){
                this.sortPenetrationData('Open Regional');
              // }
          }else if (currentWidget == this.openlobPenetrationWidgetName){
              this.openlobPenetrationLoader = false;
              this.openlobPenetrationFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
              this.openlobPenetrationData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
              d3.selectAll("#open_lob_my_dataviz svg").remove();
              d3.selectAll('.open-lob-chart-legend svg').remove();
              // if (this.common.isEmpty(this.penetrationData)){
                this.sortPenetrationData('Open Lob');
              // }
          }else if (currentWidget == this.lobPenetrationWidgetName){
            this.lobPenetrationLoader = false;
            this.lobPenetrationFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            this.lobPenetrationData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
            d3.selectAll("#lobPenetrationChart svg").remove();
            d3.selectAll('.lob-chart-legend svg').remove();
            this.sortPenetrationData('LOB');
          
         }else if (currentWidget == this.timegraphWidgetName){
            this.timegraphLoader = false;
            this.timegraphData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
            this.timegraphFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            d3.selectAll("#sf_timechart svg").remove();
            if (!this.common.isEmpty(this.timegraphData)){
              this.totalTimeGraphSlide = Math.ceil(this.timegraphData.length / 5);
              let data = [];
              if (this.timegraphData.length > this.step){
                data = this.timegraphData.slice(this.start,this.end);
              }else{
                data = this.timegraphData;
              }
           
              this.drawTimegraph(data);
            } 
          }
        }
      });
  }



createBarChart(){
  // if(this.industryWallService.iw_top_selected_filter && this.industryWallService.iw_top_selected_filter[0] == 'Automotive'){
  //   this.legendsVal = false;
  // }else{
  //   this.legendsVal = true;
  // }
  //console.log('ict_data====>',this.barChartData);
  if (this.barChart) {
    this.barChart.destroy();
  }
 
  var ict_datasets : any = [];
  this.barChartData['datasets'].forEach((value,key) => { 
    var dataarrayt : any = [];
    dataarrayt[key] = value;
    ict_datasets['datasets']  = {
      label : this.barChartData['labels'][key],
      data : dataarrayt
    }

    this.barChartData['datasets'][key] = ict_datasets['datasets'];
  });
  
  //console.log('ict_datasets ==',ict_datasets);
  //console.log(' this.barChartData[datasets] ==',this.barChartData);
  var ict_labels = this.barChartData && this.barChartData['labels'] ? this.barChartData['labels'] : [];
  var ict_dataset =  this.barChartData['datasets'].map(function(ele) {
     ele.backgroundColor = getRandomColor();
     return ele;
  });
   //console.log(ict_labels, ict_dataset)
   //const e2 = <HTMLCanvasElement> document.getElementById('bar-chart');
   //var ctx = e2.getContext('2d');
  var ctx = this.childComponent.nativeElement.getContext("2d"); 
  
  this.barChart = new Chart(ctx, {
    type: 'horizontalBar',
    data: {
      labels: ict_labels,
      datasets: ict_dataset,      
    },
    options : {
      scaleShowVerticalLines: false,
      responsive: true,      
      scales: {
        xAxes: [{
          stacked: true,
          ticks:{
            fontColor: '#737373', //#747272
            padding: 10
          },
          scaleLabel: {
            display: true,
            //labelString: '(USD m)'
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
        }],
        yAxes: [{
          stacked: true,
          ticks:{
            fontColor: '#737373' //#747272
          }, 
          gridLines: { 
            display: false,
          },
          barPercentage: 0.4,
            
        }]
      },
      legend: {
        display: this.legendsVal,
        //position: 'right',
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
            if(tooltipItem.xLabel){
              return data.datasets[tooltipItem.datasetIndex].label + ": " + numberformatinBM(tooltipItem.xLabel);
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

  resetvRelationalFilter() {
    this.isResetFilter = false;
    this.filtersSelectedObj = [];
    this.widgetFilters = [];    
    this.requestWithFilter(this.widgetFilters,this.widgetName,'section1');
  }
  
  resetvPenetrationFilter() {
    this.isPenetrationResetFilter = false;
    this.penetrationFiltersSelectedObj = []
    this.penetrationFilter = []
    this.requestWithFilter(this.penetrationFilter,this.penetrationWidgetName,'section2');
  }

resetDonutenetrationFilter() {
      this.donutPenetrationResetFilter = false;
      this.donutpenetrationFiltersSelectedObj = []
      this.donutpenetrationWidgetFilters = []
      this.requestWithFilter(this.donutpenetrationWidgetFilters,this.stageDonutGraphWidgetName,'section7');
    }

resetopenRegionalvPenetrationFilter() {
      this.openisRegionalPenetrationResetFilter = false;
      this.openpenetrationFiltersSelectedObj = []
      this.openRegionalPenetrationFilter = []
      this.requestWithFilter(this.openRegionalPenetrationFilter,this.openRegionalPenetrationWidgetName,'section5');
    }

  resetopenLobvPenetrationFilter() {
      this.openisLobPenetrationResetFilter = false;
      this.lobPenetrationFiltersSelectedObj = []
      this.openlobPenetrationFilter = []
      this.requestWithFilter(this.openlobPenetrationFilter,this.openlobPenetrationWidgetName,'section6');
  }

 

  resetLobPenetrationFilter() {
    this.isLobPenetrationResetFilter = false;
    this.lobPenetrationFiltersSelectedObj = []
    this.lobPenetrationFilter = []
    this.requestWithFilter(this.lobPenetrationFilter,this.lobPenetrationWidgetName,'section4');
  }

  resetvTimegraphFilter() {
    this.isTimegraphResetFilter = false;
    this.timegraphFiltersSelectedObj = []
    this.timegraphFilter = []
    this.requestWithFilter(this.timegraphFilter,this.timegraphWidgetName,'section3');
  }

  pushToArray ( arr, obj ) {
    var existingIds = arr.map((obj) => obj.filter_name);  
      if (! existingIds.includes(obj.filter_name)) {
        arr.push(obj);
      } else {
        arr.forEach((element, index) => {
          if (element.filter_name === obj.filter_name) {
            arr[index] = obj;
          };
        });
      };
    return arr;
  };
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

function numberformatinBM(number){
  //let hasMinus = String(number).charAt(0) === '-' ? true:false;
    number =  String(number).charAt(0) === '-' ?
          + String(number).substring(1, number.length)  : number;
      // hundreds
      if(number <= 999){
        number = number ;
      }
      // thousands
      else if(number >= 1000 && number <= 999999){
        number = (number / 1000).toFixed(1) + 'K';
      }
      // millions
      else if(number >= 1000000 && number <= 999999999){
        number = (number / 1000000).toFixed(1) + 'M';
      }
      // billions
      else if(number >= 1000000000 && number <= 999999999999){
        number = (number / 1000000000).toFixed(1) + 'B';
      }
          return number;
         
}