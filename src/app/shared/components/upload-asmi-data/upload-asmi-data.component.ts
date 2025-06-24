import { HttpClient } from '@angular/common/http';
import { Component, ElementRef, Inject, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
import { CommonServiceService } from '../../services/common/common-service.service';
import { ToastrService } from 'ngx-toastr';
import { MatDialogRef, MAT_DIALOG_DATA } from '@angular/material';
import { environment } from 'src/environments/environment';
import { Subscription } from 'rxjs';
import { DatePipe } from '@angular/common';
// import * as ss from './socket.io-stream';
var ss = require('./socket.io-stream');
@Component({
  selector: 'app-upload-asmi-data',
  templateUrl: './upload-asmi-data.component.html',
  styleUrls: ['./upload-asmi-data.component.css'],
  providers: [ DatePipe ]
})
export class UploadAsmiDataComponent implements OnInit {
  // stream1 = ss.createStream();
  updateAsmiDataForm:FormGroup;
  updateAsmiDataSubscription: Subscription;
  usageData: any = [];
  public error:any = [];
  formLoader:boolean = true;
  submitted = false;
  showLoader:boolean = false;
  
  showUpload = true; //show/hide upload file part
  excelTypeFlag = false;
  fileExt = 'xls, xlsx, pdf, ppt, pptx';
  fileErrorMessage;
  fileName = "No file chosen....";
  uploadingFileName;
  docType: string;
  uploadedFile: any;
  filesArr: any;
  disableSubmit = true;
  showErrorMsg = false;
  industry_arr:any = [];

  regionData: any = [];
  lobData: any = [];
  industry_Update_Analyst_Insights_Data_flag:boolean = false;
  constructor(
    private fb: FormBuilder, 
    private elRef:ElementRef,
    private common: CommonServiceService,
    private http: HttpClient,
    private v3PropensityService: V3PropensityService,
    private datePipe: DatePipe,
    private toastr: ToastrService,
    private dialogRef: MatDialogRef<UploadAsmiDataComponent>,
    @Inject(MAT_DIALOG_DATA) data
  ) { 
    console.log(data);
    if(data.DownloadReportAndUpdateAsmiEmailIds.hasOwnProperty('upload_dropdown_level_access')){
      if(data.DownloadReportAndUpdateAsmiEmailIds.upload_dropdown_level_access){
        this.usageData = data.DownloadReportAndUpdateAsmiEmailIds.upload_dropdown_level_access[data.reuesterEmailId];    
      }
    }
  }

  ngOnInit() {
    this.formLoader = false;
    // this.usageData = [
    //   { id:1, name:"Update Customer Reference Data" },
    //   { id:2, name:"Update Marketing Touch Data" } //Update Marketing Touch Data
    // ];
    this.updateAsmiDataForm = this.fb.group({
      usage:[null, [Validators.required]],
      upload_file_name:[null,[Validators.required]],
      industry:[null], //active for - 3:Update Industry Wall Valuechain Data, 4:Update Industry Wall Benchmarking Data, 5:Update Industry Wall Events Data
      // scope:[null],
      lobs:[null],
      regions:[null],
      publish_date:[null],
      analyst_email_id:[null],
      // rating:[null]
    });
    this.uploadAsmiDataResponse();
  }

  sendupdateAsmiDataForm(){
    // console.log('this.f : ', this.f);
    this.submitted = true;
    if (this.updateAsmiDataForm.invalid) {
      return;
    }
    this.showLoader = true;
    this.disableSubmit = true;
    var sendData:any = {
      section : 'update_data', 
      job_name: this.f.usage.value,
      last:true
      // uploaded_sheet_object: this.uploadedFile
    }
    if(this.f.industry.value){
      sendData.industry = this.f.industry.value;
    }
    if(this.f.usage.value == 'Update Analyst Insights Data'){
      // if(this.f.scope.value){            sendData.scope = this.f.scope.value;    }
      if(this.f.lobs.value){             sendData.lobs = this.f.lobs.value;    }
      if(this.f.regions.value){          sendData.regions = this.f.regions.value;    }
      if(this.f.publish_date.value){     sendData.publish_date = this.datePipe.transform(this.f.publish_date.value, 'dd-MMM-yyyy');   }
      if(this.f.analyst_email_id.value){ sendData.analyst_email_id = this.f.analyst_email_id.value    }
      // if(this.f.rating.value){           sendData.rating = this.f.rating.value   }
    }

    console.log('sendData : ', sendData);
    let fileData = this.uploadedFile;
    var stream222 = ss.createStream();
    console.log('stream222==>',stream222);
    ss.forceBase64 = true;
    // upload a file to the server.
    sendData['file_name'] = this.uploadedFile.name;
    this.v3PropensityService.send_upload_stream_file(ss, stream222, sendData);
    ss.createBlobReadStream(fileData).pipe(stream222);
    // this.v3PropensityService.req_download_usage_report_ui_to_dev(sendData); 
  }
  
  uploadAsmiDataResponse(){
    if(this.updateAsmiDataSubscription){
      this.updateAsmiDataSubscription.unsubscribe();
    }
    this.updateAsmiDataSubscription = this.v3PropensityService.res_download_usage_report_dev_to_ui().subscribe(
      (res:any)=>{
        this.showLoader = false;
        this.disableSubmit = false;
        console.log('download_report__update_asmi_data_to_uii==>',res);
        if(res.data){
          if(res.data){
            // this.toastr.success('File uploaded successfully..!', '');
            res.data.forEach(element => {
              if(element.error_log){
                this.toastr.error(element.error_log, '');
              }else{
                if(element.response){
                  this.toastr.success(element.response, '');
                  this.resetPopupForm();     
                  this.clearIndustryValue(); 
                  this.resetFormVal();    
                }else{
                  this.toastr.success('Data Updated Successfully', '');
                  this.resetPopupForm(); 
                  this.clearIndustryValue(); 
                  this.resetFormVal();   
                }
              }  
            });
          }else{
            // this.toastr.error('File uploaded successfully..!', '');
            console.log('upload asmi data ==============>',res);
          }
        }
      },
      (error:any)=>{
        this.showLoader = false;
        this.disableSubmit = false;
        console.log('Error==>',error);
    });
  }
  onFileChange(event) {
    console.log("gdgd", event.target.files)
    const files = event.target.files;

    this.saveFiles(files);
  }
  
  saveFiles(files) {
    // Validate file size and allowed extensions
    if (files.length > 0 && this.isValidFiles(files)) {
        if (files.length > 0) {
            this.resetPopupForm();
            
            if (this.docType === 'xls') { // if doc type is excel then add excel type validation and show excel dropdown
                this.addExcelTypeInputValidation();
            }
            
            this.uploadedFile = files[0];
            // console.log("files", this.uploadedFile);
            this.fileName = files[0].name; // show filename in setting popup
            this.disableSubmit = false;
            this.showErrorMsg = false;
        }
    } else {
      // this.openModal('custom-modal-2');
      this.disableSubmit = true; //file is not valid
      this.showErrorMsg = true;
    }
  }
  private isValidFiles(files) {
    // Check file extension
    return this.isValidFileExtension(files);
  }

  private isValidFileExtension(files) {
    // Make array of file extensions
    const extensions = (this.fileExt.split(','))
        .map(function (x) { return x.toLocaleUpperCase().trim(); });
    console.log('extensions==>',extensions);
    for (let i = 0; i < files.length; i++) {
        // Get file extension
        const ext = files[i].name.toUpperCase().split('.').pop() || files[i].name;
        console.log('ext==>',ext);
        // Check the extension exists
        const exists = extensions.includes(ext);
        if (!exists) {
            this.fileErrorMessage = 'Only XLS and XLSX file type is valid!!';
            return false;
        } else {
            this.docType = ''; // reset the doc type when new file is uploaded
            this.setDocType(ext);
            return true;
        }
    }
  }

  setDocType(ext) {
    switch (ext) {
      case 'XLS':
        this.docType = 'xls';
        break;
      case 'XLSX':
        this.docType = 'xls';
        break;
      case 'PDF':
        this.docType = 'pdf';
        break;
      case 'PPT':
        this.docType = 'ppt';
        break;
      case 'PPTX':
        this.docType = 'pptx';
        break;
      default:
        break;
    }
  }
  
  resetPopupForm() {
    this.uploadedFile = {};
    this.fileErrorMessage = ''; // hide file error message when user try to upload new file
    this.fileName = ''; // hide filename when user try to upload new file
    this.uploadingFileName = ''; // hide uploadingFileName when user try to upload new file
  }

  addExcelTypeInputValidation() {
    this.excelTypeFlag = true;
  }
  get f() { return this.updateAsmiDataForm.controls; }
  
  closeDialog() {
    this.dialogRef.close();
  }
  ngOnDestroy() {
    if(this.updateAsmiDataSubscription){
      this.updateAsmiDataSubscription.unsubscribe();
    }
    this.clearIndustryValue();
  } 
  industry_wall_flag:boolean = false;
  selectedIndustry:any = null; 
  onChangeUsage(value: any){
    this.industry_wall_flag = false;
    this.industry_Update_Analyst_Insights_Data_flag =  false;
    // console.log('Usage ==============',value);
    if(value){
      this.clearIndustryValue();
      if(value.id == 3 || value.id == 4 || value.id == 5 || value.id == 7){  
        this.industry_arr = value.industry;
        this.industry_wall_flag = true;
        this.updateAsmiDataForm.get('industry').setValidators([Validators.required]);
        this.updateAsmiDataForm.get('industry').updateValueAndValidity();
      }else{
        this.updateAsmiDataForm.get('industry').clearValidators();
        this.updateAsmiDataForm.get('industry').updateValueAndValidity();
      }

      if(value.id == 7) { // "Update Analyst Insights Data"
        this.getLobsAndRegionsData();
        this.industry_Update_Analyst_Insights_Data_flag =  true;
        // this.updateAsmiDataForm.get('scope').setValidators([Validators.required]);
        // this.updateAsmiDataForm.get('scope').updateValueAndValidity();
        this.updateAsmiDataForm.get('lobs').setValidators([Validators.required]);
        this.updateAsmiDataForm.get('lobs').updateValueAndValidity();
        this.updateAsmiDataForm.get('regions').setValidators([Validators.required]);
        this.updateAsmiDataForm.get('regions').updateValueAndValidity();
        this.updateAsmiDataForm.get('publish_date').setValidators([Validators.required]);
        this.updateAsmiDataForm.get('publish_date').updateValueAndValidity();
        this.updateAsmiDataForm.get('analyst_email_id').setValidators([Validators.required]);
        this.updateAsmiDataForm.get('analyst_email_id').updateValueAndValidity();
        // this.updateAsmiDataForm.get('rating').setValidators([Validators.required]);
        // this.updateAsmiDataForm.get('rating').updateValueAndValidity();
      }else{
        // this.updateAsmiDataForm.get('scope').updateValueAndValidity();
        // this.updateAsmiDataForm.get('scope').clearValidators();
        this.updateAsmiDataForm.get('lobs').updateValueAndValidity();
        this.updateAsmiDataForm.get('lobs').clearValidators();
        this.updateAsmiDataForm.get('regions').updateValueAndValidity();
        this.updateAsmiDataForm.get('regions').clearValidators();
        this.updateAsmiDataForm.get('publish_date').updateValueAndValidity();
        this.updateAsmiDataForm.get('publish_date').clearValidators();
        this.updateAsmiDataForm.get('analyst_email_id').updateValueAndValidity();
        this.updateAsmiDataForm.get('analyst_email_id').clearValidators();
        // this.updateAsmiDataForm.get('rating').updateValueAndValidity();
        // this.updateAsmiDataForm.get('rating').clearValidators();
      }
    }
  }
  onChangeIndutry($event){
    if($event){
      this.selectedIndustry = $event;
    }
  }
  clearIndustryValue(){
    this.selectedIndustry = null;
  }
  getLobsAndRegionsData(){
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
  }
  resetFormVal(){
    // this.updateAsmiDataForm.get('scope').updateValueAndValidity();
    // this.updateAsmiDataForm.get('scope').clearValidators();
    this.updateAsmiDataForm.get('lobs').updateValueAndValidity();
    this.updateAsmiDataForm.get('lobs').clearValidators();
    this.updateAsmiDataForm.get('regions').updateValueAndValidity();
    this.updateAsmiDataForm.get('regions').clearValidators();
    this.updateAsmiDataForm.get('publish_date').updateValueAndValidity();
    this.updateAsmiDataForm.get('publish_date').clearValidators();
    this.updateAsmiDataForm.get('analyst_email_id').updateValueAndValidity();
    this.updateAsmiDataForm.get('analyst_email_id').clearValidators();
    // this.updateAsmiDataForm.get('rating').updateValueAndValidity();
    // this.updateAsmiDataForm.get('rating').clearValidators();
    this.updateAsmiDataForm.get('industry').clearValidators();
    this.updateAsmiDataForm.get('industry').updateValueAndValidity();
    this.updateAsmiDataForm.reset();
    this.industry_Update_Analyst_Insights_Data_flag =  false;
    this.industry_wall_flag =  false;
  }
}
