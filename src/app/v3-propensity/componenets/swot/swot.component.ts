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
  swotDataNotFound: boolean = false;
  step ='strengths';
  sourceName;
  constructor(private common: CommonServiceService ) {}

  ngOnInit() {
  }
  showTab(key){
    this.step = key;
  }
  ngOnChanges(changes: SimpleChanges){
    const currentValue = changes['businessSwotData']['currentValue'];
    const previousValue = changes['businessSwotData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      console.log("inside swot ",changes);
      this.swotDataNotFound = false;
      if (!this.common.isEmpty(this.businessSwotData)) {
        if(!this.common.isEmpty(this.businessSwotData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'])) {
          this.subSectionWidgetData = this.businessSwotData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
          console.log(this.subSectionWidgetData,"****** subsection widget dataaa ")
        
          this.sourceName = this.subSectionWidgetData[0]['data'][13]['source']
          console.log(this.sourceName,"***Source Name")
        }
      }else{
        console.log("inside swot not found");
        this.swotDataNotFound = true;
      }
    }  
  }
}
