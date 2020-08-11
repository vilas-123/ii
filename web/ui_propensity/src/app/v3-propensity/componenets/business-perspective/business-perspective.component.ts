import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-business-perspective',
  templateUrl: './business-perspective.component.html',
  styleUrls: ['./business-perspective.component.css']
})
export class BusinessPerspectiveComponent implements OnInit {

  subSectionList:any = ['Business Overview','Business Strategy','Business Impacts', 'SWOT', 'Industry Trends' ];
  constructor() { }

  ngOnInit() {
  }

}
