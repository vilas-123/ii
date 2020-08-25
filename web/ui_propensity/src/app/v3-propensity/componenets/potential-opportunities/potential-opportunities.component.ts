import { Component, OnInit } from '@angular/core';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-potential-opportunities',
  templateUrl: './potential-opportunities.component.html',
  styleUrls: ['./potential-opportunities.component.css']
})
export class PotentialOpportunitiesComponent implements OnInit {
  opSubscription: Subscription;
  funnelAnalysisView: any;
  filterData:any;
  datatosend:any;
  selectedTab:any;
  tempsubSelectionName:string;
  subSectionName: any;
  widgetName: any = "";
  opportunitiesAreaData: any = [];
  potentialOpportunitiesData:any = [];
  productAffinityData: any = [];
  accountId:any;
  matrixOf = {};
  //matrixOf: any = { y: 3, x: 3 };
  all_product_names = [];
  // all_product_names = [
  //   "MANAGED PUBLIC CLOUD",
  //   "SIEM + SOC",
  //   "IZO PRIVATE CLOUD",
  //   "IZO Cloud storage",
  //   "MHS"
  // ]
  
  chartData: any = {};
  accId: string;

  constructor( private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
    private v3propensityService : V3PropensityService ) { }
  
  productGridCategories = [{'cat': 'Possibility of a new opportunity', 'class':'possibility-of-opportunity'} , {'cat': 'Possibility to churn competition', 'class': 'possibility-of-competition'}, {'cat': 'Possibility of upsell', 'class': 'possibility-of-upsell'}];
  catPopup = ['No previous Open / Won / Lost opportunity for the product, but 1st / 3rd party Intent is present', 'Previously Dropped / Lost opportunity exists for the product and 1st / 3rd party Intent is also present', 'Previously Won opportunity exists for the product and 1st / 3rd party Intent is also present'];

  ngOnInit() {
    
      this.subSectionName = "potential_opportunities";      
      this.datatosend = {
        "section_name" : "potential_opportunities",
        "sub_section_name" : this.subSectionName,
        "widget_name" : "",
        "asmi_v3_call_type" : "fresh",
        "widget_filter" : [],
        "account_id" : this.common.accountId,
      }

      console.log("Account Id =========> ",this.common.accountId);
      console.log("OnInIt query requery data ========> ",this.datatosend);

      //To send Request
      this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
      //Response of account engagement
      this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
        (msg: any)  => {
          this.potentialOpportunitiesData = msg;
          if (!this.common.isEmpty(this.potentialOpportunitiesData)) {
            if(!this.common.isEmpty(this.potentialOpportunitiesData) && this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_name == 'product_affinity_matrix'){
              this.productAffinityData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_data;
              console.log('opSubscription product Affinity Data ===================>', this.productAffinityData);               
              console.log('opSubscription all_product_names ===================>', Object.keys(this.productAffinityData.product_propensity_grid)); 
              this.chartData = this.productAffinityData.product_propensity_grid;
              this.matrixOf = this.productAffinityData.product_propensity_grid;
              this.all_product_names = Object.keys(this.productAffinityData.product_propensity_grid);
              this.chartData['flag'] = "propensity_grid";
              this.accId = this.common.accountId;
          
            }
            if(!this.common.isEmpty(this.potentialOpportunitiesData) && this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1].widget_name == 'opportunities_areas'){
              this.opportunitiesAreaData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1]['widget_data'];
              console.log('opSubscription opportunities Area Data ===================>', this.opportunitiesAreaData); 
            }
          
          }
         
      });
  }

}
