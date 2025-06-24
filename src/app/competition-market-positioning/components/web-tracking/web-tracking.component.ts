// import { Component, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Component, ElementRef, Inject, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { ToastrService } from 'ngx-toastr';
import { MatDialogRef, MAT_DIALOG_DATA } from '@angular/material';
import { environment } from 'src/environments/environment';
import { Subscription } from 'rxjs';
import { DatePipe } from '@angular/common';
import { CompetitorDashboardService } from 'src/app/competitor-dashboard/services/competitor-dashboard.service';
import { WebsiteTrackerService } from 'src/app/website-tracker/services/website-tracker.service';
// import * as ss from './socket.io-stream';
var ss = require('./socket.io-stream');
@Component({
  selector: 'app-web-tracking',
  templateUrl: './web-tracking.component.html',
  styleUrls: ['./web-tracking.component.css'],
  providers: [ DatePipe ]
})
export class WebTrackingComponent implements OnInit {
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
  getDataSubscription: Subscription;
  websiteTableData: any[];
  imgPath: any;
  msgaa:boolean=false
  msg: any;
  constructor(
    private webTrackerService: WebsiteTrackerService,
    private fb: FormBuilder, 
    private elRef:ElementRef,
    private common: CommonServiceService,
    private http: HttpClient,
    private competitorDashboardService: CompetitorDashboardService,
    private v3PropensityService: V3PropensityService,
    private datePipe: DatePipe,
    private toastr: ToastrService,
    private dialogRef: MatDialogRef<WebTrackingComponent>,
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
      // usage:[null, [Validators.required]],
      upload_file_name:[null,[Validators.required]],
      // indufrequencystry:[null], //active for - 3:Update Industry Wall Valuechain Data, 4:Update Industry Wall Benchmarking Data, 5:Update Industry Wall Events Data
      section:[null, [Validators.required]],
      link:[null, [Validators.required]],
      company_name:[null, [Validators.required]],
      frequency:[null],
      // lobs:[null],
      // regions:[null],
      // publish_date:[null],
      // analyst_email_id:[null],
    });
    this.download();
  }

  sendupdateAsmiDataForm(){
    debugger
    // console.log('this.f : ', this.f);
    this.submitted = true;
    if (this.updateAsmiDataForm.invalid) {
      return;
    }
    this.showLoader = true;
    // this.disableSubmit = true;
    var sendData:any = {
      section : this.f.section.value, 
      company_name: this.f.company_name.value,
      link:this.f.link.value,
      upload_file_name: this.uploadedFile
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
    
    var wtData = {
      "task": 'form_data', 
      // "task": 'excel_download',
      "data": sendData,
      // 'flag':true,
    };
    this.competitorDashboardService.sendWebTrackRequest(wtData);
    this.showLoader = false;
  this.closeDialog() 
    // this.
    // this.v3PropensityService.req_download_usage_report_ui_to_dev(sendData); 
  }
  
  onFileChange(event) {
    console.log("gdgd", event.target.files)
    const files = event.target.files; 
    this.saveFiles(files);
  }
  download(){
    var wtData = {  
      "task": 'excel_download', 
    };
    this.competitorDashboardService.sendWebTrackRequest(wtData);
    this.getDataSubscription = this.webTrackerService
    .getWebsiteTrackerData()
    .subscribe((msg: any) => {

      // this.websiteTableData = [];
      this.msg = msg.message;
      console.log("company List is ----", msg.link);
      this.export(msg.link);
      this.imgPath =   msg.link;
    });
  }
  
  export(data){
    this.msgaa=true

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
  }  
 
   
  
  resetFormVal(){
    // this.updateAsmiDataForm.get('scope').updateValueAndValidity();
    // this.updateAsmiDataForm.get('scope').clearValidators();
    this.updateAsmiDataForm.get('company_name').clearValidators();
    this.updateAsmiDataForm.get('link').clearValidators();
    this.updateAsmiDataForm.get('section').clearValidators();
    this.updateAsmiDataForm.get('frequency').clearValidators();
    this.updateAsmiDataForm.get('upload_file_name').clearValidators();
    // this.updateAsmiDataForm.get('publish_date').clearValidators();
    // this.updateAsmiDataForm.get('analyst_email_id').updateValueAndValidity();
    // this.updateAsmiDataForm.get('analyst_email_id').clearValidators();
    // // this.updateAsmiDataForm.get('rating').updateValueAndValidity();
    // // this.updateAsmiDataForm.get('rating').clearValidators();
    // this.updateAsmiDataForm.get('industry').clearValidators();
    // this.updateAsmiDataForm.get('industry').updateValueAndValidity();
    // this.updateAsmiDataForm.reset();
    // this.industry_Update_Analyst_Insights_Data_flag =  false;
    // this.industry_wall_flag =  false;
  }
}
