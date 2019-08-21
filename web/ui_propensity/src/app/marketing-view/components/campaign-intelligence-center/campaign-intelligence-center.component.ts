import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from '../../../shared/services/opportunities-service/opportunities.service';
import { Subscription } from 'rxjs';
import { Router } from '@angular/router';

@Component({
  selector: 'app-campaign-intelligence-center',
  templateUrl: './campaign-intelligence-center.component.html',
  styleUrls: ['./campaign-intelligence-center.component.css']
})
export class CampaignIntelligenceCenterComponent implements OnInit {

  campaignListSubscription : Subscription;
  campaignsMenu = [];
  winHT:number;
  winWT:number;
  headerHt:number;
  resultHT:number;
  headSpace:number;
  showHistory = true;
  showEnrichment = true;

  tableData: any = [];
  opSubscription : Subscription;
  mainLoader: boolean = true;
  uniqueId = "";
  uploadeExcelPopup:boolean = false;

  constructor(private common : CommonServiceService, private opService : OpportunitiesService, private router: Router) { }

  ngOnInit() {

    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    this.resultHT = this.winHT - this.headerHt;
    if(this.winWT <= 768){
      this.headSpace = this.headerHt+30;
    } else {
      this.headSpace = this.headerHt;
    }

    this.tableData = [];

    this.opService.requestForCampaignMenu({'get_flow_questions': true});

    //get campaign builder menu list
    if(this.campaignListSubscription) {
      this.campaignListSubscription.unsubscribe();
    }
    this.campaignListSubscription = this.opService.getCampaignMenuList().subscribe((msg: any)  => {
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.marketing_view_data) && !this.common.isEmpty(msg.marketing_view_data.flow_questions)){
          this.campaignsMenu = msg.marketing_view_data.flow_questions;
        }
    });

  }

  //show widgets data
  showData(key){
    if(key == 'campaign_builder'){
      this.router.navigate(['/campaign-builder']);
    } else if(key == 'campaign_history'){
      // this.showHistory = false;
    } else if(key == 'account_enrichment'){
      this.showEnrichment = false;
      this.getUploadExcelCall();
    }
  }

  //close enrichment
  closeEnrichment(){
    this.showEnrichment = true;
  }

  //get list of uploaded excel
  getUploadExcelCall(){
    this.opService.uploadExcel({"request_type": "status", "upload_sheet": "", "uploaded_file_name":"", "unique_id": this.uniqueId, "user_specific": "yes", "timestamp": new Date().getTime()});
    this.opSubscription = this.opService.getUploadedExcelData().subscribe(
      (data: any) => {

        this.mainLoader = false;

        this.uniqueId = (data.unique_id) ? data.unique_id : "";
        // this.sheets_in_report = (data.sheets_in_report) ? data.sheets_in_report : [];
        // this.widgetsValue = (data.sheets_in_report) ? data.sheets_in_report : [];

        if(!this.common.isEmpty(data) && data.hasOwnProperty('history') && !this.common.isEmpty(data.history)){
          this.tableData = data.history;
        } else if(!this.common.isEmpty(data) && data.hasOwnProperty('data_status')){
          if(data.data_status.toLowerCase() == "valid"){
            // this.showErrorMsg = false;
            // this.emailText = (data.email_id) ? data.email_id : "";
            // this.openModal('custom-modal-1') //open email model
          } else {
            // this.showErrorMsg = true;
          }
        }
      }
    );
  }

  // show upload excel div
  addExcel() {
    this.uploadeExcelPopup = true;
  }

  // hide upload excel div
  hideUploadExcel(vall) {
    this.uploadeExcelPopup = vall;
  }
}
