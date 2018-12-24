import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-recommendations',
  templateUrl: './recommendations.component.html',
  styleUrls: ['./recommendations.component.css']
})
export class RecommendationsComponent implements OnInit {
  recommendationslist: any = [];
  constructor() { }

  ngOnInit() {
    this.recommendationslist = [
      {
        dotlist_msg: 'Grupo Positivo Switches to Rimini Street Support for its Oracle',
        dotlisted_name: 'John doe',
        dotlist_date: 1485717216
      },
      {
        dotlist_msg: 'Oracle Database Vulnerability CVE-2018-3110',
        dotlisted_name: 'John doe',
        dotlist_date: 1485745061
      }
    ];
  }

}
