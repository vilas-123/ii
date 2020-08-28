import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-swot',
  templateUrl: './swot.component.html',
  styleUrls: ['./swot.component.css']
})
export class SwotComponent implements OnInit {
  @Input () businessSwotData:any;
 // businessSwotData:any; 
  subSectionWidgetData:any = [];
  showLoader: boolean = true;
  constructor(private common: CommonServiceService ) {}

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){
    if (!this.common.isEmpty(this.businessSwotData)) {
      this.showLoader = false;
      //console.log('opSubscription Business SWOT Data ===================>', this.businessSwotData); 
      if(!this.common.isEmpty(this.businessSwotData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'])) {
        this.subSectionWidgetData = this.businessSwotData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
      }
      //console.log('opSubscription Business SWOT Data ===================>', this.subSectionWidgetData); 
    }
  }

}
