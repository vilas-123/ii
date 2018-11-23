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
import { FormControl, ValidatorFn } from '@angular/forms';
import { AbstractControl } from '@angular/forms';
import { FormGroup } from '@angular/forms';
import { FormBuilder } from '@angular/forms';
import { Validators } from '@angular/forms';


@Component({
  selector: 'app-mailer',
  templateUrl: './mailer.component.html',
  styleUrls: ['./mailer.component.css']
})
export class MailerComponent implements OnInit, OnChanges {


  Emailreg = /^[_a-z0-9]+(\.[_a-z0-9]+)*@[a-z0-9-]+(\.[a-z0-9-]+)*(\.[a-z]{2,4})$/;
  emailForm: FormGroup;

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
  to_email: any = [];
  cc_email:any = [];

  visible = true;
  selectable = true;
  removable = true;
  addOnBlur = true;
  readonly separatorKeysCodes: number[] = [ENTER, COMMA];
  disableSubmit = false; //disable submit button
  // fruits:any = [
  //   {name: 'Lemon'},
  //   {name: 'Lime'},
  //   {name: 'Apple'},
  // ];


  constructor(
    private common: CommonServiceService,
    private opService : OpportunitiesService,
    public modalService:SuiModalService,
    private fb: FormBuilder
  ) { }

  emailValidator(): ValidatorFn {
    return (control: AbstractControl): {[key: string]: any}  | null => {
      const forbidden = control.value;
      let reg = /^[_a-zA-Z0-9]+(\.[_a-zA-Z0-9]+)*@[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)*(\.[a-zA-Z]{2,4})$/;
      let flag = true;

      // for(let i=0; i <forbidden.length; i++){
      //   flag =  (reg.test(forbidden[i])) ? true : false;
      //   if(!flag){
      //     break;
      //   }
      // }

      flag = (forbidden == "" || reg.test(forbidden)) ? true : false;

      this.disableSubmit = (flag) ? false : true; //disable submit button

      return flag ? null : {'emailValidator': {value: false}};
    };
  }

  ngOnDestroy(): void {


    // if(this.opSubscription){
    //   this.opSubscription.unsubscribe();
    // }
  }
  ngOnInit() {

    this.emailForm = this.fb.group({
      toEmail: ['', [Validators.required,this.emailValidator()]],
      ccEmail: ['',[this.emailValidator()]]
    });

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

  check_email(e){
    // console.log('sssss ==========',e);
  }

  to_add(event: MatChipInputEvent): void {
    const input = event.input;
    const value = event.value;

    // console.log('value ===',value);

    // Add our to_email
    if ((value !== '')) {
      this.to_email.push(value);
    }

    // console.log('to_email ===',this.to_email);

    // Reset the input value
    if (input) {
      input.value = '';
    }
  }

  to_remove(email:any): void {
    const index = this.to_email.indexOf(email);
    // console.log('value ===',email);

    if (index >= 0) {
      this.to_email.splice(index, 1);
    }
    // console.log('to_email ===',this.to_email);
  }



  cc_add(event: MatChipInputEvent): void {
    const input = event.input;
    const value = event.value;

    // console.log('value ===',value);

    // Add our fruit
    if ((value !== '')) {
      this.cc_email.push(value);
    }

    // console.log('cc_email ===',this.cc_email);

    // Reset the input value
    if (input) {
      input.value = '';
    }
  }

  cc_remove(email:any): void {
    const index = this.cc_email.indexOf(email);
    // console.log('value ===',email);

    if (index >= 0) {
      this.cc_email.splice(index, 1);
    }
    // console.log('cc_email ===',this.cc_email);
  }



  public open(data):void {

      data['flag'] = "send";
      this.modalService
          .open(new ConfirmModal(data.html, data.emailer_id, this.size, data.flag))
          .onApprove(result => {
              this.saveEmailer("send");
              this.hideMailerPopup();
              // console.log("result----------", result);
          })
          // .onDeny(result => console.log("---------deny", result));
    }

  ngOnChanges(){

    if (!this.common.isEmpty(this.emailer)) {
        // console.log('==emailer ',this.emailer);
        if (!this.common.isEmpty(this.emailer.widgets)) {
          this.widgetsValue =  Object.assign([], this.emailer.widgets);
        }
        if (!this.common.isEmpty(this.emailer.asmi_statements)) {
          this.asmiStatValue =  Object.assign([], this.emailer.asmi_statements);
        }
        if (!this.common.isEmpty(this.emailer.analyst_recommendations)) {
          this.analystStatValue =  Object.assign([], this.emailer.analyst_recommendations);
        }
        if (!this.common.isEmpty(this.emailer.to_email)) {
          this.to_email.push(this.emailer.to_email);
        }
        if (!this.common.isEmpty(this.emailer.cc_email)) {
          this.cc_email =  this.emailer.cc_email;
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
    data['cc_email'] = this.cc_email;
    data['to_email'] = this.to_email;
    if(flag == 'send') {
      data['send'] = true;
    }
    // console.log('cesdcecec ced=c==c=ed',data)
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
