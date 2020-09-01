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
  sectionName = "Potential Opportunities";
  subSectionName: any;
  widgetName: any = "";
  opportunitiesAreaData: any = [];
  potentialOpportunitiesData:any = [];
  productAffinityData: any = [];
  accountId:string;
  matrixOf = {};
  presentWidgets : any = []
  //matrixOf: any = { y: 3, x: 3 };
  all_product_names = [];
  chartData: any = {};
  
  carausalConfig={items: 1, dots: true, nav: true};
  showLoader: boolean = true;
  dataNotFound: boolean = false;
  colorCodes:any = ['#009DFF', '#35A847', '#D8DC03'];

  constructor( 
    private common: CommonServiceService, 
    private route: ActivatedRoute,  
    private router: Router,
    private v3propensityService : V3PropensityService ) { }
  
  productGridCategories = [{'cat': 'Possibility of a new opportunity', 'class':'possibility-of-opportunity'} , {'cat': 'Possibility to churn competition', 'class': 'possibility-of-competition'}, {'cat': 'Possibility of upsell', 'class': 'possibility-of-upsell'}];
  catPopup = ['No previous Open / Won / Lost opportunity for the product, but 1st / 3rd party Intent is present', 'Previously Dropped / Lost opportunity exists for the product and 1st / 3rd party Intent is also present', 'Previously Won opportunity exists for the product and 1st / 3rd party Intent is also present'];

  ngOnInit() {
    
      //Get account id from url
      if (!this.common.accountId){
        let accountId = this.route.snapshot.params['accountId'];
        this.accountId = accountId;
        this.v3propensityService.updateAccId.next(accountId);
      }else{
        this.accountId = this.common.accountId
      }
      this.sectionName = "Potential Opportunities"
      this.subSectionName = "";
      //this.subSectionName = "potential_opportunities";      
      this.datatosend = {
        "section_name" : this.sectionName,
        "sub_section_name" : this.subSectionName,
        "widget_name" : "",
        "asmi_v3_call_type" : "section_fresh_job",
        "widget_filter" : [],
        "account_id" : this.accountId,
      }
      
      //To send Request
      this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
      //Response of account engagement
      this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
        (msg: any)  => {
          console.log("potential data................. ",msg);
          this.showLoader = false;          
          this.potentialOpportunitiesData = msg;
          if(!this.common.isEmpty(msg.section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_name;
          }
          if (!this.common.isEmpty(this.potentialOpportunitiesData)) {
            this.presentWidgets = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_present'];
            if(this.presentWidgets.indexOf('Product Affinity Matrix') != -1){
              
              this.productAffinityData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_data;
              this.chartData = this.productAffinityData.product_propensity_grid;
              this.matrixOf = this.productAffinityData.product_propensity_grid;
              this.all_product_names = Object.keys(this.productAffinityData.product_propensity_grid);
              this.chartData['flag'] = "propensity_grid";  
              
              if(this.presentWidgets.indexOf('Opportunities Areas') != -1){
                let opportunityData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1]['widget_data'];
                for (let key in this.chartData){
                  if (key != "flag"){
                    const random = Math.floor(Math.random() * 3);
                    this.chartData[key]['color'] = this.colorCodes[random];
                  }
                  opportunuty_loop:  for (let index in opportunityData){
                    let rows = opportunityData[index]['data']['rows'];
                    for (let i in rows) {
                      if (opportunityData[index]['data']['rows'][i]['relevant_products'].indexOf(key) != -1){
                        this.chartData[key]['v3Flag'] = true;
                        break opportunuty_loop;
                      } 
                    } 
                  }
              }
            }
            if(this.presentWidgets.indexOf('Opportunities Areas') != -1){
              this.opportunitiesAreaData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1]['widget_data'];
            }
          }
        }else{
          this.dataNotFound = true;
          this.showLoader = false;
        }
         
      });
  }

}
