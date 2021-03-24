import { Component, OnDestroy, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { Subscription } from 'rxjs-compat/Subscription';
import { MarketingService } from 'src/app/marketing-view/services/marketingService/marketing.service';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ModalService } from 'src/app/shared/services/modal-service/modal.service';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';

@Component({
  selector: 'app-account-enrichment',
  templateUrl: './account-enrichment.component.html',
  styleUrls: ['./account-enrichment.component.css']
})
export class AccountEnrichmentComponent implements OnInit, OnDestroy {
  tableData: any = [];
  uniqueId = "";
  opSubscription : Subscription;
  uploadeExcelPopup:boolean = false;
  disableHeader: boolean;
  modalType: string;
  modalMsg: string;
  hide: string;
  constructor(
    private  router: Router,
    public common : CommonServiceService,
    private opService : OpportunitiesService,
    public customModalService: ModalService,
    private marketingService: MarketingService,
    
    ) { }

  ngOnDestroy(): void {
    if(this.opSubscription){
      this.opSubscription.unsubscribe();
    }
  }

  ngOnInit() {
    this.tableData = [];
    //set excel upload history data
    this.getUploadExcelCall();
    this.uploadeExcelPopup = false;
  }
  //get list of uploaded excel
  getUploadExcelCall(){
    this.opService.uploadExcel({"request_type": "status", "upload_sheet": "", "uploaded_file_name":"", "unique_id": this.uniqueId, "user_specific": "yes", "timestamp": new Date().getTime()});
    this.opSubscription = this.opService.getUploadedExcelData().subscribe(
      (data: any) => {
        this.uniqueId = (data.unique_id) ? data.unique_id : "";
        if(!this.common.isEmpty(data) && data.hasOwnProperty('history') && !this.common.isEmpty(data.history)){
          this.tableData = data.history;
        } 
      }
    );
  }
  uploadExcel() {
      this.uploadeExcelPopup = true;
  }
  hideMailerPopup(vall) {
    this.uploadeExcelPopup = vall.emailPopup;
    // if(vall.mainPopup){
    //   if(this.listPopup){
    //     this.listPopup.close();
    //   }

    //   if(this.menuListPopup){
    //     this.menuListPopup.close();
    //   }

    // } else 
    if(vall.showErrorModal){
      this.disableHeader = true;

      if(vall.msgType == 'error'){
        this.modalType = 'error';
        this.modalMsg = 'Invalid File';
      } else if(vall.msgType == 'success'){
        this.modalType = 'success';
        this.modalMsg = 'You will receive a mail after some time';
      }

    this.customModalService.open('custom-modal-2');
    }
  }
  //close custom modal
  closeModal(id: string) {
    this.disableHeader = false;
    this.hide = "";
    this.customModalService.close(id);
  }
  buildCampaign(id){
    this.sendCampaignRequest(id);
  }
  //send campaign request
  sendCampaignRequest(id = ""){
    localStorage.setItem('isHeaderAction','true');

    let sendData = {};
    sendData['accounts_view'] = [];
    sendData['filters'] = {};
    sendData['offset'] = 0;
    sendData['asmi_campaign_id'] = '';
    sendData['section'] = 'accounts';
    sendData['step'] = 0;
    sendData['flow_key'] = 'campaign_builder';

    if(id){
      sendData['unique_id'] = id;
      sendData['build_campaign'] = true;
    }

    this.marketingService.sendInit(sendData);

    // this.router.navigate(['/campaign-builder']).then(() => window.location.reload());
    this.router.navigate(['/campaign-builder']);
  }
  

}
