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
  swotDataNotFound: boolean = false;
  constructor(private common: CommonServiceService ) {}

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){
    if (!this.common.isEmpty(changes['businessSwotData']['currentValue'])){
      this.showLoader = true;
      this.swotDataNotFound = false;
      if (!this.common.isEmpty(this.businessSwotData)) {
        this.showLoader = false;
        if(!this.common.isEmpty(this.businessSwotData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'])) {
          this.subSectionWidgetData = this.businessSwotData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
        }
      }else{
        console.log("inside swot not found");
        this.showLoader = false;
        this.swotDataNotFound = true;
      }
    }  
  }
}
