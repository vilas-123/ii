import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-customer-intent',
  templateUrl: './customer-intent.component.html',
  styleUrls: ['./customer-intent.component.css']
})
export class CustomerIntentComponent implements OnInit {

  marketingData: any = []
  intentChart: any = []
  constructor() { }

  ngOnInit() {
  }

}
