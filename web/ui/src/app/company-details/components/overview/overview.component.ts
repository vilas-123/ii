import { Component, OnInit, Input } from '@angular/core';

@Component({
  selector: 'app-overview',
  templateUrl: './overview.component.html'
})
export class OverviewComponent implements OnInit {
  @Input() overviewData: any;

  // overviewDatas:any;

  constructor() {
  }

  ngOnInit() {
    // console.log('overviewData',this.overviewData)
  }

}
