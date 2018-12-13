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

  relationshipData:any = {
    "filters": {
      "stage_name": [
        "Identified",
        "Closed Won \\u2013 Order Accepted",
        "Proposal Sent"
      ],
      "opportunity_owner_region": [
        "America",
        "APAC",
        "India"
      ]
    },
    "product_list": [
      {
        "product": "Global VPN",
        "opportunity_owner_region": "India",
        "stage_name": "Identified",
        "mrc": 0.0
      },
      {
        "product": "Global VPN",
        "opportunity_owner_region": "India",
        "stage_name": "Closed Won \u2013 Order Accepted",
        "mrc": 59358.33
      },
      {
        "product": "Internet Access Service",
        "opportunity_owner_region": "APAC",
        "stage_name": "Closed Won \u2013 Order Accepted",
        "mrc": 21425.0
      },
      {
        "product": "VCIPLC",
        "opportunity_owner_region": "America",
        "stage_name": "Closed Won \u2013 Order Accepted",
        "mrc": 16666.0
      },
      {
        "product": "IZO SDWAN",
        "opportunity_owner_region": "India",
        "stage_name": "Closed Won \u2013 Order Accepted",
        "mrc": 4166.0
      },
      {
        "product": "VCIPLC",
        "opportunity_owner_region": "India",
        "stage_name": "Closed Won \u2013 Order Accepted",
        "mrc": 50000.0
      },
      {
        "product": "National Dedicated Ethernet",
        "opportunity_owner_region": "India",
        "stage_name": "Closed Won \u2013 Order Accepted",
        "mrc": 2791.04
      },
      {
        "product": "National Dedicated Ethernet",
        "opportunity_owner_region": "India",
        "stage_name": "Proposal Sent",
        "mrc": 17500.0
      },
      {
        "product": "VCIPLC",
        "opportunity_owner_region": "India",
        "stage_name": "Closed Won \u2013 Order Accepted",
        "mrc": 416666.67
      }
    ]
  }

  constructor(private common : CommonServiceService) { }

  ngOnInit() {
  }

  ngOnChanges(changes: SimpleChanges){    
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
        const element = key
        if(key == 'stage_name'){   
          this.stageArr = vall
        }
        if(key == 'opportunity_owner_region'){
          this.regionArr = vall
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
      console.log('this.stageSelected',this.stageSelected,'this.regionSelected',this.regionSelected)
      for (let i = 0; i < this.relationshipData.product_list.length; i++) {
            const element = this.relationshipData.product_list[i];
            // console.log('===>',element);
            if((this.stageSelected == this.relationshipData.product_list[i]['stage_name'] || this.stageSelected == 'All') && (this.regionSelected == this.relationshipData.product_list[i]['opportunity_owner_region'] || this.regionSelected == 'All')){
              // console.log('calll')
              this.tableData.push(element);
              this.noData = false;
            }else{
              this.noData = true
            }
        }
    }

  }

}
