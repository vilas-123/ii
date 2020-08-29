import { Component, OnInit, Input, SimpleChanges, Renderer2 } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Subscription } from 'rxjs';
import { Chart } from 'chart.js';
import { ChartsModule } from 'ng2-charts';
import * as d3 from 'd3';
import * as d3Cloud from "d3-cloud";

@Component({
  selector: 'app-itinitiatives',
  templateUrl: './itinitiatives.component.html',
  styleUrls: ['./itinitiatives.component.css']
})
export class ITInitiativesComponent implements OnInit {
  @Input () itInitiativesData:any;
  subSectionWidgetData:any;
  showWordCloudD3: boolean = true;
  wordCloudData:any = [];
  showWordcloudChart: boolean =false;
  getDataSubscription : Subscription;
  wordInsignt: any = [];
  showWordInsight: boolean = false;
  word: string; 
  keyInsight = [];
  keyInsightShow : boolean = false;
  showLoader: boolean = true;
  itInitiativeIcon = {
    "AR/VR" : "assets/images/v3/itinitiative-arvr.png",
    "Network transformation (sites/ offices optimization)" : "assets/images/v3/itinitiative-networktransformation.png",
    "Data Lake/ Big data analytics" : "assets/images/v3/itinitiative-datalakebigdataanalytics.png",
    "Automation (AI/ ML)" : "assets/images/v3/itinitiative-automation.png",
    "Blockchain" : "assets/images/v3/itinitiative-blockchain.png",
    "Security" : "assets/images/v3/itinitiative-security.png",
    "Cyber-risks/ Breaches" : "assets/images/v3/itinitiative-cyberriskbreaches.png",
    "Connected ecosystem (IoT)" : "assets/images/v3/itinitiative-connectedecosystem.png",
    "Collaboration (employee, partners)" : "assets/images/v3/itinitiative-collaboration.png",
    "Cloud First strategy" : "assets/images/v3/itinitiative-cloudfirststrategy.png",
    "Others" : "assets/images/v3/itinitiative-others.png"   
  }
  constructor(private common: CommonServiceService ) {}

 

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){
    this.keyInsightShow = false;
    this.showLoader = true;
    if (!this.common.isEmpty(this.itInitiativesData)) {
      this.showLoader = false;
      if(!this.common.isEmpty(this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'])) {
        this.subSectionWidgetData = this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];
        this.keyInsight = this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['key_insights'];
        if(this.keyInsight.length > 0) {
          this.keyInsightShow = true;
        }
        this.wordCloudData = [];
        for(let datacounter = 0; datacounter < this.subSectionWidgetData.length; datacounter++){
          let tempArray = {};        
          tempArray = {
            'text': this.subSectionWidgetData[datacounter]['sub_mod_name'],
            'size': this.subSectionWidgetData[datacounter]['count'],
            'count': this.subSectionWidgetData[datacounter]['count'],
            'tooltip': this.subSectionWidgetData[datacounter]['insights'],
          };
          this.wordCloudData.push(tempArray);
        } 
        console.log("WORD CLOUD DATA==========>",this.wordCloudData);
        if(this.wordCloudData.length > 0) {
          this.createWordCloud(this.wordCloudData); 
        }
        // if(this.wordCloudData.length < 1) {
        //   this.showWordCloudD3 = false;
        // }
        console.log('opSubscription IT Initiative Data ===================>', this.subSectionWidgetData); 
      }
    }
  }

   /* WORD CLOUD */ 
   createWordCloud(words){
    var competitorWordCloud = document.getElementById('competitor-word-cloud');
    //var wordcloudTooltip = document.getElementsByClassName('wordcloud-tooltip');
    competitorWordCloud.innerHTML = "";
    if(words.length > 0){
      var words = words.map((d)=>{
        var retVal = {
          text: d.text, 
          size: 10 + Math.random() * 30, 
          color: getGrayColor() ,
          displayData: d.tooltip,
          _this: this
        }
        var tooltipStr = '<div style="text-align:left; padding:0px 10px;"><b>Count : '+d.count+'</b></div>';
        // if(d.tooltip.length){
        //   tooltipStr += '<hr>';
        //   tooltipStr += '<ul style="list-style:none; margin:0; padding:0;">';
        //   d.tooltip.map(function(val){
        //     tooltipStr += '<li style="margin:0px; padding:5px 0px;"><b>'+val.name+' : '+val.count+'</b></li>';
        //   });
        //   tooltipStr += '</ul>';
        // }
        // tooltipStr += '</div>';
        retVal['tooltip'] = tooltipStr ;
        return retVal;
      });
      d3Cloud().size([700, 300])
        .words(words)
        .rotate(function() { return ~~(Math.random() * 2) * 1; })
        .font("Impact")
        .fontSize(function(d) { return d.size; })
        .on("end", this.draw)
        .start();
    }
  }

  draw(words) {
    let _this = this;
    if (words.length > 0){
      var index = words[0].custIndex;
      Array.from(document.querySelectorAll('div.wordCloudDiv')).forEach(function(a){
        a.remove()
      });
      var tooltipDiv = d3.select("body").append("div")
                .attr("class", "wordcloud-tooltip wordCloudDiv");

      d3.select("#competitor-word-cloud").append("svg")
          .attr("width", 700)
          .attr("height", 300)
        .append("g")
          .attr("transform", "translate(350,150)")
        .selectAll("text")
          .data(words)
        .enter().append("text")
          .style("font-size", function(d) {
            return d.size + "px"; }
          )
          .style("font-family", "Impact")
          .style("cursor", "pointer")
          .style("fill", function(d, i) {
            var color = ['#1f77b4','#aec7e8','#ff7f0e','#ffbb78'];
            return d['color'];
          })
          .attr("text-anchor", "middle")
          .attr("transform", function(d) {
            return "translate(" + [d['x'], d['y']] + ")rotate(" + d['rotate'] + ")";
          })
          .text(function(d) { return d['text']; })
          .on("click", (d)=>{            
            d._this.word = d.text;
            d._this.wordInsignt = d.displayData;
            d._this.showWordInsight = true;    
            console.log("sss==>",d);
            // var bbox = this.getBBox();
            // d3.insert("rect",":first-child")
            //   .attr("x", bbox.x)
            //   .attr("y", bbox.y)
            //   .attr("width", bbox.width)
            //   .attr("height", bbox.height)
            //   .style("fill", "blue");

           return d;
        })
      }
  }

}

function getRandomColor() {
  var letters = '0123456789ABCDEF';
  var color = '#';
  for (var i = 0; i < 6; i++) {
    color += letters[Math.floor(Math.random() * 16)];
  }
  return color;
}

function getGrayColor() {
  var letters = '0123456789ABCDEF';
  var color ='#DCDCDC';
  var colorCode = ['#DCDCDC','#D3D3D3','#C0C0C0','#A9A9A9','#808080','#696969','#778899','#708090','#2F4F4F','#000000']
  color = colorCode[Math.floor(Math.random() * 10)];  
  return color;
}