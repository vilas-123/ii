import { Component, OnInit, Output, EventEmitter } from '@angular/core';
import { Input } from '@angular/core';
import { CommonServiceService } from '../../services/common/common-service.service';
import { OnChanges } from '@angular/core';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { Subscription } from 'rxjs';
import { ModalPopupComponent } from '../modal-popup/modal-popup.component';
import { ConfirmModal } from '../modal-popup/modal-popup.component';
import { ViewChild } from '@angular/core';
import { SuiModalService, ModalSize } from 'ng2-semantic-ui';

import {COMMA, ENTER} from '@angular/cdk/keycodes';
import {MatChipInputEvent} from '@angular/material';


@Component({
  selector: 'app-mailer',
  templateUrl: './mailer.component.html',
  styleUrls: ['./mailer.component.css']
})
export class MailerComponent implements OnInit, OnChanges {

  visible = true;
  selectable = true;
  removable = true;
  addOnBlur = true;
  readonly separatorKeysCodes: number[] = [ENTER, COMMA];
  fruits:any = [
    {name: 'Lemon'},
    {name: 'Lime'},
    {name: 'Apple'},
  ];



  opSubscription: Subscription;
  @Output() valueChange = new EventEmitter();
  @Input() emailer:any;

  @ViewChild('app-modal-popup') child:ModalPopupComponent;
  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  widgetsValue: any = [];
  asmiStatValue: any = [];
  analystStatValue: any = [];
  mainLoader: boolean = false;
    public size:ModalSize = ModalSize.Large;
  constructor(
    private common: CommonServiceService,
    private opService : OpportunitiesService,
    public modalService:SuiModalService
  ) { }

  ngOnDestroy(): void {


    // if(this.opSubscription){
    //   this.opSubscription.unsubscribe();
    // }
  }
  ngOnInit() {
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
    // if(this.opSubscription){
    //   this.opSubscription.unsubscribe();
    // }
    // this.opSubscription = this.opService.getEmailerPreview().subscribe((msg: any)  => {
    //     this.mainLoader = false;
    //     this.open(msg);
    // });

  }


  add(event: MatChipInputEvent): void {
    const input = event.input;
    const value = event.value;

    // Add our fruit
    if ((value || '').trim()) {
      this.fruits.push({name: value.trim()});
    }

    // Reset the input value
    if (input) {
      input.value = '';
    }
  }

  remove(fruit:any): void {
    const index = this.fruits.indexOf(fruit);

    if (index >= 0) {
      this.fruits.splice(index, 1);
    }
  }



  public open(data):void {
      
      data['flag'] = "send";
      this.modalService
          .open(new ConfirmModal(data.html, data.emailer_id, this.size, data.flag))
          .onApprove(result => {
              this.saveEmailer("send");
              this.hideMailerPopup();
              console.log("result----------", result);
          })
          .onDeny(result => console.log("---------deny", result));
    }

  ngOnChanges(){

    if (!this.common.isEmpty(this.emailer)) {
        if (!this.common.isEmpty(this.emailer.widgets)) {
          this.widgetsValue =  Object.assign([], this.emailer.widgets);
        }
        if (!this.common.isEmpty(this.emailer.asmi_statements)) {
          this.asmiStatValue =  Object.assign([], this.emailer.asmi_statements);
        }
        if (!this.common.isEmpty(this.emailer.analyst_recommendations)) {
          this.analystStatValue =  Object.assign([], this.emailer.analyst_recommendations);
        }
    }

  }
  changedValue(){
      // console.log("changed --------------", this.analystStatValue, this.asmiStatValue);
      //this.open();
  }

  saveEmailer(flag){
    let data = {};
    this.mainLoader = true;
    data['analyst_recommendations'] = [];
    if(!this.common.isEmpty(this.emailer.analyst_recommendations)) {
      data['analyst_recommendations'] = this.getFilterData(this.analystStatValue, this.emailer.analyst_recommendations);

    }
    data['asmi_statements'] = this.getFilterData(this.asmiStatValue, this.emailer.asmi_statements);
    data['widgets'] = this.getFilterData(this.widgetsValue, this.emailer.widgets);
    data['opportunityId'] = this.common.opportunityId;
    if(flag == 'send') {
      data['send'] = true;
    }
    this.opService.setEmailerData(data);
    // this.child.op
  }


  getFilterData(filter, selectedData){
    let data = [];
    let cnt = 0;
    for(let row of selectedData) {
        if(filter[cnt]) {
            data.push(row);
        }
        cnt ++;
    }
    return data;
  }

  hideMailerPopup() {
    this.valueChange.emit(false);
  }
}
