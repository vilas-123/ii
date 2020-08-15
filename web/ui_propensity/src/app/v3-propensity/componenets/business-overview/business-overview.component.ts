import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
// import { Router, ActivatedRoute, Params } from '@angular/router';
// import { Subscription } from 'rxjs';
// import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-business-overview',
  templateUrl: './business-overview.component.html',
  styleUrls: ['./business-overview.component.css']
})
export class BusinessOverviewComponent implements OnInit {
  @Input () businessOverviewData:any; 
  subSectionWidgetData:any;
  //businessPerspectiveOverviewData:any;
  constructor(private common: CommonServiceService ) {

  }

  ngOnInit() { }

  ngOnChanges(changes: SimpleChanges){
    if (!this.common.isEmpty(this.businessOverviewData)) {
      this.subSectionWidgetData = this.businessOverviewData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
      console.log('opSubscription Business Overview Data ===================>', this.subSectionWidgetData); 
    }

  }

}
