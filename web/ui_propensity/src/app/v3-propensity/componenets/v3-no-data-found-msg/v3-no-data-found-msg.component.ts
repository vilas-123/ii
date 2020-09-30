import { Component, Input, OnInit } from '@angular/core';

@Component({
  selector: 'app-v3-no-data-found-msg',
  templateUrl: './v3-no-data-found-msg.component.html',
  styleUrls: ['./v3-no-data-found-msg.component.css']
})
export class V3NoDataFoundMsgComponent implements OnInit {
  @Input() smallNoDataFoundFlag:boolean = false;
  
  constructor() { }

  ngOnInit() {
  }

}
