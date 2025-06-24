import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Component, ElementRef, Inject, OnInit, SimpleChanges, ViewChild } from '@angular/core';
import { FormBuilder, FormGroup, NgForm, Validators } from '@angular/forms';
import { MatDialogRef, MatFormFieldControl, MAT_DIALOG_DATA } from '@angular/material';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { environment } from 'src/environments/environment';
import { DatePipe } from '@angular/common';
import { ToastrService } from 'ngx-toastr';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
const AccountUrl = environment.api_url;

let headers = new HttpHeaders({  
  'Accept':'*/*'
});

let options = {
  headers: headers
}

@Component({
  selector: 'app-new-request-form',
  templateUrl: './new-request-form.component.html',
  styleUrls: ['./new-request-form.component.css'],
  providers: [ DatePipe ]
})
export class NewRequestFormComponent implements OnInit {
  RequestForm: FormGroup;
  submitted = false;
  public error = [];
  
  account_id = '';
  account_name: any;
  requester_name: any;
  exp_delivery_date: any;
  requester_region: any;
  desc = ''; 
  regionData: any = [];
  newReqSubscription:Subscription;
  usageData: any = [];
  lobData: any = [];
  formLoader:boolean = true;

  sectionName = ""; //prerana 30-10-2020
  subSectionName = ""; //prerana 30-10-2020
  widgetName = ""; //prerana 30-10-2020
  localData: any; //prerana 30-10-2020
  zone= ""; //prerana 6-11-2020
  accountListData:any = [];
  showAccountFlag:boolean = false;
  constructor(
    private fb: FormBuilder, 
    private elRef:ElementRef,
    private common: CommonServiceService,
    private http: HttpClient,
    private v3PropensityService: V3PropensityService,
    private datePipe: DatePipe,
    private toastr: ToastrService,
    private dialogRef: MatDialogRef<NewRequestFormComponent>,
    @Inject(MAT_DIALOG_DATA) data
    ) { 
      // console.log(data);
      if(data){
        this.account_id = data.accountId;
        this.account_name = data.accountName;
        this.requester_name = data.reuesterEmailId;  
        this.sectionName = (data.section) ? data.section : ""; //prerana 30-10-2020 
        this.subSectionName = (data.subsection) ? data.subsection : ""; //prerana 30-10-2020 
        this.widgetName = (data.widget) ? data.widget : ""; //prerana 30-10-2020      
        this.showAccountFlag = (data.showAccountFlag) ? data.showAccountFlag : false;
        this.zone = (data.zone) ? data.zone : ""; //prerana 6-11-2020
      }
    }

  ngOnInit() {

    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020

    this.usageData = [
      { id:1, name:"Existing Opportunity" },
      { id:2, name:"New Opportunity" },
      { id:3, name:"Account Discovery" },
      { id:4, name:"Account Review/Leadership Review" },
      { id:5, name:"Customer Meeting" },
      { id:6, name:"ABM" }
    ]
    this.v3PropensityService.getAllregion().subscribe(
      (data:any) => {
        this.regionData = data; 

      }
    );
    this.v3PropensityService.getAlllob().subscribe(
      (data:any) => {
        this.lobData = data;
      }
    );
    if(this.showAccountFlag){
      var searchAccName = '';
      this.v3PropensityService.getAccountList(searchAccName).subscribe(
        (resData:any) => {
          this.accountListData = [];
          if(resData.status == 200){
            this.accountListData = resData.data;
          }
        }
      );
    }
    this.formLoader = false;
    this.RequestForm = this.fb.group({
      account_name: [this.account_name, Validators.required],
      requester_name: [this.requester_name, [Validators.required]],
      exp_delivery_date: [null, Validators.required],
      requester_region: ['', [Validators.required]],
      desc: ['', [Validators.required]],
      usage:['', [Validators.required]],
      potential_meeting_date:[null],
      review_date:[null],
      meeting_date:[null],
      launch_date:[null],
      opportunity_id:[null],
      new_opportunity_id:[null]
    });
  }
  
  ngAfterViewInit(): void {
    setTimeout(() => {
      this.RequestForm.patchValue({
        account_name: this.account_name,
        requester_name: this.requester_name, 
      });
    }, 0);   
  }

