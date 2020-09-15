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

declare var Chart: any;

@Component({
  selector: 'app-funnel-analysis',
  templateUrl: './funnel-analysis.component.html',
  styleUrls: ['./funnel-analysis.component.css']
})
export class FunnelAnalysisComponent implements OnInit {
  
  @Input() funnelAnalysisData;
  showRegionalSummary: boolean = false;
  @ViewChild('penetrationChart') penetrationChart: ElementRef<SVGElement>;
  @ViewChild('penetrationLegend') penetrationLegend: ElementRef<SVGElement>;

  showView: boolean = false;
  relationShipData: any = []
  filtersSelectedObj: any = [];
  penetrationFiltersSelectedObj: any = [];
  widgetFilters:any=[];
  penetrationWidgetFilters: any = [];
  sectionName: string;
  subSectionName: string;
  widgetName: string;
  penetrationWidgetName: string;
  tableLoader: boolean = false;
  penetrationLoader: boolean = false;
  isResetFilter: boolean = false;
  isPenetrationResetFilter: boolean = false;
  opSubscription: any;
  filterList: any = [];
  penetrationFilter: any = []
  showRegionalPenetration: boolean = false;
  showQualifiedLeads: boolean = false;

  penetrationSvg: any;
  qualifiedLeads: any = []
  penetrationData: any = {};
  penetrationChartLabels:string[] = [];
  penetrationChartData:number[] = [];
  doughnutChartType:string = 'pie';
  doughnutChartLegend: boolean = true;  
  penetrationbackgroundColor: any = [
    {
      backgroundColor: [
        '#0066cc',
        '#ff5c33',
        '#00ffff',
        '#ffff66',
        '#9933ff'
      ]
    }
  ];
  
  doughnutChartOptions: any = {
    /* responsive: true,
    plugins: {
      labels: [{
        render: function (args) {
          return  args.value;
        },
        fontSize: 8,
        fontColor: '#333',
        fontStyle: 'normal',
        fontFamily: 'regular-font',
        showActualPercentages: false
      },{
        render: 'label',
        fontColor: '#000',
        position: 'outside'
      }]      
    },
    cutoutPercentage:70 */
    responsive: true,
    maintainAspectRatio: false,
    cutoutPercentage	:70,
    // legend: { 
    //   display: true,
    //   position: 'bottom',
      
    // },
    layout: {
      padding: {
          left: 50,
          right: 50,
          top: 50,
          bottom: 60
      }
    },
    plugins: {
      legend: false,
      labels: [{
        render: function (args) {
          return  args.value + '%';
        },
        fontSize: 8,
        fontColor: '#333',
        fontStyle: 'normal',
        fontFamily: 'regular-font',
        showActualPercentages: false,
      }],
      outlabels: {
          text:' %l',
          backgroundColor: "transparent",
          color: '#333',
          font: {
              resizable: true,
              minSize: 10,
              maxSize: 18,
              size:10,
              weight:'bold'
          },
          stretch: 30,
          lineWidth: 2, // Thickness of line between chart arc and Label
          padding: 0,
          borderRadius:3,
          textAlign: "right"
      }      
    },

  };

  constructor(
    private common: CommonServiceService,
    private v3propensityService : V3PropensityService
  ) { }

  ngOnChanges(changes: SimpleChange){
    const currentValue = changes['funnelAnalysisData']['currentValue'];
    const previousValue = changes['funnelAnalysisData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      if (this.funnelAnalysisData['section_data']['sub_section_data']['widgets_present'].indexOf('Relationship Summary') != -1){
        this.showView = true;
        console.log("funnelAnalysisData ",this.funnelAnalysisData);
        this.showRegionalSummary = true;
        this.sectionName = this.funnelAnalysisData.section_name;
        this.subSectionName = this.funnelAnalysisData['section_data']['sub_section_name'];
        if (!this.common.isEmpty(this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][0])){
          this.qualifiedLeads = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
          if (!this.common.isEmpty(this.qualifiedLeads)){
            this.showQualifiedLeads = true;
          }
        }
        if (!this.common.isEmpty(this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][1])){
          this.filterList = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][1]['widget_filter'];
          this.widgetName = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][1]['widget_name'];
          this.relationShipData = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][1]['widget_data']['data'];
        }
        if (!this.common.isEmpty(this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2])){
          this.penetrationData = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2]['widget_data'];
          this.penetrationFilter = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2]['widget_filter'];
          this.penetrationWidgetName = this.funnelAnalysisData['section_data']['sub_section_data']['widgets_data'][2]['widget_name'];
          this.showRegionalPenetration = true;
          for (let key in this.penetrationData){
            this.penetrationChartLabels.push(key);
            this.penetrationChartData.push(Math.round(this.penetrationData[key]));
            
          }
        }  
      }
    }
  }
  ngOnInit(){}
  ngAfterViewInit(){
    if (!this.common.isEmpty(this.penetrationData)){
      console.log("penetration data..... ",this.penetrationData);
      this.sortPenetrationData();
    }
  }
  sortPenetrationData(){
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
  drawRegionalPenetration(data){
    
    var width = 370;
    var height = 350;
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

// Create dummy data
// var data = {APAC: 96, America: 3, Europe:1}

// set the color scale

const colorsScale = ['#0066cc', '#ff5c33', '#00ffff', '#ffff66', '#9933ff']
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
  .innerRadius(radius * 0.5)         // This is the size of the donut hole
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
svg
  .selectAll('allLabels')
  .data(data_ready)
  .enter()
  .append('text')
    .text( function(d) { console.log(d.data.key) ; return d.data.key } )
    .style('font-size','12px')
    .attr('transform', function(d) {
        var pos = outerArc.centroid(d);
        var midangle = d.startAngle + (d.endAngle - d.startAngle) / 2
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
        		console.log("d ",d.data.key);
        		return d.data.key;
        	}))
        ;

    var legend = d3.select(this.penetrationLegend.nativeElement).append('svg')
    .attr('width',350)
	  .attr('height', 20)

	  var circles = legend.selectAll('circle')
	  .data(data_ready)

    circles.enter()
	  .append('circle')
    .attr('cx',(d,i)=>{
      console.log("d ",d);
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
    }
    
    this.v3propensityService.requestForAsmiv3FromUItoDev(dataToSend);
    
    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        if (!this.common.isEmpty(msg)){
          const currentWidget = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_name'];
          if (currentWidget == this.widgetName){
            this.tableLoader = false;
            this.filterList = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            this.relationShipData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];
          }else if (currentWidget == this.penetrationWidgetName){
            this.penetrationLoader = false;
            this.penetrationFilter = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
            this.penetrationData = msg['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
            // this.drawRegionalPenetration(this.penetrationData);
            // this.penetrationChartLabels = [];
            // this.penetrationChartData = [];
            // for (let key in this.penetrationData){
            //   this.penetrationChartLabels.push(key);
            //   this.penetrationChartData.push(Math.round(this.penetrationData[key]));
            // }
            d3.selectAll("svg").remove();
            // this.drawRegionalPenetration(this.penetrationData);
            this.sortPenetrationData();
          }
        }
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
