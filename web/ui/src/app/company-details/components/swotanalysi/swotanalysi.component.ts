import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-swotanalysi',
  templateUrl: './swotanalysi.component.html',
  styleUrls: ['./swotanalysi.component.css']
})
export class SWOTAnalysiComponent implements OnInit {
  num = 12;
  SWOTlist: any = [];
  constructor() { }

  ngOnInit() {
    this.SWOTlist = [
      {
        dotlist_head: 'STRENGTHS',
        // tslint:disable-next-line:max-line-length
        dotlist_msg: 'We focus our development efforts on improving the performance security, on improving the performance security operation and integration of these'
      },
      {
        dotlist_head: 'WEAKNESSES',
        dotlist_msg: 'We focus our development efforts on improving the performance security, operation and integration of these'
      },
      {
        dotlist_head: 'STRENGTHS',
        dotlist_msg: 'We focus our improving the performance security, operation and integration of these'
      },
    ];
  }

  public swotreadMore(tag) {
    tag.innerText = '...read Less';
    console.dir(tag);
  }

}
