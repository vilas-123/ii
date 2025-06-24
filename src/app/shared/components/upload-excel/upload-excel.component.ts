import { Component, OnInit, Output, EventEmitter, ElementRef } from '@angular/core';
import { Input } from '@angular/core';
import { CommonServiceService } from '../../services/common/common-service.service';
import { OnChanges } from '@angular/core';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { Subscription } from 'rxjs';
import { ModalPopupComponent } from '../modal-popup/modal-popup.component';
import { ConfirmModal } from '../modal-popup/modal-popup.component';
import { ModalService } from '../../services/modal-service/modal.service';
import { ViewChild } from '@angular/core';
// import { SuiModalService, ModalSize } from 'ng2-semantic-ui';

import {COMMA, ENTER} from '@angular/cdk/keycodes';
import {MatChipInputEvent} from '@angular/material';
import { FormControl, ValidatorFn } from '@angular/forms';
import { AbstractControl } from '@angular/forms';
import { FormGroup } from '@angular/forms';
import { FormBuilder } from '@angular/forms';
import { Validators } from '@angular/forms';
import { Router } from '@angular/router';
import {IPopup} from "ng2-semantic-ui";


@Component({
  selector: 'app-upload-excel',
  templateUrl: './upload-excel.component.html',
  styleUrls: ['./upload-excel.component.css']
})
export class UploadExcelComponent implements OnInit, OnChanges {


  Emailreg = /^[_a-z0-9]+(\.[_a-z0-9]+)*@[a-z0-9-]+(\.[a-z0-9-]+)*(\.[a-z]{2,4})$/;
  emailForm: FormGroup;
  opSubscription: Subscription;
  @Output() valueChange = new EventEmitter();
  @Input() emailer:any;

  @ViewChild('app-modal-popup') child:ModalPopupComponent;
  @ViewChild('chooseFile')myInputVariable: ElementRef;

  excelTypeFlag = false;
  fileExt = 'xls, xlsx';
  fileErrorMessage;
  fileName = "No file chosen....";
  uploadingFileName;
  docType: string;
  uploadedFile: any;
  filesArr: any;
  tableLoader = false;
  tableData = [];
  showErrorMsg = false;
  emailText = "";
  uniqueId = "";
  disableSubmit = true;
  sheets_in_report = [];
  widgetsValue: any = [];
  showEmail = false;//show/hide email part
  showUpload = true; //show/hide upload file part
  to_email: any = [];
  removable = true;
  readonly separatorKeysCodes: number[] = [ENTER, COMMA];

  constructor(
    private common: CommonServiceService,
    private opService : OpportunitiesService,
    public modalService:ModalService,
    private fb: FormBuilder,
    private router: Router
  ) { }

  onFileChange(event) {
      // console.log("gdgd", event.target.files)
      const files = event.target.files;

      this.saveFiles(files);
        // event.target.value = "";
  }

