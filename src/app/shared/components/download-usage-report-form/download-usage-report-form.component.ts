import { DatePipe } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, ElementRef, Inject, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Subscription } from 'rxjs';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
import { CommonServiceService } from '../../services/common/common-service.service';
import { ToastrService } from 'ngx-toastr';
import { MatDialogRef, MAT_DIALOG_DATA } from '@angular/material';
import { environment } from 'src/environments/environment';
@Component({
  selector: 'app-download-usage-report-form',
  templateUrl: './download-usage-report-form.component.html',
  styleUrls: ['./download-usage-report-form.component.css'],
  providers: [ DatePipe ]
})
export class DownloadUsageReportFormComponent implements OnInit {
  downloadUsageReportForm:FormGroup;
  downloadUsageReportSubscription:Subscription;
  // usageData: any = ['V2 Usage Report', 'V3 Usage Report', 'Competitor Dashboard Report', 'Customer Reference'];
  usageData: any = [];
  public error:any = [];
  formLoader:boolean = true;
  submitted = false;
  showLoader:boolean = false;
  constructor(
    private fb: FormBuilder, 
    private elRef:ElementRef,
    private common: CommonServiceService,
    private http: HttpClient,
    private v3PropensityService: V3PropensityService,
    private datePipe: DatePipe,
    private toastr: ToastrService,
    private dialogRef: MatDialogRef<DownloadUsageReportFormComponent>,
    @Inject(MAT_DIALOG_DATA) data
  ) { 
    console.log('data==',data);
    if(data.DownloadReportAndUpdateAsmiEmailIds.hasOwnProperty('download_dropdown_level_access')){
      if(data.DownloadReportAndUpdateAsmiEmailIds.download_dropdown_level_access){
        this.usageData = data.DownloadReportAndUpdateAsmiEmailIds.download_dropdown_level_access[data.reuesterEmailId];    
      }
    }
  }

  ngOnInit() {
    this.formLoader = false;
    // this.usageData = [
    //   { id:1, name:"V2 Usage Report" },
    //   { id:2, name:"V3 and Research Usage Report" },
    //   { id:3, name:"Campaign Intelligence Centre Usage Report" },
    //   { id:4, name:"Customer Reference Usage Report" }
    // ];
    this.downloadUsageReportForm = this.fb.group({
      usage:[null, [Validators.required]],
      start_date:[null],
      end_date:[null]      
    });
    this.downloadReportRes();
  }
  sendDownloadUsageReportForm(){
    this.submitted = true;
    if (this.downloadUsageReportForm.invalid) {
      return;
    }
    this.showLoader = true;
    
    var sendData = {
      section : 'download_report',
      job_name: this.f.usage.value,
      start_date: this.datePipe.transform(this.f.start_date.value, 'dd-MMM-yyyy'),
      end_date: this.datePipe.transform(this.f.end_date.value, 'dd-MMM-yyyy'),
    }
    // if( (this.f.usage.value != 'V2 Usage Report') && ( this.f.usage.value != 'G50 Usage Report' ) && ( this.f.usage.value != 'Social Listening Tool Usage Report' ) && ( this.f.usage.value != 'Competitor Market Positioning Usage Report' )){
    //   sendData.start_date = '';
    //   sendData.end_date = '';
    // }
    console.log('sendData : ', sendData);
    this.v3PropensityService.req_download_usage_report_ui_to_dev(sendData);    
  }
  downloadReportRes(){
    if(this.downloadUsageReportSubscription){
      this.downloadUsageReportSubscription.unsubscribe();
    }
    this.downloadUsageReportSubscription = this.v3PropensityService.res_download_usage_report_dev_to_ui().subscribe(
      (res:any)=>{
        this.showLoader = false;
        console.log('download_report__update_asmi_data_to_ui==>',res);
        if(res.data){
          if(res.data){
            res.data.forEach(element => {
              console.log('file downliad==============>',element);
              if(element.error_log){
                // this.error.push(element.error_log);
                this.toastr.error(element.error_log, '');
              }else{
                this.downloadFile(element);            
              }  
            });
          }else{
            console.log('No file to download==============>');
          }
        }
      },
      (error:any)=>{
        this.showLoader = false;
        console.log('Error==>',error);
    });
  }
  downloadFile(fileVal){
    var urlString = fileVal.file_path;
    let link = document.createElement("a");
    if (urlString.indexOf('http://') === 0 || urlString.indexOf('https://') === 0){
      link.href = fileVal.file_path;
    }else {
      link.href = environment.ws_url+'/'+fileVal.file_path;
    }
    link.download = fileVal.file_name;
    link.target = '_blank';
    link.click();
  }
  get f() { return this.downloadUsageReportForm.controls; }

  v2_usage_report_flag:boolean = false;
  onChangeUsage(value: any){
    this.v2_usage_report_flag = false;
    console.log('Usage ==============',value);
    if(value){
      this.v2_usage_report_flag = true;
      console.log('Usage ==============',value.nam);
      this.downloadUsageReportForm.get('start_date').setValidators([Validators.required]);
      this.downloadUsageReportForm.get('start_date').updateValueAndValidity();
      this.downloadUsageReportForm.get('end_date').setValidators([Validators.required]);
      this.downloadUsageReportForm.get('end_date').updateValueAndValidity();
      // if( (value.id == 1) || (value.id == 6) || (value.id == 7 ) || (value.id == 8 )){  
      //   this.v2_usage_report_flag = true;
      //   console.log('Usage ==============',value.nam);
      //   this.downloadUsageReportForm.get('start_date').setValidators([Validators.required]);
      //   this.downloadUsageReportForm.get('start_date').updateValueAndValidity();
      //   this.downloadUsageReportForm.get('end_date').setValidators([Validators.required]);
      //   this.downloadUsageReportForm.get('end_date').updateValueAndValidity();
      // }else{
      //   this.downloadUsageReportForm.get('start_date').clearValidators();
      //   this.downloadUsageReportForm.get('start_date').updateValueAndValidity();
      //   this.downloadUsageReportForm.get('end_date').clearValidators();
      //   this.downloadUsageReportForm.get('end_date').updateValueAndValidity();
      // }
    }
  }
  closeDialog() {
    this.dialogRef.close();
  }
  ngOnDestroy() {
    if(this.downloadUsageReportSubscription){
      this.downloadUsageReportSubscription.unsubscribe();
    }
  } 
}
