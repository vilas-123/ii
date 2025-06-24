import { Component, OnInit, OnChanges, SimpleChanges, Input, ElementRef, ViewChild } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Subscription } from 'rxjs';
import { Chart } from 'chart.js';
import { ChartsModule } from 'ng2-charts';
import * as d3 from 'd3';
import * as d3Cloud from "d3-cloud";
import { d } from '@angular/core/src/render3';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';

@Component({
  selector: 'app-itinitiatives',
  templateUrl: './itinitiatives.component.html',
  styleUrls: ['./itinitiatives.component.css']
})
export class ITInitiativesComponent implements OnInit, OnChanges {
  @Input () itInitiativesData:any;
  subSectionWidgetData:any;
  showInitiativeData: boolean = true;
  wordCloudData:any = [];
  getDataSubscription : Subscription;
  wordInsignt: any = [];
  showWordInsight: boolean = false;
  word: string; 
  keyInsight = [];
  keyInsightShow : boolean = false;

  widgetName: any; //prerana 30-10-2020
  localData: any; //prerana 30-10-2020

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
    "Others" : "assets/images/v3/itinitiative-others.png",
    "Region - Global" : "assets/images/v3/region.png",
    "Region - Europe & Uki" : "assets/images/v3/region.png",
    "Region - India" : "assets/images/v3/region.png",
    "Region - APAC" : "assets/images/v3/region.png",
    "Region - Europe & UKI" : "assets/images/v3/region.png",
    "Region - MECCA" : "assets/images/v3/region.png",
    "Region - Americas" : "assets/images/v3/region.png",
  };

  @ViewChild('childComponent') childComponentIntiative: ElementRef;

  sectionName: any; //prerana 30-10-2020
  subSectionName: any; //prerana 30-10-2020
  account_name:any;
  constructor(private common: CommonServiceService, private v3propensityService : V3PropensityService ) {}

 

  ngOnInit() {
    this.localData = this.common.getLocalData(0); //prerana 30-10-2020
  }

   //prerana 30-10-2020
   sendTrackData(){
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "IT Perspective", "IT Initiatives", this.widgetName, [], "", this.word);
  }

  ngOnChanges(changes: SimpleChanges){
    this.keyInsightShow = false;
    const currentValue = changes['itInitiativesData']['currentValue'];
    const previousValue = changes['itInitiativesData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
    
      if (!this.common.isEmpty(this.itInitiativesData)) {
        this.showInitiativeData = true;
        //prerana 30-10-2020
        if(this.itInitiativesData.hasOwnProperty('account_name')){
          this.account_name = this.itInitiativesData.account_name;
        }
        this.sectionName = (this.itInitiativesData['section_name']) ? this.itInitiativesData['section_name'] : "";
        this.subSectionName = (this.itInitiativesData['section_data']['sub_section_name']) ? this.itInitiativesData['section_data']['sub_section_name'] : "";
        

        if(!this.common.isEmpty(this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'])) {
          this.subSectionWidgetData = this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];

          //prerana 30-10-2020
          this.widgetName = this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_name'];

        }

        if(!this.common.isEmpty(this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['key_insights'])) {
          this.keyInsight = this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['key_insights'];
          if(this.keyInsight.length > 0) {
            this.keyInsightShow = true;
          }
        }

        if(!this.common.isEmpty(this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['preselect_data'])) {
          if(!this.keyInsightShow) {
            var tmpData = this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['preselect_data'];
            this.word = tmpData.sub_mod_name;
            this.wordInsignt = tmpData.insights;
            this.showWordInsight = true; 
          }
        }

        this.wordCloudData = [];         
        console.log("Before for loop Condition:");
        for(let datacounter = 0; datacounter < this.subSectionWidgetData.length; datacounter++){
          let tempArray = {};        
          tempArray = {
            'text': this.subSectionWidgetData[datacounter]['sub_mod_name'],
            'size': this.subSectionWidgetData[datacounter]['count'],
            'count': this.subSectionWidgetData[datacounter]['count'],
            'tooltip': this.subSectionWidgetData[datacounter]['insights']
          };
          this.wordCloudData.push(tempArray);
        } 
        console.log("After for loop Condition:");    
        console.log("WORD CLOUD DATA==========>",this.wordCloudData);
        
        if (this.wordCloudData.length > 0) {
          setTimeout(() => {
            this.createWordCloud(this.wordCloudData);
          }, 10);
        }
      }
      else{
        this.showInitiativeData = false;
      }      
    }
  }


   /* WORD CLOUD */ 