  saveFiles(files) {
      this.removeExcelTypeInputValidation(); // remove excel type input validation when new file is uploaded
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

  submitEmail(flag){
    this.fileName = "No file chosen....";
    let sendFileName = (this.fileName == "No file chosen....") ? "" : this.fileName;

    let uploaded_sheets_arr = [];
    uploaded_sheets_arr = this.getFilterData(this.widgetsValue, this.sheets_in_report);

    // this.opService.uploadExcel({"request_type": "set_recipient_and_generate_report", "upload_sheet": this.uploadedFile, "uploaded_file_name": sendFileName, "unique_id": this.uniqueId, "user_specific": "yes", "timestamp": new Date().getTime(), "recipient_email": this.emailText, "sheets_in_report": uploaded_sheets_arr});

    this.opService.uploadExcel({"request_type": "set_recipient_and_generate_report", "upload_sheet": this.uploadedFile, "uploaded_file_name": sendFileName, "unique_id": this.uniqueId, "user_specific": "yes", "timestamp": new Date().getTime(), "recipient_email": this.to_email, "sheets_in_report": uploaded_sheets_arr, 'build_campaign': flag});

    if(flag){
      this.hideMailerPopup(true, false, false, '');
      this.router.navigate(['/campaign-builder']);
    } else {
      this.hideMailerPopup(false, true, false, 'success');
      this.getUploadHistory();
    }

  }

  //set filtered data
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

  removeExcelTypeInputValidation() {
      this.excelTypeFlag = false;
  }



  ngOnInit() {

    this.emailForm = this.fb.group({
      toEmail: ['', [Validators.required,this.emailValidator()]],
    });

    this.showEmail = false;
    // this.getUploadHistory();
  }

  emailValidator(): ValidatorFn {
    return (control: AbstractControl): {[key: string]: any}  | null => {
      const forbidden = control.value;
      let reg = /^[_a-zA-Z0-9]+(\.[_a-zA-Z0-9]+)*@[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)*(\.[a-zA-Z]{2,4})$/;
      let flag = true;

      flag = (forbidden == "" || reg.test(forbidden)) ? true : false;

      return flag ? null : {'emailValidator': {value: false}};
    };
  }

  getUploadHistory(){
    this.opService.uploadExcel({"request_type": "status", "upload_sheet": "", "uploaded_file_name":"", "unique_id": this.uniqueId, "user_specific": "yes", "timestamp": new Date().getTime()});
    this.opSubscription = this.opService.getUploadedExcelData().subscribe(
      (data: any) => {
        this.tableLoader = false;

        this.showEmail = true;
        this.showUpload = false;

        this.uniqueId = (data.unique_id) ? data.unique_id : "";
        this.sheets_in_report = (data.sheets_in_report) ? data.sheets_in_report : [];
        // this.widgetsValue = (data.sheets_in_report) ? data.sheets_in_report : [];

        if (!this.common.isEmpty(this.sheets_in_report)) {
          this.widgetsValue =  Object.assign([], this.sheets_in_report);
        }
        if(data.data_status.toLowerCase() == "valid"){
          this.showErrorMsg = false;
          this.showEmail = true;

          // this.emailText = (data.email_id) ? data.email_id : "";
          this.to_email = (data.email_id) ? data.email_id : [];
          // this.openModal('custom-modal-1') //open email model

        } else {
          // this.openModal('custom-modal-2'); 
          this.hideMailerPopup(false, true, true, 'error'); 
          this.showErrorMsg = true;
          this.showEmail = false;
          this.showUpload = true;
        }
        if(!this.common.isEmpty(data) && data.hasOwnProperty('history') && !this.common.isEmpty(data.history)){
          this.tableData = data.history;
        } else if(!this.common.isEmpty(data) && data.hasOwnProperty('data_status')){
          if(data.data_status.toLowerCase() == "valid"){
            this.showErrorMsg = false;
            // this.emailText = (data.email_id) ? data.email_id : "";
            this.to_email = (data.email_id) ? data.email_id : [];
            // this.openModal('custom-modal-1') //open email model

          } else {
            // this.openModal('custom-modal-2');

            this.hideMailerPopup(false, true, true, 'error');

            this.showErrorMsg = true;
            this.showEmail = false;
            this.showUpload = true;
          }
        }
      }
    );
  }

  ngOnChanges(){

  }
  hideMailerPopup(flag = false, errorPopup = false, emailPopup, msgType = '') {
    let obj = {};
    obj['emailPopup'] = emailPopup;
    obj['mainPopup'] = flag;
    obj['showErrorModal'] = errorPopup; //to show/hide file upload error modal
    obj['msgType'] = msgType;
    this.valueChange.emit(obj);
  }

  private isValidFiles(files) {
      // Check file extension
     return this.isValidFileExtension(files);
  }

  private isValidFileExtension(files) {
      // Make array of file extensions
      const extensions = (this.fileExt.split(','))
          .map(function (x) { return x.toLocaleUpperCase().trim(); });

      for (let i = 0; i < files.length; i++) {
          // Get file extension
          const ext = files[i].name.toUpperCase().split('.').pop() || files[i].name;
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
          default:
              break;
      }
  }

  resetPopupForm() {
      this.fileErrorMessage = ''; // hide file error message when user try to upload new file
      this.fileName = ''; // hide filename when user try to upload new file
      this.uploadingFileName = ''; // hide uploadingFileName when user try to upload new file
  }


  addExcelTypeInputValidation() {
      this.excelTypeFlag = true;
  }

  uploadFile(){
    this.tableLoader = true;
    this.disableSubmit = true;
    this.myInputVariable.nativeElement.value = "";

    this.opService.uploadExcel({"request_type": "validate_report", "upload_sheet": this.uploadedFile, "uploaded_file_name": this.fileName, "unique_id": this.uniqueId, "user_specific": "yes", "timestamp": new Date().getTime()});
    this.uploadedFile = {};
    this.tableData = [];

    this.getUploadHistory();
  }

  openModal(id: string) {
      this.modalService.open(id);
  }

  closeModal(id: string) {
      this.modalService.close(id);
  }

  //add multiple emails
  to_add(event: MatChipInputEvent): void {
    const input = event.input;
    const value = event.value;

    // Add our to_email
    if ((value !== '')) {
      this.to_email.push(value);
    }
    // Reset the input value
    if (input) {
      input.value = '';
    }
  }

  to_remove(email:any): void {
    const index = this.to_email.indexOf(email);

    if (index >= 0) {
      this.to_email.splice(index, 1);
    }

  }

  checkEmail(e){
    console.log("gggg", e.target.value)
  }

}
