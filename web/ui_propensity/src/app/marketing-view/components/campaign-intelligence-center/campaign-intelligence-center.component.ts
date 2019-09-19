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
  showHistoryLoader = false;
  historyData = [];
  showDeleteHistoryPopup = false;
  deleteCampaignId = "";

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
      this.showHistory = false;
      this.loadHistory();
    } else if(key == 'account_enrichment'){
      this.showEnrichment = false;
      this.getUploadExcelCall();
    } else if(key == 'campaign_analyzer'){
      this.router.navigate(['/campaign-analyzer']);
    }
  }

  //load history
  loadHistory(){
    this.showHistoryLoader = true;
    this.opService.requestForCampaignMenu({'flow_key': 'campaign_history'});

    //get history data
    if(this.campaignListSubscription) {
      this.campaignListSubscription.unsubscribe();
    }
    this.campaignListSubscription = this.opService.getCampaignHistory().subscribe((msg: any)  => {
        this.showHistoryLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.marketing_view_data) && !this.common.isEmpty(msg.marketing_view_data.campaign_history)){
          this.historyData = msg.marketing_view_data.campaign_history;
        }
    });
  }

  //close enrichment
  closeEnrichment(){
    this.showEnrichment = true;
  }

  //close history
  closeHistory(){
    this.showHistory = true;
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

  //open confirm dialog click on delete history
  openDeleteDialog(id){
    this.showDeleteHistoryPopup = true;
    this.deleteCampaignId = id;
  }

  //confirm delete record from history
  confirmDelete(){
    this.showDeleteHistoryPopup = false;
    this.showHistoryLoader = true;

    this.opService.requestForCampaignMenu({"flow_key":"campaign_history", "asmi_campaign_id": this.deleteCampaignId, "action": "delete"});

    let newHistoryData = Object.assign([], this.historyData);
    this.historyData = [];
    newHistoryData.forEach((element)=>{
      if(element.asmi_campaign_id != this.deleteCampaignId){
        this.historyData.push(element);
      }
    });

    this.deleteCampaignId = "";
    this.showHistoryLoader = false;
  }

  //click on cancel in delete history dialog
  hideDeletePopup(){
    this.deleteCampaignId = "";
    this.showDeleteHistoryPopup = false;
  }

  //track campaign
  trackCampaign(id, type){
    this.showHistoryLoader = true;
    if(type != 'default'){
      this.common.accountsTableLoader = false;
      this.opService.requestForCampaignMenu({"section":"track","flow_key":"campaign_builder", "asmi_campaign_id": id});
      localStorage.setItem('campaign_section', 'track');
    } else {
      this.common.accountsTableLoader = true;
      this.opService.requestForCampaignMenu({"flow_key":"campaign_builder", "asmi_campaign_id": id});
      localStorage.setItem('campaign_section', 'accounts');
    }

    this.router.navigate(['/campaign-builder/'+id]);
  }

  //download excel
  downloadExcel(type, id){
    this.showHistoryLoader = true;
    this.opService.requestForCampaignMenu({"flow_key":"campaign_history", "asmi_campaign_id": id, "section": type, "action": "export_excel"});

    //download excel
    if(this.campaignListSubscription) {
      this.campaignListSubscription.unsubscribe();
    }
    this.campaignListSubscription = this.opService.downloadExcelCall().subscribe((msg: any)  => {
        this.showHistoryLoader = false;
        if(msg && msg.marketing_view_data && msg.marketing_view_data.excel_path){
          window.open(msg.marketing_view_data.excel_path, '_blank');
        }
    });

  }
}
