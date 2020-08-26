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
  constructor(private common: CommonServiceService ) {}

 

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){
    this.keyInsightShow = false;
    if (!this.common.isEmpty(this.itInitiativesData)) {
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
      this.createWordCloud(this.wordCloudData);
      console.log('opSubscription IT Initiative Data ===================>', this.subSectionWidgetData); 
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
          color: getRandomColor() ,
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
        .rotate(function() { return ~~(Math.random() * 2) * 90; })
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
            tooltipDiv.transition()
                .duration(200)
                .style("opacity", .9);
            tooltipDiv.html(d['text']+': '+d['tooltip'])
                .style("left", (d3.event.pageX) + "px")
                .style("top", (d3.event.pageY - 28) + "px");
          // return d.text;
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