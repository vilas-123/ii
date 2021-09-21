import { Component, OnInit } from '@angular/core';
declare var $: any;
@Component({
  selector: 'app-account-insights-industry',
  templateUrl: './account-insights-industry.component.html',
  styleUrls: ['./account-insights-industry.component.css']
})
export class AccountInsightsIndustryComponent implements OnInit {
  selectedlobs: number;
  lobs = [
    { id: 1, name: 'Security' },
    { id: 2, name: 'Network' },
    { id: 3, name: 'Mobility' },
    { id: 4, name: 'UCC' },
    { id: 4, name: 'Cloud' }
  ];
  selectedregions: number;
  regions = [
    { id: 1, name: 'APAC' },
    { id: 2, name: 'Americas' },
    { id: 3, name: 'Europe' },
    { id: 4, name: 'India' }
  ];
  constructor() { }

  ngOnInit() {
  }
  ngAfterViewInit(){
    // $('.tabs-ul .item').tab();
  }
}
