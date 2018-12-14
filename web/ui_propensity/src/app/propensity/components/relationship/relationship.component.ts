import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ProductPropensityGridService } from '../../services/product-propensity-grid.service';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-relationship',
  templateUrl: './relationship.component.html'
})
export class RelationshipComponent implements OnInit {

  @Input() relationshipDataTable;
  stageArr:any = [];
  regionArr:any = [];
  financiaArr:any = [];
  
  tableData:any =[];
  stageSelected:any = 'All';
  regionSelected:any = 'All';
  financiaSelected:any = 'All';
  noData = false;
  filterIcon = false;

  relationshipData:any = {} ; 
  valueChanges: any;
  filterSub: Subscription;

  constructor(private common : CommonServiceService, private propservice: ProductPropensityGridService) { }

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){   
    this.relationshipData = this.relationshipDataTable 
    if(!this.common.isEmpty(this.relationshipData)){
      console.log('mane-data==>',this.relationshipData);
      this.createfilters(this.relationshipData.filters);
      this.tableData = this.relationshipData.product_list;
    }  
       
  } 


  createfilters(data){
    this.stageArr = [];
    this.regionArr = []
    for (const key in data) {
      if (data.hasOwnProperty(key)) {
        const vall = data[key];
        vall.unshift('All');
        const element = key;
        if(key == 'stage_name'){   
          this.stageArr = vall;
        }else if(key == 'opportunity_owner_region'){ 
          this.regionArr = vall;
        }
        if(key == 'financial_year'){
          this.financiaArr = vall;
        }
      }
    }  
  }

  stageChange(e) {
    this.createTable(); 
  }

  regionChange(e) {
    this.createTable();
  }

  financialChange(e) {
    this.createTable();
  }

  checkFilterIcon(){
    if(this.stageSelected != 'All' || this.regionSelected != 'All' || this.financiaSelected != 'All')  {
      this.filterIcon = true; 
    } else {
      this.filterIcon = false;
    }
  }

  resetAllFilter(){
    this.stageSelected = 'All';
    this.regionSelected = 'All';
    this.financiaSelected = 'All';
    this.createfilters(this.relationshipData.filters);
    this.tableData = this.relationshipData.product_list;
    this.checkFilterIcon();
  }

  createTable(){    
    this.checkFilterIcon();
    let accountData = this.propservice.getAccountData();
    let filterData = {stage_name : this.stageSelected,opportunity_owner_region:this.regionSelected,financial_year:this.financiaSelected};
    let sendfilterData = {accountId : accountData.account_id,filters: filterData};

    this.propservice.propensityRelationshipFilterData(sendfilterData);

    if(this.filterSub) {
      this.filterSub.unsubscribe();
    }

    this.filterSub = this.propservice.getpropensityFilterData().subscribe((msg: any)  => {
      console.log('msg===>',msg);
      if(!this.common.isEmpty(msg)){
        if(!this.common.isEmpty(msg.filters)){
          this.createfilters(msg.filters);
        }
        if(!this.common.isEmpty(msg.product_list)){
          this.tableData = msg.product_list;
        }
      }
     
      if(this.tableData){
        this.noData = true
      }else{
        this.noData = false;
      }
    });

  }

}
