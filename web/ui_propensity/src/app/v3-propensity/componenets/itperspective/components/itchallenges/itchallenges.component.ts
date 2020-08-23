import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-itchallenges',
  templateUrl: './itchallenges.component.html',
  styleUrls: ['./itchallenges.component.css']
})
export class ITChallengesComponent implements OnInit {
  @Input () itChallengesData:any; 
  subSectionWidgetData:any;
  keyInsight:any = [];
  constructor(private common: CommonServiceService ) {}

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){
    if (!this.common.isEmpty(this.itChallengesData)) {
      this.subSectionWidgetData = this.itChallengesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['data'];
      this.keyInsight = this.itChallengesData['section_data']['sub_section_data']['widgets_data'][0]['widget_data']['key_insights'];
      console.log('opSubscription IT Challenges Data ===================>', this.subSectionWidgetData); 
    }

  }

}
