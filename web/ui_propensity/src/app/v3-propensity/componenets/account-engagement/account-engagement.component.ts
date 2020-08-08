import { Component, OnInit } from '@angular/core';
import { NgSelectModule } from '@ng-select/ng-select';

@Component({
  selector: 'app-account-engagement',
  templateUrl: './account-engagement.component.html',
  styleUrls: ['./account-engagement.component.css']
})
export class AccountEngagementComponent implements OnInit {
  //filterList: any = [];
  filtersData = {};
  // filtersObj: any = {};
  selectedFilters = {};
  filterValueList: any = [];

  filtersObj =  {
      "Status": [
        "Attended",
        "Invited",
        "Registered",
        "Member",
        "Touched",
        "Reached",
        "Visited",
        "Accepted",
        "Responded"
      ],
      "quarter": [
        "Q3, 2019",
        "Q2, 2019",
        "Q1, 2019",
        "Q4, 2018",
        "Q3, 2018",
        "Q2, 2018",
        "Q1, 2018"
      ],
      "Tactic Type": [
        "Tata Communications Event",
        "Inbound",
        "Webinar",
        "Digital Campaign",
        "ABM",
        "Email Campaign",
        "Industry Event"
      ]
    };
  

  filterList = [
    "Status",
    "quarter",
    "Tactic Type"
  ];
  // filterValueList = (arg) => ({
  //   console.log(" In FIlter Vlue List",arg);
  // });
  constructor() { }
  ngOnInit() {
  }

}
