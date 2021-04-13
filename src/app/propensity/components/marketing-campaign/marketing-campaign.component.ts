import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ProductPropensityGridService } from '../../services/product-propensity-grid.service';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-marketing-campaign',
  templateUrl: './marketing-campaign.component.html',
  styleUrls: ['./marketing-campaign.component.css']

})
export class MarketingCampaignComponent implements OnInit {
  @Input() marketingData;

  filterSub: Subscription;

  tableLoader: boolean = false;
  marketingcampData: any = {};
  tableData: any = [];

  statusArr: any = [];
  tacticArr: any = [];
  quarterArr: any = [];

  statusSelected: any = [];
  tacticSelected: any = [];
  quarterSelected: any = [];

  noData = false;
  filterIcon = false;

  constructor(private common: CommonServiceService, private propservice: ProductPropensityGridService) { }

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges) {
    if (!this.common.isEmpty(this.marketingData)) {
      // console.log('marketing_touch_data===================>',this.marketingData);
    }

    this.tableLoader = true;
    this.marketingcampData = this.marketingData
    if (!this.common.isEmpty(this.marketingcampData)) {
      // console.log('mane-data==>',this.relationshipData);
      if (!this.common.isEmpty(this.marketingcampData.filters)) {
        this.createfilters(this.marketingcampData.filters);
      }
      if (!this.common.isEmpty(this.marketingcampData.campaign_data)) {
        this.tableData = this.marketingcampData.campaign_data;
        this.tableLoader = false;
      } else {
        this.tableLoader = true;
      }
      // if(!this.common.isEmpty(this.relationshipData.selected_filters)){
      //   if(!this.common.isEmpty(this.relationshipData.selected_filters)){
      //     this.selectedfinancial = this.relationshipData.selected_filters.financial_year
      //     this.financiaSelected = this.selectedfinancial;
      //   }else{
      //     this.financiaSelected = [];
      //   }
      // }else{
      //   this.stageSelected = [];
      //   this.regionSelected = [];
      //   this.financiaSelected = [];
      // }
    }

  }

  createfilters(data) {
    this.statusArr = [];
    this.tacticArr = [];
    this.quarterArr = [];
    for (const key in data) {
      if (data.hasOwnProperty(key)) {
        const vall = data[key];
        // vall.unshift('All');
        const element = key;
        if (key == 'Status') {
          this.statusArr = vall;
        } else if (key == 'Tactic Type') {
          this.tacticArr = vall;
        }
        if (key == 'quarter') {
          this.quarterArr = vall;
        }
      }
    }
  }

  checkFilterIcon() {
    if ((this.statusSelected.length > 0) || (this.tacticSelected.length > 0) || (this.quarterSelected.length > 0)) {
      this.filterIcon = true;
    } else {
      this.filterIcon = false;
    }
  }

  resetAllFilter() {
    this.statusSelected = [];
    this.tacticSelected = [];
    this.quarterSelected = [];
    this.createTable()
  }

  createTable() {
    this.tableLoader = true;
    this.checkFilterIcon();
    let accountData = this.propservice.getAccountData();
    let filterData = { 'Status': this.statusSelected, 'Tactic Type': this.tacticSelected, 'quarter': this.quarterSelected };
    let sendfilterData = { accountId: accountData.account_id, filters: filterData, type: 'maketing campaign' };

    this.propservice.propensityRelationshipFilterData(sendfilterData);

    if (this.filterSub) {
      this.filterSub.unsubscribe();
    }

  
    this.filterSub = this.propservice.getpropensityFilterData().subscribe((msg: any) => {
      // console.log('msg===>',msg);
      if (!this.common.isEmpty(msg.propensity_data)) {
        if (!this.common.isEmpty(msg.propensity_data.type) && msg.propensity_data.type == "maketing campaign") {
          if (!this.common.isEmpty(msg.propensity_data.filters)) {
            this.createfilters(msg.propensity_data.filters);
          }

          if (!this.common.isEmpty(msg.propensity_data.selected_filters)) {
            if (!this.common.isEmpty(msg.propensity_data.selected_filters.Status)) {
              this.statusSelected = msg.propensity_data.selected_filters.Status;
            } else {
              this.statusSelected = [];
            }

            if (!this.common.isEmpty(msg.propensity_data.selected_filters['Tactic Type'])) {
              this.tacticSelected = msg.propensity_data.selected_filters['Tactic Type'];
            } else {
              this.tacticSelected = [];
            }

            if (!this.common.isEmpty(msg.propensity_data.selected_filters.quarter)) {
              this.quarterSelected = msg.propensity_data.selected_filters.quarter;
            } else {
              this.quarterSelected = [];
            }

          } else {
            this.statusSelected = [];
            this.tacticSelected = [];
            this.quarterSelected = [];
          }

          if (!this.common.isEmpty(msg.propensity_data.campaign_data)) {
            this.tableData = msg.propensity_data.campaign_data;
            this.tableLoader = false;
          } else {
            this.tableLoader = true;
          }
        }
      }

      if (this.tableData.length) {
        this.noData = true
      } else {
        this.noData = false;
      }
      
    });

  }



}
