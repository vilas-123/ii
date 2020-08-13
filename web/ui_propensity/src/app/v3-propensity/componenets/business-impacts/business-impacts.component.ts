import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-business-impacts',
  templateUrl: './business-impacts.component.html',
  styleUrls: ['./business-impacts.component.css']
})
export class BusinessImpactsComponent implements OnInit {

  panelOpenState: any = [];
  constructor() { }

  ngOnInit() {
    this.panelOpenState.push({img: "assets/images/v3/customer.svg", title: "Customer Perspective",open: false});
    this.panelOpenState.push({img: "assets/images/v3/organisation.svg", title: "Organization Perspective",open: false});
  }

}
