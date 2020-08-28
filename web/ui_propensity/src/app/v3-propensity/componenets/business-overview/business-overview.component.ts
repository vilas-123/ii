import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-business-overview',
  templateUrl: './business-overview.component.html',
  styleUrls: ['./business-overview.component.css']
})
export class BusinessOverviewComponent implements OnInit {
  @Input () businessOverviewData:any; 
  subSectionWidgetData: any = [];
  showLoader: boolean = true;
  overviewDataNotFound: boolean = false;
  constructor(private common: CommonServiceService ) {}

  ngOnInit() { }

  ngOnChanges(changes: SimpleChanges){
    if (!this.common.isEmpty(changes['businessOverviewData']['currentValue'])){
      this.showLoader = true;
      this.overviewDataNotFound = false;
      if (!this.common.isEmpty(this.businessOverviewData)) {
        this.showLoader = false;
        this.subSectionWidgetData = this.businessOverviewData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
        console.log('opSubscription Business Overview Data ===================>', this.subSectionWidgetData); 
      }else{
        this.showLoader = false;
        this.overviewDataNotFound = true;
      }
    }  
  }

}