  sendTrackData(word=""){
    //added call for user activity Prerana 30-10-2020
    this.v3PropensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "Home", this.subSectionName, "New Request", [], "", word, "", this.zone);
  }
  
  addRequest() {

    this.sendTrackData('Submit'); //prerana 30-10-2020

    this.submitted = true;
    if (this.RequestForm.invalid) {
      return;
    }
    //console.log('this.f-----------------' , this.f);
    var formData: any = new FormData();
    
    formData.append("account_name", this.f.account_name.value);
    formData.append("account_id",this.account_id);
    formData.append("requester_email_id", this.f.requester_name.value);
    formData.append("exp_delivery_date", this.datePipe.transform(this.f.exp_delivery_date.value, 'yyyy-MM-dd'));
    formData.append("requester_region",this.f.requester_region.value);
    formData.append("desc",this.f.desc.value);
    formData.append("usage",this.f.usage.value);
    var extra_data_json = {};
    if(this.f.usage.value == 'Existing Opportunity'){
      extra_data_json = { 'Opportunity Id':  this.f.opportunity_id.value };
    }else if(this.f.usage.value == 'New Opportunity'){
      extra_data_json = { 'LOB':  this.f.new_opportunity_id.value };
    }else if(this.f.usage.value == 'Account Discovery'){
      extra_data_json = { 'Potential Meeting Date':  this.datePipe.transform(this.f.potential_meeting_date.value, 'yyyy-MM-dd')  }
    }else if(this.f.usage.value == 'Account Review/Leadership Review'){
      extra_data_json = { 'Review Date':  this.datePipe.transform(this.f.review_date.value, 'yyyy-MM-dd')  }
    }else if(this.f.usage.value == 'Customer Meeting'){
      extra_data_json = { 'Meeting Date':  this.datePipe.transform(this.f.meeting_date.value, 'yyyy-MM-dd')  }
    }else if(this.f.usage.value == 'ABM'){
      extra_data_json = { 'Campaign Launch Date':  this.datePipe.transform(this.f.launch_date.value, 'yyyy-MM-dd')  }
    }    
    formData.append("extra_data_json",JSON.stringify(extra_data_json));

    var sendData = {
      account_name: this.f.account_name.value,
      account_id: this.account_id,
      requester_name: this.f.requester_name.value,
      exp_delivery_date: this.datePipe.transform(this.f.exp_delivery_date.value, 'yyyy-MM-dd'),
      requester_region: this.f.requester_region.value,
      desc: this.f.desc.value,
      usage: this.f.usage.value,
      extra_data_json: extra_data_json
    }
    // console.log('formData', sendData);
    //alert('form submitted');
    this.http.post(AccountUrl+'/scratchpad/save_new_request',formData,options)
    .subscribe(
      (reqData1: any) => {
        // console.log(reqData1);          
        if(reqData1.status == 200){
          //alert('form submitted');
          this.toastr.success('', 'New Request sent to regional analysts!');
          this.closeDialog();
        }else{
          this.toastr.error('', reqData1.message+', Please try again later !');
          this.closeDialog();
        }          
      },
      (error:any) => {
        // console.log('error',error);
        this.toastr.error('', error.message+', Please try again later !');
        this.closeDialog();
      }
    ); 
   
  }
  potential_meeting_date_flag = false;
  review_date_flag = false;
  meeting_date_flag = false;
  launch_date_flag = false;
  opp_id_flag = false;
  new_opp_id_flag = false;
  onChangeUsage(value: any){
    this.potential_meeting_date_flag = false;
    this.review_date_flag = false;
    this.meeting_date_flag = false;
    this.launch_date_flag = false;
    this.opp_id_flag = false;
    this.new_opp_id_flag = false;
    // console.log('Usage ==============',value);
    if(value){
      if(value.id == 1){  // Existnig Opportunity
        this.opp_id_flag = true;
        // console.log('Usage ==============',value.name);
        this.RequestForm.get('opportunity_id').setValidators([Validators.required]);
        this.RequestForm.get('opportunity_id').updateValueAndValidity();
        this.RequestForm.get('potential_meeting_date').clearValidators();
        this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
        this.RequestForm.get('review_date').clearValidators();
        this.RequestForm.get('review_date').updateValueAndValidity();
        this.RequestForm.get('meeting_date').clearValidators();
        this.RequestForm.get('meeting_date').updateValueAndValidity();
        this.RequestForm.get('launch_date').clearValidators();
        this.RequestForm.get('launch_date').updateValueAndValidity();
        this.RequestForm.get('new_opportunity_id').clearValidators();
        this.RequestForm.get('new_opportunity_id').updateValueAndValidity();
      }else if(value.id == 2){  // New Opportunity
        this.new_opp_id_flag = true;
        // console.log('Usage ==============',value.name);
        this.RequestForm.get('new_opportunity_id').setValidators([Validators.required]);
        this.RequestForm.get('new_opportunity_id').updateValueAndValidity();
        this.RequestForm.get('potential_meeting_date').clearValidators();
        this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
        this.RequestForm.get('review_date').clearValidators();
        this.RequestForm.get('review_date').updateValueAndValidity();
        this.RequestForm.get('meeting_date').clearValidators();
        this.RequestForm.get('meeting_date').updateValueAndValidity();
        this.RequestForm.get('launch_date').clearValidators();
        this.RequestForm.get('launch_date').updateValueAndValidity();
        this.RequestForm.get('opportunity_id').clearValidators();
        this.RequestForm.get('opportunity_id').updateValueAndValidity();
      }else if(value.id == 3){  // Account Discovery
        // console.log('Usage ==============',value.name);
        this.potential_meeting_date_flag = true;
        this.RequestForm.get('potential_meeting_date').setValidators([Validators.required]);
        this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
        this.RequestForm.get('review_date').clearValidators();
        this.RequestForm.get('review_date').updateValueAndValidity();
        this.RequestForm.get('meeting_date').clearValidators();
        this.RequestForm.get('meeting_date').updateValueAndValidity();
        this.RequestForm.get('launch_date').clearValidators();
        this.RequestForm.get('launch_date').updateValueAndValidity();
        this.RequestForm.get('opportunity_id').clearValidators();
        this.RequestForm.get('opportunity_id').updateValueAndValidity();
        this.RequestForm.get('new_opportunity_id').clearValidators();
        this.RequestForm.get('new_opportunity_id').updateValueAndValidity();
      }else if(value.id == 4){  // Account Review/Leadership Review
        // console.log('Usage ==============',value.name);
        this.review_date_flag = true;
        this.RequestForm.get('review_date').setValidators([Validators.required]);
        this.RequestForm.get('review_date').updateValueAndValidity();
        this.RequestForm.get('potential_meeting_date').clearValidators();
        this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
        this.RequestForm.get('meeting_date').clearValidators();
        this.RequestForm.get('meeting_date').updateValueAndValidity();
        this.RequestForm.get('launch_date').clearValidators();
        this.RequestForm.get('launch_date').updateValueAndValidity();
        this.RequestForm.get('opportunity_id').clearValidators();
        this.RequestForm.get('opportunity_id').updateValueAndValidity();
        this.RequestForm.get('new_opportunity_id').clearValidators();
        this.RequestForm.get('new_opportunity_id').updateValueAndValidity();
      }else if(value.id == 5){ // Customer Meeting
        // console.log('Usage ==============',value.name);  
        this.meeting_date_flag = true;
        this.RequestForm.get('meeting_date').setValidators([Validators.required]);
        this.RequestForm.get('meeting_date').updateValueAndValidity();
        this.RequestForm.get('potential_meeting_date').clearValidators();
        this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
        this.RequestForm.get('review_date').clearValidators();
        this.RequestForm.get('review_date').updateValueAndValidity();
        this.RequestForm.get('launch_date').clearValidators();
        this.RequestForm.get('launch_date').updateValueAndValidity();
        this.RequestForm.get('opportunity_id').clearValidators();
        this.RequestForm.get('opportunity_id').updateValueAndValidity();
        this.RequestForm.get('new_opportunity_id').clearValidators();
        this.RequestForm.get('new_opportunity_id').updateValueAndValidity();
      }else if(value.id == 6){  // ABM 
        this.launch_date_flag = true;
        // console.log('Usage ==============',value.name);
        this.RequestForm.get('launch_date').setValidators([Validators.required]);
        this.RequestForm.get('launch_date').updateValueAndValidity();
        this.RequestForm.get('potential_meeting_date').clearValidators();
        this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
        this.RequestForm.get('review_date').clearValidators();
        this.RequestForm.get('review_date').updateValueAndValidity();
        this.RequestForm.get('meeting_date').clearValidators();
        this.RequestForm.get('meeting_date').updateValueAndValidity();
        this.RequestForm.get('opportunity_id').clearValidators();
        this.RequestForm.get('opportunity_id').updateValueAndValidity();
        this.RequestForm.get('new_opportunity_id').clearValidators();
        this.RequestForm.get('new_opportunity_id').updateValueAndValidity();
      }
    }
  }

  get f() { return this.RequestForm.controls; }

  closeDialog() {
    this.dialogRef.close();

    this.sendTrackData('Cancel'); //prerana 30-10-2020
  }
  ngOnDestroy() {
    // this.newReqSubscription.unsubscribe();
  } 
  customSearchFn($event) {
    const term = $event;
    this.getAccountListSearch(term);
  }

  getAccountListSearch(term) {
    this.v3PropensityService.getAccountList(term).subscribe(
      (resData:any) => {
        if(resData.status == 200){
          this.accountListData = resData.data;
        }
      }
    );
  }

  getAccountId(event: any){   
    this.account_id = event.account_id; 
  }
}