createWordCloud(words){
  var competitorWordCloud = document.getElementById('competitor-word-cloud');
  //var competitorWordCloud = this.childComponentIntiative.nativeElement.getContext("2d");
  //var wordcloudTooltip = document.getElementsByClassName('wordcloud-tooltip');
  competitorWordCloud.innerHTML = "";
  if(words.length > 0){
    var wordcount = Object.keys(words).length;
    var width = wordcount * 100+220;
    var height = wordcount * 25+50;
    var sizMultiplier = 12;
    if(wordcount > 10){
      sizMultiplier = 13;
      width = wordcount * 100;
      height = wordcount * 25;
    }else if(wordcount < 10 && wordcount > 5){
      sizMultiplier = 15;
      width = wordcount * 100+320;
    }else{
      sizMultiplier = 20;
      width = wordcount * 100+420;
    }
    console.log("wordcount :"+wordcount+" WIDTH :"+width +" HEIGHT :"+height);
    var words = words.map((d)=>{
      var retVal = {
        text: d.text, 
        size: (sizMultiplier + d.size*2), 
        color: getRandomColor(), //getGrayColor(d.size) ,
        displayData: d.tooltip,
        _this: this
      }
      var tooltipStr = '<div style="text-align:left; padding:0px 10px;"><b>Count : '+d.count+'</b></div>';
      retVal['tooltip'] = tooltipStr ;
      return retVal;
    });
    console.log('New words====>',words);
    d3Cloud().size([width, height])
      .words(words)
      .rotate(function() { return ~~(Math.random() * 2) * 1; })
      .font("Impact")
      .fontSize(function(d) { return d.size; })
      .on("end", this.draw)
      .start();
  }
}

  draw(words) {
    let _this = this; var __this = this;
    var wordcount = Object.keys(words).length;
    var width = wordcount * 100+220;
    var height = wordcount * 25+50;
    if(wordcount > 10){
      width = wordcount * 100;
      height = wordcount * 25;
    }else if(wordcount < 10 && wordcount > 5){
      width = wordcount * 100+320;
    }else{
      width = wordcount * 100+420;
    }
    console.log("inside draw WIDTH :"+width +"HEIGHT :"+height);
    if (words.length > 0){
      var index = words[0].custIndex;
      Array.from(document.querySelectorAll('div.wordCloudDiv')).forEach(function(a){
        a.remove()
      });
      // var tooltipDiv = d3.select("body").append("div")
      //           .attr("class", "wordcloud-tooltip wordCloudDiv");

      d3.select("#competitor-word-cloud").append("svg")
          .attr("width", width)
          .attr("height", height)
        .append("g")
          .attr("transform", "translate("+(width/2)+","+(height/2)+")")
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
          .attr("class", "")
          .attr("transform", function(d) {
            return "translate(" + [d['x'], d['y']] + ")rotate(" + d['rotate'] + ")";
          })
          .text(function(d) { return d['text']; })
          .on("click", (d)=>{            
            d._this.word = d.text;
            d._this.wordInsignt = d.displayData;
            d._this.showWordInsight = true;   
            d._this.sendTrackData() 
            console.log("sss==>",d);           
           //return d;
          })
          .on('mouseover', handleMouseOver)
          .on('mouseout', handleMouseOut);
      }
  }

  openMailTo(insightdata){
    var link ="mailto:"+((insightdata.user_email) ? insightdata.user_email : '') +"?subject=Sources requested : "+this.account_name +"&body="+ this.sectionName + ' -- '+ this.subSectionName +'%0D%0A%0D%0A'+ insightdata.insight;
    this.sendTrackData_link(link);
    const windowRef = window.open(link, '_blank');
    windowRef.focus();
    setTimeout(function(){
      if(!windowRef.document.hasFocus()) {
          windowRef.close();
      }
    }, 500);
  }
  sendTrackData_link(newword){
    var temp = this.word;
    this.word = newword;
    this.sendTrackData();
    this.word = temp;
  }
}

function handleMouseOver(d){
  d.old_color = d.color;
  d3.select(this).style("fill", "rgb(61, 134, 198)");
  
}
function handleMouseOut(d){
  d3.select(this).style("fill", d.old_color);
}
function getRandomColor() {
  var letters = '0123456789ABCDEF';
  var color = '#';
  for (var i = 0; i < 6; i++) {
    color += letters[Math.floor(Math.random() * 16)];
  }
  return color;
}

function getGrayColor(sizeInx) {
  // var letters = '0123456789ABCDEF';
  // var color ='#DCDCDC';
  // var colorCode = ['#DCDCDC','#D3D3D3','#C0C0C0','#A9A9A9','#808080','#696969','#778899','#708090','#2F4F4F','#000000']
  // color = colorCode[Math.floor(Math.random() * 10)];  
  // return color;
  var colorCode = ['#bfbfbf', '#b3b3b3', '#a6a6a6', '#999999', '#8c8c8c', '#808080', '#737373', '#666666', '#595959', '#4d4d4d', '#404040', '#333333', '#262626', '#1a1a1a', '#0d0d0d', '#000000'];
  var color = colorCode[sizeInx];  
  return color;
}
