import { Component, Input, OnInit, SimpleChange } from '@angular/core';
import { Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';
declare var $: any;
@Component({
  selector: 'app-value-chain-of-industry',
  templateUrl: './value-chain-of-industry.component.html',
  styleUrls: ['./value-chain-of-industry.component.css']
})
export class ValueChainOfIndustryComponent implements OnInit {
  @Input() industrySectionName:string;
  @Input() topFilterValueChange:string;
  valueChainPageSubscription:Subscription;
  englishIntegers:any = [ "", "one ", "two ", "three ", "four ", "five ", "six ", "seven ", "eight ", "nine ", "ten ", "eleven ", "twelve ", "thirteen ", "fourteen ", "fifteen ", "sixteen ", "seventeen ", "eighteen ", "nineteen "];
  key_stackholder_arr:any = {
    'Customers':'assets/industry-wall/images/key-external/Customers.png',
    'Consumers':'assets/industry-wall/images/key-external/Customers.png',
    'Dealers':'assets/industry-wall/images/key-external/Customers.png',
    'Contract Manufacturers':'assets/industry-wall/images/key-external/Customers.png',
    'Suppliers':'assets/industry-wall/images/key-external/Suppliers.png',
    'Tier 1 Suppliers':'assets/industry-wall/images/key-external/Suppliers.png',
    'Lower Tier Suppliers':'assets/industry-wall/images/key-external/Suppliers.png',
    'Institutes': 'assets/industry-wall/images/key-external/Institutes.png',
    'Research Institutes': 'assets/industry-wall/images/key-external/Institutes.png',
    'Third-party-logistics': 'assets/industry-wall/images/key-external/Third-party-logistics.png',
    'Third-Party Logistics Provider': 'assets/industry-wall/images/key-external/Third-party-logistics.png',
    'Wholesalers': 'assets/industry-wall/images/key-external/Wholesalers.png',
  };
  keyPlayerCarouselOptions = {
    items: 3, 
    dots: false, 
    nav: true, 
    // navText:["<div class='nav-btn prev-slide'></div>","<div class='nav-btn next-slide'></div>"],
    navSpeed: 750,
    margin: 3,
    loop:true,
    autoplaySpeed:1000,
    autoplay:true,
    responsiveClass:true,
    responsive: {
        0: {
          items: 1 
        },
        400: {
          items: 1
        },
        767: {
          items: 2
        },
        1024: {
          items: 3
        }
    },
    onTranslate: () => {
        // console.log()
    }
  };
  keyChallengesCarouselOptions = {
    items: 1, 
    dots: false, 
    nav: true, 
    // navText:["<div class='nav-btn prev-slide'></div>","<div class='nav-btn next-slide'></div>"],
    navSpeed: 750,
    margin: 30,
    loop:true,
    // autoplaySpeed:3000,
    autoplay:false,
    responsiveClass:true,
    responsive: {
        0: {
          items: 1,
          dots: false,
          nav:true 
        },
        400: {
          items: 1,
          dots: false,
          nav:true
        },
        767: {
          items: 1,
          dots: false,
          nav:true
        },
        1024: {
          items: 1,
          dots: false,
          nav:true
        }
    },
    onTranslate: () => {
        // console.log()
    }
  };
  selectedWidgetFilters:any = [];
  reqWidgetFilters:any = [];
  widgetNameArr:any = [];
  widgetNameArrData:any = {};
  datatosend:any;
  showLoader: boolean = true;
  selectedWidgetTabIndex:number = 0;
  widgetFilter:any = [];
  widget_name = 'Valuechain_input';
  sub_widget_name = '';
  overview_data:any = [];
  key_objective_data:any = [];
  key_technology_data:any = [];
  industry_initiative_data:any = [];
  stagesImages:any = {
    'research_&_development': 'assets/industry-wall/images/stages/Research_and_Development.png',
    'manufacturing_&_supply_chain': 'assets/industry-wall/images/stages/Manufacturing_and_Supply_Chain.png',
    'marketing_and_sales': 'assets/industry-wall/images/stages/Sales_and_Marketing.png',
    'after_sales_services': 'assets/industry-wall/images/stages/After_Sales_Services.png',
    'inbound_logistics': 'assets/industry-wall/images/stages/Inbound_Logistics_icon.png',
    'manufacturing_operations': 'assets/industry-wall/images/stages/Manufacturing_Operations_icon.png',
    'distribution_and_outbound_logistics': 'assets/industry-wall/images/stages/Distribution_and_Outbound_Logistics_icon.png'
  }
  challenges_img:any = {
    'rising_cost_of_r&d_1': 'assets/industry-wall/images/key-challenges/Rising_Cost_of_R&D.png',
    'decline_in_automobile_sales_1': 'assets/industry-wall/images/key-challenges/Decline_in_Automobile_Sales.png',
    'semiconductor_shortage_1': 'assets/industry-wall/images/key-challenges/Semiconductor_Shortage.png',
    'outdated_distribution_models_1': 'assets/industry-wall/images/key-challenges/Outdated_Distribution_Models.png',
    'increased_dependence_on_chinese_suppliers_1': 'assets/industry-wall/images/key-challenges/Increased_Dependence_on_Chinese_Suppliers.png',
    'decentralized_it_systems_1': 'assets/industry-wall/images/key-challenges/Decentralized_IT_systems.png',
    'supply_chain_challenges_due_to_brexit_1': 'assets/industry-wall/images/key-challenges/Supply_Chain_Challenges_due_to_Brexit.png',
    'machine_downtime_1': 'assets/industry-wall/images/key-challenges/Machine_Downtime.png',

    'rising_cost_of_r&d': 'assets/industry-wall/images/key-challenges/Rising_Cost_of_R&D_1.png',
    'decline_in_automobile_sales': 'assets/industry-wall/images/key-challenges/Decline_in_Automobile_Sales_1.png',
    'semiconductor_shortage': 'assets/industry-wall/images/key-challenges/Semiconductor_Shortage_1.png',
    'outdated_distribution_models': 'assets/industry-wall/images/key-challenges/Outdated_Distribution_Models_1.png',
    'increased_dependence_on_chinese_suppliers': 'assets/industry-wall/images/key-challenges/Increased_Dependence_on_Chinese_Suppliers_1.png',
    'decentralized_it_systems': 'assets/industry-wall/images/key-challenges/Decentralized_IT_systems_1.png',
    'supply_chain_challenges_due_to_brexit': 'assets/industry-wall/images/key-challenges/Supply_Chain_Challenges_due_to_Brexit_1.png',
    'machine_downtime': 'assets/industry-wall/images/key-challenges/Machine_Downtime_1.png',
  }
  priority_img:any = {
    'increasing_collaboration_to_drive_product_innovation': 'assets/industry-wall/images/priorities/Increasing_Collaboration_to_Drive_Product_Innovation.png',
    'building_resilient_and_transparent_supply_chains': 'assets/industry-wall/images/priorities/Building_Resilient_and_Transparent_Supply_Chains.png',
    'developing_cost_effective_r&d_operations': 'assets/industry-wall/images/priorities/Developing_Cost_Effective_R&D_Operations.png',
    'enabling_an_omni_channel_customer_experience': 'assets/industry-wall/images/priorities/Enabling_an_Omni-Channel_Customer_Experience.png',
    'outdated_distribution_models': 'assets/industry-wall/images/priorities/Outdated_Distribution_Models.png',

    'increasing_collaboration_to_drive_product_innovation_1': 'assets/industry-wall/images/priorities/Increasing_Collaboration_to_Drive_Product_Innovation_1.png',
    'building_resilient_and_transparent_supply_chains_1': 'assets/industry-wall/images/priorities/Building_Resilient_and_Transparent_Supply_Chains_1.png',
    'developing_cost_effective_r&d_operations_1': 'assets/industry-wall/images/priorities/Developing_Cost_Effective_R&D_Operations_1.png',
    'enabling_an_omni_channel_customer_experience_1': 'assets/industry-wall/images/priorities/Enabling_an_Omni-Channel_Customer_Experience_1.png',
    'outdated_distribution_models_1': 'assets/industry-wall/images/priorities/Outdated_Distribution_Models_1.png'
  }
  tech_img:any = {
    'a2p_messaging': 'assets/industry-wall/images/technologies/A2P_Messaging.png',
    'ai_ml': 'assets/industry-wall/images/technologies/AI_ML.png',
    'analytics_tools': 'assets/industry-wall/images/technologies/Analytics_tools.png',
    'application_programming_interface': 'assets/industry-wall/images/technologies/Application_Programming_Interface.png',
    'ar_vr_mr': 'assets/industry-wall/images/technologies/AR_VR_MR.png',
    'big_data': 'assets/industry-wall/images/technologies/Big_Data.png',
    'blockchain': 'assets/industry-wall/images/technologies/Blockchain.png',
    'chat_bots_software_bots': 'assets/industry-wall/images/technologies/Chat_bots_Software_bots.png',
    'cloud': 'assets/industry-wall/images/technologies/Cloud.png',
    'cobots': 'assets/industry-wall/images/technologies/Cobots.png',
    'data_analytics': 'assets/industry-wall/images/technologies/Data_Analytics.png',
    'data_storage': 'assets/industry-wall/images/technologies/Data_storage.png',
    'digital_platforms': 'assets/industry-wall/images/technologies/Digital_platforms.png',
    'digital_twin': 'assets/industry-wall/images/technologies/Digital_Twin.png',
    'drones': 'assets/industry-wall/images/technologies/Drones.png',
    'emv_chip': 'assets/industry-wall/images/technologies/EMV_chip.png',
    'iot': 'assets/industry-wall/images/technologies/IoT.png',
    'lpwan': 'assets/industry-wall/images/technologies/LPWAN.png',
    'rfid': 'assets/industry-wall/images/technologies/RFID.png',
    'rfid_nfc': 'assets/industry-wall/images/technologies/RFID_NFC.png',
    'robots': 'assets/industry-wall/images/technologies/Robots.png',
    'rpa': 'assets/industry-wall/images/technologies/RPA.png',
    'rule_based_tasks': 'assets/industry-wall/images/technologies/Rule-based_tasks.png',
    'ucc_ucaas': 'assets/industry-wall/images/technologies/UCC_UCaaS.png',
    'video_conferencing': 'assets/industry-wall/images/technologies/Video_Conferencing.png',
    'video_streaming': 'assets/industry-wall/images/technologies/Video_Streaming.png',
  }
  trend_img:any = {
    'advanced_process_automation': 'assets/industry-wall/images/trends/Advanced_Process_Automation.png',
    'automatic_service_scheduling': 'assets/industry-wall/images/trends/Automatic_Service_Scheduling.png',
    'chatbot_and_ott_apps': 'assets/industry-wall/images/trends/Chatbot_and_OTT_Apps.png',
    'data_driven_manufacturing': 'assets/industry-wall/images/trends/Data_Driven_Manufacturing.png',
    'demand_forecasting_and_inventory_management': 'assets/industry-wall/images/trends/Demand_Forecasting_and_Inventory_Management.png',
    'livestreaming_&_social_media': 'assets/industry-wall/images/trends/Livestreaming_&_Social_Media.png',
    'personalized_customer_experience': 'assets/industry-wall/images/trends/Personalized_Customer_Experience.png',
    'predictive_maintenance': 'assets/industry-wall/images/trends/Predictive_Maintenance.png',
    'product_life_cycle_management': 'assets/industry-wall/images/trends/Product_Life_Cycle_Management.png',
    'remote_assistance': 'assets/industry-wall/images/trends/Remote_Assistance.png',
    'remote_monitoring_and_management': 'assets/industry-wall/images/trends/Remote_Monitoring_and_Management.png',
    'simulation_based_testing': 'assets/industry-wall/images/trends/Simulation_Based_Testing.png',
    'supply_chain_transparency': 'assets/industry-wall/images/trends/Supply_Chain_Transparency.png',
    'video_based_consultation': 'assets/industry-wall/images/trends/Video_Based_Consultation.png',
    'virtual_design_and_testing': 'assets/industry-wall/images/trends/Virtual_Design_and_Testing.png',
    'virtual_show_rooms_&_test_drives': 'assets/industry-wall/images/trends/Virtual_Show_Rooms_&_Test_Drives.png',
  }
  default_company_logo:any = 'assets/images/company-icon.png';
  constructor(
    public industryWallService:IndustryWallService,
    public common: CommonServiceService,
    private router: Router
  ) { }

  ngOnInit() {
    console.log('onnnnnnnnnnnnnnnnnn');
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.onInitCall();
   }

  // ngOnChanges(changes: SimpleChange){
  //   const currentValue = changes['industrySectionName']['currentValue'];
  //   const previousValue = changes['industrySectionName']['previousValue'];
  //   if (currentValue == 'industry_value_chain'){
  //     this.onInitCall();    
  //   }
  // }
  onInitCall(){
    console.log('value chain first call-----');
    this.setvalueChainCall();
    this.valueChainPageSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        var valueChainePageData = msg;
        console.log("Industry wall --- value chain page data :=====> ",msg);
        if(!this.common.isEmpty(valueChainePageData)){
          if(!this.common.isEmpty(valueChainePageData.widgets_data)){
            valueChainePageData.widgets_data.forEach(elv => {
              if(elv.widget_name == 'Valuechain_input'){
                // this.widgetNameArrData = [];
                if(elv.sub_widget_names_datapresent){
                  this.widgetNameArr = elv.sub_widget_names_datapresent;
                  if(elv.sub_widget_name == 'Overview'){
                    this.overview_data = elv.widget_data;
                  }else if(elv.sub_widget_name == 'Key_Challenges_&_Objectives'){
                    this.key_objective_data = elv.widget_data;
                  }else if(elv.sub_widget_name == 'Key_Technology_Trends'){
                    this.key_technology_data = elv.widget_data;
                  }else if(elv.sub_widget_name == 'Industry_Initiatives'){
                    this.industry_initiative_data = elv.widget_data;
                  }
                  // this.widgetNameArrData[elv.sub_widget_name] = elv.widget_data;
                  // console.log('ppppppppppppppppppppppppppppppp'+elv.sub_widget_name,this.widgetNameArrData);
                  this.widgetFilter = elv.filters;
                }
              }
            });
          }
          this.showLoader = false;           
        }else{
          this.showLoader = false;           
        }
      },(error: any) => {
        console.log('API ERROR : ',error); 
        this.showLoader = false;         
      }
    );
  }
  setvalueChainCall(){
    this.datatosend = {
      'job_type':'widget_data_request',
      'widget_name':this.widget_name,
      'sub_widget_name':this.sub_widget_name,
      'filters' : this.reqWidgetFilters
    }
    // if(this.valueChainPageSubscription){ this.valueChainPageSubscription.unsubscribe();    }
    //To send Request
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(this.datatosend);
  }
  onChangedWidgetFilterValue(event, wideget_filter_v, f_i, w_name){
    this.sub_widget_name = w_name;
    console.log('fffffffffffffffff'+f_i,event);
    if(event){
      this.selectedWidgetFilters[f_i] = event;
      this.reqWidgetFilters = [];
      this.reqWidgetFilters = [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }];
      this.widgetFilter.forEach((elev, k) => {
        if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selectedWidgetFilters[k])){
          var tmp = {
            'filter_name' : elev.filter_name,
            'top_filter' : false,
            'widget_filter' : false,
            'widget_name' : 'Valuechain_input',
            'sub_widget_filter' : true,
            'sub_widget_name' : w_name,
            'filter_values':this.selectedWidgetFilters[k]
          };
          this.reqWidgetFilters.push(tmp);
        }
      });
      this.setvalueChainCall();
    }
  }
  onChangeWidgetTab(ind, w_name){
    this.selectedWidgetTabIndex = ind;
    this.sub_widget_name = w_name;
    this.selectedWidgetFilters = [];
    this.widgetFilter = [];
    this.showLoader = true;
    this.setvalueChainCall();
  }
  ngOnDestroy(): void {
    // console.log('offfffffffffffffffffff');
    if(this.valueChainPageSubscription){ this.valueChainPageSubscription.unsubscribe();    }
  }
  get_key_stackholder_imgUrl(external_stakeholders_name){
    var tmpStr = external_stakeholders_name.trim();
    if(this.key_stackholder_arr[tmpStr]){
      return this.key_stackholder_arr[tmpStr]
    }else{
      return this.key_stackholder_arr['Customer'];
    }
  }
  get_stage_img(name)
  {
    var img_name = name.trim();
    img_name = img_name.split('/').join('_').toLowerCase();
    img_name = img_name.replace(/ /g,"_").replace('-',"_");
    if(this.stagesImages[img_name]){
      return this.stagesImages[img_name];
    }else{
      return this.stagesImages['Research_&_Development'];
      // return false;
    }
  }
  get_challenges_img(name)
  {
    var img_name = name.trim();
    img_name = img_name.split('/').join('_').toLowerCase();
    img_name = img_name.replace(/ /g,"_").replace('-',"_");
    if(this.challenges_img[img_name]){
      return this.challenges_img[img_name];
    }else{
      // return this.challenges_img[0];
      return false;
    }
    
  }
  get_priority_img(name)
  {
    var img_name = name.trim();
    img_name = img_name.split('/').join('_').toLowerCase();
    img_name = img_name.replace(/ /g,"_").replace('-',"_");
    if(this.priority_img[img_name]){
      return this.priority_img[img_name];
    }else{
      return false;
    }    
  }
  get_tech_img(name, type)
  {
    if(name){
      var img_name = name.trim();
      img_name = img_name.split('/').join('_').toLowerCase();
      img_name = img_name.replace(/ /g,"_").replace('-',"_");
      if(type == 'Technology'){
        if(this.tech_img[img_name]){
          return this.tech_img[img_name];
        }else{
          return false;
        }
      }else if(type == 'Trend'){
        if(this.trend_img[img_name]){
          return this.trend_img[img_name];
        }else{
          return false;
        }
      }
    }else{
      return false;
    }
  }
  onImgError(event) { 
    event.target.src = this.default_company_logo;
  }
  openCompanyLogoLink(url){
    window.open(url, '_blank');
  }
}
