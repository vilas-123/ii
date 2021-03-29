import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';

@Component({
  selector: 'app-account-history',
  templateUrl: './account-history.component.html',
  styleUrls: ['./account-history.component.css']
})
export class AccountHistoryComponent implements OnInit {
  historyData = [{'name' : 'aaaa aaaa', 'tactic': 'Insights', 'created_date': '02/04/2019', 'download': 'sssssss', 'tracking_status': 'Track'}];
  showHistoryLoader: boolean = false;
  showDeleteHistoryPopup: boolean = false;
  deleteCampaignId: any = "";

  constructor(
    private  router: Router,
    private opService : OpportunitiesService,
    public common : CommonServiceService,
    ) {}

  ngOnInit() {
    this.loadHistory();
  }
  loadHistory(){
    this.showHistoryLoader = true;
    this.opService.requestForCampaignMenu({'flow_key': 'campaign_history'});
    //get history data
    // if(this.campaignListSubscription) {
    //   this.campaignListSubscription.unsubscribe();
    // }
    // this.campaignListSubscription = 
    this.opService.getCampaignHistory().subscribe((msg: any)  => {
        this.showHistoryLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.marketing_view_data) && !this.common.isEmpty(msg.marketing_view_data.campaign_history)){
          this.historyData = msg.marketing_view_data.campaign_history;
        }
    });
  }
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
  downloadExcel(type, id){
    this.showHistoryLoader = true;
    this.opService.requestForCampaignMenu({"flow_key":"campaign_history", "asmi_campaign_id": id, "section": type, "action": "export_excel"});

    // //download excel
    // if(this.campaignListSubscription) {
    //   this.campaignListSubscription.unsubscribe();
    // }
    // this.campaignListSubscription = 
    this.opService.downloadExcelCall().subscribe((msg: any)  => {
        this.showHistoryLoader = false;
        if(msg && msg.marketing_view_data && msg.marketing_view_data.excel_path){
          window.open(msg.marketing_view_data.excel_path, '_blank');
        }
    });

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
}


