import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
 
@Component({
  selector: 'app-v3-marketing-campaign',
  templateUrl: './v3-marketing-campaign.component.html',
  styleUrls: ['./v3-marketing-campaign.component.css']
})
export class V3MarketingCampaignComponent implements OnInit {
  tableLoader: boolean = false;
  filtersData = {};
  selectedFilters = {};
  filterValueList: any = [];
  @Input () marketingData:any;
  subSectionFilterData: any;
  tableData: any;
  constructor() { }

  ngOnInit() {
    console.log("Inside campaign v3 component :",this.marketingData);
  }

  ngOnChanges(changes: SimpleChanges){
    console.log(" NG ON CHANGES :",this.marketingData);
    
    //console.log("NG sub SECTION DATA1:",this.marketingData['section_data']['sub_section_data']);
    this.subSectionFilterData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_filter'];
    this.tableData = this.marketingData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
    console.log("ng sub this tableData:",this.tableData);    
  }

}
