import { Component, OnInit, Output, EventEmitter } from '@angular/core';

@Component({
  selector: 'app-mailer',
  templateUrl: './mailer.component.html',
  styleUrls: ['./mailer.component.css']
})
export class MailerComponent implements OnInit {

  @Output() valueChange = new EventEmitter();

  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;


  constructor() { }

  ngOnInit() {
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }

  }

  hideMailerPopup() {
    this.valueChange.emit(false);
  }
}
