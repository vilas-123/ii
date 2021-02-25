import { Component, OnInit, Input } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-overview',
  templateUrl: './overview.component.html'
})
export class OverviewComponent implements OnInit {
  @Input() overviewData: any;

  // overviewDatas:any;

  constructor(
    public common: CommonServiceService
  ) {
  }

  ngOnInit() {
    console.log('overviewData',this.overviewData)
  }

}
