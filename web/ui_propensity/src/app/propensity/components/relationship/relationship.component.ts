import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-relationship',
  templateUrl: './relationship.component.html'
})
export class RelationshipComponent implements OnInit {

  @Input() relationshipDataTable;
  stageArr:any = [];
  regionArr:any = [];
  
  tableData:any =[];
  stageSelected:any = 'All'
  regionSelected = 'All'
  noData = false;

  relationshipData:any = {} ; 

  constructor(private common : CommonServiceService) { }

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){   
    this.relationshipData = this.relationshipDataTable 
    if(!this.common.isEmpty(this.relationshipData)){
      this.createfilters(this.relationshipData.filters);
      this.createTable(this.relationshipData.product_list,'All');
    }    
  }


  createfilters(data){
    this.stageArr = []
    for (const key in data) {
      if (data.hasOwnProperty(key)) {
        const vall = data[key];
        vall.unshift('All');
        const element = key;
        if(key == 'stage_name'){   
          this.stageArr = vall;
        }
        if(key == 'opportunity_owner_region'){
          this.regionArr = vall;
        }
      }
    }    
  }

  stageChange(e) {
    this.createTable(this.relationshipData.product_list,e)    
  }

  regionChange(e) {
    this.createTable(this.relationshipData.product_list,e)
  }

  createTable(data,e){
    this.tableData = [];
    if(this.stageSelected == 'All' && this.regionSelected == 'All'){
      this.tableData = data;
      this.noData = false;
    }else{
      this.noData = false;
      for (let i = 0; i < this.relationshipData.product_list.length; i++) {
            const element = this.relationshipData.product_list[i];
            if((this.stageSelected == this.relationshipData.product_list[i]['stage_name'] || this.stageSelected == 'All') && (this.regionSelected == this.relationshipData.product_list[i]['opportunity_owner_region'] || this.regionSelected == 'All')){
              this.tableData.push(element);
              this.noData = false;
            }else{
              this.noData = true
            }
        }
    }

  }

}
