import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-business-strategy',
  templateUrl: './business-strategy.component.html',
  styleUrls: ['./business-strategy.component.css']
})
export class BusinessStrategyComponent implements OnInit {

  panelOpenState: any = []
  constructor() { }

  ngOnInit() {
    this.panelOpenState.push({img: "assets/images/v3/customer.svg", title: "Customer Perspective",open: false});
    this.panelOpenState.push({img: "assets/images/v3/organisation.svg", title: "Organization Perspective",open: false}) 
  }

}
