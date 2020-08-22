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
  wordCloudImg:any = [];
  showWordcloudChart: boolean =false;
  getDataSubscription : Subscription;
  constructor(private common: CommonServiceService ) {}

  

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){
    if (!this.common.isEmpty(this.itInitiativesData)) {
      this.subSectionWidgetData = this.itInitiativesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];
      console.log('opSubscription IT Initiative Data ===================>', this.subSectionWidgetData); 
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