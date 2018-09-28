import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-opportunities',
  templateUrl: './opportunities.component.html',
})
export class OpportunitiesComponent implements OnInit {

  opportunitieData: any = [
    {
      'opportunitieType' : 'Total opportunities',
      'totalOpportunities' : 80,
      'totlePrice' : 6980.012
    },
    {
      'opportunitieType' : 'My opportunities',
      'totalOpportunities' : 80,
      'totlePrice' : 1200.52
    }
  ];

  constructor() { }

  ngOnInit() {
  }

}
