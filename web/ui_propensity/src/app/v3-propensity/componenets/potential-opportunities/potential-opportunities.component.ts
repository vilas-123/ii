import { Component, OnInit } from '@angular/core';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-potential-opportunities',
  templateUrl: './potential-opportunities.component.html',
  styleUrls: ['./potential-opportunities.component.css']
})
export class PotentialOpportunitiesComponent implements OnInit {

  matrixOf: any = { y: 3, x: 3 };
  all_product_names = [
    "MANAGED PUBLIC CLOUD",
    "SIEM + SOC",
    "IZO PRIVATE CLOUD",
    "IZO Cloud storage",
    "MHS"
  ]
  
  chartData: any = {};
  accId: string;
  productGridCategories = [{'cat': 'Possibility of a new opportunity', 'class':'possibility-of-opportunity'} , {'cat': 'Possibility to churn competition', 'class': 'possibility-of-competition'}, {'cat': 'Possibility of upsell', 'class': 'possibility-of-upsell'}];
  catPopup = ['No previous Open / Won / Lost opportunity for the product, but 1st / 3rd party Intent is present', 'Previously Dropped / Lost opportunity exists for the product and 1st / 3rd party Intent is also present', 'Previously Won opportunity exists for the product and 1st / 3rd party Intent is also present'];
  
  constructor(private common: CommonServiceService) { }

  ngOnInit() {
    this.chartData = {
      "INTEGRATED SECURE NETWORK, VUTM, SWG , ZSCALER , MANAGED CPE": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with moderate levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 3,
        "icp_rating": "2"
      },
      "INTERNET SERVICES": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with high levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 3,
        "icp_rating": "3"
      },
      "SIM CONNECT": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with moderate levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 2,
        "icp_rating": "2"
      },
      "Mobile Network enablement (MVNE)": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with moderate levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 2,
        "icp_rating": "2"
      },
      "GHCC": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "No",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Unestablished: Customer is showing inconsistent / low interest (not able to establish a behaviour)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "0",
        "box_type": 0,
        "icp_rating": "2"
      },
      "IZO WAN / SD-WAN": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with high levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 1,
        "icp_rating": "2"
      },
      "GSIP": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "No",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Unestablished: Customer is showing inconsistent / low interest (not able to establish a behaviour)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "0",
        "box_type": 0,
        "icp_rating": "3"
      },
      "UCAAS": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "No",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Unestablished: Customer is showing inconsistent / low interest (not able to establish a behaviour)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "0",
        "box_type": 0,
        "icp_rating": "1"
      },
      "GVPN": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with high levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 3,
        "icp_rating": "2"
      },
      "IOT CONNECT": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with moderate levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 2,
        "icp_rating": "2"
      },
      "ETHERNET": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with high levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 3,
        "icp_rating": "3"
      },
      "Managed DDoS": {
        "tooltip_data": [
          {
            "value": "No",
            "key": "Engagement on Tata Communications website"
          },
          {
            "value": "Yes",
            "key": "Engagement on other Websites/ Journals/ Review portals"
          },
          {
            "value": "Researching: Customer is currently researching solutions but has not shown relevant engagement on our website (with moderate levels of interest on B2B websites)",
            "key": "Degree of Account's focus"
          },
          {
            "value": "Yes",
            "key": "Account engaging above relative threshold?"
          },
          {
            "value": "No",
            "key": "Related Qualified Lead?"
          },
          {
            "value": "Yes",
            "perform_operation": "pop_up",
            "key": "Product related content?"
          }
        ],
        "engagment_rating": "1",
        "box_type": 3,
        "icp_rating": "3"
      },
      "flag": "propensity_grid"
    }
    this.chartData['flag'] = "propensity_grid";
    this.accId = this.common.accountId;
  }

}
