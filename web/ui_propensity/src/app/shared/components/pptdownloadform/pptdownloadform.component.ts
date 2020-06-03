import { Component, OnInit, Inject, OnDestroy } from '@angular/core';
import {MAT_DIALOG_DATA, MatDialogRef, MatDialog} from "@angular/material";
import { FormGroup, FormBuilder, Validators, FormControl } from '@angular/forms';
import { Observable, Subscription } from 'rxjs';
import { CommonServiceService } from '../../services/common/common-service.service';
import { Router } from '@angular/router';
import { ToastrService } from 'ngx-toastr';
import { HttpClient } from '@angular/common/http';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-pptdownloadform',
  templateUrl: './pptdownloadform.component.html',
  styleUrls: ['./pptdownloadform.component.css']
})
export class PptdownloadformComponent implements OnInit,OnDestroy {
  ppt_name:any = 'Help us to serve you better...' ;
  pptQues1Loader:boolean = true;
  pptQues2Loader:boolean = false;
  pptDownloadFrm: FormGroup;
  constructor(
    public common: CommonServiceService,
    public dialogRef: MatDialogRef<PptdownloadformComponent>,
    private router: Router,
    private http: HttpClient,
    private toastr: ToastrService,
    public dialog: MatDialog,
    private fb: FormBuilder, 
    @Inject(MAT_DIALOG_DATA)  public data: any
  ) 
  { 
    //console.log('data',data);
  }
  
  ngOnInit() {
    this.pptDownloadFrm = this.fb.group({
      docUsefulQues: new FormControl('', Validators.required),
      downloadComment: new FormControl('', Validators.required)
    }); 
  }

  closeDialog() {
    this.dialogRef.close({'downloadFlag':false});
  }
  ngOnDestroy() {
    
  } 

  get f(){
    return this.pptDownloadFrm.controls;
  }
   
  submit(){
    //console.log(this.pptDownloadFrm.value);
    if (this.pptDownloadFrm.invalid) {
        return;
    }
    const formData = new FormData();
    formData.append('doc_id', this.data.doc_id);
    formData.append('email_id', this.data.email);
    formData.append('comment', this.pptDownloadFrm.value.downloadComment);
    formData.append('helpful', this.pptDownloadFrm.value.docUsefulQues);
    
    this.http.post<any>(environment.api_url+'/asmi/update_req_report', formData).subscribe((data:any) => {
      if(data.status == 200){
         this.dialogRef.close({'downloadFlag':true});
      }else{
        this.toastr.error('', 'Download Failed...Please try again later !');
        this.dialogRef.close({'downloadFlag':false});
        //return false;
      }
    });    
  }
 
  changeDocUsefulQues(e) {
    setTimeout(() => {
      this.pptQues1Loader = false;
      this.pptQues2Loader = true;
    }, 200);
  }
  

}
