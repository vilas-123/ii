import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ProductPropensityGridService } from '../../services/product-propensity-grid.service';
import { Subscription } from 'rxjs';
import { debug } from 'util';

@Component({
  selector: 'app-relationship',
  templateUrl: './relationship.component.html',
  styleUrls: ['./relationship.component.css']
})
export class RelationshipComponent implements OnInit {

  @Input() relationshipDataTable;
  stageArr: any = [];
  regionArr: any = [];
  financiaArr: any = [];
  opportunityTypeArr: any = [];
  productLobArr: any = [];
  tableData: any = [];
  stageSelected: any = [];
  regionSelected: any = [];
  financiaSelected: any = [];
  opptypeSelected: any = [];
  productLobSelected: any = [];
  noData = false;
  filterIcon = false;

  relationshipData: any = {};
  valueChanges: any;
  filterSub: Subscription;
  selectedfinancial: any = [];
  tableLoader: boolean = true;
  showMrcColumn = false;
  filterImg: any;

  constructor(private common: CommonServiceService, private propservice: ProductPropensityGridService) { }

  ngOnInit() {
    this.filterImg = "assets/images/filter.svg";
  }

  ngOnChanges(changes: SimpleChanges) {
    this.tableLoader = true;
    this.relationshipData = this.relationshipDataTable
    if (!this.common.isEmpty(this.relationshipData)) {
      console.log('mane-data==>',this.relationshipData);

      //show hide mrc column
      this.showMrcColumn = (this.relationshipData.hasOwnProperty('access')) ? this.relationshipData.access : false;

      this.createfilters(this.relationshipData.filters);
      if (!this.common.isEmpty(this.relationshipData.product_list)) {
        this.tableData = this.relationshipData.product_list;
        this.tableLoader = false;
      } else {
        this.tableLoader = true;
      }
      if (!this.common.isEmpty(this.relationshipData.selected_filters)) {
        if (!this.common.isEmpty(this.relationshipData.selected_filters)) {
          this.selectedfinancial = this.relationshipData.selected_filters.financial_year
          this.financiaSelected = this.selectedfinancial;
        } else {
          this.financiaSelected = [];
        }
      } else {
        this.stageSelected = [];
        this.regionSelected = [];
        this.financiaSelected = [];
      }
    }

  }

  checkFilterIcon() {
    if ((this.stageSelected.length > 0) || (this.regionSelected.length > 0) || (this.financiaSelected.length > 0) || (this.opptypeSelected.length > 0) || (this.productLobSelected.length > 0)) {
      this.filterIcon = true;
    } else {
      this.filterIcon = false;
    }
  }

  resetAllFilter() {
    this.stageSelected = [];
    this.regionSelected = [];
    this.financiaSelected = this.selectedfinancial;
    this.opptypeSelected = [];
    this.productLobSelected = [];
    this.createTable()
  }


  createfilters(data) {
    this.stageArr = [];
    this.regionArr = [];
    this.financiaArr = [];
    this.opportunityTypeArr = [];
    this.productLobArr = [];
    for (const key in data) {
      if (data.hasOwnProperty(key)) {
        const vall = data[key];
        // vall.unshift('All');
        const element = key;
        if (key == 'stage_name') {
          this.stageArr = vall;
        } else if (key == 'opportunity_owner_region') {
          this.regionArr = vall;
        }
        if (key == 'financial_year') {
          this.financiaArr = vall;
        }
        if (key == 'opportunity_type') {
          this.opportunityTypeArr = vall;
        }
        if(key == 'product_lob'){
          this.productLobArr = vall;
        }
      }
    }
  }

  createTable() {
    // console.log("stage", this.stageSelected);
    this.tableLoader = true;
    this.checkFilterIcon();
    let accountData = this.propservice.getAccountData();
    let filterData = { stage_name: this.stageSelected, opportunity_owner_region: this.regionSelected, financial_year: this.financiaSelected, opportunity_type: this.opptypeSelected, product_lob: this.productLobSelected };
    let sendfilterData = { accountId: accountData.account_id, filters: filterData, type: 'relationship' };

    this.propservice.propensityRelationshipFilterData(sendfilterData);

    if (this.filterSub) {
      this.filterSub.unsubscribe();
    }

    this.filterSub = this.propservice.getpropensityFilterData().subscribe((msg: any) => {
      // console.log('msg===>',msg);

      if (!this.common.isEmpty(msg.propensity_data)) {
        if (!this.common.isEmpty(msg.propensity_data.type) && msg.propensity_data.type == "relationship") {
          if (!this.common.isEmpty(msg.propensity_data.filters)) {
            this.createfilters(msg.propensity_data.filters);
          }
          if (!this.common.isEmpty(msg.propensity_data.selected_filters)) {
            if (!this.common.isEmpty(msg.propensity_data.selected_filters.financial_year)) {
              this.financiaSelected = msg.propensity_data.selected_filters.financial_year;
            } else {
              this.financiaSelected = [];
            }

            if (!this.common.isEmpty(msg.propensity_data.selected_filters.stage_name)) {
              this.stageSelected = msg.propensity_data.selected_filters.stage_name;
            } else {
              this.stageSelected = [];
            }

            if (!this.common.isEmpty(msg.propensity_data.selected_filters.opportunity_owner_region)) {
              this.regionSelected = msg.propensity_data.selected_filters.opportunity_owner_region;
            } else {
              this.regionSelected = [];
            }

            if (!this.common.isEmpty(msg.propensity_data.selected_filters.opportunity_type)) {
              this.opptypeSelected = msg.propensity_data.selected_filters.opportunity_type;
            } else {
              this.opptypeSelected = [];
            }

            if(!this.common.isEmpty(msg.propensity_data.selected_filters.product_lob)){
              this.productLobSelected = msg.propensity_data.selected_filters.product_lob;
            } else {
              this.productLobSelected = [];
            }

          } else {
            this.stageSelected = [];
            this.regionSelected = [];
            this.financiaSelected = [];
            this.opptypeSelected = [];
            this.financiaSelected = [];
            this.productLobSelected = [];
          }
          if (!this.common.isEmpty(msg.propensity_data.product_list)) {
            this.tableData = msg.propensity_data.product_list;
            this.tableLoader = false;
          } else {
            this.tableLoader = true;
          }
        }

      }

      if (this.tableData) {
        this.noData = true
      } else {
        this.noData = false;
      }


    });

  }

}
