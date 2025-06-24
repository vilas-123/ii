import { Component, Input, OnInit, SimpleChange, HostListener, ElementRef, ViewChildren, QueryList } from '@angular/core';
import { Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';
import { AUTO_STYLE, animate, state, style, transition, trigger } from '@angular/animations';
declare var $: any;
const DEFAULT_DURATION = 300;
import LeaderLine from "../../../../assets/js/leader-line.min.js"; //"../../../../assets/js/leader-line.min.js";
// declare var LeaderLine: any;
@Component({
  selector: 'app-value-chain-of-industry',
  templateUrl: './value-chain-of-industry.component.html',
  styleUrls: ['./value-chain-of-industry.component.css'],
  animations: [
    trigger('collapse', [
      state('false', style({ height: AUTO_STYLE, visibility: AUTO_STYLE })),
      state('true', style({ height: '0', visibility: 'hidden' })),
      transition('false => true', animate(DEFAULT_DURATION + 'ms ease-in')),
      transition('true => false', animate(DEFAULT_DURATION + 'ms ease-out'))
    ])
  ]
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
    // items: 3, 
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
          items: 2
        },
        767: {
          items: 4
        },
        1024: {
          items: 6
        }
    },
    onTranslate: () => {
        // console.log()
    }
  };
  keyChallengesCarouselOptions = {
    items: 4, 
    dots: true, 
    nav: false, 
    // navText:["<div class='nav-btn prev-slide'></div>","<div class='nav-btn next-slide'></div>"],
    navSpeed: 750,
    margin: 30,
    loop:true,
    // autoplaySpeed:3000,
    autoplay:false,
    responsiveClass:true,
    // singleItem:true,
    autoHeight:true,
    responsive: {
      0: {
        items: 1,
        dots: true,
        nav:false 
      },
      400: {
        items: 1,
        dots: true,
        nav:false
      },
      767: {
        items: 3,
        dots: true,
        nav:false
      },
      1024: {
        items: 4,
        dots: true,
        nav:false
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
    'distribution_and_outbound_logistics': 'assets/industry-wall/images/stages/Distribution_and_Outbound_Logistics_icon.png',
    
    //bfsi
    'front_office': 'assets/industry-wall/images/stages/Front_Office.png',
    'middle_office': 'assets/industry-wall/images/stages/Middle_Office.png',
    'back_office': 'assets/industry-wall/images/stages/Back_Office.png',
    'sales___marketing': 'assets/industry-wall/images/stages/Sales_and_Marketing_1.png',
    'sales_marketing': 'assets/industry-wall/images/stages/Sales_and_Marketing_1.png',
    'sales_order_creation': 'assets/industry-wall/images/stages/Sales_order_creation_1.png',
    'fund_accounting': 'assets/industry-wall/images/stages/Fund_accounting_1.png',
    'product_design': 'assets/industry-wall/images/stages/Product_Design_1.png',
    'transaction_&_claim_processing': 'assets/industry-wall/images/stages/Transaction_&_Claim_Processing_1.png',
    'compliance': 'assets/industry-wall/images/stages/Compliance_1.png',
    'regulatory_reporting': 'assets/industry-wall/images/stages/Regulatory_reporting_1.png',
    'customer_service': 'assets/industry-wall/images/stages/Customer_service_1.png',
    'onboarding_customers': 'assets/industry-wall/images/stages/Onboarding_customers_1.png',
    'asset_management_service': 'assets/industry-wall/images/stages/Asset_management_service_1.png',
    'security_setups': 'assets/industry-wall/images/stages/Security_setups_1.png',
    'investment_control': 'assets/industry-wall/images/stages/Investment_Control_1.png',
    'risk_management': 'assets/industry-wall/images/stages/Risk_Management_1.png',

    //Manufacturing
    'm_research_&_development': 'assets/industry-wall/images/stages/M/Research_and_Development.png',
    'm_supply_chain_&_manufacturing': 'assets/industry-wall/images/stages/M/Supply_Chain_and_Manufacturing.png',
    'm_marketing_&_sales': 'assets/industry-wall/images/stages/M/Marketing_and_Sales.png',
    'm_aftermarket_services': 'assets/industry-wall/images/stages/M/Aftermarket_Services.png',
    'm_customer_feedback': 'assets/industry-wall/images/stages/M/Customer_Feedback.png',
    'm_design_&_engineering': 'assets/industry-wall/images/stages/M/Design_&_Engineering.png',
    'm_design_and_engineering': 'assets/industry-wall/images/stages/M/Design_&_Engineering.png',
    'm_logistics_and_warehousing': 'assets/industry-wall/images/stages/M/Logistics_and_Warehousing.png',
    'm_production_&_assembly': 'assets/industry-wall/images/stages/M/Production_&_Assembly.png',
    'm_production_and_assembly': 'assets/industry-wall/images/stages/M/Production_&_Assembly.png',
    'm_prototype_development_&_testing': 'assets/industry-wall/images/stages/M/Prototype_Development_&_Testing.png',
    'm_quality_control': 'assets/industry-wall/images/stages/M/Quality_Control.png',

    // LifeSciences
    'l_marketing_&_sales': 'assets/industry-wall/images/stages/L/Marketing_and_Sales.png',
    'l_drug_discovery_&_clinical_development': 'assets/industry-wall/images/stages/L/Drug_Discovery_&_Clinical_Development.png',
    'l_manufacturing_&_supply_chain': 'assets/industry-wall/images/stages/L/Manufacturing_and_Supply_Chain.png',
    'l_patient_experience': 'assets/industry-wall/images/stages/L/Patient_Experience.png', 
    'l_clinical_development': 'assets/industry-wall/images/stages/L/Clinical_Development.png',
    'l_discovery': 'assets/industry-wall/images/stages/L/Discovery.png',
    'l_logistics_and_warehousing': 'assets/industry-wall/images/stages/L/Logistics_and_Warehousing.png',
    'l_preclinical_research': 'assets/industry-wall/images/stages/L/Preclinical_Research.png',
    
    // Ites
    'ites_analysis_and_planning': 'assets/industry-wall/images/stages/ites/Analysis_and_Planning.png',
    'ites_application_management': 'assets/industry-wall/images/stages/ites/Application_management.png',
    'ites_design': 'assets/industry-wall/images/stages/ites/Design.png',
    'ites_development': 'assets/industry-wall/images/stages/ites/Development.png',
    'ites_implementation': 'assets/industry-wall/images/stages/ites/Implementation.png',
    'ites_infrastructure_management': 'assets/industry-wall/images/stages/ites/Infrastructure_management.png',
    'ites_infrastructure_provisioning': 'assets/industry-wall/images/stages/ites/Infrastructure_Provisioning.png',
    'ites_integration_and_testing': 'assets/industry-wall/images/stages/ites/Integration_and_Testing.png',
    'ites_product_and_solution_development': 'assets/industry-wall/images/stages/ites/Product_and_Solution_Development.png',
    'ites_research_&_development_consulting': 'assets/industry-wall/images/stages/ites/Research_&_Development_Consulting.png',
    'ites_service_delivery_outbound': 'assets/industry-wall/images/stages/ites/Service_Delivery_Outbound.png'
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
    
    //BFSI
    'increasing_competition_from_new_entrants': 'assets/industry-wall/images/key-challenges/Increasing_Competition_from_New_Entrants.png',
    'legacy_core_banking_platforms': 'assets/industry-wall/images/key-challenges/bfsi/Legacy_core_banking_platforms.png',
    'declining_bank_profitability': 'assets/industry-wall/images/key-challenges/bfsi/Declining_bank_profitability.png',
    'cultural_and_technological_barrier': 'assets/industry-wall/images/key-challenges/bfsi/Cultural_and_technological_barrier.png',
    'frequently_changing_regulatory_compliance': 'assets/industry-wall/images/key-challenges/bfsi/Frequently_Changing_Regulatory_Compliance.png',
    'service_integration_and_infrastructure_challenge': 'assets/industry-wall/images/key-challenges/bfsi/Service_Integration_and_Infrastructure_challenge.png',
    'slow_adoption_of_technology': 'assets/industry-wall/images/key-challenges/bfsi/Slow_adoption_of_technology.png',
    'cyber_threats': 'assets/industry-wall/images/key-challenges/bfsi/Cyber_threats.png',
    'lacking_skilled_workforce': 'assets/industry-wall/images/key-challenges/bfsi/Lacking_skilled_workforce.png',
    'fragmented_infrastructure_&_data_silos': 'assets/industry-wall/images/key-challenges/bfsi/Fragmented_infrastructure_&_Data_Silos.png',

    //m
    'complex_interdependencies_in_supply_network': 'assets/industry-wall/images/key-challenges/m/Complex_Interdependencies_in_Supply_Network.png',
    'complex_interdependecies_in_supply_network': 'assets/industry-wall/images/key-challenges/m/Complex_Interdependencies_in_Supply_Network.png',
    'decline_of_traditional_retail': 'assets/industry-wall/images/key-challenges/m/Decline_of_Traditional_Retail.png',
    'increased_cyber_risk': 'assets/industry-wall/images/key-challenges/m/Increased_Cyber_Risk.png',
    'labor_and_material_shortage': 'assets/industry-wall/images/key-challenges/m/Labor_and_Material_Shortage.png',
    'machinery_silos': 'assets/industry-wall/images/key-challenges/m/Machinery_Silos.png',
    'need_for_increased_visibility': 'assets/industry-wall/images/key-challenges/m/Need_for_Increased_Visibility.png',
    'obstacles_in_digital_transformation': 'assets/industry-wall/images/key-challenges/m/Obstacles_in_Digital_Transformation.png',
    'obstacles_in_digital_transformation_of_industrial_sales_and_marketing': 'assets/industry-wall/images/key-challenges/m/Obstacles_in_Digital_Transformation.png',    
    'restarting_production_&_optimizing_logistics': 'assets/industry-wall/images/key-challenges/m/Restarting_production_&_optimizing_logistics.png',
    'restarting_production_and_optimizing_logistics': 'assets/industry-wall/images/key-challenges/m/Restarting_production_&_optimizing_logistics.png',
    'revenue_loss_due_to_equipment_failure': 'assets/industry-wall/images/key-challenges/m/Revenue_Loss_Due_to_Equipment_Failure.png',
    'technology_adoption_in_r&d_practice': 'assets/industry-wall/images/key-challenges/m/Technology_Adoption_in_R&D_practice.png',
    'unplanned_downtime': 'assets/industry-wall/images/key-challenges/m/Unplanned_Downtime.png',

    // Lifesciences
    'cost_control': 'assets/industry-wall/images/key-challenges/lifesciences/Cost_control.png',
    'covid_disruption_of_sales_reps': 'assets/industry-wall/images/key-challenges/lifesciences/Covid_disruption_of_sales_reps.png',
    'data_management': 'assets/industry-wall/images/key-challenges/lifesciences/Data_Management.png',
    'data_silos': 'assets/industry-wall/images/key-challenges/lifesciences/Data_Silos.png',
    'forecasting_supply_and_demand': 'assets/industry-wall/images/key-challenges/lifesciences/Forecasting_supply_and_demand.png',
    'increased_costs': 'assets/industry-wall/images/key-challenges/lifesciences/Increased_Costs.png',
    // 'increased_cyber_risk': 'assets/industry-wall/images/key-challenges/lifesciences/Increased_cyber_risk.png',
    'lack_of_efficient_customer_support': 'assets/industry-wall/images/key-challenges/lifesciences/Lack_of_efficient_customer_support.png',
    'lack_of_productivity': 'assets/industry-wall/images/key-challenges/lifesciences/Lack_of_productivity.png',
    'legacy_infrastructure': 'assets/industry-wall/images/key-challenges/lifesciences/Legacy_Infrastructure.png',
    'non_streamlined_supply_chains': 'assets/industry-wall/images/key-challenges/lifesciences/Non-streamlined_Supply_Chains.png',
    'stringent_regulatory_approvals': 'assets/industry-wall/images/key-challenges/lifesciences/Stringent_regulatory_approvals.png',
    'workplace_safety': 'assets/industry-wall/images/key-challenges/lifesciences/Workplace_Safety.png',
    
    // IT ITes
    // 'increasing_competition_from_new_entrants': 'assets/industry-wall/images/key-challenges/ites/Increasing_competition_from_new_entrants.png',
    'increasing_cyber_threats': 'assets/industry-wall/images/key-challenges/ites/Increasing_Cyber_Threats.png',
    'lack_of_cross_platform_functionality': 'assets/industry-wall/images/key-challenges/ites/Lack_of_Cross_Platform_Functionality.png',
    'lack_of_skilled_workforce': 'assets/industry-wall/images/key-challenges/ites/Lack_of_skilled_workforce.png',
    'lack_of_teamwork_and_collaboration': 'assets/industry-wall/images/key-challenges/ites/Lack_of_skilled_workforce.png',
    'legacy_&_outdated_technologies': 'assets/industry-wall/images/key-challenges/ites/Legacy_&_Outdated_Technologies.png',
    'low_level_of_innovation_and_digital_transformation': 'assets/industry-wall/images/key-challenges/ites/Low_level_of_Innovation_and_digital_transformation.png',
    'network_downtime': 'assets/industry-wall/images/key-challenges/ites/Network_downtime.png',
    'varying_data_protection_compliance_across_geographies': 'assets/industry-wall/images/key-challenges/ites/Varying_Data_Protection_compliance_across_geographies.png',
    'timely_meeting_slas': 'assets/industry-wall/images/key-challenges/ites/Timely_Meeting_SLAs.png',
    'lacking_investment_towards_customer_experience': 'assets/industry-wall/images/key-challenges/ites/Lacking_Investment_towards_Customer_experience.png',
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
    'outdated_distribution_models_1': 'assets/industry-wall/images/priorities/Outdated_Distribution_Models_1.png',

    //BFSI
    'enabling_omnichannel_customer_experience': 'assets/industry-wall/images/priorities/bfsi/Enabling_Omnichannel_customer_experience.png',
    'building_simple_and_easy_to_use_customer_interface': 'assets/industry-wall/images/priorities/bfsi/Building_simple_and_easy_to_use_customer_interface.png',
    'collaborating_with_fintechs_to_drive_digital_maturity': 'assets/industry-wall/images/priorities/bfsi/Collaborating_with_fintechs_to_drive_digital_maturity.png',
    'enhancing_digital_capabilities': 'assets/industry-wall/images/priorities/bfsi/Enhancing_digital_capabilities.png',
    'focusing_on_innovation_labs_for_digital_transformation': 'assets/industry-wall/images/priorities/bfsi/Focusing_on_Innovation_Labs_for_digital_transformation.png',
    'shift_towards_hybrid_working_model_during_pandemic': 'assets/industry-wall/images/priorities/bfsi/Shift_towards_hybrid_working_model_during_Pandemic.png',
    'enhancing_cybersecurity': 'assets/industry-wall/images/priorities/bfsi/Enhancing_Cybersecurity.png',
    'customer_retention_through_customer_satisfaction': 'assets/industry-wall/images/priorities/bfsi/Customer_retention_through_customer_satisfaction.png',
    'reducing_operational_cost_with_automation': 'assets/industry-wall/images/priorities/bfsi/Reducing_operational_cost_with_automation.png',

    //m
    'covid_19_proof_environment': 'assets/industry-wall/images/priorities/m/COVID_19_Proof_Environment.png',
    'covid__19_proof_environment': 'assets/industry-wall/images/priorities/m/COVID_19_Proof_Environment.png',
    'digitally_transforming_operations': 'assets/industry-wall/images/priorities/m/Digitally_Transforming_Operations.png',
    'employee_safety': 'assets/industry-wall/images/priorities/m/Employee_Safety.png',
    'localized_production': 'assets/industry-wall/images/priorities/m/Localized_Production.png',
    'omni_channel_customer_experience': 'assets/industry-wall/images/priorities/m/Omni_Channel_Customer_Experience.png',
    'resilient_&_transparent_supply_chains': 'assets/industry-wall/images/priorities/m/Resilient_&_Transparent_Supply_Chains.png',
    'workforce_retention_and_training': 'assets/industry-wall/images/priorities/m/Workforce_retention_and_training.png',

    // Lifesciences
    'accelerated_growth_of_decentralized_trials': 'assets/industry-wall/images/priorities/lifesciences/Accelerated_Growth_of_Decentralized_Trials.png',
    'cloud_migration': 'assets/industry-wall/images/priorities/lifesciences/Cloud_Migration.png',
    'data_driven_r&d': 'assets/industry-wall/images/priorities/lifesciences/Data-driven_R&D.png',
    'digitally_connected_supply_chains': 'assets/industry-wall/images/priorities/lifesciences/Digitally_Connected_Supply_Chains.png',
    'efficient_medical_supply_chain_management': 'assets/industry-wall/images/priorities/lifesciences/Efficient_Medical_Supply_Chain_Management.png',
    'localized_on_shore_production': 'assets/industry-wall/images/priorities/lifesciences/Localized_On-shore_Production.png',
    // 'omni_channel_customer_experience': 'assets/industry-wall/images/priorities/lifesciences/Omni-Channel_Customer_Experience.png',
    'optimizing_the_patient_experience': 'assets/industry-wall/images/priorities/lifesciences/Optimizing_the_Patient_Experience.png',
    'optimizing_the_patient_experience_(px)': 'assets/industry-wall/images/priorities/lifesciences/Optimizing_the_Patient_Experience.png',
    'primary_laboratory_safety': 'assets/industry-wall/images/priorities/lifesciences/Primary_Laboratory_Safety.png',
    'seamless_collaboration': 'assets/industry-wall/images/priorities/lifesciences/Seamless_Collaboration.png',
    'work_from_office': 'assets/industry-wall/images/priorities/lifesciences/Work_From_Office.png',

    // IT ITes
    'building_expertise_through_m&a': 'assets/industry-wall/images/priorities/ites/Building_expertise_through_M&A.png',
    // 'digitally_transforming_operations': 'assets/industry-wall/images/priorities/ites/Digitally_transforming_operations.png',
    'improve_analytical_capability_for_better_decision-making': 'assets/industry-wall/images/priorities/ites/Improve_analytical_capability_for_better_decision-making.png',
    'improve_analytical_capability_for_better_decision_making': 'assets/industry-wall/images/priorities/ites/Improve_analytical_capability_for_better_decision-making.png',
    'talent_acquisition_to_fill_skill_gaps': 'assets/industry-wall/images/priorities/ites/Talent_acquisition_to_fill_skill_gaps.png',
    'cybersecurity_to_reduce_business_risk': 'assets/industry-wall/images/priorities/ites/Cybersecurity_to_reduce_business_risk.png',
    'enhance_customer_experience_and_engagement': 'assets/industry-wall/images/priorities/ites/Enhance_customer_experience_and_engagement.png',
    'outsourcing_businesses_to_reduce_cost': 'assets/industry-wall/images/priorities/ites/Outsourcing_businesses_to_reduce_cost.png',
    'virtual_workspaces_collaboration_to_better_productivity': 'assets/industry-wall/images/priorities/ites/Virtual_workspaces_collaboration_to_better_productivity.png',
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
    'robotic_process_automation': 'assets/industry-wall/images/technologies/RPA.png',
    'rpa': 'assets/industry-wall/images/technologies/RPA.png',
    'rule_based_tasks': 'assets/industry-wall/images/technologies/Rule-based_tasks.png',
    'ucc_ucaas': 'assets/industry-wall/images/technologies/UCC_UCaaS.png',
    'ucaas': 'assets/industry-wall/images/technologies/UCC_UCaaS.png',
    'connectivity': 'assets/industry-wall/images/technologies/connectivity.png',
    'video_conferencing': 'assets/industry-wall/images/technologies/Video_Conferencing.png',
    'video_streaming': 'assets/industry-wall/images/technologies/Video_Streaming.png',
    'ai_&_analytics': 'assets/industry-wall/images/technologies/AI_&_Analytics_1.png',
    '3d_printing_additive_manufacturing': 'assets/industry-wall/images/technologies/3D_Printing_Additive_Manufacturing_1.png',
    'ar_vr': 'assets/industry-wall/images/technologies/AR_VR_1.png',
    'cloud_manufacturing': 'assets/industry-wall/images/technologies/cloud_manufacturing_1.png',
    'iiot_factory4.0': 'assets/industry-wall/images/technologies/IIoT_Factory4.0_1.png',
    
    'ai_&_ml': 'assets/industry-wall/images/technologies/AI_&_ML_1.png',
    'cloud_computing': 'assets/industry-wall/images/technologies/Cloud_Computing_1.png',
    //'ar_vr': 'assets/industry-wall/images/technologies/AR_VR_1.png',
    'iot_smart_laboratories': 'assets/industry-wall/images/technologies/IoT_Smart_Laboratories_1.png',
    'digital_platform_channel': 'assets/industry-wall/images/technologies/Digital_platform_channel_1.png',
    
    'augmented_analytics': 'assets/industry-wall/images/technologies/Augmented_analytics.png',
    'blockchain_distributed_ledger':'assets/industry-wall/images/technologies/Blockchain_Distributed_ledger.png',
    'distributed_ledger':'assets/industry-wall/images/technologies/Blockchain_Distributed_ledger.png',
    '5g':'assets/industry-wall/images/technologies/5G.png',
    'private_5g':'assets/industry-wall/images/technologies/5G.png',
    'automation': 'assets/industry-wall/images/technologies/RPA.png',
    'al': 'assets/industry-wall/images/technologies/AI_ML.png',
    'security': 'assets/industry-wall/images/technologies/Security.png',
    'audio_conferencing': 'assets/industry-wall/images/technologies/Audio_conference.png',
    'edge': 'assets/industry-wall/images/technologies/edge.png',
    'genai': 'assets/industry-wall/images/technologies/genai.png',
    'gen_ai': 'assets/industry-wall/images/technologies/genai.png',
    'cybersecurity': 'assets/industry-wall/images/technologies/cybersecurity.png',
    'quantum_computing': 'assets/industry-wall/images/technologies/quantum_computing.png',
    'network': 'assets/industry-wall/images/technologies/network.png',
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

    //bfsi
    'remote_and_virtual_assistance': 'assets/industry-wall/images/trends/bfsi/Remote_and_Virtual_assistance.png',
    'process_automation_for_repetitive_and_high_volume_tasks': 'assets/industry-wall/images/trends/bfsi/Process_Automation_for_repetitive_and_high_volume_tasks.png',
    'chatbots_to_increase_interaction_and_customer_service': 'assets/industry-wall/images/trends/bfsi/Chatbots_to_increase_interaction_and_customer_service.png',
    'communications_across_channels_to_attain_scalability': 'assets/industry-wall/images/trends/bfsi/Communications_across_channels_to_attain_scalability.png',
    'unified_communication_across_channels': 'assets/industry-wall/images/trends/bfsi/Communications_across_channels_to_attain_scalability.png',
    'mobile_app_experience': 'assets/industry-wall/images/trends/bfsi/Mobile_app_experience.png',
    'neo_banking_digital_banking': 'assets/industry-wall/images/trends/bfsi/Neo_banking_Digital_banking.png',
    'personalized_experience': 'assets/industry-wall/images/trends/bfsi/Personalized_Experience.png',
    'contactless_payments': 'assets/industry-wall/images/trends/bfsi/Remote_and_Virtual_assistance.png',    
    'open_banking': 'assets/industry-wall/images/trends/bfsi/Open_banking.png',
    'omnichannel_strategy': 'assets/industry-wall/images/trends/bfsi/Omnichannel_strategy.png',
    'expanding_network_and_it_infrastructure': 'assets/industry-wall/images/trends/bfsi/Expanding_network_and_IT_infrastructure.png',
    'teller_kiosk_for_virtual_assistance': 'assets/industry-wall/images/trends/bfsi/Teller_kiosk_for_virtual_assistance.png',
    'improved_transactions_and_security': 'assets/industry-wall/images/trends/bfsi/Improved_transactions_and_security.png',

    //m
    'm_advanced_process_automation': 'assets/industry-wall/images/trends/m/Advanced_Process_Automation.png',
    'm_automation_&_robotics': 'assets/industry-wall/images/trends/m/Automation_&_Robotics.png',
    'm_chatbot_on_websites': 'assets/industry-wall/images/trends/m/Chatbot_on_Websites.png',
    'm_industry_4.0': 'assets/industry-wall/images/trends/m/Industry_4.0.png',
    'm_livestreaming_on_social_media_platforms': 'assets/industry-wall/images/trends/m/Livestreaming_on_Social_Media_Platforms.png',
    'm_predictive_maintenance': 'assets/industry-wall/images/trends/m/Predictive_Maintenance.png',
    'm_prototype_development': 'assets/industry-wall/images/trends/m/Prototype_Development.png',
    'm_remote_assistance': 'assets/industry-wall/images/trends/m/Remote_Assistance.png',
    'm_remote_monitoring_&_operations': 'assets/industry-wall/images/trends/m/Remote_Monitoring_&_Operations.png',
    'm_supply_chain_transparency': 'assets/industry-wall/images/trends/m/Supply_Chain_Transparency.png',
    'm_transition_to_cloud': 'assets/industry-wall/images/trends/m/Transition_to_Cloud.png',
    'm_understanding_customer_preferences': 'assets/industry-wall/images/trends/m/Understanding_Customer_Preferences.png',
    'm_virtual_reality_headsets': 'assets/industry-wall/images/trends/m/Virtual_Reality_Headsets.png',  
    
    // Lifesciences
    'l_advanced_clinal_decision_making': 'assets/industry-wall/images/trends/lifesciences/Advanced_Clinal_Decision_Making.png',  
    'l_asset_tracking': 'assets/industry-wall/images/trends/lifesciences/Asset_Tracking.png',  
    'l_cloud_communication': 'assets/industry-wall/images/trends/lifesciences/Cloud_Communication.png',  
    'l_connected_laboratories': 'assets/industry-wall/images/trends/lifesciences/Connected_laboratories.png',  
    'l_digital_ecosystem': 'assets/industry-wall/images/trends/lifesciences/Digital_Ecosystem.png',  
    'l_extended_reality_experience': 'assets/industry-wall/images/trends/lifesciences/Extended_Reality_Experience.png',  
    'l_intelligent_automation': 'assets/industry-wall/images/trends/lifesciences/Intelligent_Automation.png',  
    'l_marketing_content_management': 'assets/industry-wall/images/trends/lifesciences/Marketing_Content_Management.png',  
    'l_medtech': 'assets/industry-wall/images/trends/lifesciences/MedTech.png',  
    'l_predictive_maintenance': 'assets/industry-wall/images/trends/lifesciences/Predictive_Maintenance.png', 
    'l_remote_patient_monitoring': 'assets/industry-wall/images/trends/lifesciences/Remote_Patient_Monitoring.png', 
    'l_research_advancement': 'assets/industry-wall/images/trends/lifesciences/Research_Advancement.png', 
    'l_seamless_communications': 'assets/industry-wall/images/trends/lifesciences/Seamless_Communications.png', 
    'l_supply_chain_transparency': 'assets/industry-wall/images/trends/lifesciences/Supply_Chain_Transparency.png', 
    'l_telemedicine': 'assets/industry-wall/images/trends/lifesciences/Telemedicine.png', 
    'l_workplace_safety': 'assets/industry-wall/images/trends/lifesciences/Workplace_Safety.png', 

    // IT ITes
    '5g_spurring_new_opportunities': 'assets/industry-wall/images/trends/ites/5G_Spurring_New_Opportunities.png',
    'private_5g': 'assets/industry-wall/images/trends/ites/5G_Spurring_New_Opportunities.png',
    'ai-driven_applications_across_business_functions': 'assets/industry-wall/images/trends/ites/AI-driven_applications_across_business_functions.png',
    'ai_driven_applications_across_business_functions': 'assets/industry-wall/images/trends/ites/AI-driven_applications_across_business_functions.png',
    'analytics_for_better_productivity': 'assets/industry-wall/images/trends/ites/Analytics_for_better_productivity.png',
    'automation_to_increase_productivity': 'assets/industry-wall/images/trends/ites/Automation_to_increase_productivity.png',
    'business_transformations_with_cloud': 'assets/industry-wall/images/trends/ites/Business_transformations_with_Cloud.png',
    'focus_on_blockchain_for_better_data_transparency': 'assets/industry-wall/images/trends/ites/Focus_on_Blockchain_for_better_data_transparency.png',
    'growth_in_iot_networks': 'assets/industry-wall/images/trends/ites/Growth_in_IoT_Networks.png',
    'hybrid_working_model': 'assets/industry-wall/images/trends/ites/Hybrid_working_model.png',
    'investing_on_r&d_innovations': 'assets/industry-wall/images/trends/ites/Investing_on_R&D_innovations.png',
    'predictive_analytics_to_track_customer_behavior': 'assets/industry-wall/images/trends/ites/Predictive_Analytics_to_track_customer_behavior.png',
    'prevalence_of_artificial_intelligence_for_it_operations_(aiops)': 'assets/industry-wall/images/trends/ites/Prevalence_of_Artificial_Intelligence_for_IT_Operations_(AIOps).png',
    'upskilling_employees_with_technology_tools': 'assets/industry-wall/images/trends/ites/Upskilling_employees_with_technology_tools.png', 
  }
  tech_img_display:any = {};
  default_company_logo:any = 'assets/images/company-icon.png';
  filtericon = 'assets/images/filter-icon.svg';
  showInnerClearFilter:boolean = false;
  recommendations_data:any = [];
  collapsed_key_external:boolean = false;
  collapsed_sub_stages_1:boolean = false;
  collapsed_sub_stages_2:boolean = false;
  collapsed_sub_stages_3:boolean = false;
  collapsed_sub_stages_4:boolean = false;
  collapsed_challenges:boolean = false;
  collapsed_priority:boolean = false;
  collapsed_tech_trend:boolean = false;
  substage_linking:any = [];

  @ViewChildren('div') divs:QueryList<ElementRef>;
  constructor(
    public industryWallService:IndustryWallService,
    public common: CommonServiceService,
    private router: Router
  ) { }

  ngOnInit() {
    // console.log('onnnnnnnnnnnnnnnnnn');
    this.tech_img_display = this.tech_img;
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.onInitCall();
   }

  ngOnChanges(changes: SimpleChange){
    if (changes.hasOwnProperty('topFilterValueChange')){
      const currentValue_topFilterValueChange = changes['topFilterValueChange']['currentValue'];
      if(currentValue_topFilterValueChange && !changes['topFilterValueChange']['firstChange']){
        this.resetCall();
        this.onInitCall();  
      }
    }    
  }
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
                    this.widgetFilter = elv.top_filters;
                    this.removeLeaderLine();
                    this.substage_linking = [];
                    for (let index = 0; index < this.overview_data.length; index++) {
                      const sub_stage_data = this.overview_data[index].sub_stage;
                      if(sub_stage_data){
                        sub_stage_data.forEach(element_v => {
                          if(element_v.connects_to_substage_number){
                            this.substage_linking.push({ 
                              'id1': elv.sub_widget_name + '_sub_stage_' + element_v.substage_number, 
                              'id2': elv.sub_widget_name+'_sub_stage_' + element_v.connects_to_substage_number
                            });
                          }
                        });
                      }
                    }
                    setTimeout(() => {
                      if(this.collapsed_sub_stages_1){
                        this.removeLeaderLine();
                      }else{
                        this.setSubstage();
                      }
                    }, 1000);
                  }else if(elv.sub_widget_name == 'Key_Challenges_&_Objectives'){
                    this.key_objective_data = elv.widget_data;
                    this.widgetFilter = elv.top_filters;
                    this.removeLeaderLine();
                    this.substage_linking = [];
                    for (let index = 0; index < this.key_objective_data.length; index++) {
                      const sub_stage_data = this.key_objective_data[index].sub_stage;
                      if(sub_stage_data){
                        sub_stage_data.forEach(element_v => {
                          if(element_v.connects_to_substage_number){
                            this.substage_linking.push({ 
                              'id1': elv.sub_widget_name + '_sub_stage_' + element_v.substage_number, 
                              'id2': elv.sub_widget_name+'_sub_stage_' + element_v.connects_to_substage_number
                            });
                          }
                        });
                      }
                    }
                    setTimeout(() => {
                      if(this.collapsed_sub_stages_2){
                        this.removeLeaderLine();
                      }else{
                        this.setSubstage();
                      }
                    }, 1000);
                  }else if(elv.sub_widget_name == 'Key_Technology_Trends'){
                    this.key_technology_data = elv.widget_data;
                    this.widgetFilter = elv.top_filters;
                    this.removeLeaderLine();
                    this.substage_linking = [];
                    for (let index = 0; index < this.key_technology_data.length; index++) {
                      const sub_stage_data = this.key_technology_data[index].sub_stage;
                      if(sub_stage_data){
                        sub_stage_data.forEach(element_v => {
                          if(element_v.connects_to_substage_number){
                            this.substage_linking.push({ 
                              'id1': elv.sub_widget_name + '_sub_stage_' + element_v.substage_number, 
                              'id2': elv.sub_widget_name+'_sub_stage_' + element_v.connects_to_substage_number
                            });
                          }
                        });
                      }
                    }
                    setTimeout(() => {
                      if(this.collapsed_sub_stages_3){
                        this.removeLeaderLine();
                      }else{
                        this.setSubstage();
                      }
                    }, 1000);
                  }else if(elv.sub_widget_name == 'Industry_Initiatives'){
                    this.industry_initiative_data = elv.widget_data;
                    this.widgetFilter = elv.top_filters;
                    this.removeLeaderLine();
                    this.substage_linking = [];
                    for (let index = 0; index < this.industry_initiative_data.length; index++) {
                      const sub_stage_data = this.industry_initiative_data[index].sub_stage;
                      if(sub_stage_data){
                        sub_stage_data.forEach(element_v => {
                          if(element_v.connects_to_substage_number){
                            this.substage_linking.push({ 
                              'id1': elv.sub_widget_name + '_sub_stage_' + element_v.substage_number, 
                              'id2': elv.sub_widget_name+'_sub_stage_' + element_v.connects_to_substage_number
                            });
                          }
                        });
                      }
                    }
                    setTimeout(() => {
                      if(this.collapsed_sub_stages_4){
                        this.removeLeaderLine();
                      }else{
                        this.setSubstage();
                      }               
                    }, 1000);
                  }else if(elv.sub_widget_name == 'Recommendations'){
                    let data = elv.widget_data;
                    if(!this.common.isEmpty(data)){
                      this.recommendations_data = [];
                      for(let key in data){
                        let obj = {};
                        obj['recom_data'] = {};
                        obj['tata_comms_lob'] = key;
                        let recom = '';
                        if(!this.common.isEmpty(data[key]['challenges'])){
                          obj['recom_data']['Challenges'] = data[key]['challenges']
                          recom += data[key]['challenges'].join(' ');
                        }
                        if(!this.common.isEmpty(data[key]['outcomes'])){
                          obj['recom_data']['Outcomes'] = data[key]['outcomes']
                          recom += data[key]['outcomes'].join(' ');
                        }
                        if(!this.common.isEmpty(data[key]['solutions'])){
                          obj['recom_data']['Solutions'] = data[key]['solutions']
                          recom += data[key]['solutions'].join(' ');
                        }
                        if(!this.common.isEmpty(data[key]['customer_logos'])){
                          obj['recom_data']['customer_logos'] = data[key]['customer_logos']
                        }
                        obj['recommendations'] = recom;
                        this.recommendations_data.push(obj);
                      }
                    }
                    // this.recommendations_data =  elv.widget_data;
                  }
                  // this.widgetNameArrData[elv.sub_widget_name] = elv.widget_data;
                  // console.log('ppppppppppppppppppppppppppppppp'+elv.sub_widget_name,this.widgetNameArrData);
                  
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
    
    //added second call for getting recommendation
    setTimeout(() => {
      var temp = this.sub_widget_name;
      this.sub_widget_name = 'Recommendations';
      this.setvalueChainCall();
      this.sub_widget_name = temp;
    }, 1000);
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
            'widget_name' : this.widget_name,
            'sub_widget_filter' : true,
            'sub_widget_name' : w_name,
            'filter_values':this.selectedWidgetFilters[k]
          };
          this.reqWidgetFilters.push(tmp);
        }
      });
      this.showInnerClearFilter = true;
      this.setvalueChainCall();
    }
  }
  onChangeWidgetTab(ind, w_name){
    this.selectedWidgetTabIndex = ind;
    this.sub_widget_name = w_name;
    this.selectedWidgetFilters = [];
    this.widgetFilter = [];
    this.showLoader = true;
    this.showInnerClearFilter = false;
    this.removeLeaderLine();
    this.setvalueChainCall();
    if(w_name == 'Overview'){
      this.sub_widget_name = 'Recommendations';
      this.setvalueChainCall();
      this.sub_widget_name = w_name;
    }
  }
  ngOnDestroy(): void {
    // console.log('offfffffffffffffffffff');
    if(this.valueChainPageSubscription){ this.valueChainPageSubscription.unsubscribe();    }    
    this.removeLeaderLine();
  }
  linePosition:any = [];
  setSubstage(){
    console.log('this.substage_linking', this.substage_linking);
    if(this.substage_linking.length){
      this.substage_linking.forEach((elev,i) => {
        // this.leader(elev.id1, elev.id2);
        this.linePosition[i] = this.leader(elev.id1, elev.id2);
      });
    }
  }
  removeLeaderLine(){
    if(this.linePosition){
      this.linePosition.forEach((line)=>{
        // console.log('line==>',line);
        if(line._id){
          line.remove();
        }
      });
    }
    this.linePosition = [];
    if(document.querySelectorAll('svg.leader-line')){
      Array.from(document.querySelectorAll('svg.leader-line')).forEach(function(a){
        if(a){ a.remove(); }
      });
    }
    // Array.from(document.querySelectorAll('svg#leader-line-defs')).forEach(function(a){
    //   if(a){ a.remove(); }
    // });
  }
  removeLeaderLineFromDOM(){
    Array.from(document.querySelectorAll('svg.leader-line')).forEach(function(a){
      if(a){
        a.remove();
      }
    });
    Array.from(document.querySelectorAll('svg#leader-line-defs')).forEach(function(a){
      if(a){ a.remove(); }
    });
  }
  clearInnerFilters(w_name){
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.sub_widget_name = w_name;
    this.selectedWidgetFilters = [];
    this.showInnerClearFilter = false;
    this.showLoader = true;
    this.setvalueChainCall();
  }
  resetCall(){
    this.selectedWidgetTabIndex = 0;
    this.sub_widget_name = '';
    this.selectedWidgetFilters = [];
    this.widgetFilter = [];
    this.showLoader = true;
    this.showInnerClearFilter = false;
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.collapsed_key_external = false;
    this.collapsed_sub_stages_1 = false;
    this.collapsed_sub_stages_2 = false;
    this.collapsed_sub_stages_3 = false;
    this.collapsed_sub_stages_4 = false;
    this.collapsed_challenges = false;
    this.collapsed_priority = false;
    this.removeLeaderLine();
    this.substage_linking = [];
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
    if(this.industryWallService.iw_top_selected_filter[0] == 'Manufacturing'){
      img_name = 'm_' + img_name;
    }else if(this.industryWallService.iw_top_selected_filter[0] == 'LifeSciences'){
      img_name = 'l_' + img_name;
    }else if(this.industryWallService.iw_top_selected_filter[0] == 'IT ITes' || this.industryWallService.iw_top_selected_filter[0] == 'IT-ITes'){
      img_name = img_name.replace(/_+/g, '_');
      img_name = 'ites_' + img_name;
    }
    if(this.stagesImages[img_name]){
      return this.stagesImages[img_name];
    }else{
      // console.log('sssssssss   ',img_name);
      return this.stagesImages['Research_&_Development'];
      // return false;
    }
  }
  get_challenges_img(name)
  {
    var img_name = name.trim().replace(/^\s+|\s+$|\s+(?=\s)/g, "");
    img_name = img_name.split('/').join('_').toLowerCase();
    img_name = img_name.replace(/ /g,"_").replace('-',"_");
    if(this.challenges_img[img_name]){
      return this.challenges_img[img_name];
    }else{
      console.log(img_name);
      // return this.challenges_img[0];
      return false;
    }
    
  }
  get_priority_img(name)
  {
    var img_name = name.trim().replace(/^\s+|\s+$|\s+(?=\s)/g, "");
    img_name = img_name.split('/').join('_').toLowerCase();
    img_name = img_name.replace(/ /g,"_").replace('-',"_");
    if(this.priority_img[img_name]){
      return this.priority_img[img_name];
    }else{
      // console.log(img_name);
      return false;
    }    
  }
  get_tech_img(name, type)
  {
    //console.log("name ang type--", name, type)
    if(name){
      //console.log('check for name connect ==',name)
      var img_name = name.trim();
      img_name = img_name.split('/').join('_').toLowerCase();
      img_name = img_name.replace(/ /g,"_").replace('-',"_");
      if(type == 'Technology'){
        img_name = img_name.replace(/_+/g, '_');
        console.log("* image name is --", img_name)
        if(this.tech_img[img_name]){
          return this.tech_img[img_name];
        }else{
          // console.log(img_name);
          return false;
        }
      }else if(type == 'Trend'){
        if(this.industryWallService.iw_top_selected_filter[0] == 'Manufacturing'){
          img_name = 'm_' + img_name;
        }else if(this.industryWallService.iw_top_selected_filter[0] == 'LifeSciences'){
          img_name = 'l_' + img_name;
        }
        if(this.trend_img[img_name]){
          return this.trend_img[img_name];
        }else{
          // console.log(img_name);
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
  openCompanyLogoLink(url,heading,company_name){
    this.setUserTracking('SourceLink',{sheet_name: 'Initiatives','heading': heading +' - '+ company_name, source_link: url});
    window.open(url, '_blank');
  }
  toggle(key, w_name = '', click_text = '') {
    if(w_name){
      if(this.sub_widget_name == ''){
        this.sub_widget_name = w_name;
      }
    }
    if(key == 'key_external'){
      this.collapsed_key_external = !this.collapsed_key_external;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Key External Stakeholders'});
    } else if(key == 'sub_stages_1'){
      this.collapsed_sub_stages_1 = !this.collapsed_sub_stages_1;
      if(this.collapsed_sub_stages_1){
        this.removeLeaderLine();
      }else{
        this.setSubstage();
      }
      this.setUserTracking('Expand/Collapse', {'stage_name': click_text });
    } else if(key == 'sub_stages_2'){
      this.collapsed_sub_stages_2 = !this.collapsed_sub_stages_2;
      if(this.collapsed_sub_stages_2){
        this.removeLeaderLine();
      }else{
        this.setSubstage();
      }
      this.setUserTracking('Expand/Collapse', {'stage_name': click_text });
    } else if(key == 'sub_stages_3'){
      this.collapsed_sub_stages_3 = !this.collapsed_sub_stages_3;
      if(this.collapsed_sub_stages_3){
        this.removeLeaderLine();
      }else{
        this.setSubstage();
      }
      this.setUserTracking('Expand/Collapse', {'stage_name': click_text });
    } else if(key == 'sub_stages_4'){
      this.collapsed_sub_stages_4 = !this.collapsed_sub_stages_4;
      if(this.collapsed_sub_stages_4){
        this.removeLeaderLine();
      }else{
        this.setSubstage();
      }
      this.setUserTracking('Expand/Collapse', {'stage_name': click_text });
    } else if(key == 'challenges'){
      this.collapsed_challenges = !this.collapsed_challenges;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Challenges'});
    } else if(key == 'priority'){
      this.collapsed_priority = !this.collapsed_priority;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Priority'});
    } else if(key == 'tech_trend'){
      this.collapsed_tech_trend = !this.collapsed_tech_trend;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Technology Trends'});
    }
  }

  expand(key) {
    if(key == 'key_external'){
      this.collapsed_key_external = false;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Key External Stackholders'});
    } else if(key == 'sub_stages_1'){
      this.collapsed_sub_stages_1 = false;
    } else if(key == 'sub_stages_2'){
      this.collapsed_sub_stages_2 = false;
    } else if(key == 'sub_stages_3'){
      this.collapsed_sub_stages_3 = false;
    } else if(key == 'sub_stages_4'){
      this.collapsed_sub_stages_4 = false;
    } else if(key == 'challenges'){
      this.collapsed_challenges = false;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Challenges'});
    } else if(key == 'priority'){
      this.collapsed_priority = false;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Priority'});
    } else if(key == 'tech_trend'){
      this.collapsed_tech_trend = false;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Technology Trends'});
    }
  }

  collapse(key) {
    if(key == 'key_external'){
      this.collapsed_key_external = true;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Key External Stackholders'});
    } else if(key == 'sub_stages_1'){
      this.collapsed_sub_stages_1 = true;
    } else if(key == 'sub_stages_2'){
      this.collapsed_sub_stages_2 = true;
    } else if(key == 'sub_stages_3'){
      this.collapsed_sub_stages_3 = true;
    } else if(key == 'sub_stages_4'){
      this.collapsed_sub_stages_4 = true;
    } else if(key == 'challenges'){
      this.collapsed_challenges = true;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Challenges'});
    } else if(key == 'priority'){
      this.collapsed_priority = true;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Priority'});
    } else if(key == 'tech_trend'){
      this.collapsed_tech_trend = true;
      this.setUserTracking('Expand/Collapse', {'sheet_name': 'Technology Trends'});
    }
  }
  leaderDraw(start, end) { return new LeaderLine(start, end); }
  leader(id, id2) {
    // console.log(id, id2);
    let startEl = window.document.getElementById(id);
    let endEl = window.document.getElementById(id2);
    if (startEl !== null && endEl !== null) {
      return new LeaderLine(
        startEl,
        endEl, 
        {
          endPlugOutline: false,
          color: '#383838', size: 3,
          animOptions: { duration: 3000, timing: 'linear' }
        }
      );
    }
  }  
  setUserTracking(click_type?:any, tracking_data?:any, event_name:any = 'click'){
    this.industryWallService.setUserTracking(this.widget_name, this.sub_widget_name, this.reqWidgetFilters, click_type, tracking_data, event_name);
  }
  
  getTechInfoIcon(iconImg){
    if(iconImg.indexOf('_1') > -1){
      return true;
    }else{
      return false;
    }
  }
  tm;
  @HostListener('window:resize',['$event'])
  onResize(event){
    if(event){
      this.removeLeaderLine();
      
      clearTimeout(this.tm); 
      this.tm = setTimeout(() => { this.resEnded() }, 500);
    }
  }
  resEnded() { console.log('ended');
    // this.removeLeaderLine();
    this.setSubstage(); 
    // if(this.linePosition){
    //   this.linePosition.forEach((line)=>{
    //     line.position();
    //   });
    // } 
  }

  //to expand recommendations
  expandanim(type, rec_val, index){
    
    let expandtag = this.divs.filter((element, i) =>i === index)
    
    if(type === 'open'){
      
      expandtag[0].nativeElement['id'] = 'makefull';
      setTimeout(() => {
        expandtag[0].nativeElement['children'][0].firstChild.classList.remove('thumbnailShow');
        expandtag[0].nativeElement['children'][0].firstChild.classList.add('thumbnailHide');
        expandtag[0].nativeElement['children'][0].lastChild.style.display = 'block';

        setTimeout(() => {
          expandtag[0].nativeElement['children'][0].firstChild.style.display = 'none';
        }, 100);
        setTimeout(() => {
          expandtag[0].nativeElement['children'][0].lastChild.classList.remove('slidehide');
          expandtag[0].nativeElement['children'][0].lastChild.classList.add('slideshow');
        }, 300);
        // this.scrollToTop(expandtag);
        
      }, 300);
    } else if(type === 'close'){
      expandtag[0].nativeElement['children'][0].lastChild.classList.remove('slideshow');
      expandtag[0].nativeElement['children'][0].lastChild.classList.add('slidehide');
      setTimeout(() => {
        expandtag[0].nativeElement['id'] = 'custom-pad';
        setTimeout(() => {
          expandtag[0].nativeElement['children'][0].lastChild.style.display = 'none';
          expandtag[0].nativeElement['children'][0].firstChild.classList.remove('thumbnailHide');
          expandtag[0].nativeElement['children'][0].firstChild.classList.add('thumbnailShow');
        }, 300);
        setTimeout(() => {
          expandtag[0].nativeElement['children'][0].firstChild.style.display = 'block';
        }, 100);
      }, 400);
    }

    this.setUserTracking('ReadMore',{sheet_name: 'Recommendation', heading: rec_val.tata_comms_lob, text:rec_val.recommendations});
  }
}
