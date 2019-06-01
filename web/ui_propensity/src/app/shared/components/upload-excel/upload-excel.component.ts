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
  selector: 'app-upload-excel',
  templateUrl: './upload-excel.component.html',
  styleUrls: ['./upload-excel.component.css']
})
export class UploadExcelComponent implements OnInit, OnChanges {


  Emailreg = /^[_a-z0-9]+(\.[_a-z0-9]+)*@[a-z0-9-]+(\.[a-z0-9-]+)*(\.[a-z]{2,4})$/;
  opSubscription: Subscription;
  @Output() valueChange = new EventEmitter();
  @Input() emailer:any;

  @ViewChild('app-modal-popup') child:ModalPopupComponent;

  excelTypeFlag = false;
  fileExt = 'xls, xlsx';
  fileErrorMessage;
  fileName;
  uploadingFileName;
  docType: string;
  uploadedFile: any;
  filesArr: any;
  tableLoader = true;
  tableData = [];


  constructor(
    private common: CommonServiceService,
    private opService : OpportunitiesService,
    public modalService:SuiModalService,
    private fb: FormBuilder
  ) { }

  onFileChange(event) {
      const files = event.target.files;

      this.saveFiles(files);
        event.target.value = "";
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
              console.log("files", this.uploadedFile);
              this.fileName = files[0].name; // show filename in setting popup
          }
      }
  }

  removeExcelTypeInputValidation() {
      this.excelTypeFlag = false;
  }



  ngOnInit() {
    this.getUploadHistory();
  }

  getUploadHistory(){
    this.opService.uploadExcel({"request_type": "status", "upload_sheet": "", "user_id": "abc", "user_specific": "", "timestamp": new Date().getTime()});

    this.opSubscription = this.opService.getUploadedExcelData().subscribe(
      (data: any) => {
        this.tableLoader = false;
        if(!this.common.isEmpty(data)){
          this.tableData = data;
        }
      }
    );
  }

  ngOnChanges(){

  }
  hideMailerPopup() {
    this.valueChange.emit(false);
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
              this.fileErrorMessage = 'Only PDF, XLS and XLSX file type is valid!!';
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
    this.opService.uploadExcel({"request_type": "generate", "upload_sheet": this.uploadedFile, "user_id": "abc", "user_specific": "yes", "timestamp": new Date().getTime()});
    this.uploadedFile = {};
    this.tableData = [];

    this.getUploadHistory();
  }
}
