import { Component, OnInit, Inject, OnDestroy, ElementRef, ViewChild } from '@angular/core';
import {MAT_DIALOG_DATA, MatDialogRef, MatDialog} from "@angular/material";
import { FormGroup, FormBuilder, Validators, FormControl } from '@angular/forms';
import { Observable, Subscription } from 'rxjs';
import { CommonServiceService } from '../../services/common/common-service.service';
import { Router } from '@angular/router';
import { ToastrService } from 'ngx-toastr';
import { HttpClient, HttpParams } from '@angular/common/http';
import { PptdownloadformComponent } from '../pptdownloadform/pptdownloadform.component';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-researchpptPopup',
  templateUrl: './researchppt-popup.component.html',
  styleUrls: ['./researchppt-popup.component.css']
})
export class ResearchpptPopupComponent implements OnInit,OnDestroy {
  ppt_name:any = 'Test' ;
  srcPath:string = '';
  selectedPagesToDownload:any = [];
  downloadLink:string="";
  pdfloader:boolean = true;
  showDownloadBtnFlag:boolean;
  @ViewChild('allSelectedCheck',{static:false} as any) allCheckbox: ElementRef;

  constructor(
    public common: CommonServiceService,
    public dialogRef: MatDialogRef<ResearchpptPopupComponent>,
    private router: Router,
    private http: HttpClient,
    private toastr: ToastrService,
    public dialog: MatDialog,
    @Inject(MAT_DIALOG_DATA)  public data: any
  ) 
  { 
    //console.log('data',data);
  }


  ngOnInit() {
    this.ppt_name = this.data.doc_name;  
    this.srcPath = this.data.pdf_link;
    this.downloadLink = this.data.document_link;
    this.showDownloadBtnFlag = this.data.show_download_btn_flag;
    this.sendStatusToDev('view');
  }

  onSidebarVisible(event){
    if(event)
      this.allCheckbox.nativeElement.style.display = "block";
    else
      this.allCheckbox.nativeElement.style.display = "none";   
  }
  onAllCheckChange(event){
    let elArr: any = document.querySelectorAll('.thumbnail_checkbox');
    if (event.currentTarget.checked){
      for (let i = 0; i< elArr.length; i++){
        elArr[i].checked = true;
      }
    }else{
      for (let i = 0; i< elArr.length; i++){
        elArr[i].checked = false;
      }
    }
  }

  closeDialog(closeflag) {
    if(closeflag){
      this.dialogRef.close({downloadFlag:true});
    }else{
      this.dialogRef.close({downloadFlag:false});
    }
  }
  ngOnDestroy() {
    
  } 
  downloadPPT(event){
    let elArr: any;
    this.selectedPagesToDownload = [];
    elArr = document.querySelectorAll('.thumbnail_checkbox');
    for (let i = 0; i< elArr.length; i++){
      if(elArr[i].checked){
        let pageNo = elArr[i].getAttribute('data-page-number');
        this.selectedPagesToDownload.push(pageNo);
      }
    }
    if(this.showDownloadBtnFlag){
      if(!this.common.isEmpty(this.selectedPagesToDownload)){
        this.getSelecetdPagespptLink();
      }
      const dialogRef = this.dialog.open(PptdownloadformComponent, {
        width: '800px',
        disableClose: true,
        data: {
          'document_link':this.data.document_link,
          'doc_id': this.data.doc_id, 
          'doc_name': this.data.doc_name,
          'email': this.data.email
        }
      });
      dialogRef.afterClosed().subscribe(result => {
        //console.log('Dialog result:', result);
        if(result.downloadFlag){
          this.showDownloadBtnFlag = false;
          let link = document.createElement("a");
          link.download = this.ppt_name;
          link.href = this.downloadLink;
          link.target = '_blank';
          link.click();
          this.closeDialog(result.downloadFlag);
        }
      });
    }else{
      if(!this.common.isEmpty(this.selectedPagesToDownload)){
        let pages:string = this.selectedPagesToDownload.join(',');
        let params = new HttpParams();
        params = params.append("doc_id", this.data.doc_id);
        params = params.append("pages", pages);
        
        this.http.get<any>(environment.api_url+'/asmi/get_selected_pages', {params: params}).subscribe((dataRes:any) => {
          if(dataRes.status == 200){
            this.downloadLink = dataRes.data;
            let link = document.createElement("a");
            link.download = this.ppt_name;
            link.href = this.downloadLink;
            link.target = '_blank';
            this.sendStatusToDev('download');
            link.click();
            this.closeDialog(false);
          }else{
            //this.toastr.error('', 'Download Failed...Please try again later !');
            let link = document.createElement("a");
            link.download = this.ppt_name;
            link.href = this.downloadLink;
            link.target = '_blank';
            this.sendStatusToDev('download');
            link.click();
            this.closeDialog(false);
          }
        }); 
      }else{
        let link = document.createElement("a");
        link.download = this.ppt_name;
        link.href = this.downloadLink;
        link.target = '_blank';
        this.sendStatusToDev('download');
        link.click();
        this.closeDialog(false);
      }
    }
  }
  getSelecetdPagespptLink(){
    let pages:string = this.selectedPagesToDownload.join(',');
    let params = new HttpParams();
    params = params.append("doc_id", this.data.doc_id);
    params = params.append("pages", pages);
    
    this.http.get<any>(environment.api_url+'/asmi/get_selected_pages', {params: params}).subscribe((dataRes:any) => {
      if(dataRes.status == 200){
         this.downloadLink = dataRes.data;
      }else{
        //this.toastr.error('', 'Download Failed...Please try again later !');
        //return false;
      }
    });   
  }

  onPDFDownloaded(event){
    console.log('downloaded successfully....!!!');
  }
  sendStatusToDev(status){
    console.log('ppt track status :::',status);
    let userData: any = this.common.getLocalData(0);
    const formData = new FormData();
    formData.append('doc_id', this.data.doc_id);
    formData.append('status', status);
    formData.append('email_id', userData.email);
    
    this.http.post<any>(environment.api_url+'/asmi/track_user_report_activity', formData).subscribe((data:any) => {
      console.log('ppt track sssssssssssss',data);
    });
  }

}
